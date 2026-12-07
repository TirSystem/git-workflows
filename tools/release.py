"""Create a release of a repository: version tag, release page, major tag.

Run by the job `release` of .gitea/scoped_workflows/cd.yml in any
repository, on a push to the default branch that changes CHANGELOG.md, or by
hand to retry (ADR-0017, ADR-0019, ADR-0006, ADR-0007, MIL-020). It publishes a release
only when all of these hold, and stops before any write when one does not:

    - the version is MAJOR.MINOR.PATCH and CHANGELOG.md has an entry for it, in
      either heading format (`## [1.2.0] - date` or `## 0.18.0 (date)`);
    - the commit is the tip of the default branch, which is read from the API;
    - the validation run of that commit ("CI / validate (push)") is green; the
      script waits for it up to RELEASE_VALIDATION_WAIT_SECONDS (cd.yml has
      waited already and sets 0);
    - the tag vMAJOR.MINOR.PATCH does not exist yet.

When no version is given, the newest numbered entry of the changelog is the
version. If its tag exists already there is nothing to release: the run ends
green and writes nothing, so an edit of the changelog that adds no entry, and a
second run, are safe. On a push, a commit that is no longer the tip is skipped
the same way, because the newer commit has its own run.

The changelog is the opt-in. A repository without CHANGELOG.md has nothing to
release, so when no version and no CHANGELOG_FILE is given the run ends green
before it asks for the token or calls the API: a manual start of CD runs this
job in every repository (MIL-024).

It then creates the release page (which creates the tag) from the changelog
entry. From version 1.0.0 it also moves the major tag vMAJOR to the commit when
the version is the highest of its major version; a 0.x release makes no major
tag, and exact tags are never moved. It reads its settings from the environment:

    GITEA_API_URL        Gitea API base, for example https://host/api/v1
    SOURCE_REPOSITORY    owner/repo that is released
    RELEASE_CREDENTIALS  the organization secret TOKEN_FOR_GITEA_RELEASE, as
                         clear text; there is no fallback to another token
    RELEASE_VERSION      optional, the version, for example 1.0.0 (no leading v);
                         when empty, the newest released entry of CHANGELOG.md
    RELEASE_SHA          the commit to release
    RELEASE_DRY_RUN      "true" (default) checks and prints, writes nothing
    RELEASE_EVENT        the event that started the run (push or
                         workflow_dispatch); only "push" skips a commit that is
                         not the tip
    RELEASE_VALIDATION_WAIT_SECONDS
                         how long to wait for the validation run (default 600)
    RELEASE_BRANCH       optional override of the default branch (for tests)
    VALIDATION_CONTEXT   the status context that must be green
                         (default: CI / validate (push))
    CHANGELOG_FILE       default: CHANGELOG.md

Every failure is printed as ``ERROR: [category] message`` with the categories
configuration, validation, credentials, permissions and api; no secret value
is printed.
"""

import importlib.util
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REQUEST_TIMEOUT_SECONDS = 30
DEFAULT_CONTEXT = "CI / validate (push)"
DEFAULT_VALIDATION_WAIT_SECONDS = 600
VALIDATION_POLL_SECONDS = 15
FIRST_MAJOR_TAG_VERSION = (1, 0, 0)
# Every call the script can make, relative to /repos/{owner}/{repo}. The
# credentials guide lists the same calls and a test compares the two.
API_CALLS = (
    ("GET", ""),
    ("GET", "/branches/{branch}"),
    ("GET", "/commits/{sha}/statuses"),
    ("GET", "/tags"),
    ("POST", "/releases"),
    ("DELETE", "/tags/{tag}"),
    ("POST", "/tags"),
)
_VERSION = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
_TAG = re.compile(r"^v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")


def load_commit_status():
    """Import tools/commit_status.py, which sits next to this file."""
    path = Path(__file__).resolve().parent / "commit_status.py"
    spec = importlib.util.spec_from_file_location("commit_status", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


commit_status = load_commit_status()


class WorkflowError(RuntimeError):
    """A failure with a category.

    configuration: a setting or the changelog is missing or malformed.
    validation:    the release is not allowed (commit, run, tag or changelog).
    credentials:   Gitea rejected the token (HTTP 401).
    permissions:   the token is valid but not allowed (HTTP 403).
    api:           any other API or network failure.
    """

    def __init__(self, category, message):
        super().__init__(f"[{category}] {message}")
        self.category = category
        self.detail = message


def load_changelog_module():
    """Import tools/changelog.py, which sits next to this file."""
    path = Path(__file__).resolve().parent / "changelog.py"
    spec = importlib.util.spec_from_file_location("changelog", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def request_json(url, method="GET", headers=None, body=None):
    request = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8") if body is not None else None,
        headers=headers or {},
        method=method,
    )
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            content = response.read()
            return json.loads(content) if content else None
    except urllib.error.HTTPError as error:
        target = url.split("?")[0]
        detail = f"Gitea API request failed with HTTP {error.code} ({error.reason}) for {method} {target}"
        if error.code == 401:
            raise WorkflowError("credentials", f"{detail}. The token was rejected.") from None
        if error.code == 403:
            raise WorkflowError(
                "permissions",
                f"{detail}. The token lacks write access to the contents of the repository.",
            ) from None
        raise WorkflowError("api", detail) from None
    except (urllib.error.URLError, TimeoutError) as error:
        raise WorkflowError("api", f"Gitea API is unreachable ({error}).") from None


def parse_version(raw):
    """Return the version as a tuple, or raise a configuration error."""
    text = (raw or "").strip()
    match = _VERSION.match(text)
    if not match:
        raise WorkflowError(
            "configuration",
            f"'{text}' is not a version MAJOR.MINOR.PATCH (write 1.0.0, without a leading v).",
        )
    return tuple(int(part) for part in match.groups())


def parse_wait(raw):
    """Return the seconds to wait for the validation run, or raise a configuration error."""
    text = (raw or "").strip()
    if not text:
        return DEFAULT_VALIDATION_WAIT_SECONDS
    if not text.isdigit():
        raise WorkflowError(
            "configuration", f"RELEASE_VALIDATION_WAIT_SECONDS must be a whole number of seconds, not '{text}'."
        )
    return int(text)


def split_repository(full_name):
    owner, separator, repo = (full_name or "").partition("/")
    if not separator or not owner or not repo:
        raise WorkflowError("configuration", "Could not determine the Gitea repository.")
    return owner, repo


def release_notes(changelog_text, version, changelog):
    """Return the release page text for a version, or fail as a validation error."""
    problems = changelog.validate(changelog_text)
    if problems:
        raise WorkflowError("validation", "CHANGELOG.md breaks its convention: " + "; ".join(problems))
    try:
        return changelog.notes(changelog_text, version)
    except LookupError as error:
        raise WorkflowError("validation", str(error)) from None


def list_tag_names(api, headers, request):
    """Return every tag name of the repository."""
    names = []
    page = 1
    while True:
        batch = request(f"{api}/tags?limit=50&page={page}", headers=headers)
        if not batch:
            return names
        names += [item["name"] for item in batch]
        if len(batch) < 50:
            return names
        page += 1


def default_branch(api, headers, request):
    """Return the default branch of the repository, as the API reports it."""
    name = ((request(api, headers=headers) or {}).get("default_branch") or "").strip()
    if not name:
        raise WorkflowError("api", "Gitea did not report the default branch of the repository.")
    return name


def tip_of(api, headers, request, branch):
    """Return the commit id at the tip of the branch, or an empty string."""
    tip = request(f"{api}/branches/{urllib.parse.quote(branch, safe='')}", headers=headers)
    return (tip or {}).get("commit", {}).get("id", "")


def find_validation(api, headers, request, sha, context):
    """Return (context as reported, state) of the validation run, or (None, None)."""
    try:
        statuses = commit_status.read_statuses(lambda path: request(f"{api}{path}", headers=headers), sha)
    except commit_status.UnreadableStatuses as error:
        raise WorkflowError("api", str(error)) from None
    return commit_status.find_status(statuses, context)


def wait_for_validation(api, headers, request, sha, context, limit, sleep, clock):
    """Return when the validation run of the commit is green.

    A run that has not been reported yet or is pending is waited for, up to
    limit seconds, because on a push it starts at the same time as the release.
    A run that ended without success stops the release at once.
    """
    deadline = clock() + limit
    while True:
        found, state = find_validation(api, headers, request, sha, context)
        if state == "success":
            return
        if state not in (None, "pending"):
            raise WorkflowError(
                "validation", f"The validation run '{found}' of {sha[:7]} is {state}, not success."
            )
        if clock() >= deadline:
            if state is None:
                raise WorkflowError(
                    "validation",
                    f"No validation run '{context}' was found for {sha[:7]} after waiting {limit} seconds; "
                    "run it first.",
                )
            raise WorkflowError(
                "validation",
                f"The validation run '{found}' of {sha[:7]} was still pending after {limit} seconds.",
            )
        sleep(VALIDATION_POLL_SECONDS)


def plan_tags(tags, version):
    """Return (exact tag, major tag or None for a 0.x version, whether the major tag moves)."""
    exact = "v{}.{}.{}".format(*version)
    if exact in tags:
        raise WorkflowError("validation", f"The tag {exact} already exists; tags are never moved.")
    if version < FIRST_MAJOR_TAG_VERSION:
        return exact, None, False
    major = f"v{version[0]}"
    same_major = [
        tuple(int(p) for p in m.groups())
        for m in (_TAG.match(name) for name in tags)
        if m and int(m.group(1)) == version[0]
    ]
    moves = all(version > other for other in same_major)
    return exact, major, moves


def publish(api, headers, request, sha, exact, major, moves, notes, major_exists):
    """Create the release page (and with it the tag), then move the major tag."""
    request(
        f"{api}/releases",
        method="POST",
        headers=headers,
        body={
            "tag_name": exact,
            "target_commitish": sha,
            "name": exact,
            "body": notes,
            "draft": False,
            "prerelease": False,
        },
    )
    if not moves or major is None:
        return
    if major_exists:
        request(f"{api}/tags/{major}", method="DELETE", headers=headers)
    request(
        f"{api}/tags",
        method="POST",
        headers=headers,
        body={"tag_name": major, "target": sha, "message": f"{major} points to {exact}"},
    )


def _major_sentence(major, moves):
    if major is None:
        return "; no major tag for a 0.x release."
    return f" and point {major} to it." if moves else f" and leave {major} where it is."


def _major_outcome(major, moves, exact, version):
    if major is None:
        return "no major tag for a 0.x release"
    if moves:
        return f"The major tag {major} now points to {exact}."
    return f"The major tag {major} was not moved: a higher {version[0]}.x release exists."


def main(request=request_json, sleep=time.sleep, clock=time.monotonic):
    owner, repo = split_repository(os.environ.get("SOURCE_REPOSITORY"))
    sha = (os.environ.get("RELEASE_SHA") or "").strip()
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise WorkflowError("configuration", "RELEASE_SHA must be the 40-character commit to release.")
    requested = (os.environ.get("RELEASE_VERSION") or "").strip()
    named_changelog = os.environ.get("CHANGELOG_FILE")
    changelog_path = Path(named_changelog or "CHANGELOG.md")
    # lexists: a broken link or a folder of that name is a fault to report, not a missing opt-in.
    if not requested and not named_changelog and not os.path.lexists(changelog_path):
        print(f"Nothing to release: this repository has no {changelog_path}.")
        return 0
    token = (os.environ.get("RELEASE_CREDENTIALS") or "").strip()
    if not token:
        raise WorkflowError("configuration", "TOKEN_FOR_GITEA_RELEASE is missing or empty.")
    dry_run = (os.environ.get("RELEASE_DRY_RUN") or "true").strip().lower() != "false"
    context = os.environ.get("VALIDATION_CONTEXT") or DEFAULT_CONTEXT
    event = (os.environ.get("RELEASE_EVENT") or "").strip()
    wait = parse_wait(os.environ.get("RELEASE_VALIDATION_WAIT_SECONDS"))

    changelog = load_changelog_module()
    try:
        text = changelog_path.read_text(encoding="utf-8")
    except OSError as error:
        raise WorkflowError("configuration", f"Cannot read {changelog_path}: {error}") from None
    derived = not requested
    if derived:
        try:
            requested = changelog.latest_version(text)
        except LookupError as error:
            raise WorkflowError("validation", str(error)) from None
    version = parse_version(requested)
    name = "{}.{}.{}".format(*version)
    notes = release_notes(text, name, changelog)

    api_url = os.environ["GITEA_API_URL"].rstrip("/")
    api = f"{api_url}/repos/{urllib.parse.quote(owner, safe='')}/{urllib.parse.quote(repo, safe='')}"
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/json",
        "Content-Type": "application/json",
    }

    branch = (os.environ.get("RELEASE_BRANCH") or "").strip() or default_branch(api, headers, request)
    tags = list_tag_names(api, headers, request)
    exact = "v{}.{}.{}".format(*version)
    if derived and exact in tags:
        print(f"Nothing to release: the newest entry of the changelog, {exact}, has its tag already.")
        return 0
    tip_sha = tip_of(api, headers, request, branch)
    if tip_sha != sha:
        if event == "push":
            print(f"Nothing to release from {sha[:7]}: {branch} has moved on to {tip_sha[:7]}, which has its own run.")
            return 0
        raise WorkflowError(
            "validation",
            f"{sha[:7]} is not the tip of {branch} ({tip_sha[:7] or 'unknown'}); "
            "release from the latest commit of the default branch.",
        )
    wait_for_validation(api, headers, request, sha, context, wait, sleep, clock)
    exact, major, moves = plan_tags(tags, version)
    print(f"Checks passed for {exact} on {sha[:7]}: changelog entry, tip of {branch}, green run, new tag.")

    if dry_run:
        print(f"Dry run: would create the release page {exact}" + _major_sentence(major, moves))
        return 0

    publish(api, headers, request, sha, exact, major, moves, notes, major in tags)
    print(f"Released {exact} at {sha[:7]}.")
    print(_major_outcome(major, moves, exact, version))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except WorkflowError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)

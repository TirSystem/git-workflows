"""Copy the description and topics of a Gitea repository to its GitHub push mirror.

Run by the job `sync-metadata` of .gitea/scoped_workflows/cd.yml, which checks out this
repository and runs this file (MIL-004 task 6, ADR-0019). It reads its settings from the
environment:

    GITEA_API_URL          Gitea API base, for example https://host/api/v1
    GITEA_CREDENTIALS      the Gitea token, as clear text (TOKEN_FOR_GITEA_REPO)
    SOURCE_REPOSITORY      owner/repo of the repository whose metadata is synced
    TOKEN_FOR_GITHUB_REPO  the GitHub token, as clear text

A description that would give a meta description outside what search engines
accept is reported as ``::warning::[description] message`` with the allowed
range (MIL-023). It is a warning: the run stays green and the description is
copied as it is.

Every failure is printed as ``ERROR: [category] message`` with the categories
configuration, credentials, permissions and api; no secret value is printed.

METADATA_DRY_RUN=true reads both hosts and writes nothing (ADR-0017, MIL-040).
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

# Search engines flag a meta description of fewer than 25 or more than 160
# characters. The shortest text any host adds (a one-letter name and " - ")
# makes 21 the safe minimum.
META_DESCRIPTION_MAXIMUM = 160
DESCRIPTION_MINIMUM = 21

# What each host adds to the repository description in the meta description of
# its longest page. Another host is one more entry here, and its repository in
# warn_about_description; measure the text it adds before writing it.
HOST_ADDED_TEXT = {
    "gitea": "{name} - ",  # repository pages
    "github": " - Releases · {owner}/{name}",  # releases page
}


class WorkflowError(RuntimeError):
    """A failure with a category.

    configuration: a secret or repository setting is missing or malformed.
    credentials:   a service rejected the token (HTTP 401).
    permissions:   the token is valid but not allowed (HTTP 403).
    api:           any other API or network failure.
    """

    def __init__(self, category, message):
        super().__init__(f"[{category}] {message}")
        self.category = category


def service_name(url):
    hostname = urllib.parse.urlsplit(url).hostname
    return "GitHub" if hostname == "api.github.com" else "Gitea"


def request_json(url, method="GET", headers=None, body=None):
    request = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8") if body is not None else None,
        headers=headers or {},
        method=method,
    )
    service = service_name(url)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            content = response.read()
            return json.loads(content) if content else None
    except urllib.error.HTTPError as error:
        detail = (
            f"{service} API request failed with HTTP "
            f"{error.code} ({error.reason})"
        )
        if error.code == 401:
            raise WorkflowError(
                "credentials", f"{detail}. The token was rejected."
            ) from None
        if error.code == 403:
            raise WorkflowError(
                "permissions",
                f"{detail}. The token lacks a required permission.",
            ) from None
        if error.code == 404:
            raise WorkflowError(
                "configuration",
                f"{detail}. The repository was not found or the "
                "token cannot see it.",
            ) from None
        raise WorkflowError("api", detail) from None
    except (urllib.error.URLError, TimeoutError) as error:
        raise WorkflowError(
            "api", f"{service} API is unreachable ({error})."
        ) from None


def parse_github_token(raw_token):
    token = (raw_token or "").strip()
    if not token:
        raise WorkflowError(
            "configuration", "TOKEN_FOR_GITHUB_REPO is missing or empty."
        )
    return token


def parse_gitea_token(raw_token):
    token = (raw_token or "").strip()
    if not token:
        raise WorkflowError(
            "configuration", "TOKEN_FOR_GITEA_REPO is missing or empty."
        )
    return token


def split_repository(full_name):
    owner, separator, repo = (full_name or "").partition("/")
    if not separator or not owner or not repo:
        raise WorkflowError(
            "configuration",
            "Could not determine the Gitea source repository.",
        )
    return owner, repo


def find_github_targets(mirrors):
    targets = []
    for mirror in mirrors:
        remote_address = mirror.get("remote_address", "")
        if remote_address.startswith("git@github.com:"):
            mirror_path = remote_address.split(":", 1)[1]
        else:
            parsed_remote = urllib.parse.urlsplit(remote_address)
            if parsed_remote.hostname != "github.com":
                continue
            mirror_path = parsed_remote.path.lstrip("/")

        mirror_path = mirror_path.removesuffix(".git").strip("/")
        path_parts = mirror_path.split("/")
        if len(path_parts) != 2 or not all(path_parts):
            raise WorkflowError(
                "configuration",
                "Could not determine the GitHub owner and repository "
                "from a configured push mirror.",
            )
        targets.append(tuple(path_parts))

    if not targets:
        return None
    if len(targets) != 1:
        raise WorkflowError(
            "configuration",
            "Expected at most one GitHub push mirror for this repository; "
            f"found {len(targets)}.",
        )
    return targets[0]


def description_range(
    repositories: dict[str, tuple[str, str]],
) -> tuple[int, int]:
    """Return the shortest and longest description that fit every host.

    ``repositories`` maps a host of HOST_ADDED_TEXT to the (owner, name) it
    serves.
    """
    longest_addition = max(
        len(HOST_ADDED_TEXT[host].format(owner=owner, name=name))
        for host, (owner, name) in repositories.items()
    )
    return DESCRIPTION_MINIMUM, META_DESCRIPTION_MAXIMUM - longest_addition


def warn_about_description(
    description: str | None,
    source: tuple[str, str],
    mirror: tuple[str, str] | None,
) -> None:
    """Warn when the description is outside the range."""
    minimum, maximum = description_range(
        {"gitea": source, "github": mirror or source}
    )
    length = len(description or "")
    if minimum <= length <= maximum:
        return
    # The text itself is not printed: it could be read as a workflow command.
    print(
        f"::warning::[description] The description of {'/'.join(source)} is "
        f"{length} characters; search engines need {minimum} to {maximum} for "
        "this repository."
    )


def parse_dry_run_setting(text: str | None) -> bool:
    """Return the boolean of METADATA_DRY_RUN: unset or empty is false."""
    word = (text or "").strip().lower()
    if word in ("", "true", "false"):
        return word == "true"
    raise WorkflowError(
        "configuration",
        f"METADATA_DRY_RUN must be 'true' or 'false', not '{(text or '').strip()}'.",
    )


def main() -> int:
    dry_run = parse_dry_run_setting(os.environ.get("METADATA_DRY_RUN"))
    gitea_token = parse_gitea_token(os.environ.get("GITEA_CREDENTIALS"))
    source_owner, source_repo = split_repository(
        os.environ.get("SOURCE_REPOSITORY")
    )

    gitea_api_url = os.environ["GITEA_API_URL"].rstrip("/")
    source_url = f"{gitea_api_url}/repos/{source_owner}/{source_repo}"
    gitea_headers = {
        "Authorization": f"token {gitea_token}",
        "Accept": "application/json",
    }
    source = request_json(source_url, headers=gitea_headers)
    mirrors = request_json(
        f"{source_url}/push_mirrors",
        headers=gitea_headers,
    )
    target = None
    try:
        if isinstance(mirrors, list):
            target = find_github_targets(mirrors)
    finally:
        # Also when the mirrors end the run: Gitea serves the text anyway.
        warn_about_description(
            source.get("description"), (source_owner, source_repo), target
        )
    if not isinstance(mirrors, list):
        print(
            "WARNING: Gitea returned an invalid push mirror list; "
            "GitHub metadata was not synced."
        )
        return 0

    if target is None:
        print(
            "No GitHub push mirror configured for "
            f"{source_owner}/{source_repo}; nothing to sync."
        )
        print("Skipped")
        return 0

    github_token = parse_github_token(os.environ.get("TOKEN_FOR_GITHUB_REPO"))
    github_owner, github_repo = target
    github_api_url = (
        "https://api.github.com/repos/"
        f"{urllib.parse.quote(github_owner, safe='')}/"
        f"{urllib.parse.quote(github_repo, safe='')}"
    )
    github_headers = {
        "Authorization": f"Bearer {github_token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "Content-Type": "application/json",
    }

    github_repository = request_json(github_api_url, headers=github_headers)
    permissions = (github_repository or {}).get("permissions")
    if isinstance(permissions, dict) and not permissions.get("admin"):
        raise WorkflowError(
            "permissions",
            f"The GitHub token cannot administer {github_owner}/{github_repo}; "
            "editing the description and topics needs administration access.",
        )
    print("Preflight passed: Gitea and GitHub accepted the credentials.")

    if dry_run:
        print(
            "Dry run: nothing was written; the description and "
            f"{len(source.get('topics') or [])} topic(s) would be set on "
            f"{github_owner}/{github_repo}."
        )
        return 0

    request_json(
        github_api_url,
        method="PATCH",
        headers=github_headers,
        body={"description": source.get("description") or ""},
    )
    request_json(
        f"{github_api_url}/topics",
        method="PUT",
        headers=github_headers,
        body={"names": source.get("topics") or []},
    )

    print(f"Synced description and topics to {github_owner}/{github_repo}.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except RuntimeError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)

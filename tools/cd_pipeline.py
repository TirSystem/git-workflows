"""Steps of the scoped workflow cd.yml: which jobs the push needs, and the wait for the CI (ADR-0019, MIL-021).

The workflow fetches this file into shared-scripts/ and runs one command per job:

  cd_pipeline.py changes   decide, from the files the push changed, which CD jobs run, and write
                           release, sync_milestones, publish_wiki and sync_metadata
                           (true or false) to the step output
  cd_pipeline.py wait      wait until the four CI statuses of the commit are green, so nothing is
                           released or published from an unchecked commit

changes: a push runs a job only when a path of that job changed (CHANGELOG.md for the release,
docs/milestones/ and docs/sqa/reviews/ for the milestones, docs/wiki/ for the wiki); the metadata
sync runs on every push. A schedule, a manual start, or a push whose changed files cannot be read
(a force push) runs every job; the jobs are idempotent, so that is safe. cd.yml declares a
schedule, but Gitea does not run it for a scoped workflow.

wait: the contexts "CI / secret-scan", "CI / detect", "CI / validate", "CI / opengrep" and "CI / release-check"
(event push) of the commit are read from its statuses until each is green or the time is up.
A skipped status with no run, which a push of tags adds, hides no result (commit_status.py).
A red status stops the CD at once. A status that is still pending after the wait stops it, and so
does a missing one on a push; on a schedule or a manual start a missing one is only reported,
because an old commit may have no CI run.

Settings come from the environment:
  GITEA_API_URL, SOURCE_REPOSITORY, CD_SHA, CD_EVENT   the run (set by the workflow)
  GITEA_TOKEN                                         optional, the token of the run, for a private repository
  CD_CI_WAIT_SECONDS                                  how long to wait, default 600 (a repository may set it)
  GITHUB_EVENT_PATH, GITHUB_EVENT_NAME, GITHUB_OUTPUT provided by the runner

No value of any secret is read. Every failure is printed as ::error::[category] message.
"""

import importlib.util
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import Any, NoReturn  # Any: the Gitea and event JSON have no fixed shape

CI_JOBS = ("secret-scan", "detect", "validate", "opengrep", "release-check")
CI_EVENT = "push"
DEFAULT_WAIT_SECONDS = 600
POLL_SECONDS = 15
REQUEST_TIMEOUT_SECONDS = 30
RELEASE_PATHS = ("CHANGELOG.md",)
MILESTONE_PATHS = ("docs/milestones/", "docs/sqa/reviews/")
WIKI_PATHS = ("docs/wiki/",)
JOB_NAMES = ("release", "sync_milestones", "publish_wiki", "sync_metadata")
COMMIT_PATTERN = re.compile(r"[0-9a-f]{40}")
ZERO_COMMIT = re.compile(r"0{40}")
SKIPPED_STATES = ("skipped",)
# Every call the script can make, relative to /repos/{owner}/{repo}.
API_CALLS = (("GET", "/commits/{sha}/statuses"),)

Request = Callable[..., Any]


def load_commit_status() -> ModuleType:
    """Import tools/commit_status.py, which sits next to this file."""
    path = Path(__file__).resolve().parent / "commit_status.py"
    spec = importlib.util.spec_from_file_location("commit_status", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


commit_status = load_commit_status()


class WorkflowError(RuntimeError):
    """A failure with a category: configuration, validation, credentials, permissions or api."""

    def __init__(self, category: str, message: str) -> None:
        super().__init__(f"[{category}] {message}")
        self.category = category
        self.detail = message


def fail(error: WorkflowError) -> NoReturn:
    print(f"::error::{error}")
    sys.exit(1)


def request_json(url: str, headers: dict[str, str]) -> Any:
    """GET ``url`` and return its JSON; a failure is a categorised error without any token."""
    request = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:  # fixed instance URL
            content = response.read()
            return json.loads(content) if content else None
    except urllib.error.HTTPError as error:
        detail = f"Gitea API request failed with HTTP {error.code} ({error.reason}) for GET {url.split('?')[0]}"
        if error.code == 401:
            raise WorkflowError("credentials", f"{detail}. The token was rejected.") from None
        if error.code == 403:
            raise WorkflowError("permissions", f"{detail}. The token may not read commit statuses.") from None
        raise WorkflowError("api", detail) from None
    except (urllib.error.URLError, TimeoutError, ValueError) as error:
        raise WorkflowError(
            "api", f"Gitea API is unreachable or answered with something else than JSON ({error})."
        ) from None


def load_event() -> dict[str, Any]:
    """Return the event payload the runner provides, or an empty one when there is none."""
    path = os.environ.get("GITHUB_EVENT_PATH")
    if not path:
        return {}
    try:
        with open(path, encoding="utf-8") as handle:
            event = json.load(handle)
    except (OSError, ValueError) as error:
        raise WorkflowError("configuration", f"The event file {path} cannot be read: {error}") from None
    return event if isinstance(event, dict) else {}


def changed_files(before: str, after: str) -> list[str] | None:
    """Return the files changed from ``before`` to ``after``, or None when git cannot tell."""
    # The ids are checked against a pattern by the caller; no shell runs this list.
    command = ["git", "diff", "--name-only", "-z", before, after]
    try:
        completed = subprocess.run(command, check=False, capture_output=True, text=True)  # nosemgrep
    except OSError:
        return None
    if completed.returncode != 0:
        return None
    return [name for name in completed.stdout.split("\0") if name]


def touches(files: list[str], prefixes: tuple[str, ...]) -> bool:
    return any(name == prefix or name.startswith(prefix) for name in files for prefix in prefixes)


def plan_jobs(
    event_name: str,
    event: dict[str, Any],
    diff: Callable[[str, str], list[str] | None] = changed_files,
) -> tuple[dict[str, bool], str]:
    """Return which CD jobs run and a sentence saying why."""
    everything = {name: True for name in JOB_NAMES}
    if event_name != "push":
        return everything, f"a {event_name or 'manual'} start runs every job"
    before, after = event.get("before"), event.get("after")
    if not (isinstance(before, str) and isinstance(after, str) and COMMIT_PATTERN.fullmatch(after)):
        return everything, "the push does not name its commits, so every job runs"
    if ZERO_COMMIT.fullmatch(before) or not COMMIT_PATTERN.fullmatch(before):
        return everything, "the push has no commit before it, so every job runs"
    files = diff(before, after)
    if files is None:
        return everything, "the changed files cannot be read (a force push?), so every job runs"
    plan = {
        "release": touches(files, RELEASE_PATHS),
        "sync_milestones": touches(files, MILESTONE_PATHS),
        "publish_wiki": touches(files, WIKI_PATHS),
        "sync_metadata": True,
    }
    return plan, f"the push changed {len(files)} file(s)"


def write_outputs(plan: dict[str, bool]) -> None:
    """Write the plan to the step output file of the runner and print it."""
    lines = [f"{name}={'true' if plan[name] else 'false'}" for name in JOB_NAMES]
    target = os.environ.get("GITHUB_OUTPUT")
    if target:
        with open(target, "a", encoding="utf-8") as handle:
            handle.write("\n".join(lines) + "\n")
    for line in lines:
        print(line)


def changes() -> None:
    plan, reason = plan_jobs(os.environ.get("GITHUB_EVENT_NAME", ""), load_event())
    print(f"CD plan: {reason}.")
    write_outputs(plan)


def parse_wait(raw: str | None) -> int:
    text = (raw or "").strip()
    if not text:
        return DEFAULT_WAIT_SECONDS
    if not text.isdigit():
        raise WorkflowError("configuration", f"CD_CI_WAIT_SECONDS must be a whole number of seconds, not '{text}'.")
    return int(text)


def ci_state(statuses: list[dict[str, Any]], job: str) -> tuple[str | None, str | None]:
    """Return (context as reported, state) of the CI job on the push event, or (None, None)."""
    return commit_status.find_status(statuses, f"CI / {job} ({CI_EVENT})")


def read_statuses(api: str, sha: str, headers: dict[str, str], request: Request) -> list[dict[str, Any]]:
    try:
        return commit_status.read_statuses(lambda path: request(f"{api}{path}", headers), sha)
    except commit_status.UnreadableStatuses as error:
        raise WorkflowError("api", str(error)) from None


def wait_for_ci(
    api: str,
    sha: str,
    event_name: str,
    limit: int,
    headers: dict[str, str],
    request: Request = request_json,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
) -> list[str]:
    """Return the CI jobs that never reported (empty on a push), once every reported one is green."""
    deadline = clock() + limit
    while True:
        statuses = read_statuses(api, sha, headers, request)
        waiting: list[str] = []
        missing: list[str] = []
        for job in CI_JOBS:
            found, state = ci_state(statuses, job)
            if state == "success":
                continue
            if state is None:
                missing.append(job)
            elif state == "pending":
                waiting.append(job)
            else:
                shown = "skipped" if state in SKIPPED_STATES else state
                raise WorkflowError(
                    "validation",
                    f"The CI status '{found}' of {sha[:7]} is {shown}, not success; "
                    "nothing is released or published.",
                )
        if not waiting and not missing:
            return []
        if not waiting and event_name != "push":
            return missing  # an old commit may have no CI run, and waiting would not change that
        if clock() >= deadline:
            parts = []
            if waiting:
                parts.append(f"still pending: {', '.join(waiting)}")
            if missing:
                parts.append(f"not reported: {', '.join(missing)}")
            raise WorkflowError(
                "validation", f"The CI of {sha[:7]} is not green after {limit} seconds ({'; '.join(parts)})."
            )
        sleep(POLL_SECONDS)


def wait() -> None:
    full_name = (os.environ.get("SOURCE_REPOSITORY") or "").strip()
    owner, _, repo = full_name.partition("/")
    if not owner or not repo or "/" in repo:
        raise WorkflowError("configuration", "SOURCE_REPOSITORY must be owner/repo.")
    sha = (os.environ.get("CD_SHA") or "").strip()
    if not COMMIT_PATTERN.fullmatch(sha):
        raise WorkflowError("configuration", "CD_SHA must be the 40-character commit of the run.")
    api_url = (os.environ.get("GITEA_API_URL") or "").strip().rstrip("/")
    if not api_url:
        raise WorkflowError("configuration", "GITEA_API_URL is missing.")
    api = f"{api_url}/repos/{urllib.parse.quote(owner, safe='')}/{urllib.parse.quote(repo, safe='')}"
    headers = {"Accept": "application/json"}
    token = (os.environ.get("GITEA_TOKEN") or "").strip()
    if token:
        headers["Authorization"] = f"token {token}"
    event_name = (os.environ.get("CD_EVENT") or "").strip()
    limit = parse_wait(os.environ.get("CD_CI_WAIT_SECONDS"))
    print(f"Waiting up to {limit} seconds for {', '.join('CI / ' + job for job in CI_JOBS)} on {sha[:7]}.")
    missing = wait_for_ci(api, sha, event_name, limit, headers)
    if missing:
        print(
            f"::warning::No CI status was reported for {', '.join(missing)} on {sha[:7]}; "
            f"a {event_name or 'manual'} start goes on."
        )
    else:
        print(f"The CI of {sha[:7]} is green.")


def main(argv: list[str]) -> None:
    commands = {"changes": changes, "wait": wait}
    if len(argv) != 2 or argv[1] not in commands:
        fail(WorkflowError("configuration", "usage: cd_pipeline.py changes|wait"))
    try:
        commands[argv[1]]()
    except WorkflowError as error:
        fail(error)


if __name__ == "__main__":
    main(sys.argv)

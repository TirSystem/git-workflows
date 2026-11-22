"""Move the required status checks of Gitea branch rules from the old scoped workflows to ci.yml (ADR-0019, MIL-021).

A person runs this at a terminal; no workflow runs it. The scoped workflows validate.yml, opengrep.yml and
the old release.yml are replaced by ci.yml, so the names a branch rule requires change:

  "TirSystem/git-workflows: Validate / *"   becomes  "... CI / validate (pull_request)"
  "TirSystem/git-workflows: OpenGrep / *"   becomes  "... CI / opengrep (pull_request)"
  "TirSystem/git-workflows: Release / *"    becomes  "... CI / release-check (pull_request)"

A rule that has any old pattern also needs "... CI / secret-scan (pull_request)". Other patterns of a rule
stay untouched and in their order. Rules with a wildcard of the whole prefix, with status checks off, or
without an old pattern are not changed, and the output says why.

Usage:

  migrate_required_checks.py add|remove [--apply] [--repo owner/name]... [--owner NAME]...

  add      add the new patterns next to the old ones (a rule then requires both)
  remove   replace the old patterns by the new ones in one change (never a state with fewer checks
           than needed, never an empty list with status checks on)

Dry run is the default: it lists every repository and rule with the current and the planned patterns and
changes nothing. --apply makes the changes: one PATCH per rule that sends only status_check_contexts, then a
read back that must match the plan. Archived repositories are listed and never changed. A run twice reports
"already migrated". One failure never stops the other repositories; the exit code is 1 if anything failed.

Order of use: run `add` now, so a pull request is checked by both sets of names; run `remove` only after
release 4.0.0 removed the six old scoped files, otherwise a required check could never run.

Settings come from the environment:
  TOKEN_FOR_GITEA_REPO   required, a token that may read and change branch rules (never printed)
  GITEA_API_URL          default https://git.tirsystem.com/api/v1
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any  # the Gitea JSON has no fixed shape

DEFAULT_API_URL = "https://git.tirsystem.com/api/v1"
REQUEST_TIMEOUT_SECONDS = 30
SEARCH_PAGE_SIZE = 50
PREFIX = "TirSystem/git-workflows: "
OLD_PATTERNS = (PREFIX + "Validate / *", PREFIX + "OpenGrep / *", PREFIX + "Release / *")
NEW_PATTERNS = (
    PREFIX + "CI / secret-scan (pull_request)",
    PREFIX + "CI / validate (pull_request)",
    PREFIX + "CI / opengrep (pull_request)",
    PREFIX + "CI / release-check (pull_request)",
)
WILDCARDS = (PREFIX + "*", "*")
ADD = "add"
REMOVE = "remove"
UNSUPPORTED_RULE_NAME_CODES = (404, 405)
UNREADABLE_CODES = (403, 404)

Request = Callable[..., Any]


class WorkflowError(RuntimeError):
    """A failure with a category: configuration, credentials, permissions or api."""

    def __init__(self, category: str, message: str, status: int | None = None) -> None:
        super().__init__(f"[{category}] {message}")
        self.category = category
        self.detail = message
        self.status = status


@dataclass
class Totals:
    seen: int = 0
    with_changes: int = 0
    changed: int = 0
    archived: int = 0
    wildcard: int = 0
    unreadable: int = 0
    failed: int = 0


@dataclass(frozen=True)
class RulePlan:
    action: str  # "change" or "keep"
    planned: list[str]
    reason: str


def request_json(method: str, url: str, headers: dict[str, str], body: Any = None) -> Any:
    """Call ``url`` and return its JSON; a failure is a categorised error without any token."""
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request_headers = dict(headers)
    if data is not None:
        request_headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=request_headers, method=method)
    shown = f"{method} {url.split('?')[0]}"
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:  # fixed instance URL
            content = response.read()
            return json.loads(content) if content else None
    except urllib.error.HTTPError as error:
        detail = f"Gitea API request failed with HTTP {error.code} ({error.reason}) for {shown}"
        category = {401: "credentials", 403: "permissions"}.get(error.code, "api")
        raise WorkflowError(category, detail, error.code) from None
    except (OSError, ValueError) as error:  # URLError and TimeoutError are OSError; so is a reset connection
        raise WorkflowError(
            "api", f"Gitea API is unreachable or answered with something else than JSON ({error}) for {shown}."
        ) from None


def list_repositories(api: str, headers: dict[str, str], request: Request) -> list[dict[str, Any]]:
    """Return every repository the token can search, following the pages until one is empty."""
    found: list[dict[str, Any]] = []
    page = 1
    while True:
        answer = request("GET", f"{api}/repos/search?limit={SEARCH_PAGE_SIZE}&page={page}", headers)
        items = answer.get("data", []) if isinstance(answer, dict) else answer
        items = [item for item in (items or []) if isinstance(item, dict) and item.get("full_name")]
        if not items:
            return found
        found += items
        page += 1


def select_repositories(
    repositories: list[dict[str, Any]], names: Sequence[str], owners: Sequence[str]
) -> list[dict[str, Any]]:
    """Keep the repositories named by --repo or owned by --owner; with neither, keep all."""
    if not names and not owners:
        return repositories
    wanted = {name.lower() for name in names}
    wanted_owners = {owner.lower() for owner in owners}
    return [
        repo
        for repo in repositories
        if str(repo["full_name"]).lower() in wanted
        or str(repo["full_name"]).split("/")[0].lower() in wanted_owners
    ]


def rule_name_of(rule: dict[str, Any]) -> str:
    return str(rule.get("rule_name") or rule.get("branch_name") or "")


def plan_rule(rule: dict[str, Any], phase: str) -> RulePlan:
    """Decide what a phase does to one branch rule."""
    current = [str(item) for item in (rule.get("status_check_contexts") or [])]
    if not rule.get("enable_status_check"):
        return RulePlan("keep", current, "status checks off")
    if any(item in WILDCARDS for item in current):
        return RulePlan("keep", current, "covered by wildcard")
    has_old = any(item in OLD_PATTERNS for item in current)
    missing = [item for item in NEW_PATTERNS if item not in current]
    if not has_old:
        reason = "already migrated" if not missing else "no old pattern"
        return RulePlan("keep", current, reason)
    if phase == ADD:
        if not missing:
            return RulePlan("keep", current, "already migrated")
        return RulePlan("change", current + missing, "add")
    kept = [item for item in current if item not in OLD_PATTERNS]
    return RulePlan("change", kept + missing, "remove")


def protection_url(api: str, full_name: str, rule_name: str | None = None) -> str:
    owner, _, repo = full_name.partition("/")
    url = f"{api}/repos/{urllib.parse.quote(owner, safe='')}/{urllib.parse.quote(repo, safe='')}/branch_protections"
    if rule_name is not None:
        url += "/" + urllib.parse.quote(rule_name, safe="")
    return url


def apply_rule(
    api: str, full_name: str, rule_name: str, planned: list[str], headers: dict[str, str], request: Request
) -> str | None:
    """Change one rule and read it back; return a failure message, or None when it matches the plan."""
    url = protection_url(api, full_name, rule_name)
    try:
        request("PATCH", url, headers, {"status_check_contexts": planned})
        after = request("GET", url, headers)
    except WorkflowError as error:
        if error.status in UNSUPPORTED_RULE_NAME_CODES:
            return f"the server does not accept this rule name in the URL (HTTP {error.status})"
        return error.detail
    stored = after.get("status_check_contexts") if isinstance(after, dict) else None
    if sorted(stored or []) != sorted(planned):
        return "the rule read back does not match the plan"
    return None


def show(full_name: str, rule_name: str, current: list[str], planned: list[str], action: str) -> None:
    print(f"{full_name} | {rule_name} | now: {current} | planned: {planned} | {action}")


def process_rule(
    api: str,
    full_name: str,
    rule: dict[str, Any],
    phase: str,
    apply: bool,
    headers: dict[str, str],
    request: Request,
    totals: Totals,
) -> bool:
    """Handle one rule; return True when it needs (or got) a change."""
    name = rule_name_of(rule)
    current = [str(item) for item in (rule.get("status_check_contexts") or [])]
    plan = plan_rule(rule, phase)
    if plan.action == "keep":
        if plan.reason == "covered by wildcard":
            totals.wildcard += 1
        if plan.reason != "no old pattern":
            show(full_name, name, current, current, f"unchanged: {plan.reason}")
        return False
    if not name:
        totals.failed += 1
        show(full_name, "(no name)", current, plan.planned, "failed: the rule has no name")
        return False
    if not apply:
        show(full_name, name, current, plan.planned, f"would {plan.reason}")
        return True
    problem = apply_rule(api, full_name, name, plan.planned, headers, request)
    if problem:
        totals.failed += 1
        show(full_name, name, current, plan.planned, f"failed: {problem}")
        return False
    totals.changed += 1
    show(full_name, name, current, plan.planned, "changed")
    return True


def process_repository(
    api: str,
    repo: dict[str, Any],
    phase: str,
    apply: bool,
    headers: dict[str, str],
    request: Request,
    totals: Totals,
) -> None:
    full_name = str(repo["full_name"])
    totals.seen += 1
    if repo.get("archived"):
        totals.archived += 1
        print(f"{full_name} | skipped: archived")
        return
    try:
        rules = request("GET", protection_url(api, full_name), headers)
    except WorkflowError as error:
        if error.status in UNREADABLE_CODES:
            totals.unreadable += 1
            print(f"{full_name} | skipped: branch rules cannot be read (HTTP {error.status})")
        else:
            totals.failed += 1
            print(f"{full_name} | failed: {error.detail}")
        return
    rules = [rule for rule in (rules or []) if isinstance(rule, dict)]
    results = [process_rule(api, full_name, rule, phase, apply, headers, request, totals) for rule in rules]
    if any(results):
        totals.with_changes += 1


def missing_repositories(
    repositories: list[dict[str, Any]], names: Sequence[str], totals: Totals
) -> None:
    known = {str(repo["full_name"]).lower() for repo in repositories}
    for name in names:
        if name.lower() not in known:
            totals.failed += 1
            print(f"{name} | failed: not found, or the token cannot see it")


def run(
    phase: str,
    apply: bool,
    names: Sequence[str],
    owners: Sequence[str],
    api: str,
    headers: dict[str, str],
    request: Request = request_json,
) -> int:
    """Run one phase over the selected repositories; return the exit code."""
    totals = Totals()
    everything = list_repositories(api, headers, request)
    missing_repositories(select_repositories(everything, names, []), names, totals)
    for repo in select_repositories(everything, names, owners):
        process_repository(api, repo, phase, apply, headers, request, totals)
    print(
        f"Summary ({phase}): {totals.seen} repositories seen, {totals.with_changes} with rules to change, "
        f"{totals.changed} rules changed, {totals.archived} skipped archived, "
        f"{totals.wildcard} rules covered by wildcard, {totals.unreadable} unreadable, {totals.failed} failed."
    )
    if not apply:
        print("Dry run: nothing was changed. Run again with --apply to make these changes.")
    return 1 if totals.failed else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="migrate_required_checks.py",
        description="Migrate required status checks of branch rules to the CI workflow names (dry run by default).",
    )
    parser.add_argument("phase", choices=(ADD, REMOVE), help="add the new patterns, or replace the old ones")
    parser.add_argument("--apply", action="store_true", help="make the changes (default: dry run)")
    parser.add_argument("--repo", action="append", default=[], metavar="OWNER/NAME", help="limit to a repository")
    parser.add_argument("--owner", action="append", default=[], metavar="NAME", help="limit to an owner")
    return parser


def main(argv: Sequence[str], request: Request = request_json) -> int:
    """Parse the arguments and the environment, then run; return the exit code."""
    args = build_parser().parse_args(argv[1:])
    for name in args.repo:
        if name.count("/") != 1 or not all(name.split("/")):
            print(f"error: --repo must be owner/name, not '{name}'.", file=sys.stderr)
            return 2
    token = (os.environ.get("TOKEN_FOR_GITEA_REPO") or "").strip()
    if not token:
        print("error: [configuration] TOKEN_FOR_GITEA_REPO is missing.", file=sys.stderr)
        return 1
    api = (os.environ.get("GITEA_API_URL") or "").strip().rstrip("/") or DEFAULT_API_URL
    headers = {"Accept": "application/json", "Authorization": f"token {token}"}
    try:
        return run(args.phase, args.apply, args.repo, args.owner, api, headers, request)
    except WorkflowError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

"""The statuses of a commit as the release and the CD judge them (ADR-0019, MIL-034).

Used by cd_pipeline.py and release.py, which load this file from their own folder.

A push of tags makes Gitea add, to the commit they point at, a `skipped` status with no run behind
it for every job that the push does not start, under the same name as the real result. The combined
status answers with the newest one, so these functions read the whole history instead: a `skipped`
status with an empty address does not replace an earlier status of the same name. A job that skips
itself has the address of its run, and counts. Where a name has only skips without a run, it is
skipped.
"""

from collections.abc import Callable
from typing import Any  # Any: the Gitea JSON has no fixed shape

# The instance answers at most 50 items for a page.
PAGE_SIZE = 50
MAX_PAGES = 40
SUCCESS = "success"
SKIPPED = "skipped"


class UnreadableStatuses(RuntimeError):
    """The statuses cannot be read completely, so nothing may be concluded from them."""


def read_statuses(fetch: Callable[[str], Any], sha: str) -> list[dict[str, Any]]:
    """Return every status of the commit; ``fetch`` GETs a path below the repository of the API."""
    statuses: list[dict[str, Any]] = []
    for page in range(1, MAX_PAGES + 1):
        answer = fetch(f"/commits/{sha}/statuses?limit={PAGE_SIZE}&page={page}")
        # Gitea answers null, not an empty list, for a commit without statuses.
        if answer is None or answer == []:
            return statuses
        if not isinstance(answer, list):
            raise UnreadableStatuses(f"Gitea did not answer with a list of statuses for {sha[:7]}.")
        statuses.extend(item for item in answer if isinstance(item, dict))
    raise UnreadableStatuses(f"{sha[:7]} has more than {MAX_PAGES} pages of statuses.")


def _state(item: dict[str, Any]) -> str | None:
    return item.get("status") or item.get("state")


def _has_no_run(item: dict[str, Any]) -> bool:
    return _state(item) == SKIPPED and not item.get("target_url")


def _counting(history: list[dict[str, Any]]) -> dict[str, Any]:
    """Return the status that counts among all statuses of one name."""
    with_run = [item for item in history if not _has_no_run(item)]
    return max(with_run or history, key=lambda item: item.get("id") or 0)


def find_status(statuses: list[dict[str, Any]], wanted: str) -> tuple[str | None, str | None]:
    """Return (name as reported, state) of the status ``wanted``, or (None, None).

    A scoped workflow reports as "<owner>/<repository>: <name>" in the repository it runs in. When
    more than one reported name matches, one that is not a success wins, so none hides another.
    """
    histories: dict[str, list[dict[str, Any]]] = {}
    for item in statuses:
        name = str(item.get("context") or "")
        if name == wanted or name.endswith(f": {wanted}"):
            histories.setdefault(name, []).append(item)
    found: tuple[str | None, str | None] = (None, None)
    for name, history in histories.items():
        state = _state(_counting(history))
        found = (name, state)
        if state != SUCCESS:
            break
    return found

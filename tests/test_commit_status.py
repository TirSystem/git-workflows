"""Tests of tools/commit_status.py (MIL-034, criteria 1 to 3).

The statuses of SECRET_SCAN are those read from the released commit e97e7e3 on 2026-12-07.
"""

from typing import Any

import pytest

from workflow_source import REPO_ROOT, load_script

SCRIPT = REPO_ROOT / "tools" / "commit_status.py"
SHA = "e97e7e37710e08045a78a7bee7271697cfdde8f4"
NAME = "CI / secret-scan (push)"
CONTEXT = f"TirSystem/git-workflows: {NAME}"
RUN = "/TirSystem/git-workflows/actions/runs/12484/jobs/23098"


@pytest.fixture(scope="module")
def module() -> Any:
    return load_script(SCRIPT, "commit_status")


def item(identifier: int, state: str, url: str = RUN, context: str = CONTEXT) -> dict[str, Any]:
    return {"id": identifier, "context": context, "status": state, "target_url": url}


def tag_skip(identifier: int = 71, context: str = CONTEXT) -> dict[str, Any]:
    return item(identifier, "skipped", url="", context=context)


# The newest first, as the instance answers.
SECRET_SCAN = [tag_skip(), item(33, "success"), item(29, "pending"), item(8, "pending")]


def test_the_released_commit_is_green(module: Any) -> None:
    assert module.find_status(SECRET_SCAN, NAME) == (CONTEXT, "success")


@pytest.mark.parametrize("state", ["failure", "error", "warning", "pending"])
def test_a_skip_without_a_run_hides_no_result(module: Any, state: str) -> None:
    assert module.find_status([tag_skip(), item(33, state)], NAME) == (CONTEXT, state)


def test_only_skips_without_a_run_stay_skipped(module: Any) -> None:
    assert module.find_status([tag_skip(74), tag_skip(71)], NAME) == (CONTEXT, "skipped")


def test_a_job_that_skipped_itself_counts(module: Any) -> None:
    assert module.find_status([item(40, "skipped"), item(33, "success")], NAME) == (CONTEXT, "skipped")


def test_the_newest_run_counts_whatever_the_order(module: Any) -> None:
    statuses = [item(33, "success"), item(90, "failure"), tag_skip(95), item(8, "pending")]
    assert module.find_status(statuses, NAME) == (CONTEXT, "failure")


def test_a_green_name_does_not_hide_a_red_one_of_another_origin(module: Any) -> None:
    other = item(50, "failure", context=NAME)
    assert module.find_status([item(33, "success"), other], NAME) == (NAME, "failure")
    assert module.find_status([other, item(33, "success")], NAME) == (NAME, "failure")


def test_a_missing_name_is_nothing(module: Any) -> None:
    assert module.find_status(SECRET_SCAN, "CI / validate (push)") == (None, None)


def pages(*answers: Any) -> tuple[Any, list[str]]:
    asked: list[str] = []

    def fetch(path: str) -> Any:
        asked.append(path)
        return answers[len(asked) - 1] if len(asked) <= len(answers) else []

    return fetch, asked


def test_a_result_on_the_second_page_is_seen(module: Any) -> None:
    fetch, asked = pages([tag_skip()], [item(33, "success"), "junk"])
    statuses = module.read_statuses(fetch, SHA)
    assert module.find_status(statuses, NAME) == (CONTEXT, "success")
    assert asked == [f"/commits/{SHA}/statuses?limit=50&page={page}" for page in (1, 2, 3)]


@pytest.mark.parametrize("answer", [None, []])
def test_a_commit_without_statuses_gives_nothing(module: Any, answer: Any) -> None:
    fetch, _ = pages(answer)
    assert module.read_statuses(fetch, SHA) == []


@pytest.mark.parametrize("answer", ["text", 5, {}, {"statuses": []}])
def test_an_answer_that_is_no_list_is_refused(module: Any, answer: Any) -> None:
    fetch, _ = pages([tag_skip()], answer)
    with pytest.raises(module.UnreadableStatuses, match=SHA[:7]):
        module.read_statuses(fetch, SHA)


def test_endless_pages_are_refused(module: Any) -> None:
    with pytest.raises(module.UnreadableStatuses, match="pages"):
        module.read_statuses(lambda path: [tag_skip()], SHA)

"""Offline tests for tools/cd_pipeline.py: fake API, clock and git, no network."""

import io
import json
import runpy
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from types import TracebackType
from typing import Any, Self  # the Gitea and event JSON have no fixed shape

import pytest
from workflow_source import REPO_ROOT, load_script

SCRIPT = REPO_ROOT / "tools" / "cd_pipeline.py"
BEFORE = "a" * 40
AFTER = "b" * 40
ZERO = "0" * 40
API = "https://gitea.example/api/v1"
TOKEN = "s3cret-token-value"  # a planted fake; no message may contain it
CI_JOB_NAMES = ("secret-scan", "detect", "validate", "opengrep", "release-check")


@pytest.fixture()
def cd(monkeypatch: pytest.MonkeyPatch) -> Any:  # the loaded script module
    for name in (
        "GITHUB_EVENT_PATH",
        "GITHUB_EVENT_NAME",
        "GITHUB_OUTPUT",
        "GITEA_API_URL",
        "SOURCE_REPOSITORY",
        "CD_SHA",
        "CD_EVENT",
        "CD_CI_WAIT_SECONDS",
        "GITEA_TOKEN",
    ):
        monkeypatch.delenv(name, raising=False)
    return load_script(SCRIPT, "cd_pipeline")


def status(job: str, state: str, prefix: str = "", key: str = "status") -> dict[str, str]:
    return {"context": f"{prefix}CI / {job} (push)", key: state}


def all_green(prefix: str = "") -> list[dict[str, str]]:
    return [status(job, "success", prefix) for job in CI_JOB_NAMES]


class Timeline:
    """A fake clock that only moves when the code sleeps, and the answers of the fake API in turn."""

    def __init__(self, answers: list[Any]) -> None:
        self.now = 0.0
        self.answers = answers
        self.sleeps: list[float] = []
        self.calls: list[tuple[str, dict[str, str]]] = []

    def clock(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds

    def request(self, url: str, headers: dict[str, str]) -> Any:
        if not url.endswith("&page=1"):
            return []  # one page is all the fake has
        self.calls.append((url, headers))
        index = min(len(self.calls) - 1, len(self.answers) - 1)
        return self.answers[index]


def answer(*statuses: dict[str, str]) -> list[dict[str, str]]:
    return list(statuses)


def run_wait(cd: Any, timeline: Timeline, event: str = "push", limit: int = 60) -> list[str]:
    result: list[str] = cd.wait_for_ci(
        API, AFTER, event, limit, {}, request=timeline.request, sleep=timeline.sleep, clock=timeline.clock
    )
    return result


# ---------------------------------------------------------------- plan_jobs


def no_diff(before: str, after: str) -> list[str] | None:
    raise AssertionError("git must not be asked")


def diff_of(files: list[str] | None) -> Any:
    def diff(before: str, after: str) -> list[str] | None:
        assert (before, after) == (BEFORE, AFTER)
        return files

    return diff


def push(before: Any = BEFORE, after: Any = AFTER) -> dict[str, Any]:
    return {"before": before, "after": after}


@pytest.mark.parametrize(
    ("files", "expected"),
    [
        (["CHANGELOG.md"], {"release": True, "sync_milestones": False, "publish_wiki": False}),
        (["docs/milestones/mil-001.md"], {"release": False, "sync_milestones": True, "publish_wiki": False}),
        (["docs/sqa/reviews/rc-001.md"], {"release": False, "sync_milestones": True, "publish_wiki": False}),
        (["docs/wiki/Home.md"], {"release": False, "sync_milestones": False, "publish_wiki": True}),
        (["src/app.py", "docs/other.md"], {"release": False, "sync_milestones": False, "publish_wiki": False}),
        ([], {"release": False, "sync_milestones": False, "publish_wiki": False}),
        (["docs/CHANGELOG.md"], {"release": False, "sync_milestones": False, "publish_wiki": False}),
    ],
)
def test_plan_jobs_push_runs_only_the_jobs_of_the_changed_paths(
    cd: Any, files: list[str], expected: dict[str, bool]
) -> None:
    plan, reason = cd.plan_jobs("push", push(), diff_of(files))
    assert plan == {**expected, "sync_metadata": True}
    assert reason == f"the push changed {len(files)} file(s)"


def test_plan_jobs_push_all_paths_at_once_runs_every_job(cd: Any) -> None:
    files = ["CHANGELOG.md", "docs/milestones/a.md", "docs/wiki/b.md"]
    plan, _ = cd.plan_jobs("push", push(), diff_of(files))
    assert plan == dict.fromkeys(cd.JOB_NAMES, True)


@pytest.mark.parametrize(
    "event",
    [
        {},
        {"before": BEFORE},
        {"after": AFTER},
        push(after="XYZ"),
        push(after="B" * 40),
        push(after=AFTER[:-1]),
        push(before=None),
        push(after=7),
    ],
)
def test_plan_jobs_push_without_valid_commits_runs_every_job(cd: Any, event: dict[str, Any]) -> None:
    plan, reason = cd.plan_jobs("push", event, no_diff)
    assert plan == dict.fromkeys(cd.JOB_NAMES, True)
    assert "does not name its commits" in reason


@pytest.mark.parametrize("before", [ZERO, "not-a-commit", BEFORE[:10], ""])
def test_plan_jobs_push_without_commit_before_runs_every_job(cd: Any, before: str) -> None:
    plan, reason = cd.plan_jobs("push", push(before=before), no_diff)
    assert plan == dict.fromkeys(cd.JOB_NAMES, True)
    assert "no commit before it" in reason


def test_plan_jobs_push_when_git_cannot_tell_runs_every_job(cd: Any) -> None:
    plan, reason = cd.plan_jobs("push", push(), diff_of(None))
    assert plan == dict.fromkeys(cd.JOB_NAMES, True)
    assert "force push" in reason


@pytest.mark.parametrize(
    ("event_name", "text"),
    [("schedule", "a schedule start"), ("workflow_dispatch", "a workflow_dispatch start"), ("", "a manual start")],
)
def test_plan_jobs_other_events_run_every_job(cd: Any, event_name: str, text: str) -> None:
    plan, reason = cd.plan_jobs(event_name, {}, no_diff)
    assert plan == dict.fromkeys(cd.JOB_NAMES, True)
    assert reason == f"{text} runs every job"


# ------------------------------------------------------------ write_outputs


def test_write_outputs_appends_to_the_output_file_and_prints(
    cd: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    target = tmp_path / "output"
    target.write_text("old=1\n", encoding="utf-8")
    monkeypatch.setenv("GITHUB_OUTPUT", str(target))
    cd.write_outputs({"release": True, "sync_milestones": False, "publish_wiki": False, "sync_metadata": True})
    expected = "release=true\nsync_milestones=false\npublish_wiki=false\nsync_metadata=true\n"
    assert target.read_text(encoding="utf-8") == "old=1\n" + expected
    assert capsys.readouterr().out == expected


def test_write_outputs_without_output_file_only_prints(cd: Any, capsys: pytest.CaptureFixture[str]) -> None:
    cd.write_outputs(dict.fromkeys(cd.JOB_NAMES, False))
    assert capsys.readouterr().out.splitlines() == [f"{name}=false" for name in cd.JOB_NAMES]


# ---------------------------------------------------------------- load_event


def test_load_event_without_path_is_empty(cd: Any) -> None:
    assert cd.load_event() == {}


def test_load_event_reads_the_payload(cd: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "event.json"
    path.write_text(json.dumps(push()), encoding="utf-8")
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(path))
    assert cd.load_event() == push()


def test_load_event_not_an_object_is_empty(cd: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "event.json"
    path.write_text("[1, 2]", encoding="utf-8")
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(path))
    assert cd.load_event() == {}


@pytest.mark.parametrize("content", [None, "{broken"])
def test_load_event_unreadable_is_a_configuration_error(
    cd: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, content: str | None
) -> None:
    path = tmp_path / "event.json"
    if content is not None:
        path.write_text(content, encoding="utf-8")
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(path))
    with pytest.raises(cd.WorkflowError) as caught:
        cd.load_event()
    assert caught.value.category == "configuration"
    assert str(path) in str(caught.value)


# ------------------------------------------------------------ changed_files


def git(repo: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false", *args],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    )
    return done.stdout.strip()


@pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")
def test_changed_files_lists_the_files_between_two_commits(
    cd: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git(tmp_path, "init", "-q")
    (tmp_path / "a.txt").write_text("1", encoding="utf-8")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "one")
    first = git(tmp_path, "rev-parse", "HEAD")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "with space.md").write_text("2", encoding="utf-8")
    (tmp_path / "CHANGELOG.md").write_text("3", encoding="utf-8")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "two")
    second = git(tmp_path, "rev-parse", "HEAD")
    monkeypatch.chdir(tmp_path)
    assert sorted(cd.changed_files(first, second)) == ["CHANGELOG.md", "docs/with space.md"]
    assert cd.changed_files(first, first) == []


@pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")
def test_changed_files_unknown_commit_is_none(cd: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    git(tmp_path, "init", "-q")
    monkeypatch.chdir(tmp_path)
    assert cd.changed_files(BEFORE, AFTER) is None


def test_changed_files_without_git_is_none(cd: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    def missing(*args: Any, **kwargs: Any) -> Any:
        raise FileNotFoundError("git")

    monkeypatch.setattr(cd.subprocess, "run", missing)
    assert cd.changed_files(BEFORE, AFTER) is None


def test_changed_files_nonzero_exit_is_none_and_names_are_split_on_nul(
    cd: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fake(command: list[str], **kwargs: Any) -> Any:
        assert command == ["git", "diff", "--name-only", "-z", BEFORE, AFTER]
        return subprocess.CompletedProcess(command, 0, stdout="a\0b c\0", stderr="")

    monkeypatch.setattr(cd.subprocess, "run", fake)
    assert cd.changed_files(BEFORE, AFTER) == ["a", "b c"]

    def failing(command: list[str], **kwargs: Any) -> Any:
        return subprocess.CompletedProcess(command, 128, stdout="", stderr="bad object")

    monkeypatch.setattr(cd.subprocess, "run", failing)
    assert cd.changed_files(BEFORE, AFTER) is None


# ---------------------------------------------------------------- changes()


def test_changes_reads_the_event_and_writes_the_plan(
    cd: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    event = tmp_path / "event.json"
    event.write_text(json.dumps(push()), encoding="utf-8")
    output = tmp_path / "output"
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(event))
    monkeypatch.setenv("GITHUB_EVENT_NAME", "push")
    monkeypatch.setenv("GITHUB_OUTPUT", str(output))
    monkeypatch.setattr(cd, "changed_files", lambda before, after: ["CHANGELOG.md"])
    # plan_jobs bound its default at definition time, so the module function is replaced there too.
    monkeypatch.setattr(cd.plan_jobs, "__defaults__", (cd.changed_files,))
    cd.changes()
    assert "release=true" in output.read_text(encoding="utf-8")
    assert "sync_milestones=false" in output.read_text(encoding="utf-8")
    assert "CD plan: the push changed 1 file(s)." in capsys.readouterr().out


def test_changes_without_event_runs_every_job(
    cd: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    output = tmp_path / "output"
    monkeypatch.setenv("GITHUB_OUTPUT", str(output))
    cd.changes()
    assert output.read_text(encoding="utf-8").count("=true") == 4


# --------------------------------------------------------------- parse_wait


@pytest.mark.parametrize(("raw", "expected"), [(None, 600), ("", 600), ("  ", 600), ("45", 45), (" 0 ", 0)])
def test_parse_wait_accepts_empty_and_whole_numbers(cd: Any, raw: str | None, expected: int) -> None:
    assert cd.parse_wait(raw) == expected


@pytest.mark.parametrize("raw", ["abc", "-5", "1.5", "10s"])
def test_parse_wait_rejects_anything_else(cd: Any, raw: str) -> None:
    with pytest.raises(cd.WorkflowError) as caught:
        cd.parse_wait(raw)
    assert caught.value.category == "configuration"
    assert raw in str(caught.value)


# ----------------------------------------------------------------- ci_state


def test_ci_state_matches_the_plain_context(cd: Any) -> None:
    assert cd.ci_state([status("validate", "success")], "validate") == ("CI / validate (push)", "success")


def test_ci_state_matches_the_owner_repository_prefix(cd: Any) -> None:
    prefixed = status("validate", "pending", prefix="TirSystem/git-workflows: ")
    assert cd.ci_state([prefixed], "validate") == ("TirSystem/git-workflows: CI / validate (push)", "pending")


def test_ci_state_uses_the_state_key_when_there_is_no_status_key(cd: Any) -> None:
    assert cd.ci_state([status("validate", "failure", key="state")], "validate")[1] == "failure"


@pytest.mark.parametrize(
    "context",
    ["CI / validate (pull_request)", "xCI / validate (push)", "CD / validate (push)", "CI / opengrep (push)", "", None],
)
def test_ci_state_ignores_other_contexts(cd: Any, context: str | None) -> None:
    assert cd.ci_state([{"context": context, "status": "success"}, {"status": "success"}], "validate") == (None, None)


# ------------------------------------------------------------ read_statuses


def test_read_statuses_asks_for_every_page_of_the_commit(cd: Any) -> None:
    calls: list[tuple[str, dict[str, str]]] = []

    def request(url: str, headers: dict[str, str]) -> Any:
        calls.append((url, headers))
        return [{"context": "a"}, "junk", 3, None, {"context": "b"}] if url.endswith("page=1") else []

    headers = {"Accept": "application/json"}
    assert cd.read_statuses(API, AFTER, headers, request) == [{"context": "a"}, {"context": "b"}]
    base = f"{API}/commits/{AFTER}/statuses?limit=50&page="
    assert calls == [(f"{base}1", headers), (f"{base}2", headers)]


@pytest.mark.parametrize("reply", ["text", 5, {}, {"statuses": []}])
def test_read_statuses_refuses_an_answer_that_is_no_list(cd: Any, reply: Any) -> None:
    with pytest.raises(cd.WorkflowError) as caught:
        cd.read_statuses(API, AFTER, {}, lambda url, headers: reply)
    assert caught.value.category == "api"


def test_wait_for_ci_passes_over_the_skips_of_a_tag_push(cd: Any) -> None:
    skips = [{**status(job, "skipped"), "id": 70, "target_url": ""} for job in CI_JOB_NAMES]
    green = [{**item, "id": 30, "target_url": "/run"} for item in all_green()]
    assert run_wait(cd, Timeline([answer(*skips, *green)])) == []


# -------------------------------------------------------------- wait_for_ci


def test_wait_for_ci_all_green_returns_at_once(cd: Any) -> None:
    timeline = Timeline([answer(*all_green())])
    assert run_wait(cd, timeline) == []
    assert timeline.sleeps == []
    assert len(timeline.calls) == 1


def test_wait_for_ci_accepts_the_prefixed_contexts(cd: Any) -> None:
    timeline = Timeline([answer(*all_green("TirSystem/x: "))])
    assert run_wait(cd, timeline) == []


@pytest.mark.parametrize("state", ["failure", "error", "skipped", "warning"])
def test_wait_for_ci_red_stops_at_once_even_while_others_pend(cd: Any, state: str) -> None:
    timeline = Timeline([answer(status("secret-scan", state), status("validate", "pending"))])
    with pytest.raises(cd.WorkflowError) as caught:
        run_wait(cd, timeline)
    assert caught.value.category == "validation"
    message = str(caught.value)
    assert "CI / secret-scan (push)" in message
    assert f"is {state}" in message
    assert AFTER[:7] in message
    assert timeline.sleeps == []


def test_wait_for_ci_pending_then_green_sleeps_once(cd: Any) -> None:
    pending = answer(*all_green()[:4], status("release-check", "pending"))
    timeline = Timeline([pending, answer(*all_green())])
    assert run_wait(cd, timeline) == []
    assert timeline.sleeps == [cd.POLL_SECONDS]


def test_wait_for_ci_pending_past_the_deadline_names_the_jobs(cd: Any) -> None:
    pending = answer(
        status("secret-scan", "success"),
        status("detect", "success"),
        status("validate", "pending"),
        status("opengrep", "pending"),
    )
    timeline = Timeline([pending])
    with pytest.raises(cd.WorkflowError) as caught:
        run_wait(cd, timeline, limit=20)
    assert caught.value.category == "validation"
    message = str(caught.value)
    assert "after 20 seconds" in message
    assert "still pending: validate, opengrep" in message
    assert "not reported: release-check" in message
    assert timeline.sleeps == [15, 15]


def test_wait_for_ci_missing_on_a_push_past_the_deadline_is_an_error(cd: Any) -> None:
    timeline = Timeline([answer(*all_green()[:4])])
    with pytest.raises(cd.WorkflowError) as caught:
        run_wait(cd, timeline, limit=0)
    assert "not reported: release-check" in str(caught.value)
    assert "still pending" not in str(caught.value)
    assert timeline.sleeps == []


def test_wait_for_ci_missing_on_a_push_waits_for_the_late_status(cd: Any) -> None:
    timeline = Timeline([answer(), answer(*all_green())])
    assert run_wait(cd, timeline) == []
    assert timeline.sleeps == [15]


def test_wait_for_ci_manual_start_on_a_commit_without_statuses_reports_every_job(cd: Any) -> None:
    timeline = Timeline([None])
    assert run_wait(cd, timeline, event="workflow_dispatch") == list(cd.CI_JOBS)
    assert timeline.sleeps == []


@pytest.mark.parametrize("event", ["schedule", "workflow_dispatch", ""])
def test_wait_for_ci_missing_on_other_events_returns_without_waiting(cd: Any, event: str) -> None:
    timeline = Timeline(
        [answer(status("secret-scan", "success"), status("detect", "success"), status("validate", "success"))]
    )
    assert run_wait(cd, timeline, event=event) == ["opengrep", "release-check"]
    assert timeline.sleeps == []
    assert len(timeline.calls) == 1


def test_wait_for_ci_other_event_with_a_pending_job_waits_for_it(cd: Any) -> None:
    first = answer(status("validate", "pending"))
    second = answer(status("secret-scan", "success"), status("detect", "success"), status("validate", "success"))
    timeline = Timeline([first, second])
    assert run_wait(cd, timeline, event="schedule") == ["opengrep", "release-check"]
    assert timeline.sleeps == [15]


def test_wait_for_ci_other_event_with_a_pending_job_past_the_deadline_is_an_error(cd: Any) -> None:
    timeline = Timeline([answer(status("validate", "pending"))])
    with pytest.raises(cd.WorkflowError, match="still pending: validate"):
        run_wait(cd, timeline, event="workflow_dispatch", limit=10)


# ------------------------------------------------------------- request_json


class FakeResponse:
    def __init__(self, content: bytes) -> None:
        self.content = content

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self, kind: type[BaseException] | None, error: BaseException | None, trace: TracebackType | None
    ) -> None:
        return None

    def read(self) -> bytes:
        return self.content


def test_request_json_returns_the_parsed_body(cd: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[urllib.request.Request] = []

    def urlopen(request: urllib.request.Request, timeout: float) -> FakeResponse:
        seen.append(request)
        assert timeout == cd.REQUEST_TIMEOUT_SECONDS
        return FakeResponse(b'{"statuses": []}')

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    assert cd.request_json(f"{API}/x?limit=1", {"Accept": "application/json"}) == {"statuses": []}
    assert seen[0].get_method() == "GET"
    assert seen[0].get_header("Accept") == "application/json"


def test_request_json_empty_body_is_none(cd: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(urllib.request, "urlopen", lambda request, timeout: FakeResponse(b""))
    assert cd.request_json(API, {}) is None


@pytest.mark.parametrize(
    ("code", "category", "hint"),
    [
        (401, "credentials", "rejected"),
        (403, "permissions", "may not read commit statuses"),
        (404, "api", ""),
        (500, "api", ""),
    ],
)
def test_request_json_http_errors_are_categorised_without_the_token(
    cd: Any, monkeypatch: pytest.MonkeyPatch, code: int, category: str, hint: str
) -> None:
    def urlopen(request: urllib.request.Request, timeout: float) -> FakeResponse:
        raise urllib.error.HTTPError(request.full_url, code, "Reason", {}, io.BytesIO(b""))  # type: ignore[arg-type]

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    with pytest.raises(cd.WorkflowError) as caught:
        cd.request_json(f"{API}/commits/x/status?limit=100", {"Authorization": f"token {TOKEN}"})
    message = str(caught.value)
    assert caught.value.category == category
    assert f"HTTP {code}" in message
    assert hint in message
    assert "limit=100" not in message
    assert TOKEN not in message


@pytest.mark.parametrize(
    "error",
    [urllib.error.URLError("refused"), TimeoutError("slow")],
)
def test_request_json_unreachable_is_an_api_error_without_the_token(
    cd: Any, monkeypatch: pytest.MonkeyPatch, error: Exception
) -> None:
    def urlopen(request: urllib.request.Request, timeout: float) -> FakeResponse:
        raise error

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    with pytest.raises(cd.WorkflowError) as caught:
        cd.request_json(API, {"Authorization": f"token {TOKEN}"})
    assert caught.value.category == "api"
    assert "unreachable" in str(caught.value)
    assert TOKEN not in str(caught.value)


def test_request_json_not_json_is_an_api_error(cd: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(urllib.request, "urlopen", lambda request, timeout: FakeResponse(b"<html>"))
    with pytest.raises(cd.WorkflowError) as caught:
        cd.request_json(API, {})
    assert caught.value.category == "api"


# --------------------------------------------------------------------- wait


@pytest.fixture()
def run_env(cd: Any, monkeypatch: pytest.MonkeyPatch) -> list[tuple[Any, ...]]:
    """A valid environment and a recorder in place of wait_for_ci; returns the recorded calls."""
    monkeypatch.setenv("GITEA_API_URL", f"{API}/")
    monkeypatch.setenv("SOURCE_REPOSITORY", "Tir System/repo")
    monkeypatch.setenv("CD_SHA", AFTER)
    monkeypatch.setenv("CD_EVENT", "push")
    calls: list[tuple[Any, ...]] = []

    def recorder(*args: Any) -> list[str]:
        calls.append(args)
        return []

    monkeypatch.setattr(cd, "wait_for_ci", recorder)
    return calls


def test_wait_passes_the_settings_and_says_the_ci_is_green(
    cd: Any, run_env: list[tuple[Any, ...]], capsys: pytest.CaptureFixture[str]
) -> None:
    cd.wait()
    api, sha, event, limit, headers = run_env[0]
    assert api == f"{API}/repos/Tir%20System/repo"
    assert (sha, event, limit) == (AFTER, "push", 600)
    assert headers == {"Accept": "application/json"}
    out = capsys.readouterr().out
    assert "Waiting up to 600 seconds for CI / secret-scan, CI / detect, CI / validate" in out
    assert f"The CI of {AFTER[:7]} is green." in out


def test_wait_sends_the_token_only_when_there_is_one(
    cd: Any, run_env: list[tuple[Any, ...]], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("GITEA_TOKEN", f" {TOKEN} ")
    monkeypatch.setenv("CD_CI_WAIT_SECONDS", "30")
    cd.wait()
    assert run_env[0][4]["Authorization"] == f"token {TOKEN}"
    assert run_env[0][3] == 30
    assert TOKEN not in capsys.readouterr().out
    monkeypatch.setenv("GITEA_TOKEN", "  ")
    cd.wait()
    assert "Authorization" not in run_env[1][4]


@pytest.mark.parametrize("event", ["schedule", ""])
def test_wait_warns_about_missing_jobs_and_goes_on(
    cd: Any, monkeypatch: pytest.MonkeyPatch, run_env: list[tuple[Any, ...]], capsys: pytest.CaptureFixture[str],
    event: str,
) -> None:
    monkeypatch.setenv("CD_EVENT", event)
    monkeypatch.setattr(cd, "wait_for_ci", lambda *args: ["opengrep"])
    cd.wait()
    out = capsys.readouterr().out
    assert f"::warning::No CI status was reported for opengrep on {AFTER[:7]}; a {event or 'manual'} start goes on." in out
    assert "is green" not in out


@pytest.mark.parametrize("repository", ["", "owner", "owner/", "/repo", "a/b/c"])
def test_wait_bad_repository_is_a_configuration_error(
    cd: Any, run_env: list[tuple[Any, ...]], monkeypatch: pytest.MonkeyPatch, repository: str
) -> None:
    monkeypatch.setenv("SOURCE_REPOSITORY", repository)
    with pytest.raises(cd.WorkflowError, match=r"\[configuration\] SOURCE_REPOSITORY must be owner/repo"):
        cd.wait()
    assert run_env == []


@pytest.mark.parametrize("sha", ["", "abc", "B" * 40, "b" * 41])
def test_wait_bad_sha_is_a_configuration_error(
    cd: Any, run_env: list[tuple[Any, ...]], monkeypatch: pytest.MonkeyPatch, sha: str
) -> None:
    monkeypatch.setenv("CD_SHA", sha)
    with pytest.raises(cd.WorkflowError, match=r"\[configuration\] CD_SHA"):
        cd.wait()


@pytest.mark.parametrize("url", ["", "/"])
def test_wait_missing_api_url_is_a_configuration_error(
    cd: Any, run_env: list[tuple[Any, ...]], monkeypatch: pytest.MonkeyPatch, url: str
) -> None:
    monkeypatch.setenv("GITEA_API_URL", url)
    with pytest.raises(cd.WorkflowError, match="GITEA_API_URL is missing"):
        cd.wait()


def test_wait_bad_wait_seconds_is_a_configuration_error(
    cd: Any, run_env: list[tuple[Any, ...]], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("CD_CI_WAIT_SECONDS", "soon")
    with pytest.raises(cd.WorkflowError, match="CD_CI_WAIT_SECONDS"):
        cd.wait()


# --------------------------------------------------------------------- main


def test_main_usage_error_exits_with_one(cd: Any, capsys: pytest.CaptureFixture[str]) -> None:
    for argv in (["cd_pipeline.py"], ["cd_pipeline.py", "other"], ["cd_pipeline.py", "wait", "extra"]):
        with pytest.raises(SystemExit) as caught:
            cd.main(argv)
        assert caught.value.code == 1
    assert capsys.readouterr().out.count("::error::[configuration] usage: cd_pipeline.py changes|wait") == 3


def test_main_workflow_error_prints_the_annotation_and_exits_with_one(
    cd: Any, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as caught:
        cd.main(["cd_pipeline.py", "wait"])
    assert caught.value.code == 1
    assert capsys.readouterr().out.strip() == "::error::[configuration] SOURCE_REPOSITORY must be owner/repo."


def test_main_runs_the_command(cd: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    output = tmp_path / "output"
    monkeypatch.setenv("GITHUB_OUTPUT", str(output))
    cd.main(["cd_pipeline.py", "changes"])
    assert "release=true" in output.read_text(encoding="utf-8")


def test_running_the_file_as_a_program_reports_the_usage(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "argv", ["cd_pipeline.py"])
    with pytest.raises(SystemExit) as caught:
        runpy.run_path(str(SCRIPT), run_name="__main__")
    assert caught.value.code == 1
    assert "usage" in capsys.readouterr().out


def test_wait_for_ci_only_pending_past_the_deadline_does_not_list_missing_jobs(cd: Any) -> None:
    timeline = Timeline([answer(*[status(job, "pending") for job in CI_JOB_NAMES])])
    with pytest.raises(cd.WorkflowError) as caught:
        run_wait(cd, timeline, limit=0)
    assert "still pending: secret-scan, detect, validate, opengrep, release-check" in str(caught.value)
    assert "not reported" not in str(caught.value)

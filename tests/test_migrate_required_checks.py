"""Offline tests for tools/migrate_required_checks.py: a fake API records every call, no network."""

import io
import json
import runpy
import sys
import urllib.error
import urllib.request
from types import TracebackType
from typing import Any, Self  # the Gitea JSON has no fixed shape

import pytest
from workflow_source import REPO_ROOT, load_script

SCRIPT = REPO_ROOT / "tools" / "migrate_required_checks.py"
API = "https://gitea.example/api/v1"
TOKEN = "s3cret-token-value"  # a planted fake; no output may contain it
P = "TirSystem/git-workflows: "
OLD = [P + "Validate / *", P + "OpenGrep / *", P + "Release / *"]
NEW = [
    P + "CI / secret-scan (pull_request)",
    P + "CI / validate (pull_request)",
    P + "CI / opengrep (pull_request)",
    P + "CI / release-check (pull_request)",
]
OTHER = "other-ci / build (pull_request)"
MODULE = load_script(SCRIPT, "migrate_required_checks")  # one module, so every test sees one WorkflowError


@pytest.fixture()
def mig(monkeypatch: pytest.MonkeyPatch) -> Any:
    monkeypatch.setenv("GITEA_API_URL", API)
    monkeypatch.setenv("TOKEN_FOR_GITEA_REPO", TOKEN)
    return MODULE


def rule(name: str, contexts: list[str], enabled: bool = True, key: str = "rule_name") -> dict[str, Any]:
    return {key: name, "enable_status_check": enabled, "status_check_contexts": contexts}


class FakeApi:
    """Serves repositories (in pages of the given size) and rules, and records (method, url, body)."""

    def __init__(self, rules: dict[str, Any], archived: tuple[str, ...] = (), page: int = 50) -> None:
        self.rules = rules  # full_name -> list of rules, or an int HTTP code for the list call
        self.archived = archived
        self.page = page
        self.calls: list[tuple[str, str, Any]] = []
        self.patch_error: int | None = None
        self.drop_on_patch = False
        self.store: dict[tuple[str, str], list[str]] = {}

    def __call__(self, method: str, url: str, headers: dict[str, str], body: Any = None) -> Any:
        self.calls.append((method, url, body))
        path = url.removeprefix(API)
        if path.startswith("/repos/search"):
            number = int(path.rsplit("page=", 1)[1])
            names = list(self.rules)
            chosen = names[(number - 1) * self.page : number * self.page]
            return {"data": [{"full_name": n, "archived": n in self.archived} for n in chosen], "ok": True}
        parts = path.split("/")  # "", repos, owner, repo, branch_protections[, rule]
        full_name = f"{parts[2]}/{parts[3]}"
        if len(parts) == 5:
            if isinstance(self.rules[full_name], int):
                raise_http(self.rules[full_name])
            return self.rules[full_name]
        if method == "PATCH":
            if self.patch_error:
                raise_http(self.patch_error)
            self.store[(full_name, parts[5])] = body["status_check_contexts"][:] if not self.drop_on_patch else []
            return {}
        return {"status_check_contexts": self.store[(full_name, parts[5])]}

    def patches(self) -> list[tuple[str, str, Any]]:
        return [call for call in self.calls if call[0] == "PATCH"]


def raise_http(code: int) -> None:
    raise MODULE.WorkflowError("api", f"HTTP {code}", code)


def run(mig: Any, api: FakeApi, phase: str, *extra: str) -> int:
    code: int = mig.main(["migrate_required_checks.py", phase, *extra], request=api)
    return code


def test_add_phase_dry_run_keeps_old_and_changes_nothing(
    mig: Any, capsys: pytest.CaptureFixture[str]
) -> None:
    api = FakeApi({"o/r": [rule("main", [OLD[0], OTHER])]})
    assert run(mig, api, "add") == 0
    out = capsys.readouterr().out
    assert api.patches() == []
    assert "would add" in out
    assert str([OLD[0], OTHER, *NEW]) in out
    assert "Dry run: nothing was changed" in out
    assert "--apply" in out


def test_add_phase_apply_sends_only_contexts(mig: Any) -> None:
    api = FakeApi({"o/r": [rule("main", [OLD[1], NEW[1]])]})
    assert run(mig, api, "add", "--apply") == 0
    assert api.patches() == [
        (
            "PATCH",
            f"{API}/repos/o/r/branch_protections/main",
            {"status_check_contexts": [OLD[1], NEW[1], NEW[0], NEW[2], NEW[3]]},
        )
    ]


def test_remove_phase_replaces_old_in_one_change_and_keeps_other_order(mig: Any) -> None:
    api = FakeApi({"o/r": [rule("main", ["a", OLD[0], "b", OLD[2], NEW[3]])]})
    assert run(mig, api, "remove", "--apply") == 0
    assert len(api.patches()) == 1
    assert api.patches()[0][2] == {"status_check_contexts": ["a", "b", NEW[3], NEW[0], NEW[1], NEW[2]]}


def test_remove_phase_never_leaves_empty_list(mig: Any) -> None:
    api = FakeApi({"o/r": [rule("main", [OLD[0]])]})
    run(mig, api, "remove", "--apply")
    assert api.patches()[0][2]["status_check_contexts"] == NEW


def test_older_branch_name_field_is_used(mig: Any) -> None:
    api = FakeApi({"o/r": [rule("legacy", [OLD[0]], key="branch_name")]})
    assert run(mig, api, "add", "--apply") == 0
    assert api.patches()[0][1].endswith("/branch_protections/legacy")


def test_rule_without_name_fails(mig: Any, capsys: pytest.CaptureFixture[str]) -> None:
    api = FakeApi({"o/r": [{"enable_status_check": True, "status_check_contexts": [OLD[0]]}]})
    assert run(mig, api, "add", "--apply") == 1
    assert "the rule has no name" in capsys.readouterr().out


def test_wildcard_status_off_and_no_old_pattern_are_unchanged(
    mig: Any, capsys: pytest.CaptureFixture[str]
) -> None:
    api = FakeApi(
        {
            "o/r": [
                rule("wild", [P + "*", OLD[0]]),
                rule("off", [OLD[0]], enabled=False),
                rule("none", [OTHER]),
                {"rule_name": "null", "enable_status_check": True, "status_check_contexts": None},
            ]
        }
    )
    assert run(mig, api, "remove", "--apply") == 0
    out = capsys.readouterr().out
    assert api.patches() == []
    assert "covered by wildcard" in out
    assert "status checks off" in out
    assert "| none |" not in out  # trivially nothing to do: only counted
    assert "1 rules covered by wildcard" in out


def test_second_run_reports_already_migrated(mig: Any, capsys: pytest.CaptureFixture[str]) -> None:
    api = FakeApi({"o/r": [rule("main", [OLD[0]]), rule("done", [*NEW, OLD[1]])]})
    run(mig, api, "add", "--apply")
    capsys.readouterr()
    api.calls.clear()
    api.rules["o/r"] = [rule("main", [OLD[0], *NEW]), rule("done", [*NEW, OLD[1]])]
    assert run(mig, api, "add", "--apply") == 0
    assert api.patches() == []
    assert capsys.readouterr().out.count("already migrated") == 2
    api.rules["o/r"] = [rule("main", list(NEW))]
    run(mig, api, "remove", "--apply")
    assert "already migrated" in capsys.readouterr().out
    assert api.patches() == []


def test_archived_repository_is_skipped_and_not_read(mig: Any, capsys: pytest.CaptureFixture[str]) -> None:
    api = FakeApi({"o/old": [rule("main", [OLD[0]])]}, archived=("o/old",))
    assert run(mig, api, "add", "--apply") == 0
    assert "o/old | skipped: archived" in capsys.readouterr().out
    assert all("branch_protections" not in url for _, url, _ in api.calls)


def test_repo_and_owner_filters(mig: Any) -> None:
    rules = {"a/one": [rule("main", [OLD[0]])], "a/two": [rule("main", [OLD[0]])], "b/three": [rule("main", [OLD[0]])]}
    api = FakeApi(dict(rules))
    run(mig, api, "add", "--apply", "--repo", "A/One", "--owner", "b")
    touched = sorted(url.split("/")[6] + "/" + url.split("/")[7] for _, url, _ in api.patches())
    assert touched == ["a/one", "b/three"]


def test_unknown_repo_is_failed(mig: Any, capsys: pytest.CaptureFixture[str]) -> None:
    api = FakeApi({"a/one": []})
    assert run(mig, api, "add", "--repo", "a/nope") == 1
    assert "a/nope | failed: not found" in capsys.readouterr().out


def test_pagination_follows_pages_until_empty(mig: Any) -> None:
    api = FakeApi({f"o/r{i}": [rule("main", [OLD[0]])] for i in range(5)}, page=2)
    run(mig, api, "add", "--apply")
    searches = [url for _, url, _ in api.calls if "/repos/search" in url]
    assert len(searches) == 4  # pages 1-3 have items, page 4 is empty
    assert "limit=50&page=1" in searches[0]
    assert len(api.patches()) == 5


def test_search_accepts_a_plain_list(mig: Any) -> None:
    pages = [[{"full_name": "o/r"}], []]
    assert [r["full_name"] for r in mig.list_repositories(API, {}, lambda *a, **k: pages.pop(0))] == ["o/r"]


@pytest.mark.parametrize("code", [403, 404])
def test_unreadable_protections_are_reported_and_run_goes_on(
    mig: Any, capsys: pytest.CaptureFixture[str], code: int
) -> None:
    api = FakeApi({"o/hidden": code, "o/ok": [rule("main", [OLD[0]])]})
    assert run(mig, api, "add", "--apply") == 0
    out = capsys.readouterr().out
    assert f"o/hidden | skipped: branch rules cannot be read (HTTP {code})" in out
    assert len(api.patches()) == 1
    assert "1 unreadable" in out


def test_server_error_on_read_is_failed(mig: Any, capsys: pytest.CaptureFixture[str]) -> None:
    api = FakeApi({"o/bad": 500, "o/ok": [rule("main", [OLD[0]])]})
    assert run(mig, api, "add", "--apply") == 1
    assert "o/bad | failed" in capsys.readouterr().out
    assert len(api.patches()) == 1


def test_release_rule_name_is_url_encoded(mig: Any) -> None:
    api = FakeApi({"o/r": [rule("release/**", [OLD[2]])]})
    assert run(mig, api, "add", "--apply") == 0
    assert api.patches()[0][1] == f"{API}/repos/o/r/branch_protections/release%2F%2A%2A"


@pytest.mark.parametrize("code", [404, 405, 500])
def test_patch_failure_is_reported_and_others_continue(
    mig: Any, capsys: pytest.CaptureFixture[str], code: int
) -> None:
    api = FakeApi({"o/r": [rule("release/**", [OLD[0]])], "o/s": [rule("main", [OLD[0]])]})
    api.patch_error = code
    assert run(mig, api, "add", "--apply") == 1
    out = capsys.readouterr().out
    assert out.count("failed:") == 2
    assert len(api.patches()) == 2
    assert "0 rules changed" in out


def test_read_back_mismatch_is_failed(mig: Any, capsys: pytest.CaptureFixture[str]) -> None:
    api = FakeApi({"o/r": [rule("main", [OLD[0]])]})
    api.drop_on_patch = True
    assert run(mig, api, "add", "--apply") == 1
    assert "does not match the plan" in capsys.readouterr().out


def test_read_back_error_is_failed(mig: Any) -> None:
    api = FakeApi({"o/r": [rule("main", [OLD[0]])]})

    def flaky(method: str, url: str, headers: dict[str, str], body: Any = None) -> Any:
        if method == "GET" and url.endswith("/main"):
            raise_http(500)
        return api(method, url, headers, body)

    assert mig.main(["x", "add", "--apply"], request=flaky) == 1


def test_summary_counts(mig: Any, capsys: pytest.CaptureFixture[str]) -> None:
    api = FakeApi({"o/a": [rule("main", [OLD[0]])], "o/b": [rule("main", [OTHER])]})
    run(mig, api, "add", "--apply")
    assert (
        "Summary (add): 2 repositories seen, 1 with rules to change, 1 rules changed, 0 skipped archived, "
        "0 rules covered by wildcard, 0 unreadable, 0 failed." in capsys.readouterr().out
    )
    assert api.patches()[0][1].endswith("/o/a/branch_protections/main")


def test_token_is_sent_but_never_printed(
    mig: Any, capsys: pytest.CaptureFixture[str]
) -> None:
    seen: list[dict[str, str]] = []
    api = FakeApi({"o/r": [rule("main", [OLD[0]])], "o/x": 500})

    def spy(method: str, url: str, headers: dict[str, str], body: Any = None) -> Any:
        seen.append(headers)
        return api(method, url, headers, body)

    mig.main(["x", "add", "--apply"], request=spy)
    captured = capsys.readouterr()
    assert all(h["Authorization"] == f"token {TOKEN}" for h in seen)
    assert TOKEN not in captured.out + captured.err
    assert all(TOKEN not in url for _, url, _ in api.calls)


def test_search_failure_is_an_error_without_token(mig: Any, capsys: pytest.CaptureFixture[str]) -> None:
    def broken(method: str, url: str, headers: dict[str, str], body: Any = None) -> Any:
        raise mig.WorkflowError("credentials", "HTTP 401", 401)

    assert mig.main(["x", "add"], request=broken) == 1
    captured = capsys.readouterr()
    assert "error: [credentials] HTTP 401" in captured.err
    assert TOKEN not in captured.out + captured.err


def test_main_requires_token(mig: Any, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.delenv("TOKEN_FOR_GITEA_REPO")
    assert mig.main(["x", "add"]) == 1
    assert "TOKEN_FOR_GITEA_REPO is missing" in capsys.readouterr().err


@pytest.mark.parametrize("argv", [["x"], ["x", "bogus"], ["x", "add", "--unknown"]])
def test_main_argument_errors_exit_with_usage(mig: Any, argv: list[str]) -> None:
    with pytest.raises(SystemExit) as stopped:
        mig.main(argv, request=FakeApi({}))
    assert stopped.value.code == 2


@pytest.mark.parametrize("bad", ["name", "a/b/c", "/x", "x/"])
def test_main_rejects_malformed_repo(mig: Any, bad: str, capsys: pytest.CaptureFixture[str]) -> None:
    assert mig.main(["x", "add", "--repo", bad], request=FakeApi({})) == 2
    assert "owner/name" in capsys.readouterr().err


def test_api_url_comes_from_environment_without_trailing_slash(
    mig: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GITEA_API_URL", "https://other.example/api/v1/")
    urls: list[str] = []

    def spy(method: str, url: str, headers: dict[str, str], body: Any = None) -> Any:
        urls.append(url)
        return {"data": []}

    assert mig.main(["x", "add"], request=spy) == 0
    assert urls == ["https://other.example/api/v1/repos/search?limit=50&page=1"]


def test_default_api_url(mig: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GITEA_API_URL")
    urls: list[str] = []

    def spy(method: str, url: str, headers: dict[str, str], body: Any = None) -> Any:
        urls.append(url)
        return []

    mig.main(["x", "add"], request=spy)
    assert urls[0].startswith("https://git.tirsystem.com/api/v1/repos/search")


class FakeResponse:
    def __init__(self, payload: bytes) -> None:
        self.payload = payload

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self, kind: type[BaseException] | None, error: BaseException | None, trace: TracebackType | None
    ) -> None:
        return None

    def read(self) -> bytes:
        return self.payload


def test_request_json_sends_method_body_and_parses(mig: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    sent: list[urllib.request.Request] = []

    def fake_urlopen(request: urllib.request.Request, timeout: int) -> FakeResponse:
        sent.append(request)
        assert timeout == 30
        return FakeResponse(b'{"a": 1}')

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    assert mig.request_json("PATCH", f"{API}/x", {"Accept": "application/json"}, {"k": ["v"]}) == {"a": 1}
    assert sent[0].get_method() == "PATCH"
    assert sent[0].data == b'{"k": ["v"]}'
    assert sent[0].get_header("Content-type") == "application/json"


def test_request_json_empty_body_is_none(mig: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(urllib.request, "urlopen", lambda request, timeout: FakeResponse(b""))
    assert mig.request_json("GET", f"{API}/x", {}) is None


@pytest.mark.parametrize(("code", "category"), [(401, "credentials"), (403, "permissions"), (404, "api")])
def test_request_json_http_errors_are_categorised_without_token(
    mig: Any, monkeypatch: pytest.MonkeyPatch, code: int, category: str
) -> None:
    def refuse(request: urllib.request.Request, timeout: int) -> None:
        raise urllib.error.HTTPError(request.full_url, code, "nope", {}, io.BytesIO(b""))  # type: ignore[arg-type]

    monkeypatch.setattr(urllib.request, "urlopen", refuse)
    with pytest.raises(mig.WorkflowError) as caught:
        mig.request_json("GET", f"{API}/x?token={TOKEN}", {"Authorization": f"token {TOKEN}"})
    assert caught.value.category == category
    assert caught.value.status == code
    assert TOKEN not in str(caught.value)


@pytest.mark.parametrize("failure", [urllib.error.URLError("down"), TimeoutError("slow"), ValueError("bad")])
def test_request_json_unreachable_is_api_error(
    mig: Any, monkeypatch: pytest.MonkeyPatch, failure: Exception
) -> None:
    def broken(request: urllib.request.Request, timeout: int) -> None:
        raise failure

    monkeypatch.setattr(urllib.request, "urlopen", broken)
    with pytest.raises(mig.WorkflowError) as caught:
        mig.request_json("GET", f"{API}/x", {})
    assert caught.value.category == "api"


class ResettingResponse(FakeResponse):
    def read(self) -> bytes:
        raise ConnectionResetError(f"connection reset by peer")


@pytest.mark.parametrize("when", ["open", "read"])
def test_request_json_connection_reset_is_api_error_without_token(
    mig: Any, monkeypatch: pytest.MonkeyPatch, when: str
) -> None:
    def reset(request: urllib.request.Request, timeout: int) -> ResettingResponse:
        if when == "open":
            raise ConnectionResetError("connection reset by peer")
        return ResettingResponse(b"")

    monkeypatch.setattr(urllib.request, "urlopen", reset)
    with pytest.raises(mig.WorkflowError) as caught:
        mig.request_json("GET", f"{API}/x", {"Authorization": f"token {TOKEN}"})
    assert caught.value.category == "api"
    assert f"GET {API}/x" in str(caught.value)
    assert TOKEN not in str(caught.value)


def test_running_as_a_script_exits_with_main_code(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TOKEN_FOR_GITEA_REPO", TOKEN)
    monkeypatch.setattr(sys, "argv", ["migrate_required_checks.py", "bogus"])
    with pytest.raises(SystemExit) as stopped:
        runpy.run_path(str(SCRIPT), run_name="__main__")
    assert stopped.value.code == 2


def test_old_and_new_patterns_are_the_agreed_names(mig: Any) -> None:
    assert list(mig.OLD_PATTERNS) == OLD
    assert list(mig.NEW_PATTERNS) == NEW
    assert json.dumps(mig.NEW_PATTERNS)  # plain strings

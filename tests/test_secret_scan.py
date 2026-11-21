"""Offline tests for tools/secret_scan.py: a fake gitleaks, fake download, no network."""

import hashlib
import io
import json
import runpy
import subprocess
import sys
import tarfile
from pathlib import Path
from types import ModuleType
from typing import Any, Self  # JSON documents have no fixed shape

import pytest
from workflow_source import REPO_ROOT, load_script

BINARY = b"#!/bin/sh\necho 8.30.1\n"
BEFORE = "a" * 40
AFTER = "b" * 40
BASE = "c" * 40
SECRET = "AKIAIOSFODNN7EXAMPLE"  # a planted fake credential; no test may print it


@pytest.fixture()
def scan(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Any:  # the loaded script module
    monkeypatch.setenv("SECRET_SCAN_REPORT", str(tmp_path / "report.json"))
    monkeypatch.setenv("SECRET_SCAN_HOME", str(tmp_path / "home"))
    monkeypatch.setenv("SECRET_SCAN_BASELINE", str(tmp_path / "baseline.json"))
    for name in ("SECRET_SCAN_BIN", "SECRET_SCAN_REPORT_ONLY", "GITHUB_STEP_SUMMARY", "GITHUB_EVENT_PATH"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("GITHUB_EVENT_NAME", "workflow_dispatch")
    module = load_script(REPO_ROOT / "tools" / "secret_scan.py", "secret_scan")
    monkeypatch.setattr(module.platform, "system", lambda: "Linux")
    monkeypatch.setattr(module.platform, "machine", lambda: "x86_64")
    return module


def leak(rule: str = "aws-access-token", path: str = "src/app.py", line: int = 7) -> dict[str, Any]:
    """A finding as Gitleaks writes it with --redact: the value is already REDACTED."""
    return {
        "RuleID": rule,
        "File": path,
        "StartLine": line,
        "Commit": "0123456789abcdef0123456789abcdef01234567",
        "Secret": "REDACTED",
        "Match": "token = REDACTED",
    }


def fake_gitleaks(
    monkeypatch: pytest.MonkeyPatch,
    scan: ModuleType,
    findings: list[dict[str, Any]] | None,
    returncode: int = 0,
    stdout: bytes = b"",
) -> list[tuple[list[str], dict[str, Any]]]:
    """Replace subprocess.run: write ``findings`` where --report-path points and return ``returncode``."""
    calls: list[tuple[list[str], dict[str, Any]]] = []

    def run(command: list[str], check: bool = False, **options: Any) -> subprocess.CompletedProcess[bytes]:
        calls.append((command, options))
        if "--report-path" in command and findings is not None:
            Path(command[command.index("--report-path") + 1]).write_text(json.dumps(findings), encoding="utf-8")
        return subprocess.CompletedProcess(command, returncode, stdout=stdout, stderr=b"")

    monkeypatch.setattr(scan.subprocess, "run", run)
    return calls


def write_event(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, name: str, payload: dict[str, Any]) -> None:
    path = tmp_path / "event.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    monkeypatch.setenv("GITHUB_EVENT_NAME", name)
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(path))


def archive_with(binary: bytes, name: str = "gitleaks") -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as bundle:
        info = tarfile.TarInfo(name)
        info.size = len(binary)
        bundle.addfile(info, io.BytesIO(binary))
    return buffer.getvalue()


def fake_download(monkeypatch: pytest.MonkeyPatch, scan: ModuleType, data: bytes) -> list[str]:
    urls: list[str] = []

    def download(url: str, target: str) -> None:
        urls.append(url)
        Path(target).write_bytes(data)

    monkeypatch.setattr(scan, "download", download)
    return urls


def expect_exit(capsys: pytest.CaptureFixture[str], call: Any, text: str) -> None:
    with pytest.raises(SystemExit) as exit_info:
        call()
    assert exit_info.value.code == 1
    assert text in capsys.readouterr().out


class FakeResponse:
    def __init__(self, data: bytes) -> None:
        self.data = data

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *arguments: object) -> None:
        return None

    def read(self) -> bytes:
        return self.data


# --- install ---


def test_install_verifies_the_archive_and_takes_out_the_binary(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    archive = archive_with(BINARY)
    monkeypatch.setattr(scan, "GITLEAKS_SHA256", hashlib.sha256(archive).hexdigest())
    urls = fake_download(monkeypatch, scan, archive)
    scan.install()
    assert urls == [scan.GITLEAKS_URL]
    assert Path(scan.binary_path()).read_bytes() == BINARY
    if sys.platform != "win32":  # Windows has no executable bit to report
        assert Path(scan.binary_path()).stat().st_mode & 0o100
    assert not (Path(scan.home_dir()) / scan.ARCHIVE_NAME).exists()


def test_the_download_url_and_checksum_name_the_pinned_release(scan: ModuleType) -> None:
    assert scan.GITLEAKS_VERSION == "8.30.1"
    assert scan.GITLEAKS_URL == (
        "https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz"
    )
    assert len(scan.GITLEAKS_SHA256) == 64


def test_install_removes_an_archive_with_a_wrong_checksum(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    fake_download(monkeypatch, scan, archive_with(BINARY))
    expect_exit(capsys, scan.install, "the archive is removed")
    assert not (Path(scan.home_dir()) / scan.ARCHIVE_NAME).exists()
    assert not Path(scan.binary_path()).exists()


def test_install_fails_when_the_archive_has_no_binary(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    archive = archive_with(BINARY, name="other")
    monkeypatch.setattr(scan, "GITLEAKS_SHA256", hashlib.sha256(archive).hexdigest())
    fake_download(monkeypatch, scan, archive)
    expect_exit(capsys, scan.install, "[tool] The Gitleaks archive cannot be read")


def test_install_fails_when_the_binary_is_a_directory_entry(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as bundle:
        info = tarfile.TarInfo("gitleaks")
        info.type = tarfile.DIRTYPE
        bundle.addfile(info)
    archive = buffer.getvalue()
    monkeypatch.setattr(scan, "GITLEAKS_SHA256", hashlib.sha256(archive).hexdigest())
    fake_download(monkeypatch, scan, archive)
    expect_exit(capsys, scan.install, "has no file named gitleaks")


def test_install_fails_when_the_archive_is_not_an_archive(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(scan, "GITLEAKS_SHA256", hashlib.sha256(b"not a tar").hexdigest())
    fake_download(monkeypatch, scan, b"not a tar")
    expect_exit(capsys, scan.install, "[tool] The Gitleaks archive cannot be read")


@pytest.mark.parametrize(("system", "machine"), [("Windows", "AMD64"), ("Linux", "aarch64")])
def test_install_refuses_a_platform_without_a_checksum(
    scan: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    system: str,
    machine: str,
) -> None:
    monkeypatch.setattr(scan.platform, "system", lambda: system)
    monkeypatch.setattr(scan.platform, "machine", lambda: machine)
    expect_exit(capsys, scan.install, "[configuration]")


def test_download_writes_the_response_to_the_target(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(scan.urllib.request, "urlopen", lambda url, timeout: FakeResponse(b"data"))
    target = tmp_path / "file"
    scan.download("https://example.invalid/file", str(target))
    assert target.read_bytes() == b"data"


def test_download_failure_is_a_tool_error(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    def refuse(url: str, timeout: int) -> None:
        raise OSError("connection refused")

    monkeypatch.setattr(scan.urllib.request, "urlopen", refuse)
    expect_exit(capsys, lambda: scan.download("https://example.invalid/x", str(tmp_path / "x")), "[tool]")


# --- what is scanned ---


def test_a_pull_request_scans_the_commits_from_its_base(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    write_event(monkeypatch, tmp_path, "pull_request", {"pull_request": {"base": {"sha": BASE}}})
    calls = fake_gitleaks(monkeypatch, scan, [], 0)
    scan.run()
    assert f"--log-opts={BASE}..HEAD" in calls[0][0]


def test_a_push_scans_the_commits_it_adds(scan: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    write_event(monkeypatch, tmp_path, "push", {"before": BEFORE, "after": AFTER})
    calls = fake_gitleaks(monkeypatch, scan, [], 0)
    scan.run()
    assert f"--log-opts={BEFORE}..{AFTER}" in calls[0][0]


def test_a_new_branch_scans_its_whole_history(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_event(monkeypatch, tmp_path, "push", {"before": "0" * 40, "after": AFTER})
    calls = fake_gitleaks(monkeypatch, scan, [], 0)
    scan.run()
    assert f"--log-opts={AFTER}" in calls[0][0]
    assert "a new branch has no commit before it" in capsys.readouterr().out


@pytest.mark.parametrize("name", ["workflow_dispatch", "schedule", ""])
def test_a_manual_start_or_an_unknown_event_scans_the_whole_history(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    monkeypatch.setenv("GITHUB_EVENT_NAME", name)
    calls = fake_gitleaks(monkeypatch, scan, [], 0)
    scan.run()
    assert "--log-opts=--all" in calls[0][0]


@pytest.mark.parametrize(
    ("name", "payload"),
    [
        ("pull_request", {"pull_request": {"base": {"sha": "--output=/tmp/x"}}}),
        ("pull_request", {}),
        ("push", {"before": BEFORE, "after": "$(id)"}),
        ("push", {"before": "main", "after": AFTER}),
        ("push", {"before": 5, "after": AFTER}),
    ],
)
def test_event_data_that_is_not_a_commit_id_never_reaches_git(
    scan: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    name: str,
    payload: dict[str, Any],
) -> None:
    write_event(monkeypatch, tmp_path, name, payload)
    calls = fake_gitleaks(monkeypatch, scan, [], 0)
    expect_exit(capsys, scan.run, "[configuration]")
    assert calls == []


def test_an_unreadable_event_file_is_a_tool_error(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "event.json").write_text("{not json", encoding="utf-8")
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(tmp_path / "event.json"))
    expect_exit(capsys, scan.run, "[tool] The event file")


def test_an_event_that_is_not_an_object_is_ignored(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    (tmp_path / "event.json").write_text("[1, 2]", encoding="utf-8")
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(tmp_path / "event.json"))
    calls = fake_gitleaks(monkeypatch, scan, [], 0)
    scan.run()
    assert "--log-opts=--all" in calls[0][0]


# --- the command and the result ---


def test_the_command_redacts_and_never_holds_a_value(scan: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    calls = fake_gitleaks(monkeypatch, scan, [], 0)
    scan.run()
    command, options = calls[0]
    assert command[:2] == [scan.binary_path(), "git"]
    for flag in ("--redact", "--no-banner"):
        assert flag in command
    assert command[command.index("--exit-code") + 1] == str(scan.LEAKS_EXIT_CODE)
    assert options["capture_output"] is True  # what Gitleaks prints never reaches the log
    assert SECRET not in " ".join(command)
    assert "--baseline-path" not in command


def test_a_baseline_file_is_passed_when_the_repository_has_one(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    (tmp_path / "baseline.json").write_text("[]", encoding="utf-8")
    calls = fake_gitleaks(monkeypatch, scan, [], 0)
    scan.run()
    command = calls[0][0]
    assert command[command.index("--baseline-path") + 1] == str(tmp_path / "baseline.json")


def test_gitleaks_can_be_replaced_for_a_test(scan: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SECRET_SCAN_BIN", "/opt/gitleaks")
    calls = fake_gitleaks(monkeypatch, scan, [], 0)
    scan.run()
    assert calls[0][0][0] == "/opt/gitleaks"


def test_a_clean_run_is_green_and_leaves_no_report(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    fake_gitleaks(monkeypatch, scan, None, 0)
    scan.run()
    assert "0 finding(s)." in capsys.readouterr().out
    assert not Path(scan.report_path()).exists()


def test_a_finding_fails_the_run_names_rule_file_and_line_and_never_the_value(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    findings = [leak(), {**leak("generic-api-key", "ci/deploy.sh", 12), "Secret": SECRET, "Match": f"key={SECRET}"}]
    fake_gitleaks(monkeypatch, scan, findings, scan.LEAKS_EXIT_CODE, stdout=f"leaks: {SECRET}".encode())
    with pytest.raises(SystemExit) as exit_info:
        scan.run()
    out = capsys.readouterr().out
    assert exit_info.value.code == 1
    assert "::error file=src/app.py,line=7::[finding] aws-access-token" in out
    assert "::error file=ci/deploy.sh,line=12::[finding] generic-api-key" in out
    assert "(commit 01234567)" in out
    assert "[finding] 2 credential(s) found" in out
    assert SECRET not in out
    assert "REDACTED" not in out
    assert not Path(scan.report_path()).exists()


def test_a_finding_without_a_line_or_commit_is_still_described(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    fake_gitleaks(monkeypatch, scan, [{"RuleID": "x"}], scan.LEAKS_EXIT_CODE)
    with pytest.raises(SystemExit):
        scan.run()
    assert "::error file=unknown,line=1::[finding] x: a credential is in this file;" in capsys.readouterr().out


def test_report_only_prints_warnings_and_ends_green(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("SECRET_SCAN_REPORT_ONLY", "true")
    fake_gitleaks(monkeypatch, scan, [leak()], scan.LEAKS_EXIT_CODE)
    scan.run()
    out = capsys.readouterr().out
    assert "::warning file=src/app.py,line=7::[finding]" in out
    assert "1 finding(s)." in out


@pytest.mark.parametrize("code", [1, 126])
def test_an_error_of_gitleaks_is_a_tool_error_with_no_output_of_it(
    scan: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    code: int,
) -> None:
    fake_gitleaks(monkeypatch, scan, [leak()], code, stdout=SECRET.encode())
    expect_exit(capsys, scan.run, f"[tool] Gitleaks exited with code {code}")
    assert not Path(scan.report_path()).exists()


def test_gitleaks_that_cannot_start_is_a_tool_error(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def refuse(command: list[str], **options: Any) -> None:
        raise OSError("no such file")

    monkeypatch.setattr(scan.subprocess, "run", refuse)
    expect_exit(capsys, scan.run, "[tool] Gitleaks cannot be started")


@pytest.mark.parametrize("content", ["{not json", '{"a": 1}'])
def test_an_unreadable_or_odd_report(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], content: str
) -> None:
    def run(command: list[str], **options: Any) -> subprocess.CompletedProcess[bytes]:
        Path(command[command.index("--report-path") + 1]).write_text(content, encoding="utf-8")
        return subprocess.CompletedProcess(command, scan.LEAKS_EXIT_CODE, stdout=b"", stderr=b"")

    monkeypatch.setattr(scan.subprocess, "run", run)
    if content.startswith("{not"):
        expect_exit(capsys, scan.run, "[tool] The Gitleaks report")
    else:
        scan.run()  # a report that is not a list has no findings
        assert "0 finding(s)." in capsys.readouterr().out


def test_a_missing_report_after_findings_is_a_tool_error(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    fake_gitleaks(monkeypatch, scan, None, scan.LEAKS_EXIT_CODE)
    expect_exit(capsys, scan.run, "[tool] The Gitleaks report")


# --- the summary ---


def test_the_summary_lists_rule_file_and_line_without_a_value(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    summary = tmp_path / "summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    monkeypatch.setenv("SECRET_SCAN_REPORT_ONLY", "true")
    findings = [leak(path=f"f{index}.py") for index in range(scan.SUMMARY_LIMIT + 2)]
    fake_gitleaks(monkeypatch, scan, findings, scan.LEAKS_EXIT_CODE)
    scan.run()
    text = summary.read_text(encoding="utf-8")
    assert "## Credential scan" in text
    assert "| `aws-access-token` | f0.py | 7 | 01234567 |" in text
    assert "2 more in the log" in text
    assert "REDACTED" not in text


def test_a_short_summary_has_no_overflow_line(
    scan: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    summary = tmp_path / "summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    monkeypatch.setenv("SECRET_SCAN_REPORT_ONLY", "true")
    fake_gitleaks(monkeypatch, scan, [leak()], scan.LEAKS_EXIT_CODE)
    scan.run()
    text = summary.read_text(encoding="utf-8")
    assert "| Rule | File | Line | Commit |" in text
    assert "more in the log" not in text


def test_a_clean_summary_has_no_table(scan: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    summary = tmp_path / "summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    fake_gitleaks(monkeypatch, scan, None, 0)
    scan.run()
    assert "0 finding(s); no value is shown." in summary.read_text(encoding="utf-8")
    assert "| Rule |" not in summary.read_text(encoding="utf-8")


# --- the command line ---


def test_main_dispatches_the_commands(scan: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    called: list[str] = []
    monkeypatch.setattr(scan, "install", lambda: called.append("install"))
    monkeypatch.setattr(scan, "run", lambda: called.append("run"))
    scan.main(["secret_scan.py", "install"])
    scan.main(["secret_scan.py", "run"])
    assert called == ["install", "run"]


@pytest.mark.parametrize("arguments", [["secret_scan.py"], ["secret_scan.py", "other"], ["secret_scan.py", "run", "x"]])
def test_main_rejects_other_arguments(
    scan: ModuleType, capsys: pytest.CaptureFixture[str], arguments: list[str]
) -> None:
    expect_exit(capsys, lambda: scan.main(arguments), "usage: secret_scan.py install|run")


def test_the_script_runs_as_a_program(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(sys, "argv", ["secret_scan.py", "bad"])
    with pytest.raises(SystemExit):
        runpy.run_path(str(REPO_ROOT / "tools" / "secret_scan.py"), run_name="__main__")
    assert "usage: secret_scan.py install|run" in capsys.readouterr().out

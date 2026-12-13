"""Offline tests for tools/framework_checks_job.py (MIL-041 task 2, ADR-0028).

A fake runner answers for git, curl, tar, pip and bash, so nothing is downloaded or installed
and no host is contacted.
"""

import hashlib
from collections.abc import Mapping, Sequence
from pathlib import Path

import pytest
from workflow_source import CI_WORKFLOW, REPO_ROOT, load_script, load_workflow

job = load_script(
    REPO_ROOT / "tools" / "framework_checks_job.py", "framework_checks_job"
)

ARCHIVE = b"the actionlint archive"
GITMODULES = (
    '[submodule "fw"]\n\tpath = framework\n\turl = ssh://git@evil.example/x.git\n'
)


class FakeRunner:
    def __init__(self, red: Sequence[str] = (), archive: bytes = ARCHIVE) -> None:
        self.red = red
        self.archive = archive
        self.calls: list[tuple[list[str], dict[str, str] | None]] = []

    def __call__(
        self,
        command: Sequence[str],
        *,
        cwd: Path | None = None,
        env: Mapping[str, str] | None = None,
        capture: bool = False,
    ):
        command = list(command)
        self.calls.append((command, None if env is None else dict(env)))
        if command[0] == "git" and "--get-regexp" in command:
            return job.shared.CommandResult(0, "submodule.fw.path framework\n")
        if command[0] == "curl":
            Path(command[command.index("-o") + 1]).write_bytes(self.archive)
        if command[0] == "bash":
            return job.shared.CommandResult(
                1 if Path(command[1]).name in self.red else 0
            )
        return job.shared.CommandResult(0)

    def commands(self, program: str) -> list[list[str]]:
        return [command for command, _ in self.calls if command[0] == program]


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    monkeypatch.chdir(root)
    monkeypatch.setenv("RUNNER_TEMP", str(tmp_path / "temp"))
    monkeypatch.setenv("SOURCE_REPOSITORY", "TirSystem/some-project")
    monkeypatch.setenv("GITHUB_SERVER_URL", "http://gitea.internal")
    monkeypatch.delenv(job.TOKEN, raising=False)
    monkeypatch.setattr(job, "ACTIONLINT_SHA256", hashlib.sha256(ARCHIVE).hexdigest())
    return root


def with_framework(repo: Path, scripts: Sequence[str] = job.CHECKS) -> None:
    (repo / ".gitmodules").write_text(GITMODULES, encoding="utf-8")
    folder = repo / "framework" / "scripts"
    folder.mkdir(parents=True)
    for name in scripts:
        (folder / name).write_text("", encoding="utf-8")


class TestFetch:
    def test_a_repository_without_the_framework_needs_no_token(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        runner = FakeRunner()
        assert job.main(["fetch"], runner) == 0
        assert not runner.calls
        assert "no framework submodule" in capsys.readouterr().out

    def test_a_missing_token_is_red_and_named(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with_framework(repo)
        assert job.main(["fetch"], FakeRunner()) == 1
        assert job.TOKEN in capsys.readouterr().out

    def test_the_framework_comes_from_its_fixed_address(
        self, repo: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        with_framework(repo)
        monkeypatch.setenv(job.TOKEN, "sekret")
        runner = FakeRunner()
        assert job.main(["fetch"], runner) == 0
        git = runner.commands("git")
        assert git[1] == [
            "git",
            "config",
            "submodule.fw.url",
            "http://gitea.internal/TirSystem/sqa-qc-framework.git",
        ]
        assert git[2][-2:] == ["--depth=1", "framework"]
        environment = runner.calls[2][1]
        assert (
            environment["GIT_CONFIG_KEY_1"] == "http.http://gitea.internal/.extraheader"
        )
        assert not any("sekret" in part for command in git for part in command)

    def test_the_framework_itself_fetches_its_checklists(
        self, repo: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("SOURCE_REPOSITORY", job.FRAMEWORK_REPOSITORY)
        monkeypatch.setenv(job.TOKEN, "sekret")
        runner = FakeRunner()
        assert job.main(["fetch"], runner) == 0
        git = runner.commands("git")
        assert git[0][-1] == "http://gitea.internal/TirSystem/sqa-qc-checklists.git"
        assert git[1][-1] == "qc"


class TestRun:
    def test_a_repository_without_the_framework_is_told_why(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        assert not runner.commands("bash")
        assert "skipped: this repository has no framework" in capsys.readouterr().out

    def test_all_three_checks_run_when_the_first_is_red(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with_framework(repo)
        runner = FakeRunner(red=["check-workflows.sh"])
        assert job.main(["run"], runner) == 1
        assert [command[1] for command in runner.commands("bash")] == [
            f"framework/scripts/{name}" for name in job.CHECKS
        ]
        assert "red: check-workflows.sh." in capsys.readouterr().out

    def test_green_checks_get_the_tools_and_no_token(
        self, repo: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        with_framework(repo)
        monkeypatch.setenv(job.TOKEN, "sekret")
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        for command, environment in runner.calls:
            if command[0] == "bash":
                assert job.TOKEN not in environment
                assert environment["ACTIONLINT"].endswith("actionlint")
                assert environment["PYTHON"].endswith("python")

    def test_a_check_the_framework_does_not_have_is_named(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with_framework(repo, scripts=["check-baseline.sh"])
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        assert not runner.commands("curl")
        output = capsys.readouterr().out
        assert "check-workflows.sh skipped" in output
        assert "check-reviews.sh skipped" in output

    def test_a_framework_that_was_not_fetched_is_red(self, repo: Path) -> None:
        (repo / ".gitmodules").write_text(GITMODULES, encoding="utf-8")
        assert job.main(["run"], FakeRunner()) == 1

    def test_the_framework_is_checked_from_its_own_scripts(
        self, repo: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("SOURCE_REPOSITORY", job.FRAMEWORK_REPOSITORY)
        (repo / "scripts").mkdir()
        (repo / "scripts" / "check-reviews.sh").write_text("", encoding="utf-8")
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        assert runner.commands("bash") == [["bash", "scripts/check-reviews.sh", "."]]

    def test_another_archive_is_not_unpacked(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with_framework(repo)
        runner = FakeRunner(archive=b"something else")
        assert job.main(["run"], runner) == 1
        assert not runner.commands("tar")
        assert not runner.commands("bash")
        assert "SHA-256" in capsys.readouterr().out


def test_an_unknown_command_is_refused(capsys: pytest.CaptureFixture[str]) -> None:
    assert job.main(["nonsense"], FakeRunner()) == 1
    assert "usage" in capsys.readouterr().out


def test_the_ci_job_gives_the_token_to_the_fetch_step_only() -> None:
    ci = load_workflow(CI_WORKFLOW)["jobs"]["framework-checks"]
    assert ci["permissions"] == {"contents": "read"}
    assert ci["if"] == "${{ gitea.event_name == 'pull_request' }}"
    assert ci["steps"][0]["with"] == {"persist-credentials": False}
    with_secret = [step for step in ci["steps"] if "secrets." in str(step)]
    assert [step["run"].split()[-1] for step in with_secret] == ["fetch"]
    assert ci["steps"][-1]["run"].endswith("framework_checks_job.py run")

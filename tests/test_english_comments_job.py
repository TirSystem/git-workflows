"""Offline tests for tools/english_comments_job.py (MIL-026, ADR-0019).

Every subprocess is a fake that records its command, so no virtual environment is made, no
package is installed and no host is contacted.
"""

import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml
from workflow_source import (
    CI_WORKFLOW,
    REPO_ROOT,
    job_of,
    load_script,
    load_workflow,
    step_of,
)

job = load_script(REPO_ROOT / "tools" / "english_comments_job.py", "english_comments_job")
ec = load_script(REPO_ROOT / "tools" / "english_comments.py", "english_comments")
WORKFLOW = REPO_ROOT / ".gitea" / "workflows" / "english-comments.yml"
REQUIREMENTS = REPO_ROOT / "tests" / "requirements.txt"
TOKEN = "sentinel-token-" + "s" * 30
CHECK_SCRIPT = "english_comments.py"
REPORT_SCRIPT = "english_comments_report.py"
VALIDATE_WORKFLOWS = REPO_ROOT / ".gitea" / "workflows" / "validate-workflows.yml"
# The variables english_comments_report.py refuses to run without; the job script sets FINDINGS_FILE.
REPORT_ENVIRONMENT = ("GITEA_API_URL", "SOURCE_REPOSITORY", "PR_NUMBER", "PR_AUTHOR", "REPORT_TOKEN")
INSTALL_STEP = "Install the language detector"
RUN_STEP = "Check the comments the pull request adds and tell the author"
JOB_ENVIRONMENT = (
    "ENGLISH_COMMENTS_MODE", "ENGLISH_COMMENTS_VENV", "BASE_REF", "FINDINGS_FILE",
    "PR_NUMBER", "GITHUB_STEP_SUMMARY", "REPORT_TOKEN",
)


class FakeSubprocess:
    """Stands in for the subprocess module of the job and records every command."""

    CalledProcessError = subprocess.CalledProcessError
    TimeoutExpired = subprocess.TimeoutExpired

    def __init__(self, check_code: int = 0, report_code: int = 0, install_error: Exception | None = None) -> None:
        self.check_code = check_code
        self.report_code = report_code
        self.install_error = install_error
        self.calls: list[tuple[list[str], dict[str, str] | None]] = []

    def run(self, command: list[str], check: bool = False, timeout: float | None = None,
            env: dict[str, str] | None = None) -> subprocess.CompletedProcess[bytes]:
        self.calls.append((list(command), env))
        if len(command) > 1 and command[1].endswith(CHECK_SCRIPT):
            return subprocess.CompletedProcess(command, self.check_code)
        if len(command) > 1 and command[1].endswith(REPORT_SCRIPT):
            return subprocess.CompletedProcess(command, self.report_code)
        if self.install_error is not None:
            raise self.install_error
        return subprocess.CompletedProcess(command, 0)

    def commands_of(self, script: str) -> list[list[str]]:
        return [command for command, _ in self.calls if len(command) > 1 and command[1].endswith(script)]


@pytest.fixture
def repository(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A checked-out repository as the working directory, with an installed detector."""
    for name in JOB_ENVIRONMENT:
        monkeypatch.delenv(name, raising=False)
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    venv = tmp_path / "venv"
    python = job.venv_python(venv)
    python.parent.mkdir(parents=True)
    python.write_text("", encoding="utf-8")
    monkeypatch.setenv("ENGLISH_COMMENTS_VENV", str(venv))
    monkeypatch.setenv("BASE_REF", "main")
    monkeypatch.setenv("FINDINGS_FILE", str(tmp_path / "findings.json"))
    monkeypatch.setenv("REPORT_TOKEN", TOKEN)
    monkeypatch.chdir(checkout)
    return checkout


@pytest.fixture
def fake_subprocess(monkeypatch: pytest.MonkeyPatch) -> Callable[..., FakeSubprocess]:
    def install(**codes: int | Exception | None) -> FakeSubprocess:
        fake = FakeSubprocess(**codes)  # type: ignore[arg-type]  # keyword names are those of FakeSubprocess
        monkeypatch.setattr(job, "subprocess", SimpleNamespace(
            run=fake.run, CalledProcessError=fake.CalledProcessError, TimeoutExpired=fake.TimeoutExpired,
        ))
        return fake
    return install


class TestOptOut:
    @pytest.mark.parametrize("command", ["install", "run"])
    def test_opt_out_skips_every_subprocess_and_names_the_reason(
        self, repository: Path, fake_subprocess: Callable[..., FakeSubprocess],
        capsys: pytest.CaptureFixture[str], command: str,
    ) -> None:
        (repository / job.OPT_OUT_FILE).write_text("# why\n\nArchived repository  # since 2026\n", encoding="utf-8")
        fake = fake_subprocess()
        assert job.main([command]) == 0
        out = capsys.readouterr().out
        assert "::notice::" in out and "not checked" in out and "'Archived repository'" in out
        assert fake.calls == []

    @pytest.mark.parametrize("content", ["", "# only a comment\n\n"])
    def test_opt_out_without_a_reason_says_so(
        self, repository: Path, fake_subprocess: Callable[..., FakeSubprocess],
        capsys: pytest.CaptureFixture[str], content: str,
    ) -> None:
        (repository / job.OPT_OUT_FILE).write_text(content, encoding="utf-8")
        fake = fake_subprocess()
        assert job.main(["run"]) == 0
        assert "no reason given" in capsys.readouterr().out
        assert fake.calls == []

    def test_no_opt_out_file_means_the_repository_is_checked(self, tmp_path: Path) -> None:
        assert job.opt_out_reason(tmp_path) is None


class TestSettingFiles:
    def test_the_fetched_scripts_are_always_excluded(self, tmp_path: Path) -> None:
        assert job.exclude_patterns(tmp_path) == ["shared-scripts/**"]

    def test_exclude_lines_follow_without_comments_and_blank_lines(self, tmp_path: Path) -> None:
        (tmp_path / job.EXCLUDE_FILE).write_text(
            "# generated code\nvendor/**\n\n  docs/*.py  # old examples\n", encoding="utf-8"
        )
        assert job.exclude_patterns(tmp_path) == ["shared-scripts/**", "vendor/**", "docs/*.py"]

    def test_the_words_file_is_named_only_when_it_exists(self, tmp_path: Path) -> None:
        assert job.words_file(tmp_path) == ""
        (tmp_path / job.WORDS_FILE).write_text("Kubernetes\n", encoding="utf-8")
        assert job.words_file(tmp_path) == str(tmp_path / job.WORDS_FILE)

    def test_check_command_passes_the_settings_and_keeps_the_default_numbers(self, tmp_path: Path) -> None:
        (tmp_path / job.EXCLUDE_FILE).write_text("vendor/**\nbuild/**\n", encoding="utf-8")
        (tmp_path / job.WORDS_FILE).write_text("Kubernetes\n", encoding="utf-8")
        command = job.check_command(Path("/v/bin/python"), tmp_path, "develop", "/tmp/f.json", "warning")

        def value_of(option: str) -> str:
            return str(command[command.index(option) + 1])

        assert command[1].endswith(CHECK_SCRIPT) and command[2] == "check"
        assert value_of("--directory") == str(tmp_path)
        assert value_of("--scope") == "changed"
        assert value_of("--base") == "origin/develop"
        assert value_of("--exclude") == "shared-scripts/**,vendor/**,build/**"
        assert value_of("--allowed-words") == str(tmp_path / job.WORDS_FILE)
        assert value_of("--output") == "/tmp/f.json"
        assert value_of("--annotation") == "warning"
        assert "--threshold" not in command and "--min-words" not in command

    def test_check_command_runs_the_check_next_to_the_job(self, tmp_path: Path) -> None:
        command = job.check_command(Path("/v/bin/python"), tmp_path, "main", "/tmp/f.json", "error")
        assert command[1] == str(REPO_ROOT / "tools" / CHECK_SCRIPT)


def problem_cases() -> list[tuple[str, dict[str, object]]]:
    """The cases that are a warning in report mode and an error in block mode."""
    return [
        ("finding", {"check_code": job.CHECK_FOUND}),
        ("setting error", {"check_code": job.CHECK_SETTING_ERROR}),
        ("unexpected exit code", {"check_code": 3}),
        ("missing venv python", {}),
        ("empty base ref", {}),
    ]


def prepare(case: str, repository: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    if case == "missing venv python":
        monkeypatch.setenv("ENGLISH_COMMENTS_VENV", str(repository / "absent-venv"))
    if case == "empty base ref":
        monkeypatch.setenv("BASE_REF", "  ")


class TestMode:
    @pytest.mark.parametrize("mode", [None, "report", " Report "])
    @pytest.mark.parametrize(("case", "codes"), problem_cases(), ids=[c for c, _ in problem_cases()])
    def test_report_mode_warns_and_ends_green(
        self, repository: Path, fake_subprocess: Callable[..., FakeSubprocess], monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], mode: str | None, case: str, codes: dict[str, int],
    ) -> None:
        if mode is not None:
            monkeypatch.setenv("ENGLISH_COMMENTS_MODE", mode)
        prepare(case, repository, monkeypatch)
        fake_subprocess(**codes)
        assert job.main(["run"]) == 0
        out = capsys.readouterr().out
        assert "::warning::[english-comments]" in out and "::error::" not in out

    @pytest.mark.parametrize(("case", "codes"), problem_cases(), ids=[c for c, _ in problem_cases()])
    def test_block_mode_fails_with_an_error(
        self, repository: Path, fake_subprocess: Callable[..., FakeSubprocess], monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], case: str, codes: dict[str, int],
    ) -> None:
        monkeypatch.setenv("ENGLISH_COMMENTS_MODE", "block")
        prepare(case, repository, monkeypatch)
        fake_subprocess(**codes)
        assert job.main(["run"]) == 1
        out = capsys.readouterr().out
        assert "::error::[english-comments]" in out and "::warning::" not in out

    @pytest.mark.parametrize("mode", ["report", "block"])
    def test_a_clean_check_ends_green_in_both_modes(
        self, repository: Path, fake_subprocess: Callable[..., FakeSubprocess], monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], mode: str,
    ) -> None:
        monkeypatch.setenv("ENGLISH_COMMENTS_MODE", mode)
        fake_subprocess(check_code=job.CHECK_PASSED)
        assert job.main(["run"]) == 0
        out = capsys.readouterr().out
        assert "::warning::" not in out and "::error::" not in out

    @pytest.mark.parametrize(("mode", "annotation"), [("report", "warning"), ("block", "error")])
    def test_the_annotation_follows_the_mode(
        self, repository: Path, fake_subprocess: Callable[..., FakeSubprocess], monkeypatch: pytest.MonkeyPatch,
        mode: str, annotation: str,
    ) -> None:
        monkeypatch.setenv("ENGLISH_COMMENTS_MODE", mode)
        fake = fake_subprocess(check_code=job.CHECK_FOUND)
        job.main(["run"])
        [command] = fake.commands_of(CHECK_SCRIPT)
        assert command[command.index("--annotation") + 1] == annotation
        assert command[0] == str(job.venv_python(job.venv_dir()))

    @pytest.mark.parametrize("command", ["install", "run"])
    def test_an_invalid_mode_is_a_configuration_error(
        self, repository: Path, fake_subprocess: Callable[..., FakeSubprocess], monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], command: str,
    ) -> None:
        monkeypatch.setenv("ENGLISH_COMMENTS_MODE", "strict")
        fake = fake_subprocess()
        assert job.main([command]) == 1
        assert "::error::[english-comments] [configuration]" in capsys.readouterr().out
        assert fake.calls == []


class TestInstall:
    def test_install_makes_a_venv_and_installs_the_pins(
        self, repository: Path, fake_subprocess: Callable[..., FakeSubprocess],
    ) -> None:
        fake = fake_subprocess()
        assert job.main(["install"]) == 0
        [(venv_command, _), (build_command, _), (pip_command, _)] = fake.calls
        assert "--require-hashes" in build_command and build_command[-1].endswith("build.txt")
        assert venv_command[1:5] == ["-I", "-m", "venv", "--clear"]
        assert pip_command[0] == str(job.venv_python(job.venv_dir()))
        assert "--require-hashes" in pip_command and "--no-build-isolation" in pip_command
        assert Path(pip_command[-1]) == job.LOCKS / "english-comments.txt"

    @pytest.mark.parametrize("error", [
        subprocess.CalledProcessError(1, ["pip"]),
        subprocess.TimeoutExpired(["pip"], 600),
        OSError("no python"),
    ], ids=["failed", "timeout", "os-error"])
    @pytest.mark.parametrize(("mode", "code", "annotation"), [
        (None, 0, "::warning::"), ("report", 0, "::warning::"), ("block", 1, "::error::"),
    ])
    def test_a_failed_install_follows_the_mode(
        self, repository: Path, fake_subprocess: Callable[..., FakeSubprocess], monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], error: Exception, mode: str | None, code: int, annotation: str,
    ) -> None:
        if mode is not None:
            monkeypatch.setenv("ENGLISH_COMMENTS_MODE", mode)
        fake_subprocess(install_error=error)
        assert job.main(["install"]) == code
        out = capsys.readouterr().out
        assert f"{annotation}[english-comments] The language detector could not be installed" in out


class TestTellTheAuthor:
    def test_without_a_pull_request_nobody_is_told(
        self, repository: Path, fake_subprocess: Callable[..., FakeSubprocess],
    ) -> None:
        fake = fake_subprocess(check_code=job.CHECK_FOUND)
        job.main(["run"])
        assert fake.commands_of(REPORT_SCRIPT) == []

    @pytest.mark.parametrize("check_code", [0, 1])
    def test_the_report_runs_with_the_findings_file(
        self, repository: Path, fake_subprocess: Callable[..., FakeSubprocess], monkeypatch: pytest.MonkeyPatch,
        check_code: int,
    ) -> None:
        monkeypatch.setenv("PR_NUMBER", "7")
        monkeypatch.delenv("FINDINGS_FILE")
        fake = fake_subprocess(check_code=check_code)
        job.main(["run"])
        [environment] = [env for command, env in fake.calls if command[1].endswith(REPORT_SCRIPT)]
        assert environment is not None
        assert environment["FINDINGS_FILE"] == job.DEFAULT_FINDINGS_FILE
        [check] = fake.commands_of(CHECK_SCRIPT)
        assert check[check.index("--output") + 1] == job.DEFAULT_FINDINGS_FILE

    @pytest.mark.parametrize(("mode", "check_code", "result"), [
        ("report", 0, 0), ("report", 1, 0), ("block", 0, 0), ("block", 1, 1),
    ])
    def test_a_failed_report_warns_and_does_not_change_the_result(
        self, repository: Path, fake_subprocess: Callable[..., FakeSubprocess], monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], mode: str, check_code: int, result: int,
    ) -> None:
        monkeypatch.setenv("ENGLISH_COMMENTS_MODE", mode)
        monkeypatch.setenv("PR_NUMBER", "7")
        fake_subprocess(check_code=check_code, report_code=1)
        assert job.main(["run"]) == result
        assert "::warning::[english-comments] the comment on the pull request could not be written" in (
            capsys.readouterr().out
        )

    def test_the_report_does_not_run_after_a_setting_error(
        self, repository: Path, fake_subprocess: Callable[..., FakeSubprocess], monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setenv("PR_NUMBER", "7")
        fake = fake_subprocess(check_code=job.CHECK_SETTING_ERROR)
        job.main(["run"])
        assert fake.commands_of(REPORT_SCRIPT) == []


class TestStepSummary:
    @pytest.mark.parametrize("check_code", [0, 1])
    def test_the_summary_gets_a_section(
        self, repository: Path, fake_subprocess: Callable[..., FakeSubprocess], monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path, check_code: int,
    ) -> None:
        summary = tmp_path / "summary.md"
        summary.write_text("earlier\n", encoding="utf-8")
        monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
        fake_subprocess(check_code=check_code)
        job.main(["run"])
        text = summary.read_text(encoding="utf-8")
        assert text.startswith("earlier\n") and "### English comments" in text

    def test_no_summary_file_is_written_without_the_setting(
        self, repository: Path, fake_subprocess: Callable[..., FakeSubprocess],
    ) -> None:
        fake_subprocess()
        job.main(["run"])
        assert list(repository.iterdir()) == []


class TestNumpyRequirement:
    @pytest.mark.parametrize(("version", "pin"), [
        ((3, 10), "below"), ((3, 11), "from"), ((3, 12), "from"),
    ])
    def test_the_pin_follows_the_python_version(self, version: tuple[int, int], pin: str) -> None:
        expected = job.NUMPY_BELOW_SPLIT if pin == "below" else job.NUMPY_FROM_SPLIT
        assert job.numpy_requirement(version) == expected


@pytest.fixture(scope="module")
def workflow() -> dict[object, object]:
    document = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    assert isinstance(document, dict)
    return document


class TestOneSetOfDefaults:
    """Criterion 6 of MIL-026: the job, the check and the reusable workflow share their defaults."""

    def inputs(self, workflow: dict[object, object]) -> dict[str, dict[str, str]]:
        inputs: dict[str, dict[str, str]] = workflow[True]["workflow_call"]["inputs"]  # type: ignore[index]  # PyYAML reads `on` as True
        return inputs

    def test_threshold_and_min_words_equal_the_check(self, workflow: dict[object, object]) -> None:
        inputs = self.inputs(workflow)
        assert float(inputs["threshold"]["default"]) == ec.DEFAULT_THRESHOLD
        assert int(inputs["min-words"]["default"]) == ec.DEFAULT_MIN_WORDS

    def test_the_langid_version_equals_the_job(self, workflow: dict[object, object]) -> None:
        name, version = job.LANGID_REQUIREMENT.split("==")
        assert name == "langid"
        assert self.inputs(workflow)["langid-version"]["default"] == version

    @pytest.mark.parametrize("pin", ["NUMPY_BELOW_SPLIT", "NUMPY_FROM_SPLIT"])
    def test_the_numpy_pins_equal_the_workflow_and_the_requirements(
        self, workflow: dict[object, object], pin: str,
    ) -> None:
        requirement = job[pin]
        steps = workflow["jobs"]["english-comments"]["steps"]  # type: ignore[index]  # YAML has no fixed shape
        install = next(step for step in steps if step.get("name") == "Install the language detector")
        assert f"'{requirement};" in install["run"]
        lines = REQUIREMENTS.read_text(encoding="utf-8").splitlines()
        assert any(line.split(";")[0].strip() == requirement for line in lines)

    def test_the_python_split_equals_the_requirements(self) -> None:
        split = ".".join(str(part) for part in job.NUMPY_SPLIT_VERSION)
        text = REQUIREMENTS.read_text(encoding="utf-8")
        assert f'{job.NUMPY_BELOW_SPLIT}; python_version < "{split}"' in text
        assert f'{job.NUMPY_FROM_SPLIT}; python_version >= "{split}"' in text


class TestMain:
    @pytest.mark.parametrize("argv", [[], ["check"], ["run", "install"]])
    def test_a_missing_or_unknown_command_is_a_usage_error(
        self, argv: list[str], capsys: pytest.CaptureFixture[str],
    ) -> None:
        assert job.main(argv) == 2
        assert "usage:" in capsys.readouterr().err


class TestCheckAnnotation:
    """The option the job uses: english_comments.py --annotation error|warning."""

    @pytest.fixture
    def one_finding(self, monkeypatch: pytest.MonkeyPatch) -> None:
        finding = ec.Finding("src/a.py", 4, 4, "da", 0.93, "Denne funktion beregner totalen")
        monkeypatch.setattr(ec, "check_repository", lambda *args: ([finding], 1))

    @pytest.mark.parametrize(("flags", "annotation"), [([], "error"), (["--annotation", "warning"], "warning"),
                                                        (["--annotation", "error"], "error")])
    def test_a_finding_is_annotated_as_asked(
        self, one_finding: None, tmp_path: Path, capsys: pytest.CaptureFixture[str],
        flags: list[str], annotation: str,
    ) -> None:
        assert ec.main(["check", "--directory", str(tmp_path), "--base", "main", *flags]) == 1
        out = capsys.readouterr().out
        assert f"::{annotation} file=src/a.py,line=4::[english-comments] looks Danish" in out

    def test_an_unknown_annotation_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SystemExit) as raised:
            ec.main(["check", "--directory", str(tmp_path), "--annotation", "notice"])
        assert raised.value.code == 2


class TestNoTokenIsPrinted:
    @pytest.mark.parametrize(("mode", "check_code", "report_code"), [
        ("report", 1, 1), ("block", 1, 1), ("report", 2, 0), ("block", 0, 1),
    ])
    def test_the_token_never_appears_in_the_output(
        self, repository: Path, fake_subprocess: Callable[..., FakeSubprocess], monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], mode: str, check_code: int, report_code: int,
    ) -> None:
        monkeypatch.setenv("ENGLISH_COMMENTS_MODE", mode)
        monkeypatch.setenv("PR_NUMBER", "7")
        fake_subprocess(check_code=check_code, report_code=report_code)
        job.main(["install"])
        job.main(["run"])
        captured = capsys.readouterr()
        assert TOKEN not in captured.out and TOKEN not in captured.err


# The english-comments job of the scoped workflow ci.yml (MIL-026 task 5, ADR-0019).


@pytest.fixture(scope="module")
def ci_job() -> dict[str, object]:
    return job_of(CI_WORKFLOW, "english-comments")


def ci_step(ci_job: dict[str, object], name: str) -> dict[str, object]:
    return step_of(ci_job, name)  # type: ignore[arg-type]  # YAML has no fixed shape


class TestCiJob:
    def test_the_job_needs_the_secret_scan(self, ci_job: dict[str, object]) -> None:
        assert ci_job["needs"] == "secret-scan"

    def test_the_job_runs_on_pull_requests_only(self, ci_job: dict[str, object]) -> None:
        assert ci_job["if"] == "${{ gitea.event_name == 'pull_request' }}"

    def test_the_permissions_equal_the_reusable_workflow(
        self, ci_job: dict[str, object], workflow: dict[object, object],
    ) -> None:
        expected = {"contents": "read", "issues": "write", "pull-requests": "write"}
        assert ci_job["permissions"] == expected
        assert workflow["jobs"]["english-comments"]["permissions"] == expected  # type: ignore[index]  # YAML has no fixed shape

    def test_the_job_has_a_timeout_and_a_runner(self, ci_job: dict[str, object]) -> None:
        assert isinstance(ci_job.get("timeout-minutes"), int)
        assert ci_job.get("runs-on")

    def test_the_checkout_has_the_whole_history(self, ci_job: dict[str, object]) -> None:
        checkout = ci_step(ci_job, "Check out the repository with its history")
        assert checkout["with"] == {"persist-credentials": False, "fetch-depth": 0}

    def test_the_scripts_are_fetched_at_the_major_tag(self, ci_job: dict[str, object]) -> None:
        fetch = ci_step(ci_job, "Fetch the shared script")
        assert fetch["with"] == {
            "persist-credentials": False,
            "repository": "TirSystem/git-workflows",
            "ref": "v4",
            "path": "shared-scripts",
        }

    @pytest.mark.parametrize(("step", "command"), [(INSTALL_STEP, "install"), (RUN_STEP, "run")])
    def test_the_steps_run_the_job_script(self, ci_job: dict[str, object], step: str, command: str) -> None:
        assert ci_step(ci_job, step)["run"] == f"python3 shared-scripts/tools/english_comments_job.py {command}"

    def test_the_mode_is_report_and_known_to_the_script(self, ci_job: dict[str, object]) -> None:
        mode = ci_job["env"]["ENGLISH_COMMENTS_MODE"]  # type: ignore[index]  # YAML has no fixed shape
        assert mode == "report"
        assert mode in job.MODES

    def test_the_base_ref_is_the_base_of_the_pull_request(self, ci_job: dict[str, object]) -> None:
        assert ci_job["env"]["BASE_REF"] == "${{ gitea.base_ref }}"  # type: ignore[index]  # YAML has no fixed shape

    def test_the_run_step_sets_every_variable_the_report_needs(self, ci_job: dict[str, object]) -> None:
        environment = ci_step(ci_job, RUN_STEP)["env"]
        assert isinstance(environment, dict)
        assert set(REPORT_ENVIRONMENT) <= set(environment)
        assert "FINDINGS_FILE" not in environment

    def test_the_report_token_is_the_token_of_the_run(self, ci_job: dict[str, object]) -> None:
        assert ci_step(ci_job, RUN_STEP)["env"]["REPORT_TOKEN"] == "${{ gitea.token }}"  # type: ignore[index]  # YAML has no fixed shape
        assert "secrets." not in str(ci_job)

    def test_validate_workflows_no_longer_runs_the_check(self) -> None:
        document = load_workflow(VALIDATE_WORKFLOWS)
        assert "english-comments" not in document["jobs"]
        assert "english-comments.yml" not in str(document)

    def test_the_fixtures_are_excluded_by_the_root_file(self) -> None:
        assert (REPO_ROOT / job.EXCLUDE_FILE).is_file()
        assert "tests/fixtures/**" in job.exclude_patterns(REPO_ROOT)

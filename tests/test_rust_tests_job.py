"""Offline tests for tools/rust_tests_job.py (MIL-032 task 3, ADR-0026).

The detect and publish steps run against real git repositories in tmp_path, with a bare
repository on disk as `origin`. The format and run steps get a fake runner that answers for curl,
rustup-init, rustup and cargo, so nothing is downloaded or installed and no host is contacted.
"""

import hashlib
import shutil
import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path

import pytest
from workflow_source import REPO_ROOT, load_script

job = load_script(REPO_ROOT / "tools" / "rust_tests_job.py", "rust_tests_job")
GIT = shutil.which("git")
JOB_ENVIRONMENT = (
    "GITHUB_OUTPUT",
    "RUNNER_TEMP",
    "RUST_COVERAGE_DIR",
    "COVERAGE_BRANCH",
)

pytestmark = pytest.mark.skipif(
    GIT is None, reason="git is needed for the detect and publish steps"
)

RUSTUP_BYTES = b"the rustup-init binary"
RUSTUP_SHA256 = hashlib.sha256(RUSTUP_BYTES).hexdigest()
CARGO_TOML = '[package]\nname = "calc"\nversion = "0.1.0"\nedition = "2021"\n'
# cargo-llvm-cov's layout, with {source} for the absolute path it writes
REPORT = (
    '<?xml version="1.0" ?>\n'
    '<coverage branch-rate="0" branches-covered="0" branches-valid="0" complexity="0" '
    'line-rate="0.5" lines-covered="1" lines-valid="2" timestamp="1796613804" version="2.0.3">'
    "<sources><source>{source}</source></sources><packages>"
    '<package line-rate="0.5" branch-rate="0" name="src" complexity="0"><classes>'
    '<class branch-rate="0" complexity="0" filename="src/lib.rs" line-rate="0.5" name="src.lib.rs">'
    '<methods/><lines><line hits="1" number="1" branch="false"/>'
    '<line hits="0" number="5" branch="false"/></lines></class></classes></package>'
    "</packages></coverage>\n"
)


def git(*args: str, cwd: Path) -> str:
    result = subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=cwd, text=True, capture_output=True, check=True,
    )  # fmt: skip
    return result.stdout.strip()


def write(root: Path, name: str, text: str) -> Path:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in JOB_ENVIRONMENT:
        monkeypatch.delenv(name, raising=False)


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    """An empty git repository with one commit on main."""
    root = tmp_path / "repo"
    root.mkdir()
    git("init", "-q", "-b", "main", cwd=root)
    write(root, "README.md", "readme\n")
    git("add", "-A", cwd=root)
    git("commit", "-q", "-m", "init", cwd=root)
    return root


def track(root: Path, files: Mapping[str, str]) -> None:
    for name, text in files.items():
        write(root, name, text)
    git("add", "-A", cwd=root)


def detect_in(
    root: Path, capsys: pytest.CaptureFixture[str], command=job.detect
) -> tuple[int, str]:
    code = command(job.run_command, root)
    return code, capsys.readouterr().out


# --- detect ---------------------------------------------------------------------------------


class TestDetect:
    def test_detect_is_false_without_a_cargo_project(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code, out = detect_in(repo, capsys)
        assert (code, out.strip()) == (0, "rust=false")

    def test_detect_is_true_with_a_root_cargo_toml(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {"Cargo.toml": CARGO_TOML})
        code, out = detect_in(repo, capsys)
        assert (code, out.strip()) == (0, "rust=true")

    def test_a_cargo_toml_below_the_root_does_not_count(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {"crates/a/Cargo.toml": CARGO_TOML})
        _, out = detect_in(repo, capsys)
        assert out.strip() == "rust=false"

    def test_the_framework_and_the_fetched_scripts_are_ignored(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(
            repo,
            {
                "framework/Cargo.toml": CARGO_TOML,
                "shared-scripts/Cargo.toml": CARGO_TOML,
            },
        )
        _, out = detect_in(repo, capsys)
        assert out.strip() == "rust=false"

    def test_the_opt_out_file_gives_false_and_its_reason(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(
            repo, {"Cargo.toml": CARGO_TOML, ".rust-tests-off": "\nNeeds a display.\n"}
        )
        code, out = detect_in(repo, capsys)
        assert code == 0
        assert (
            "::notice::[rust-tests] not tested: .rust-tests-off says 'Needs a display.'."
            in out
        )
        assert out.strip().endswith("rust=false")

    def test_the_output_is_appended_to_the_github_output_file(
        self, repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        output = tmp_path / "github-output"
        monkeypatch.setenv("GITHUB_OUTPUT", str(output))
        track(repo, {"Cargo.toml": CARGO_TOML})
        assert job.detect(job.run_command, repo) == 0
        assert output.read_text(encoding="utf-8") == "rust=true\n"

    def test_an_unreadable_repository_warns_and_never_fails_the_scan(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code, out = detect_in(tmp_path / "missing", capsys)
        assert code == 0
        assert "::warning::[rust-tests] the repository could not be read" in out
        assert out.strip().endswith("rust=false")


class TestDetectFormat:
    def test_the_format_is_checked_where_the_tests_run(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {"Cargo.toml": CARGO_TOML})
        code, out = detect_in(repo, capsys, job.detect_format)
        assert (code, out.strip()) == (0, "rust_format=true")

    def test_it_is_false_in_a_repository_that_is_not_rust(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        _, out = detect_in(repo, capsys, job.detect_format)
        assert out.strip() == "rust_format=false"

    def test_the_format_off_file_turns_off_only_the_format_check(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(
            repo, {"Cargo.toml": CARGO_TOML, ".rust-format-off": "Not rustfmt style.\n"}
        )
        _, out = detect_in(repo, capsys, job.detect_format)
        assert (
            "::notice::[rust-tests] not format-checked: .rust-format-off says 'Not rustfmt style.'."
            in out
        )
        assert out.strip().endswith("rust_format=false")
        _, tests = detect_in(repo, capsys, job.detect)
        assert tests.strip() == "rust=true"

    def test_the_tests_off_file_turns_off_both(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {"Cargo.toml": CARGO_TOML, ".rust-tests-off": "No.\n"})
        _, out = detect_in(repo, capsys, job.detect_format)
        assert out.strip().endswith("rust_format=false")
        assert "not tested: .rust-tests-off says 'No.'" in out


# --- toolchain ------------------------------------------------------------------------------


class TestToolchain:
    def test_the_default_is_the_pinned_version(self, tmp_path: Path) -> None:
        assert job.toolchain_channel(tmp_path) == job.DEFAULT_TOOLCHAIN == "1.100.1"

    def test_a_toolchain_toml_gives_its_channel(self, tmp_path: Path) -> None:
        write(
            tmp_path,
            "rust-toolchain.toml",
            '[toolchain]\nchannel = "1.95.0"\ncomponents = ["clippy"]\n',
        )
        assert job.toolchain_channel(tmp_path) == "1.95.0"

    def test_a_plain_toolchain_file_gives_its_first_word(self, tmp_path: Path) -> None:
        write(tmp_path, "rust-toolchain", "nightly-2026-01-01\n")
        assert job.toolchain_channel(tmp_path) == "nightly-2026-01-01"

    def test_a_toolchain_file_without_a_channel_uses_the_default(
        self, tmp_path: Path
    ) -> None:
        write(tmp_path, "rust-toolchain.toml", '[toolchain]\npath = "/opt/rust"\n')
        assert job.toolchain_channel(tmp_path) == job.DEFAULT_TOOLCHAIN

    @pytest.mark.parametrize("name", ["--help", "a b;c", "../x"])
    def test_a_channel_that_is_not_a_toolchain_name_is_refused(
        self, tmp_path: Path, name: str
    ) -> None:
        write(tmp_path, "rust-toolchain.toml", f'[toolchain]\nchannel = "{name}"\n')
        with pytest.raises(job.JobError, match="not a toolchain name"):
            job.toolchain_channel(tmp_path)

    def test_a_broken_toolchain_toml_is_refused(self, tmp_path: Path) -> None:
        write(tmp_path, "rust-toolchain.toml", "[toolchain]\nchannel = = 1\n")
        with pytest.raises(job.JobError, match="not valid TOML"):
            job.toolchain_channel(tmp_path)


# --- format and run -------------------------------------------------------------------------

Call = tuple[list[str], Mapping[str, str] | None]


class FakeRunner:
    """Runs git for real and stands in for curl, rustup-init, rustup and cargo."""

    def __init__(
        self,
        failing: str = "",
        report: str | None = REPORT,
        checksum: str = RUSTUP_SHA256,
        timestamp: str = "1796613804",
    ) -> None:
        self.failing = failing
        self.report = report
        self.checksum = checksum
        self.timestamp = timestamp
        self.calls: list[Call] = []

    def __call__(
        self,
        command: Sequence[str],
        *,
        cwd: Path | None = None,
        env: Mapping[str, str] | None = None,
        capture: bool = False,
    ) -> object:
        if command[0] == "git":
            return job.run_command(command, cwd=cwd, env=env, capture=capture)
        self.calls.append((list(command), env))
        step = self.step(command)
        if step == "download":
            return self.download(command)
        if step == self.failing:
            return job.CommandResult(1)
        if step == "coverage" and self.report is not None:
            assert cwd is not None
            text = self.report.format(source=cwd).replace("1796613804", self.timestamp)
            Path(command[command.index("--output-path") + 1]).write_text(
                text, encoding="utf-8", newline="\n"
            )
        return job.CommandResult(0)

    @staticmethod
    def step(command: Sequence[str]) -> str:
        program = Path(command[0]).name
        if program == "curl":
            return "download"
        if program == "rustup-init":
            return "rustup"
        if program == "rustup":
            return "toolchain"
        if program == "cargo":
            return {"fmt": "format", "install": "install", "llvm-cov": "coverage"}[
                command[1]
            ]
        return program

    def download(self, command: Sequence[str]) -> object:
        target = Path(command[command.index("-o") + 1])
        if target.name.endswith(".sha256"):
            target.write_text(f"{self.checksum} *./rustup-init\n", encoding="utf-8")
        else:
            target.write_bytes(RUSTUP_BYTES)
        return job.CommandResult(0)

    def steps(self) -> list[str]:
        return [self.step(command) for command, _ in self.calls]

    def call(self, step: str) -> Call:
        return next(call for call in self.calls if self.step(call[0]) == step)


@pytest.fixture()
def rust_repo(repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A Cargo repository as the working directory, with the runner's folders in tmp_path."""
    track(
        repo,
        {
            "Cargo.toml": CARGO_TOML,
            "src/lib.rs": "pub fn add(a: i32, b: i32) -> i32 {\n    a + b\n}\n",
        },
    )
    monkeypatch.setenv("RUNNER_TEMP", str(tmp_path / "runner-temp"))
    monkeypatch.chdir(repo)
    return repo


class TestFormat:
    def test_the_toolchain_is_installed_and_the_format_is_checked(
        self, rust_repo: Path
    ) -> None:
        runner = FakeRunner()
        assert job.main(["format"], runner) == 0
        assert runner.steps() == [
            "download",
            "download",
            "rustup",
            "toolchain",
            "format",
        ]
        command, _ = runner.call("format")
        assert command[1:] == ["fmt", "--all", "--check"]
        assert "install" not in runner.steps()

    def test_a_red_format_check_names_the_opt_out_file(
        self, rust_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(["format"], FakeRunner(failing="format")) == 1
        out = capsys.readouterr().out
        assert "::error::[rust-tests] cargo fmt --check is red (exit code 1)" in out
        assert ".rust-format-off" in out


class TestRun:
    def test_the_steps_run_in_order_and_the_job_is_green(
        self, rust_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        assert runner.steps() == [
            "download", "download", "rustup", "toolchain", "install", "coverage",
        ]  # fmt: skip
        assert (
            "::notice::[rust-tests] line coverage: 1 of 2 lines (50%); there is no minimum."
            in capsys.readouterr().out
        )

    def test_rustup_is_checked_against_its_published_checksum(
        self, rust_repo: Path
    ) -> None:
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        urls = [command[2] for command, _ in runner.calls if command[0] == "curl"]
        assert urls == [job.RUSTUP_URL, f"{job.RUSTUP_URL}.sha256"]
        assert job.RUSTUP_URL.endswith(
            "/rustup/archive/1.29.3/x86_64-unknown-linux-gnu/rustup-init"
        )

    def test_a_wrong_checksum_runs_nothing(
        self, rust_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        runner = FakeRunner(checksum="0" * 64)
        assert job.main(["run"], runner) == 1
        assert (
            "does not match its release 1.29.3; nothing is run"
            in capsys.readouterr().out
        )
        assert "rustup" not in runner.steps()

    def test_a_checksum_file_without_a_digest_is_red(
        self, rust_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(["run"], FakeRunner(checksum="not-a-digest")) == 1
        assert (
            "the checksum file of rustup 1.29.3 holds no SHA-256"
            in capsys.readouterr().out
        )

    def test_the_toolchain_and_the_tools_are_pinned_and_kept_in_the_work_folder(
        self, rust_repo: Path, tmp_path: Path
    ) -> None:
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        work = tmp_path / "runner-temp" / "rust-tests"
        command, env = runner.call("toolchain")
        assert command[1:4] == ["toolchain", "install", "1.100.1"]
        assert command[command.index("--component") + 1] == "llvm-tools"
        assert "rustfmt" in command and "--no-self-update" in command
        assert env is not None
        assert env["RUSTUP_HOME"] == str(work / "rustup")
        assert env["CARGO_HOME"] == str(work / "cargo")
        assert env["RUSTUP_TOOLCHAIN"] == "1.100.1"
        assert env["PATH"].startswith(str(work / "cargo" / "bin"))
        install, _ = runner.call("install")
        assert install[1:] == [
            "install",
            "cargo-llvm-cov",
            "--locked",
            "--version",
            "0.9.4",
        ]

    def test_the_toolchain_file_of_the_repository_decides_the_channel(
        self, rust_repo: Path
    ) -> None:
        track(rust_repo, {"rust-toolchain.toml": '[toolchain]\nchannel = "1.95.0"\n'})
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        command, env = runner.call("toolchain")
        assert command[3] == "1.95.0"
        assert env is not None and env["RUSTUP_TOOLCHAIN"] == "1.95.0"

    def test_the_coverage_is_locked_only_with_a_tracked_cargo_lock(
        self, rust_repo: Path
    ) -> None:
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        assert "--locked" not in runner.call("coverage")[0]
        track(rust_repo, {"Cargo.lock": "# lock\n"})
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        assert "--locked" in runner.call("coverage")[0]

    def test_the_report_is_cobertura_without_the_test_sources(
        self, rust_repo: Path
    ) -> None:
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        command, _ = runner.call("coverage")
        assert command[1:3] == ["llvm-cov", "--workspace"]
        assert "--cobertura" in command
        assert (
            command[command.index("--ignore-filename-regex") + 1] == job.IGNORED_SOURCES
        )

    @pytest.mark.parametrize(
        ("failing", "message"),
        [
            ("rustup", "the install of rustup 1.29.3 failed"),
            ("toolchain", "the install of the toolchain 1.100.1 failed"),
            ("install", "the install of cargo-llvm-cov 0.9.4 failed"),
        ],
    )  # fmt: skip
    def test_a_failed_install_is_red_and_names_the_step(
        self,
        rust_repo: Path,
        capsys: pytest.CaptureFixture[str],
        failing: str,
        message: str,
    ) -> None:
        assert job.main(["run"], FakeRunner(failing=failing)) == 1
        assert f"::error::[rust-tests] {message}" in capsys.readouterr().out

    def test_a_failed_build_or_test_is_red_and_the_coverage_is_not_written(
        self, rust_repo: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(["run"], FakeRunner(failing="coverage")) == 1
        out = capsys.readouterr().out
        assert "::error::[rust-tests] the build or a test failed (exit code 1)" in out
        assert "named in the summary of cargo test" in out
        assert not (tmp_path / "runner-temp" / "rust-coverage").exists()

    def test_a_report_that_was_not_written_is_red(
        self, rust_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(["run"], FakeRunner(report=None)) == 1
        assert "cargo llvm-cov wrote no report" in capsys.readouterr().out

    def test_the_three_files_have_a_relative_source_and_a_zero_timestamp(
        self, rust_repo: Path, tmp_path: Path
    ) -> None:
        assert job.main(["run"], FakeRunner()) == 0
        folder = tmp_path / "runner-temp" / "rust-coverage"
        assert sorted(path.name for path in folder.iterdir()) == [
            "coverage.md", "coverage.svg", "coverage.xml",
        ]  # fmt: skip
        report = (folder / "coverage.xml").read_text(encoding="utf-8")
        assert "<source>.</source>" in report
        assert 'timestamp="0"' in report
        assert str(rust_repo) not in report
        assert (
            (folder / "coverage.md")
            .read_text(encoding="utf-8")
            .startswith("# Rust coverage")
        )

    def test_the_same_coverage_gives_the_same_bytes(
        self, rust_repo: Path, tmp_path: Path
    ) -> None:
        assert job.main(["run"], FakeRunner(timestamp="1796613804")) == 0
        folder = tmp_path / "runner-temp" / "rust-coverage"
        first = (folder / "coverage.xml").read_bytes()
        assert job.main(["run"], FakeRunner(timestamp="1796999999")) == 0
        assert (folder / "coverage.xml").read_bytes() == first

    def test_the_coverage_folder_can_be_set_by_the_environment(
        self, rust_repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("RUST_COVERAGE_DIR", str(tmp_path / "elsewhere"))
        assert job.main(["run"], FakeRunner()) == 0
        assert (tmp_path / "elsewhere" / "coverage.xml").is_file()


# --- publish --------------------------------------------------------------------------------

CPP_FILES = {
    "cpp/coverage.xml": "<coverage/>\n",
    "cpp/coverage.md": "# C and C++ coverage\n",
    "cpp/coverage.svg": "<svg>cpp</svg>\n",
}
RUST_PATHS = ["rust/coverage.md", "rust/coverage.svg", "rust/coverage.xml"]


@pytest.fixture()
def remote(tmp_path: Path) -> Path:
    path = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", str(path)], check=True)
    return path


@pytest.fixture()
def checkout(
    repo: Path, remote: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Path:
    """The repository with origin, coverage files ready and as the working directory."""
    git("remote", "add", "origin", str(remote), cwd=repo)
    git("push", "-q", "origin", "main", cwd=repo)
    files = tmp_path / "coverage-files"
    write(files, "coverage.xml", REPORT.format(source="."))
    write(files, "coverage.md", "# Rust coverage\n")
    write(files, "coverage.svg", "<svg>rust</svg>\n")
    monkeypatch.setenv("RUST_COVERAGE_DIR", str(files))
    monkeypatch.chdir(repo)
    return repo


def remote_git(remote: Path, *args: str) -> str:
    return git("--git-dir", str(remote), *args, cwd=remote)


def remote_files(remote: Path, branch: str = "coverage") -> list[str]:
    return sorted(remote_git(remote, "ls-tree", "-r", "--name-only", branch).split())


def push_branch(tmp_path: Path, remote: Path, files: Mapping[str, str]) -> None:
    """Push a commit to the coverage branch from another clone, as another job would."""
    other = tmp_path / "other"
    git("clone", "-q", str(remote), str(other), cwd=tmp_path)
    git("checkout", "-q", "--orphan", "coverage", cwd=other)
    git("rm", "-rfq", "--ignore-unmatch", ".", cwd=other)
    track(other, files)
    git("commit", "-q", "-m", "other", cwd=other)
    git("push", "-q", "origin", "HEAD:refs/heads/coverage", cwd=other)


class TestPublish:
    def test_publish_creates_an_orphan_branch_with_the_rust_folder(
        self, checkout: Path, remote: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(["publish"]) == 0
        assert remote_files(remote) == RUST_PATHS
        assert remote_git(remote, "rev-list", "--count", "coverage") == "1"
        assert (
            remote_git(remote, "log", "-1", "--format=%an <%ae>|%s", "coverage")
            == "rust-coverage <rust-coverage@invalid>|Update the Rust coverage [skip ci]"
        )
        assert (
            "::notice::[rust-tests] published the coverage to the branch coverage"
            in capsys.readouterr().out
        )

    def test_publish_keeps_the_folders_of_the_other_languages(
        self, checkout: Path, remote: Path, tmp_path: Path
    ) -> None:
        push_branch(tmp_path, remote, CPP_FILES)
        assert job.main(["publish"]) == 0
        assert remote_files(remote) == sorted([*CPP_FILES, *RUST_PATHS])
        assert (
            remote_git(remote, "show", "coverage:cpp/coverage.svg") == "<svg>cpp</svg>"
        )

    def test_publish_with_the_same_files_commits_nothing(
        self, checkout: Path, remote: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(["publish"]) == 0
        head = remote_git(remote, "rev-parse", "coverage")
        capsys.readouterr()
        assert job.main(["publish"]) == 0
        assert remote_git(remote, "rev-parse", "coverage") == head
        assert "nothing to commit" in capsys.readouterr().out

    def test_publish_is_red_when_the_files_are_missing(
        self,
        checkout: Path,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        monkeypatch.setenv("RUST_COVERAGE_DIR", str(tmp_path / "none"))
        assert job.main(["publish"]) == 1
        assert "::error::[rust-tests]" in capsys.readouterr().out


# --- entry point ----------------------------------------------------------------------------


class TestMain:
    @pytest.mark.parametrize("argv", [[], ["unknown"], ["run", "extra"]])
    def test_a_wrong_command_prints_the_usage(
        self, argv: list[str], capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(argv) == 1
        assert (
            "usage: rust_tests_job.py detect|detect-format|format|run|publish"
            in capsys.readouterr().out
        )

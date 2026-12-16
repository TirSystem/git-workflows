"""Offline tests for tools/cpp_tests_job.py (MIL-031 task 3, ADR-0025; MIL-043, ADR-0029).

The detect and publish steps run against real git repositories in tmp_path, with a bare
repository on disk as `origin`. The run step gets a fake runner that answers for the virtual
environment, CMake, CTest, gcovr, apt-get and Valgrind, so nothing is installed or built and no host is contacted.
"""

import re
import shutil
import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path

import pytest
from workflow_source import REPO_ROOT, load_script

job = load_script(REPO_ROOT / "tools" / "cpp_tests_job.py", "cpp_tests_job")
GIT = shutil.which("git")
JOB_ENVIRONMENT = (
    "GITHUB_OUTPUT",
    "RUNNER_TEMP",
    "CPP_COVERAGE_DIR",
    "COVERAGE_BRANCH",
    "CFLAGS",
    "CXXFLAGS",
    "LDFLAGS",
)

pytestmark = pytest.mark.skipif(
    GIT is None, reason="git is needed for the detect and publish steps"
)

CMAKE_LISTS = (
    "cmake_minimum_required(VERSION 3.20)\n"
    "project(calc C)\n"
    "enable_testing()\n"
    "add_library(calc src/calc.c)\n"
    "add_executable(test_calc tests/test_calc.c)\n"
    "add_test(NAME calc COMMAND test_calc)\n"
)
# gcovr's layout, with {source} for the absolute path it writes
REPORT = (
    "<?xml version='1.0' encoding='utf-8'?>\n"
    '<coverage line-rate="0.5" branch-rate="1.0" lines-covered="1" lines-valid="2" '
    'branches-covered="0" branches-valid="0" complexity="0.0" timestamp="1796605590" '
    'version="gcovr 8.9"><sources><source>{source}</source></sources><packages>'
    '<package name="src" line-rate="0.5" branch-rate="1.0" complexity="0.0"><classes>'
    '<class name="calc_c" filename="src/calc.c" line-rate="0.5" branch-rate="1.0" '
    'complexity="0.0"><methods/><lines><line number="1" hits="1"/>'
    '<line number="2" hits="0"/></lines></class></classes></package>'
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


def detect_in(root: Path, capsys: pytest.CaptureFixture[str]) -> tuple[int, str]:
    code = job.detect(job.run_command, root)
    return code, capsys.readouterr().out


# --- detect ---------------------------------------------------------------------------------


class TestDetect:
    def test_detect_is_false_without_a_cmake_project(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code, out = detect_in(repo, capsys)
        assert (code, out.strip()) == (0, "cpp=false")

    @pytest.mark.parametrize(
        "setup",
        ["enable_testing()", "ENABLE_TESTING ()", "  enable_testing()", "include(CTest)", "Include( CTest )"],
    )  # fmt: skip
    def test_detect_is_true_when_the_root_enables_the_tests(
        self, repo: Path, capsys: pytest.CaptureFixture[str], setup: str
    ) -> None:
        track(repo, {"CMakeLists.txt": f"project(calc C)\n{setup}\n"})
        code, out = detect_in(repo, capsys)
        assert (code, out.strip()) == (0, "cpp=true")

    def test_detect_is_false_when_the_project_registers_no_tests(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {"CMakeLists.txt": "project(calc C)\nadd_library(calc calc.c)\n"})
        code, out = detect_in(repo, capsys)
        assert (code, out.strip()) == (0, "cpp=false")

    def test_a_commented_call_does_not_count(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {"CMakeLists.txt": "project(calc C)\n# enable_testing()\n"})
        _, out = detect_in(repo, capsys)
        assert out.strip() == "cpp=false"

    def test_a_cmake_file_below_the_root_does_not_count(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {"lib/CMakeLists.txt": CMAKE_LISTS})
        _, out = detect_in(repo, capsys)
        assert out.strip() == "cpp=false"

    def test_the_framework_and_the_fetched_scripts_are_ignored(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(
            repo,
            {
                "framework/CMakeLists.txt": CMAKE_LISTS,
                "shared-scripts/Makefile": "all:\n",
            },
        )
        _, out = detect_in(repo, capsys)
        assert out.strip() == "cpp=false"

    def test_the_opt_out_file_gives_false_and_its_reason(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(
            repo,
            {"CMakeLists.txt": CMAKE_LISTS, ".cpp-tests-off": "\nNeeds a display.\n"},
        )
        code, out = detect_in(repo, capsys)
        assert code == 0
        assert (
            "::notice::[cpp-tests] not tested: .cpp-tests-off says 'Needs a display.'."
            in out
        )
        assert out.strip().endswith("cpp=false")

    @pytest.mark.parametrize("build_file", ["Makefile", "meson.build"])
    def test_a_make_or_meson_project_is_left_out_with_a_notice(
        self, repo: Path, capsys: pytest.CaptureFixture[str], build_file: str
    ) -> None:
        track(repo, {build_file: "all:\n"})
        code, out = detect_in(repo, capsys)
        assert code == 0
        assert f"the build system of {build_file} is not supported" in out
        assert out.strip().endswith("cpp=false")

    def test_a_cmake_project_wins_over_a_makefile(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {"CMakeLists.txt": CMAKE_LISTS, "Makefile": "all:\n"})
        _, out = detect_in(repo, capsys)
        assert out.strip() == "cpp=true"

    def test_the_output_is_appended_to_the_github_output_file(
        self, repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        output = tmp_path / "github-output"
        monkeypatch.setenv("GITHUB_OUTPUT", str(output))
        track(repo, {"CMakeLists.txt": CMAKE_LISTS})
        assert job.detect(job.run_command, repo) == 0
        assert output.read_text(encoding="utf-8") == "cpp=true\n"

    def test_an_unreadable_repository_warns_and_never_fails_the_scan(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code, out = detect_in(tmp_path / "missing", capsys)
        assert code == 0
        assert "::warning::[cpp-tests] the repository could not be read" in out
        assert out.strip().endswith("cpp=false")


# --- run ------------------------------------------------------------------------------------

Call = tuple[list[str], Mapping[str, str] | None]


class FakeRunner:
    """Runs git for real and stands in for the virtual environment, CMake, CTest and gcovr."""

    def __init__(
        self,
        failing: str = "",
        tests: int = 1,
        report: str | None = REPORT,
        timestamp: str = "1796605590",
        errors: int = 0,
        logs: int = 1,
    ) -> None:
        self.errors = errors
        self.logs = logs
        self.failing = failing
        self.tests = tests
        self.report = report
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
        if step == self.failing:
            return job.CommandResult(1)
        if step == "cmake-dir":
            return job.CommandResult(0, "/opt/cmake/bin\n")
        if step == "memcheck":
            option = next(a for a in command if a.startswith("--log-file="))
            folder = Path(option.partition("=")[2]).parent
            for number in range(self.logs):
                (folder / f"{number}.log").write_text(
                    f"==1== ERROR SUMMARY: {self.errors} errors from 1 contexts\n",
                    encoding="utf-8",
                )
            return job.CommandResult(1 if self.errors else 0)
        if step == "list":
            return job.CommandResult(0, f"Test project x\nTotal Tests: {self.tests}\n")
        if step == "report" and self.report is not None:
            assert cwd is not None
            text = self.report.format(source=cwd).replace("1796605590", self.timestamp)
            Path(command[command.index("--cobertura") + 1]).write_text(
                text, encoding="utf-8", newline="\n"
            )
        return job.CommandResult(0)

    @staticmethod
    def step(command: Sequence[str]) -> str:
        program = Path(command[0]).name
        if program == "apt-get":
            return "apt"
        if program == "valgrind":
            return "memcheck"
        if job.CMAKE_BIN_CODE in command:
            return "cmake-dir"
        if "venv" in command:
            return "venv"
        if "pip" in command:
            return "pip"
        if program == "cmake":
            return "build" if "--build" in command else "configure"
        if program == "ctest":
            return "list" if "-N" in command else "test"
        return "report" if program == "gcovr" else program

    def steps(self) -> list[str]:
        return [self.step(command) for command, _ in self.calls]

    def call(self, step: str) -> Call:
        return next(call for call in self.calls if self.step(call[0]) == step)


@pytest.fixture()
def cpp_repo(repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A CMake repository as the working directory, with the runner's folders in tmp_path."""
    track(
        repo,
        {
            "CMakeLists.txt": CMAKE_LISTS,
            "src/calc.c": "int add(int a, int b) { return a + b; }\n",
            "tests/test_calc.c": "int main(void) { return 0; }\n",
        },
    )
    monkeypatch.setenv("RUNNER_TEMP", str(tmp_path / "runner-temp"))
    monkeypatch.chdir(repo)
    monkeypatch.setattr(job, "missing_compilers", lambda: [])
    # the runner has no valgrind, so the job installs it
    monkeypatch.setattr(job.shutil, "which", lambda name: None)
    return repo


class TestRun:
    def test_the_steps_run_in_order_and_the_job_is_green(
        self, cpp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        assert runner.steps() == [
            "venv", "pip", "configure", "build", "list", "test", "report",
            "apt", "apt", "cmake-dir", "memcheck",
        ]  # fmt: skip
        assert (
            "::notice::[cpp-tests] line coverage: 1 of 2 lines (50%); there is no minimum."
            in capsys.readouterr().out
        )

    def test_cmake_and_gcovr_are_installed_at_the_pinned_versions(
        self, cpp_repo: Path
    ) -> None:
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        command, _ = runner.call("pip")
        assert f"cmake=={job.CMAKE_VERSION}" in command
        assert f"gcovr=={job.GCOVR_VERSION}" in command
        assert job.CMAKE_VERSION == "4.5.1" and job.GCOVR_VERSION == "8.9"

    def test_the_build_is_a_debug_build_outside_the_repository(
        self, cpp_repo: Path, tmp_path: Path
    ) -> None:
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        command, _ = runner.call("configure")
        build = tmp_path / "runner-temp" / "cpp-tests" / "build"
        assert command[1:] == ["-S", ".", "-B", str(build), "-DCMAKE_BUILD_TYPE=Debug"]
        assert not (cpp_repo / "build").exists()

    def test_every_compiler_and_the_linker_measure_the_coverage(
        self, cpp_repo: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("CFLAGS", "-O2")
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        for step in ("configure", "build", "test", "report"):
            _, env = runner.call(step)
            assert env is not None
            assert env["CFLAGS"] == "--coverage -O2"
            assert env["CXXFLAGS"] == "--coverage"
            assert env["LDFLAGS"] == "--coverage"

    def test_ctest_prints_the_output_of_a_failing_test(self, cpp_repo: Path) -> None:
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        command, _ = runner.call("test")
        assert "--output-on-failure" in command

    def test_gcovr_leaves_out_the_tests_and_the_fetched_scripts(
        self, cpp_repo: Path
    ) -> None:
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        command, _ = runner.call("report")
        excluded = [command[i + 1] for i, a in enumerate(command) if a == "--exclude"]
        assert excluded == list(job.GCOVR_EXCLUDES)
        assert command[command.index("--root") + 1] == "."

    def test_gcovr_skips_the_compiler_probe_of_cmake(self, cpp_repo: Path) -> None:
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        command, _ = runner.call("report")
        pattern = command[command.index("--exclude-directories") + 1]
        assert pattern == job.GCOVR_SKIPPED_DIRECTORIES
        skipped = re.compile(pattern)
        assert skipped.fullmatch("/tmp/cpp-tests/build/CMakeFiles/4.5.1/CompilerIdC")
        assert skipped.fullmatch("CMakeFiles/4.5.1")
        assert not skipped.fullmatch("/tmp/cpp-tests/build/CMakeFiles/calc.dir")
        assert not skipped.fullmatch("/tmp/cpp-tests/build/src")

    @pytest.mark.parametrize(
        ("failing", "message"),
        [
            ("venv", "the creation of the virtual environment failed"),
            ("pip", "the install of cmake 4.5.1 and gcovr 8.9 failed"),
            ("configure", "the configure step (cmake) failed"),
            ("build", "the build (cmake --build) failed"),
            ("list", "the list of the tests (ctest -N) failed"),
            ("report", "the coverage report (gcovr) failed"),
            ("apt", "the install of valgrind (apt-get) failed"),
            ("cmake-dir", "the search for the ctest program of CMake failed"),
            ("memcheck", "a test failed or ctest stopped under Valgrind"),
        ],
    )  # fmt: skip
    def test_a_failed_step_is_red_and_names_the_step(
        self,
        cpp_repo: Path,
        capsys: pytest.CaptureFixture[str],
        failing: str,
        message: str,
    ) -> None:
        assert job.main(["run"], FakeRunner(failing=failing)) == 1
        assert f"::error::[cpp-tests] {message}" in capsys.readouterr().out

    def test_a_failed_test_is_red_and_the_coverage_is_not_written(
        self, cpp_repo: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        runner = FakeRunner(failing="test")
        assert job.main(["run"], runner) == 1
        out = capsys.readouterr().out
        assert (
            "::error::[cpp-tests] a test failed or ctest stopped (exit code 1)" in out
        )
        assert "named in the output of ctest" in out
        assert "report" not in runner.steps()
        assert not (tmp_path / "runner-temp" / "cpp-coverage").exists()

    def test_no_registered_test_is_red_and_names_the_opt_out_file(
        self, cpp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        runner = FakeRunner(tests=0)
        assert job.main(["run"], runner) == 1
        out = capsys.readouterr().out
        assert "::error::[cpp-tests] ctest has no registered test" in out
        assert ".cpp-tests-off" in out
        assert "test" not in runner.steps()

    def test_a_missing_compiler_is_red_before_anything_is_installed(
        self,
        cpp_repo: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        monkeypatch.setattr(job, "missing_compilers", lambda: ["c++"])
        runner = FakeRunner()
        assert job.main(["run"], runner) == 1
        assert "::error::[cpp-tests] the runner has no c++" in capsys.readouterr().out
        assert runner.calls == []

    def test_missing_compilers_names_what_is_not_on_the_path(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.undo()
        monkeypatch.setattr(
            job.shutil, "which", lambda name: None if name == "c++" else "/bin/x"
        )
        assert job.missing_compilers() == ["c++"]

    def test_a_report_that_gcovr_did_not_write_is_red(
        self, cpp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(["run"], FakeRunner(report=None)) == 1
        assert "the tests passed but gcovr wrote no report" in capsys.readouterr().out

    def test_the_three_files_have_a_relative_source_and_a_zero_timestamp(
        self, cpp_repo: Path, tmp_path: Path
    ) -> None:
        assert job.main(["run"], FakeRunner()) == 0
        folder = tmp_path / "runner-temp" / "cpp-coverage"
        assert sorted(path.name for path in folder.iterdir()) == [
            "coverage.md", "coverage.svg", "coverage.xml",
        ]  # fmt: skip
        report = (folder / "coverage.xml").read_text(encoding="utf-8")
        assert "<source>.</source>" in report
        assert 'timestamp="0"' in report
        assert str(cpp_repo) not in report
        summary = (folder / "coverage.md").read_text(encoding="utf-8")
        assert summary.startswith("# C and C++ coverage")
        assert "| Directory |" in summary

    def test_the_same_coverage_gives_the_same_bytes(
        self, cpp_repo: Path, tmp_path: Path
    ) -> None:
        assert job.main(["run"], FakeRunner(timestamp="1796605590")) == 0
        folder = tmp_path / "runner-temp" / "cpp-coverage"
        first = (folder / "coverage.xml").read_bytes()
        assert job.main(["run"], FakeRunner(timestamp="1796999999")) == 0
        assert (folder / "coverage.xml").read_bytes() == first

    def test_the_coverage_folder_can_be_set_by_the_environment(
        self, cpp_repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("CPP_COVERAGE_DIR", str(tmp_path / "elsewhere"))
        assert job.main(["run"], FakeRunner()) == 0
        assert (tmp_path / "elsewhere" / "coverage.xml").is_file()


# --- memory check ---------------------------------------------------------------------------


class TestMemoryCheck:
    def test_valgrind_runs_the_real_ctest_on_every_child_process(
        self, cpp_repo: Path, tmp_path: Path
    ) -> None:
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        command, _ = runner.call("memcheck")
        assert command[0] == "valgrind"
        for option in job.VALGRIND_OPTIONS:
            assert option in command
        ctest = str(Path("/opt/cmake/bin") / "ctest")
        build = str(tmp_path / "runner-temp" / "cpp-tests" / "build")
        assert command[command.index(ctest) :] == [
            ctest, "--test-dir", build, "--output-on-failure",
        ]  # fmt: skip
        assert not any(a.startswith("--suppressions=") for a in command)

    def test_an_installed_valgrind_is_not_installed_again(
        self, cpp_repo: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        real = shutil.which("git")
        monkeypatch.setattr(
            job.shutil,
            "which",
            lambda name: "/usr/bin/valgrind" if name == "valgrind" else real,
        )
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        assert "apt" not in runner.steps()

    def test_a_memory_error_is_red_even_when_ctest_is_green(
        self, cpp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        class GreenCtest(FakeRunner):
            def __call__(self, command: Sequence[str], **kwargs: object) -> object:
                result = super().__call__(command, **kwargs)  # type: ignore[arg-type]
                if self.step(command) == "memcheck":
                    return job.CommandResult(0)
                return result

        assert job.main(["run"], GreenCtest(errors=2)) == 1
        out = capsys.readouterr().out
        assert "ERROR SUMMARY: 2 errors" in out
        assert "::error::[cpp-tests] Valgrind found memory errors in 1 process" in out
        assert "valgrind.supp" in out

    def test_the_log_says_when_valgrind_starts_and_when_it_passes(
        self, cpp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(["run"], FakeRunner()) == 0
        out = capsys.readouterr().out
        start = "::notice::[cpp-tests] Valgrind: running the tests under Valgrind."
        end = "::notice::[cpp-tests] Valgrind passed: no memory error in"
        started, passed = out.index(start), out.index(end)
        assert started < passed

    def test_no_report_is_red(
        self, cpp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(["run"], FakeRunner(logs=0)) == 1
        assert "Valgrind wrote no report" in capsys.readouterr().out

    def test_the_opt_out_file_keeps_the_tests_and_leaves_out_valgrind(
        self, cpp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(cpp_repo, {".cpp-valgrind-off": "Uses AddressSanitizer.\n"})
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        assert runner.steps()[-1] == "report"
        assert "test" in runner.steps()
        assert (
            "no memory check: .cpp-valgrind-off says 'Uses AddressSanitizer.'."
            in capsys.readouterr().out
        )

    @pytest.mark.parametrize("tracked", [True, False])
    def test_only_a_tracked_suppression_file_is_used(
        self, cpp_repo: Path, tracked: bool
    ) -> None:
        if tracked:
            track(cpp_repo, {"valgrind.supp": "# none\n"})
        else:
            write(cpp_repo, "valgrind.supp", "# none\n")
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        command, _ = runner.call("memcheck")
        option = f"--suppressions={cpp_repo / 'valgrind.supp'}"
        assert (option in command) is tracked


# --- publish --------------------------------------------------------------------------------

PYTHON_FILES = {
    "python/coverage.xml": "<coverage/>\n",
    "python/coverage.md": "# Python coverage\n",
    "python/coverage.svg": "<svg>python</svg>\n",
}
CPP_PATHS = ["cpp/coverage.md", "cpp/coverage.svg", "cpp/coverage.xml"]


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
    write(files, "coverage.md", "# C and C++ coverage\n")
    write(files, "coverage.svg", "<svg>cpp</svg>\n")
    monkeypatch.setenv("CPP_COVERAGE_DIR", str(files))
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
    def test_publish_creates_an_orphan_branch_with_the_cpp_folder(
        self, checkout: Path, remote: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(["publish"]) == 0
        assert remote_files(remote) == CPP_PATHS
        assert remote_git(remote, "rev-list", "--count", "coverage") == "1"
        assert (
            remote_git(remote, "log", "-1", "--format=%an <%ae>|%s", "coverage")
            == "cpp-coverage <cpp-coverage@invalid>|Update the C and C++ coverage [skip ci]"
        )
        assert (
            "::notice::[cpp-tests] published the coverage to the branch coverage"
            in capsys.readouterr().out
        )

    def test_publish_keeps_the_python_folder(
        self, checkout: Path, remote: Path, tmp_path: Path
    ) -> None:
        push_branch(tmp_path, remote, PYTHON_FILES)
        assert job.main(["publish"]) == 0
        assert remote_files(remote) == sorted([*PYTHON_FILES, *CPP_PATHS])
        assert (
            remote_git(remote, "show", "coverage:python/coverage.svg")
            == "<svg>python</svg>"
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
        monkeypatch.setenv("CPP_COVERAGE_DIR", str(tmp_path / "none"))
        assert job.main(["publish"]) == 1
        assert "::error::[cpp-tests]" in capsys.readouterr().out


# --- entry point ----------------------------------------------------------------------------


class TestMain:
    @pytest.mark.parametrize("argv", [[], ["unknown"], ["run", "extra"]])
    def test_a_wrong_command_prints_the_usage(
        self, argv: list[str], capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(argv) == 1
        assert "usage: cpp_tests_job.py detect|run|publish" in capsys.readouterr().out

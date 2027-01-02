"""Steps of the C and C++ jobs of the scoped workflow ci.yml (ADR-0025, ADR-0029, MIL-031, MIL-043).

The jobs check out the repository, fetch this file into shared-scripts/ and run one command
per step:

  cpp_tests_job.py detect    in detect: write the job output cpp=true|false
  cpp_tests_job.py run       in cpp-tests: install CMake and gcovr into a virtual environment,
                             configure, build and test the project with coverage, write
                             coverage.xml, coverage.md and coverage.svg, and run the tests again
                             under Valgrind (installed with apt-get when the runner has none)
  cpp_tests_job.py publish   in cpp-coverage: commit the three files to the folder cpp/ of the
                             coverage branch, and nothing when none of them changed

The coverage files and the publish are shared with the other languages' jobs and live in
coverage_branch.py next to this file.

A scoped job has no inputs, so the settings of a repository come from files at its root:

  CMakeLists.txt     the project; it must call enable_testing() or include(CTest)
  .cpp-tests-off     the repository is not built and tested; its first line says why
  .cpp-valgrind-off  the tests run, but not under Valgrind; its first line says why
  valgrind.supp      suppressions for Valgrind, when the file is tracked

Settings of the job come from the environment:

  GITHUB_OUTPUT      the file the detect step appends cpp=... to
  RUNNER_TEMP        where the virtual environment and the build go (default the temporary folder)
  CPP_COVERAGE_DIR   the folder of the three coverage files (default RUNNER_TEMP/cpp-coverage)
  COVERAGE_BRANCH    the branch the files are committed to (default coverage)

Every message is printed as ::notice::, ::warning:: or ::error:: with the tag [cpp-tests];
no token is printed.
"""

import importlib.util
import os
import re
import shutil
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING

TAG = "[cpp-tests]"
COMMANDS = ("detect", "run", "publish")
OPT_OUT_FILE = ".cpp-tests-off"
CMAKE_LISTS = "CMakeLists.txt"
UNSUPPORTED_BUILD_FILES = ("Makefile", "makefile", "GNUmakefile", "meson.build")

# the build tools of the job; they move in a release, never silently
CMAKE_VERSION = "4.5.1"
GCOVR_VERSION = "8.9"
# hash-locked install lists, compiled from the .in file beside each (QC-WF-001 criterion 17)
LOCKS = Path(__file__).resolve().parent / "locks"
COMPILERS = ("cc", "c++")
# CMake enables the tests of a project with one of these calls (the name is case-insensitive)
TEST_SETUP = re.compile(
    r"^[ \t]*(?:enable_testing[ \t]*\(|include[ \t]*\([ \t]*CTest\b)",
    re.IGNORECASE | re.MULTILINE,
)
TEST_COUNT = re.compile(r"^Total Tests:\s*(\d+)\s*$", re.MULTILINE)

WORK_FOLDER = "cpp-tests"
OUTPUT_FOLDER = "cpp-coverage"
VENV_FOLDER = "venv"
BUILD_FOLDER = "build"
RAW_REPORT = "coverage.raw.xml"
SOURCE_REPORT = "coverage.source.xml"
COVERAGE_FLAG = "--coverage"
BUILD_TYPE = "Debug"
# the test sources and the fetched scripts are not the code that is measured
GCOVR_EXCLUDES = (
    r"(.*/)?tests?/.*",
    r"(.*/)?test_[^/]*",
    r"(.*/)?[^/]*_test\.[^/]*",
    r"framework/.*",
    r"shared-scripts/.*",
)

# CMake compiles a probe in CMakeFiles/<version>/ when it detects the compiler; with --coverage the probe
# leaves a .gcno whose source file is gone, and gcovr (gcc 13) stops on it. The folder holds no project code.
GCOVR_SKIPPED_DIRECTORIES = r"(.*/)?CMakeFiles/[0-9][0-9.]*(/.*)?"

VALGRIND_OPT_OUT_FILE = ".cpp-valgrind-off"
SUPPRESSIONS_FILE = "valgrind.supp"
VALGRIND_LOG_FOLDER = "valgrind-logs"
VALGRIND_OPTIONS = (
    "--trace-children=yes",
    "--leak-check=full",
    "--errors-for-leak-kinds=definite,indirect,possible",
    "--error-exitcode=1",
)
# a test can hide the exit code of a program (PASS_REGULAR_EXPRESSION, a shell), so every log is read
MEMORY_ERRORS = re.compile(r"ERROR SUMMARY: [1-9][0-9,]* errors")
# the ctest of the virtual environment is a Python script; Valgrind must start the real program
CMAKE_BIN_CODE = "import cmake; print(cmake.CMAKE_BIN_DIR)"

SCRIPTS = Path(__file__).resolve().parent


def _load_sibling(name: str) -> ModuleType:
    """Import a script of this folder by its path, so it works wherever the folder is."""
    spec = importlib.util.spec_from_file_location(
        f"cpp_tests_job_{name}", SCRIPTS / f"{name}.py"
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"{name}.py is missing next to cpp_tests_job.py.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


if TYPE_CHECKING:
    import coverage_branch as shared
else:
    shared = _load_sibling("coverage_branch")

COVERAGE_TARGET = shared.CoverageTarget(
    language="C and C++",
    folder="cpp",
    tag=TAG,
    author="cpp-coverage",
    package_label="Directory",
)

JobError = shared.JobError
CommandResult = shared.CommandResult
Runner = shared.Runner
run_command = shared.run_command
COVERAGE_FILES = shared.COVERAGE_FILES
tracked_files = shared.tracked_files
root_files = shared.root_files
write_output = shared.write_output
relative_sources = shared.relative_sources


@dataclass(frozen=True, slots=True)
class Detection:
    """The answer of the detect step and the message that explains it."""

    is_cpp: bool
    level: str = ""
    message: str = ""


# --- settings -------------------------------------------------------------------------------


def temp_root() -> Path:
    return Path(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir())


def work_dir() -> Path:
    return temp_root() / WORK_FOLDER


def coverage_dir() -> Path:
    configured = os.environ.get("CPP_COVERAGE_DIR")
    return Path(configured) if configured else temp_root() / OUTPUT_FOLDER


# --- detect ---------------------------------------------------------------------------------


def calls_test_setup(directory: Path) -> bool:
    """True when the CMakeLists.txt of the root calls enable_testing() or include(CTest)."""
    text = (directory / CMAKE_LISTS).read_text(encoding="utf-8", errors="replace")
    return bool(TEST_SETUP.search(text))


def detect_cpp(runner: shared.Runner, directory: Path) -> Detection:
    reason = shared.opt_out_reason(directory, OPT_OUT_FILE)
    if reason is not None:
        return Detection(
            False, "notice", f"not tested: {OPT_OUT_FILE} says '{reason}'."
        )
    roots = root_files(tracked_files(runner, directory))
    if CMAKE_LISTS in roots:
        return Detection(calls_test_setup(directory))
    unsupported = [name for name in UNSUPPORTED_BUILD_FILES if name in roots]
    if unsupported:
        return Detection(
            False,
            "notice",
            f"not tested: the build system of {unsupported[0]} is not supported; "
            f"only a CMake project with {CMAKE_LISTS} at the root is.",
        )
    return Detection(False)


def detect(runner: shared.Runner, directory: Path) -> int:
    """Write the job output cpp; the step never fails the scan it belongs to."""
    try:
        detection = detect_cpp(runner, directory)
    except (JobError, OSError) as error:
        detection = Detection(
            False,
            "warning",
            f"the repository could not be read ({error}); nothing is tested.",
        )
    if detection.message:
        print(f"::{detection.level}::{TAG} {detection.message}")
    write_output("cpp", "true" if detection.is_cpp else "false")
    return 0


# --- install and run ------------------------------------------------------------------------


def missing_compilers() -> list[str]:
    return [name for name in COMPILERS if shutil.which(name) is None]


def venv_bin(work: Path) -> Path:
    return work / VENV_FOLDER / "bin"


def install_commands(work: Path) -> list[tuple[str, list[str]]]:
    """The commands that put CMake and gcovr into a virtual environment of the work folder."""
    python = str(venv_bin(work) / "python")
    return [
        (
            "the creation of the virtual environment",
            [sys.executable, "-m", "venv", str(work / VENV_FOLDER)],
        ),
        (
            f"the install of cmake {CMAKE_VERSION} and gcovr {GCOVR_VERSION}",
            [
                python,
                "-m",
                "pip",
                "install",
                "--quiet",
                "--disable-pip-version-check",
                "--require-hashes",
                "--only-binary",
                ":all:",
                "-r",
                str(LOCKS / "cpp-coverage.txt"),
            ],
        ),
    ]


def build_environment() -> dict[str, str]:
    """The environment of the build: every compiler and the linker measure the coverage."""
    environment = dict(os.environ)
    for name in ("CFLAGS", "CXXFLAGS", "LDFLAGS"):
        existing = environment.get(name, "")
        environment[name] = f"{COVERAGE_FLAG} {existing}".strip()
    return environment


def configure_command(cmake: Path, build: Path) -> list[str]:
    return [
        str(cmake),
        "-S",
        ".",
        "-B",
        str(build),
        f"-DCMAKE_BUILD_TYPE={BUILD_TYPE}",
    ]


def build_command(cmake: Path, build: Path) -> list[str]:
    return [str(cmake), "--build", str(build)]


def list_tests_command(ctest: Path, build: Path) -> list[str]:
    return [str(ctest), "--test-dir", str(build), "-N"]


def ctest_run_command(ctest: Path, build: Path) -> list[str]:
    return [str(ctest), "--test-dir", str(build), "--output-on-failure"]


def report_command(gcovr: Path, build: Path, report: Path) -> list[str]:
    excludes = [
        argument for pattern in GCOVR_EXCLUDES for argument in ("--exclude", pattern)
    ]
    return [
        str(gcovr),
        "--root",
        ".",
        "--object-directory",
        str(build),
        "--exclude-directories",
        GCOVR_SKIPPED_DIRECTORIES,
        *excludes,
        "--cobertura",
        str(report),
    ]


def _require(result: shared.CommandResult, step: str) -> None:
    if result.returncode != 0:
        raise JobError(
            f"{step} failed (exit code {result.returncode}); see the output above."
        )


# --- memory check ---------------------------------------------------------------------------


def install_valgrind(runner: shared.Runner, directory: Path) -> None:
    """Install valgrind from the distribution of the image, unless the runner has it."""
    if shutil.which("valgrind") is not None:
        return
    for command in (
        ["apt-get", "update", "--quiet"],
        ["apt-get", "install", "--yes", "--quiet", "valgrind"],
    ):
        _require(runner(command, cwd=directory), "the install of valgrind (apt-get)")


def real_ctest(runner: shared.Runner, directory: Path, work: Path) -> Path:
    command = [str(venv_bin(work) / "python"), "-c", CMAKE_BIN_CODE]
    found = runner(command, cwd=directory, capture=True)
    _require(found, "the search for the ctest program of CMake")
    return Path(found.stdout.strip()) / "ctest"


def memory_check_command(
    ctest: Path, build: Path, logs: Path, suppressions: Path | None
) -> list[str]:
    command = ["valgrind", *VALGRIND_OPTIONS, f"--log-file={logs}/%p.log"]
    if suppressions is not None:
        command.append(f"--suppressions={suppressions}")
    return [*command, *ctest_run_command(ctest, build)]


def check_memory(
    runner: shared.Runner, directory: Path, work: Path, environment: dict[str, str]
) -> None:
    """Run the tests again under Valgrind; raise when a process has a memory error."""
    reason = shared.opt_out_reason(directory, VALGRIND_OPT_OUT_FILE)
    if reason is not None:
        print(
            f"::notice::{TAG} no memory check: {VALGRIND_OPT_OUT_FILE} says '{reason}'."
        )
        return
    install_valgrind(runner, directory)
    ctest = real_ctest(runner, directory, work)
    logs = work / VALGRIND_LOG_FOLDER
    shutil.rmtree(logs, ignore_errors=True)
    logs.mkdir(parents=True)
    suppressions = None
    if SUPPRESSIONS_FILE in root_files(tracked_files(runner, directory)):
        suppressions = directory / SUPPRESSIONS_FILE
    command = memory_check_command(ctest, work / BUILD_FOLDER, logs, suppressions)
    print(f"::notice::{TAG} Valgrind: running the tests under Valgrind.")
    checked = runner(command, cwd=directory, env=environment)
    reports = [
        log.read_text(encoding="utf-8", errors="replace")
        for log in sorted(logs.iterdir())
    ]
    findings = [report for report in reports if MEMORY_ERRORS.search(report)]
    for report in findings:
        print(report)
    if findings:
        raise JobError(
            f"Valgrind found memory errors in {len(findings)} process(es); the reports above "
            f"name them. Fix them, add a suppression to {SUPPRESSIONS_FILE}, or add "
            f"{VALGRIND_OPT_OUT_FILE} with the reason as its first line."
        )
    if checked.returncode != 0:
        raise JobError(
            f"a test failed or ctest stopped under Valgrind (exit code {checked.returncode}); "
            "Valgrind is slow, so look for a test with a time limit."
        )
    if not reports:
        raise JobError("Valgrind wrote no report, so the memory was not checked.")
    print(
        f"::notice::{TAG} Valgrind passed: no memory error in {len(reports)} process(es)."
    )


def registered_tests(result: shared.CommandResult) -> int:
    found = TEST_COUNT.search(result.stdout)
    return int(found.group(1)) if found else 0


def run(runner: shared.Runner, directory: Path) -> int:
    missing = missing_compilers()
    if missing:
        raise JobError(
            f"the runner has no {', '.join(missing)}; a C or C++ compiler is needed to build."
        )
    work = work_dir()
    build = work / BUILD_FOLDER
    shutil.rmtree(build, ignore_errors=True)
    work.mkdir(parents=True, exist_ok=True)
    for step, command in install_commands(work):
        _require(runner(command, cwd=directory), step)
    bin_dir = venv_bin(work)
    cmake, ctest, gcovr = bin_dir / "cmake", bin_dir / "ctest", bin_dir / "gcovr"
    environment = build_environment()
    print(
        f"Building with cmake {CMAKE_VERSION} in {BUILD_TYPE} mode with {COVERAGE_FLAG}."
    )
    _require(
        runner(configure_command(cmake, build), cwd=directory, env=environment),
        "the configure step (cmake)",
    )
    _require(
        runner(build_command(cmake, build), cwd=directory, env=environment),
        "the build (cmake --build)",
    )
    listed = runner(list_tests_command(ctest, build), cwd=directory, capture=True)
    _require(listed, "the list of the tests (ctest -N)")
    if registered_tests(listed) == 0:
        raise JobError(
            f"ctest has no registered test; add a test with add_test(), or add {OPT_OUT_FILE} "
            "with the reason as its first line."
        )
    tested = runner(ctest_run_command(ctest, build), cwd=directory, env=environment)
    if tested.returncode != 0:
        raise JobError(
            f"a test failed or ctest stopped (exit code {tested.returncode}); the failing tests "
            "are named in the output of ctest above."
        )
    raw = work / RAW_REPORT
    raw.unlink(missing_ok=True)
    _require(
        runner(report_command(gcovr, build, raw), cwd=directory, env=environment),
        "the coverage report (gcovr)",
    )
    if not raw.is_file():
        raise JobError("the tests passed but gcovr wrote no report.")
    report = work / SOURCE_REPORT
    report.write_bytes(relative_sources(raw.read_bytes(), directory))
    coverage = shared.write_coverage_files(report, coverage_dir(), COVERAGE_TARGET)
    print(
        f"::notice::{TAG} line coverage: {coverage.covered} of {coverage.valid} lines "
        f"({coverage.percent}%); there is no minimum."
    )
    # after the report: a second run of the tests would change its hit counts
    check_memory(runner, directory, work, environment)
    return 0


# --- publish --------------------------------------------------------------------------------


def publish(runner: shared.Runner, directory: Path) -> int:
    return shared.publish(runner, directory, coverage_dir(), COVERAGE_TARGET)


# --- entry point ----------------------------------------------------------------------------


def main(argv: list[str], runner: shared.Runner = run_command) -> int:
    if len(argv) != 1 or argv[0] not in COMMANDS:
        print(f"::error::[configuration] usage: cpp_tests_job.py {'|'.join(COMMANDS)}")
        return 1
    directory = Path.cwd()
    if argv[0] == "detect":
        return detect(runner, directory)
    try:
        if argv[0] == "run":
            return run(runner, directory)
        return publish(runner, directory)
    except (JobError, OSError) as error:
        print(f"::error::{TAG} {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Steps of the Python jobs of the scoped workflow ci.yml (ADR-0022, MIL-030).

The jobs check out the repository, fetch this file into shared-scripts/ and run one command
per step:

  python_tests_job.py detect    in secret-scan: write the job output python=true|false
  python_tests_job.py run       in python-tests: install uv, the Python version and the project,
                                run the tests with coverage and write coverage.xml, coverage.md
                                and coverage.svg
  python_tests_job.py publish   in python-coverage: commit the three files to the folder python/
                                of the coverage branch, and nothing when none of them changed
  python_tests_job.py detect-format
                                in secret-scan: write the job output python_format=true|false
  python_tests_job.py format    in python-format: install uv and the pinned ruff and run
                                ruff format --check on the repository (ADR-0024)

The coverage files and the publish are shared with the other languages' jobs and live in
coverage_branch.py next to this file.

A scoped job has no inputs, so the settings of a repository come from files at its root:

  .python-tests-off       the repository is not tested and not format-checked; its first line says why
  .python-format-off      the repository is not format-checked (ADR-0024); its first line says why
  .python-version         the first word is the Python version to test with
  pyproject.toml          requires-python gives the version when .python-version is missing

Settings of the job come from the environment:

  GITHUB_OUTPUT         the file the detect step appends python=... to
  RUNNER_TEMP           where uv, the Python builds and its cache go (default the temporary folder)
  PYTHON_COVERAGE_DIR   the folder of the three coverage files (default RUNNER_TEMP/python-coverage)
  COVERAGE_BRANCH       the branch the files are committed to (default coverage)

Every message is printed as ::notice::, ::warning:: or ::error:: with the tag [python-tests];
no token is printed.
"""

import configparser
import hashlib
import html
import importlib.util
import os
import re
import sys
import tempfile
import tomllib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING

TAG = "[python-tests]"
COMMANDS = ("detect", "run", "publish", "detect-format", "format")
OPT_OUT_FILE = ".python-tests-off"
FORMAT_OFF_FILE = ".python-format-off"
# the fetched scripts and the framework submodule are never part of the checked code
IGNORED_PREFIXES = ("framework/", "shared-scripts/")
PYPROJECT = "pyproject.toml"
SETUP_PY = "setup.py"
SETUP_CFG = "setup.cfg"
TOX_INI = "tox.ini"
COVERAGERC = ".coveragerc"
PYTHON_VERSION_FILE = ".python-version"
UV_LOCK = "uv.lock"
REQUIREMENTS = re.compile(r"^requirements[^/]*\.txt$")
TEST_FILE = re.compile(r"^(test_[^/]*|[^/]*_test)\.py$")
PROJECT_FILES = (PYPROJECT, SETUP_PY, SETUP_CFG)

DEFAULT_PYTHON_VERSION = "3.13"
# >=3.11, ~=3.12, ==3.12.* and ==3.12.4 each name the lowest minor they allow
LOWER_BOUND = re.compile(r"^\s*(?:>=|~=|==)\s*3\.(\d+)(?:\.(?:\d+|\*))*\s*$")
# a version request for uv (3.13, 3.12.4, pypy@3.10, cpython-3.12); never an option
VERSION_REQUEST = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.@+_-]*$")

# extras and dependency groups that hold what the tests need, in install order
TEST_EXTRAS = ("test", "tests", "dev")
TEST_GROUPS = ("test", "dev")

# the formatter of the format check (ADR-0024); it moves in a release, never silently
RUFF_VERSION = "0.17.0"
# the fetched scripts and the framework submodule are not the repository's own code
RUFF_EXCLUDES = ("framework", "shared-scripts")

UV_VERSION = "0.13.13"
UV_PLATFORM = "uv-x86_64-unknown-linux-gnu"
UV_ARCHIVE = f"{UV_PLATFORM}.tar.gz"
UV_URL = f"https://github.com/astral-sh/uv/releases/download/{UV_VERSION}/{UV_ARCHIVE}"
SHA256_SUFFIX = ".sha256"
SHA256_HEX = re.compile(r"^[0-9a-f]{64}$")
# installed only when the project did not install them itself
PYTEST_VERSION = "9.2.0"
COVERAGE_VERSION = "7.18.0"
TEST_TOOLS = (("pytest", PYTEST_VERSION), ("coverage", COVERAGE_VERSION))
PYTEST_COV = "pytest-cov"
NO_PYTEST_COV = "--no-cov"

VENV = ".venv"
WORK_FOLDER = "python-tests"
OUTPUT_FOLDER = "python-coverage"
RAW_REPORT = "coverage.raw.xml"
SOURCE_REPORT = "coverage.source.xml"
# without a configuration of its own, the repository's files are measured, not its tests
DEFAULT_OMIT = (
    f"{VENV}/*",
    "framework/*",
    "shared-scripts/*",
    "*/test_*.py",
    "*_test.py",
    "*/conftest.py",
)
# pytest exits 5 when it collected no test
NO_TESTS_COLLECTED = 5
# a display is never there on the runner; matplotlib draws without one
HEADLESS_BACKEND = "Agg"
DISPLAY_VARIABLES = ("DISPLAY", "WAYLAND_DISPLAY")
SOURCE_ELEMENT = re.compile(rb"<source>([^<]*)</source>")

SCRIPTS = Path(__file__).resolve().parent


def _load_sibling(name: str) -> ModuleType:
    """Import a script of this folder by its path, so it works wherever the folder is."""
    spec = importlib.util.spec_from_file_location(
        f"python_tests_job_{name}", SCRIPTS / f"{name}.py"
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"{name}.py is missing next to python_tests_job.py.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


if TYPE_CHECKING:
    import coverage_branch as shared
else:
    shared = _load_sibling("coverage_branch")

COVERAGE_TARGET = shared.CoverageTarget(
    language="Python",
    folder="python",
    tag=TAG,
    author="python-coverage",
    package_label="Package",
)

JobError = shared.JobError
CommandResult = shared.CommandResult
Runner = shared.Runner
run_command = shared.run_command
COVERAGE_FILES = shared.COVERAGE_FILES


@dataclass(frozen=True, slots=True)
class Detection:
    """The answer of the detect step and the message that explains it."""

    is_python: bool
    level: str = ""
    message: str = ""


@dataclass(frozen=True, slots=True)
class InstallStep:
    """One uv command of the install and the words that name it in an error."""

    description: str
    arguments: tuple[str, ...]


# --- settings -------------------------------------------------------------------------------


def temp_root() -> Path:
    return Path(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir())


def work_dir() -> Path:
    return temp_root() / WORK_FOLDER


def coverage_dir() -> Path:
    configured = os.environ.get("PYTHON_COVERAGE_DIR")
    return Path(configured) if configured else temp_root() / OUTPUT_FOLDER


def _first_line(path: Path) -> str:
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.strip():
            return line.strip()
    return ""


def opt_out_reason(directory: Path, name: str = OPT_OUT_FILE) -> str | None:
    """The reason in an opt-out file, or None when the repository has no such file."""
    path = directory / name
    if not path.is_file():
        return None
    return _first_line(path) or "no reason given"


def tracked_files(runner: Runner, directory: Path) -> list[str]:
    """The tracked files of the repository, without the framework and the fetched scripts."""
    result = runner(["git", "ls-files", "-z"], cwd=directory, capture=True)
    if result.returncode != 0:
        raise JobError(
            f"git ls-files failed in '{directory.as_posix()}' (exit code {result.returncode})."
        )
    return [
        name
        for name in result.stdout.split("\0")
        if name and not name.startswith(IGNORED_PREFIXES)
    ]


def root_files(files: Sequence[str]) -> set[str]:
    return {name for name in files if "/" not in name}


def requirements_of(files: Sequence[str]) -> list[str]:
    """The requirements*.txt files of the root, in order of name."""
    return sorted(name for name in root_files(files) if REQUIREMENTS.match(name))


def is_test_file(name: str) -> bool:
    return bool(TEST_FILE.match(name.rsplit("/", 1)[-1]))


# --- detect ---------------------------------------------------------------------------------


def detect_python(runner: Runner, directory: Path) -> Detection:
    reason = opt_out_reason(directory)
    if reason is not None:
        return Detection(
            False, "notice", f"not tested: {OPT_OUT_FILE} says '{reason}'."
        )
    files = tracked_files(runner, directory)
    roots = root_files(files)
    has_project = any(name in roots for name in PROJECT_FILES) or bool(
        requirements_of(files)
    )
    return Detection(has_project and any(is_test_file(name) for name in files))


def detect_python_format(runner: Runner, directory: Path) -> Detection:
    """True where python-tests runs, unless the root has .python-format-off."""
    detection = detect_python(runner, directory)
    if not detection.is_python:
        # the repository is not Python, or .python-tests-off already said why
        return detection
    reason = opt_out_reason(directory, FORMAT_OFF_FILE)
    if reason is not None:
        return Detection(
            False,
            "notice",
            f"not format-checked: {FORMAT_OFF_FILE} says '{reason}'.",
        )
    return Detection(True)


def write_output(name: str, value: str) -> None:
    print(f"{name}={value}")
    target = os.environ.get("GITHUB_OUTPUT")
    if target:
        with open(target, "a", encoding="utf-8", newline="\n") as output:
            output.write(f"{name}={value}\n")


def detect(runner: Runner, directory: Path) -> int:
    """Write the job output python; the step never fails the scan it belongs to."""
    try:
        detection = detect_python(runner, directory)
    except (JobError, OSError) as error:
        detection = Detection(
            False,
            "warning",
            f"the repository could not be read ({error}); nothing is tested.",
        )
    if detection.message:
        print(f"::{detection.level}::{TAG} {detection.message}")
    write_output("python", "true" if detection.is_python else "false")
    return 0


def detect_format(runner: Runner, directory: Path) -> int:
    """Write the job output python_format; the step never fails the scan it belongs to."""
    try:
        detection = detect_python_format(runner, directory)
    except (JobError, OSError) as error:
        detection = Detection(
            False,
            "warning",
            f"the repository could not be read ({error}); nothing is format-checked.",
        )
    if detection.message:
        print(f"::{detection.level}::{TAG} {detection.message}")
    write_output("python_format", "true" if detection.is_python else "false")
    return 0


# --- the project files ----------------------------------------------------------------------


def read_pyproject(directory: Path) -> dict[str, object]:
    """The parsed pyproject.toml, or an empty table when the root has none."""
    path = directory / PYPROJECT
    if not path.is_file():
        return {}
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
        raise JobError(f"{PYPROJECT} cannot be read: {error}") from error


def _table(document: Mapping[str, object], *keys: str) -> dict[str, object]:
    """The nested table at keys, or an empty one when any part is missing or not a table."""
    current: object = document
    for key in keys:
        if not isinstance(current, dict):
            return {}
        current = current.get(key)
    return current if isinstance(current, dict) else {}


def _normalized(name: str) -> str:
    """A package, extra or group name as PEP 503 and PEP 685 compare it."""
    return re.sub(r"[-_.]+", "-", name).lower()


def _wanted(defined: Sequence[str], wanted: Sequence[str]) -> list[str]:
    """The defined names that are wanted, spelled as defined, in the order wanted."""
    by_name = {_normalized(name): name for name in defined}
    return [by_name[name] for name in wanted if name in by_name]


def setup_cfg_extras(directory: Path) -> list[str]:
    parser = configparser.RawConfigParser(strict=False)
    try:
        parser.read(directory / SETUP_CFG, encoding="utf-8")
    except (configparser.Error, UnicodeDecodeError):
        return []
    if not parser.has_section("options.extras_require"):
        return []
    return list(parser.options("options.extras_require"))


def project_extras(directory: Path, pyproject: Mapping[str, object]) -> list[str]:
    defined = list(_table(pyproject, "project", "optional-dependencies"))
    if (directory / SETUP_CFG).is_file():
        defined += setup_cfg_extras(directory)
    return _wanted(defined, TEST_EXTRAS)


def has_installable_project(directory: Path, pyproject: Mapping[str, object]) -> bool:
    return (
        "project" in pyproject
        or (directory / SETUP_PY).is_file()
        or (directory / SETUP_CFG).is_file()
    )


# --- the Python version ---------------------------------------------------------------------


def lowest_allowed_minor(requires_python: str) -> int | None:
    """The lowest 3.N that every >=, ~= or == clause of requires-python allows."""
    minors = [
        int(match.group(1))
        for clause in requires_python.split(",")
        if (match := LOWER_BOUND.match(clause))
    ]
    return max(minors) if minors else None


def python_version(directory: Path, pyproject: Mapping[str, object]) -> str:
    """The version of .python-version, else the lowest requires-python allows, else 3.13."""
    path = directory / PYTHON_VERSION_FILE
    words = _first_line(path).split() if path.is_file() else []
    if words:
        if not VERSION_REQUEST.match(words[0]):
            raise JobError(
                f"{PYTHON_VERSION_FILE} must start with a Python version, not '{words[0]}'."
            )
        return words[0]
    requires = _table(pyproject, "project").get("requires-python")
    minor = lowest_allowed_minor(requires) if isinstance(requires, str) else None
    return f"3.{minor}" if minor is not None else DEFAULT_PYTHON_VERSION


# --- install --------------------------------------------------------------------------------


def venv_python(directory: Path) -> Path:
    return directory / VENV / "bin" / "python"


def install_plan(
    directory: Path,
    files: Sequence[str],
    pyproject: Mapping[str, object],
    version: str,
) -> list[InstallStep]:
    """The uv commands that install the project and what its tests need."""
    if UV_LOCK in root_files(files):
        return [
            InstallStep(
                f"the install of {UV_LOCK} (uv sync)",
                ("sync", "--frozen", "--all-extras", "--python", version),
            )
        ]
    python = str(venv_python(directory))
    steps = [
        InstallStep(
            f"the creation of the virtual environment with Python {version}",
            ("venv", "--clear", "--python", version, VENV),
        )
    ]
    if has_installable_project(directory, pyproject):
        extras = project_extras(directory, pyproject)
        target = f".[{','.join(extras)}]" if extras else "."
        steps.append(
            InstallStep(
                f"the install of the project ({target})",
                ("pip", "install", "--python", python, "--editable", target),
            )
        )
    for name in requirements_of(files):
        steps.append(
            InstallStep(
                f"the install of {name}",
                ("pip", "install", "--python", python, "-r", name),
            )
        )
    groups = _wanted(list(_table(pyproject, "dependency-groups")), TEST_GROUPS)
    for group in groups:
        steps.append(
            InstallStep(
                f"the install of the dependency group {group}",
                ("pip", "install", "--python", python, "--group", group),
            )
        )
    return steps


def _require(result: CommandResult, what: str) -> None:
    if result.returncode != 0:
        raise JobError(f"{what} failed (exit code {result.returncode}).")


def published_sha256(path: Path) -> str:
    words = path.read_text(encoding="utf-8", errors="replace").split()
    digest = words[0].lower() if words else ""
    if not SHA256_HEX.match(digest):
        raise JobError(f"the checksum file of uv {UV_VERSION} holds no SHA-256.")
    return digest


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def install_uv(runner: Runner, work: Path) -> Path:
    """Download uv, check it against the SHA-256 of its release and unpack it into work."""
    archive = work / UV_ARCHIVE
    checksum = work / f"{UV_ARCHIVE}{SHA256_SUFFIX}"
    for url, path in ((UV_URL, archive), (f"{UV_URL}{SHA256_SUFFIX}", checksum)):
        _require(
            runner(["curl", "-fsSL", url, "-o", str(path)]),
            f"the download of {path.name}",
        )
    if file_sha256(archive) != published_sha256(checksum):
        raise JobError(
            f"the SHA-256 of {UV_ARCHIVE} does not match its release {UV_VERSION}; "
            "nothing is unpacked."
        )
    _require(
        runner(["tar", "-xzf", str(archive), "-C", str(work)]),
        f"the unpacking of uv {UV_VERSION}",
    )
    return work / UV_PLATFORM / "uv"


def job_environment(work: Path) -> dict[str, str]:
    """The environment of uv and the tests: uv's files in work, and no display."""
    environment = dict(os.environ)
    for name in DISPLAY_VARIABLES:
        environment.pop(name, None)
    environment["MPLBACKEND"] = HEADLESS_BACKEND
    environment["UV_CACHE_DIR"] = str(work / "uv-cache")
    environment["UV_PYTHON_INSTALL_DIR"] = str(work / "uv-python")
    return environment


def install_project(
    runner: Runner,
    uv: Path,
    directory: Path,
    steps: Sequence[InstallStep],
    environment: Mapping[str, str],
) -> None:
    for step in steps:
        _require(
            runner([str(uv), *step.arguments], cwd=directory, env=environment),
            step.description,
        )


def missing_test_tools(
    runner: Runner, uv: Path, directory: Path, environment: Mapping[str, str]
) -> list[str]:
    """The pinned requirements of pytest and coverage that the environment lacks."""
    python = str(venv_python(directory))
    return [
        f"{name}=={version}"
        for name, version in TEST_TOOLS
        if runner(
            [str(uv), "pip", "show", "--quiet", "--python", python, name],
            cwd=directory,
            env=environment,
            capture=True,
        ).returncode
        != 0
    ]


def install_test_tools(
    runner: Runner, uv: Path, directory: Path, environment: Mapping[str, str]
) -> None:
    missing = missing_test_tools(runner, uv, directory, environment)
    if not missing:
        return
    command = [
        str(uv), "pip", "install", "--python", str(venv_python(directory)), *missing,
    ]  # fmt: skip
    _require(
        runner(command, cwd=directory, env=environment),
        f"the install of {' and '.join(missing)}",
    )


# --- tests and coverage ---------------------------------------------------------------------


def _ini_has_coverage_section(path: Path) -> bool:
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8", errors="replace")
    return re.search(r"^\s*\[coverage:", text, re.MULTILINE) is not None


def has_coverage_configuration(
    directory: Path, pyproject: Mapping[str, object]
) -> bool:
    """True when the repository configures coverage itself, which then wins."""
    return (
        (directory / COVERAGERC).is_file()
        or bool(_table(pyproject, "tool", "coverage"))
        or _ini_has_coverage_section(directory / SETUP_CFG)
        or _ini_has_coverage_section(directory / TOX_INI)
    )


def has_pytest_cov(
    runner: Runner, uv: Path, directory: Path, environment: Mapping[str, str]
) -> bool:
    """True when the project installed pytest-cov, whose --cov options this job must not use."""
    shown = runner(
        [
            str(uv),
            "pip",
            "show",
            "--quiet",
            "--python",
            str(venv_python(directory)),
            PYTEST_COV,
        ],
        cwd=directory,
        env=environment,
        capture=True,
    )
    return shown.returncode == 0


def coverage_run_command(
    python: Path, has_configuration: bool, pytest_cov: bool = False
) -> list[str]:
    options = (
        [] if has_configuration else ["--source=.", f"--omit={','.join(DEFAULT_OMIT)}"]
    )
    # pytest-cov measures on its own when the repository's addopts ask for --cov, and then the
    # data of this run is empty; --no-cov leaves the measuring to coverage run
    pytest_options = [NO_PYTEST_COV] if pytest_cov else []
    return [
        str(python), "-m", "coverage", "run", *options, "-m", "pytest", *pytest_options,
    ]  # fmt: skip


def report_command(python: Path, report: Path) -> list[str]:
    # the job has no minimum, even where the repository's configuration sets one
    return [str(python), "-m", "coverage", "xml", "-o", str(report), "--fail-under=0"]


def check_test_result(returncode: int) -> None:
    if returncode == NO_TESTS_COLLECTED:
        raise JobError(
            f"pytest ran no test (exit code {NO_TESTS_COLLECTED}); add a test, or add "
            f"{OPT_OUT_FILE} with the reason as its first line."
        )
    if returncode != 0:
        raise JobError(
            f"a test failed or pytest stopped (exit code {returncode}); the failing tests "
            "are named in pytest's short test summary above."
        )


def _relative_source(text: str, directory: Path) -> str:
    for root in dict.fromkeys((str(directory), str(directory.resolve()))):
        if text == root:
            return "."
        for separator in dict.fromkeys((os.sep, "/")):
            prefix = root.rstrip(separator) + separator
            if text.startswith(prefix):
                return "./" + text[len(prefix) :].replace("\\", "/")
    return text


def relative_sources(data: bytes, directory: Path) -> bytes:
    """The report with each <source> inside the repository written relative to it (".")."""

    def replace(match: re.Match[bytes]) -> bytes:
        text = html.unescape(match.group(1).decode("utf-8"))
        relative = html.escape(_relative_source(text, directory), quote=False)
        return b"<source>" + relative.encode("utf-8") + b"</source>"

    return SOURCE_ELEMENT.sub(replace, data)


def run(runner: Runner, directory: Path) -> int:
    files = tracked_files(runner, directory)
    pyproject = read_pyproject(directory)
    version = python_version(directory, pyproject)
    steps = install_plan(directory, files, pyproject, version)
    work = work_dir()
    work.mkdir(parents=True, exist_ok=True)
    uv = install_uv(runner, work)
    environment = job_environment(work)
    install_project(runner, uv, directory, steps, environment)
    install_test_tools(runner, uv, directory, environment)
    has_configuration = has_coverage_configuration(directory, pyproject)
    python = venv_python(directory)
    configuration = "the repository's own" if has_configuration else "the default"
    print(
        f"Testing with Python {version} and uv {UV_VERSION}; the coverage configuration is "
        f"{configuration}."
    )
    pytest_cov = has_pytest_cov(runner, uv, directory, environment)
    tested = runner(
        coverage_run_command(python, has_configuration, pytest_cov),
        cwd=directory,
        env=environment,
    )
    check_test_result(tested.returncode)
    raw = work / RAW_REPORT
    raw.unlink(missing_ok=True)
    _require(
        runner(report_command(python, raw), cwd=directory, env=environment),
        "the coverage report (coverage xml)",
    )
    if not raw.is_file():
        raise JobError("the tests passed but coverage wrote no report.")
    report = work / SOURCE_REPORT
    report.write_bytes(relative_sources(raw.read_bytes(), directory))
    coverage = shared.write_coverage_files(report, coverage_dir(), COVERAGE_TARGET)
    print(
        f"::notice::{TAG} line coverage: {coverage.covered} of {coverage.valid} lines "
        f"({coverage.percent}%); there is no minimum."
    )
    return 0


# --- format ---------------------------------------------------------------------------------


def format_command(uv: Path) -> list[str]:
    """ruff format --check on the repository, by the repository's own ruff configuration."""
    excludes = [
        argument for name in RUFF_EXCLUDES for argument in ("--extend-exclude", name)
    ]
    return [
        str(uv),
        "tool",
        "run",
        "--from",
        f"ruff=={RUFF_VERSION}",
        "ruff",
        "format",
        "--check",
        "--no-cache",
        *excludes,
        ".",
    ]


def format_check(runner: Runner, directory: Path) -> int:
    work = work_dir()
    work.mkdir(parents=True, exist_ok=True)
    uv = install_uv(runner, work)
    print(f"Checking the formatting with ruff {RUFF_VERSION} and uv {UV_VERSION}.")
    checked = runner(format_command(uv), cwd=directory, env=job_environment(work))
    if checked.returncode != 0:
        raise JobError(
            f"ruff format --check is red (exit code {checked.returncode}); the files are in the "
            f"output above. Run 'ruff format' (ruff {RUFF_VERSION}) and commit the result, or add "
            f"{FORMAT_OFF_FILE} with the reason as its first line."
        )
    return 0


# --- publish --------------------------------------------------------------------------------


def publish(runner: Runner, directory: Path) -> int:
    return shared.publish(runner, directory, coverage_dir(), COVERAGE_TARGET)


# --- entry point ----------------------------------------------------------------------------


def main(argv: list[str], runner: Runner = run_command) -> int:
    if len(argv) != 1 or argv[0] not in COMMANDS:
        print(
            f"::error::[configuration] usage: python_tests_job.py {'|'.join(COMMANDS)}"
        )
        return 1
    directory = Path.cwd()
    if argv[0] == "detect":
        return detect(runner, directory)
    if argv[0] == "detect-format":
        return detect_format(runner, directory)
    try:
        if argv[0] == "run":
            return run(runner, directory)
        if argv[0] == "format":
            return format_check(runner, directory)
        return publish(runner, directory)
    except (JobError, OSError) as error:
        print(f"::error::{TAG} {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Steps of the Python jobs of the scoped workflow ci.yml (ADR-0022, MIL-030).

The jobs check out the repository, fetch this file into shared-scripts/ and run one command
per step:

  python_tests_job.py detect    in detect: write the job output python=true|false
  python_tests_job.py run       in python-tests: install uv, the Python version and the project,
                                run the tests with coverage and write coverage.xml, coverage.md
                                and coverage.svg
  python_tests_job.py publish   in python-coverage: commit the three files to the folder python/
                                of the coverage branch, and nothing when none of them changed
  python_tests_job.py detect-format
                                in detect: write the job output python_format=true|false
  python_tests_job.py format    in python-format: install uv and the pinned ruff and run
                                ruff format --check on the repository (ADR-0024)
  python_tests_job.py detect-supply-chain
                                in detect: write the job output python_supply_chain=true|false
  python_tests_job.py supply-chain
                                in python-supply-chain: list every dependency of the lock files or,
                                without one, resolve what the project files declare (nothing is
                                installed), write the SBOM bom.json with pip-audit and fail on a
                                package with a known vulnerability (ADR-0027)

The coverage files and the publish are shared with the other languages' jobs and live in
coverage_branch.py next to this file.

A scoped job has no inputs, so the settings of a repository come from files at its root:

  .python-tests-off       the repository is not tested and not format-checked; its first line says why
  .python-format-off      the repository is not format-checked (ADR-0024); its first line says why
  .python-supply-chain-off
                          the dependencies are not checked (ADR-0027); its first line says why
  .python-version         the first word is the Python version to test with
  pyproject.toml          requires-python gives the version when .python-version is missing

Settings of the job come from the environment:

  GITHUB_OUTPUT         the file the detect step appends python=... to
  RUNNER_TEMP           where uv, the Python builds and its cache go (default the temporary folder)
  PYTHON_COVERAGE_DIR   the folder of the three coverage files (default RUNNER_TEMP/python-coverage)
  COVERAGE_BRANCH       the branch the files are committed to (default coverage)
  PYTHON_SBOM_DIR       the folder of the SBOM bom.json (default RUNNER_TEMP/python-supply-chain)

Every message is printed as ::notice::, ::warning:: or ::error:: with the tag [python-tests]
([python-supply-chain] for the two supply-chain commands); no token is printed.
"""

import configparser
import importlib.util
import json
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
SUPPLY_CHAIN_TAG = "[python-supply-chain]"
COMMANDS = (
    "detect",
    "run",
    "publish",
    "detect-format",
    "format",
    "detect-supply-chain",
    "supply-chain",
)
OPT_OUT_FILE = ".python-tests-off"
FORMAT_OFF_FILE = ".python-format-off"
SUPPLY_CHAIN_OFF_FILE = ".python-supply-chain-off"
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
# the supply-chain job (ADR-0027): one pip-audit version for every repository
PIP_AUDIT_VERSION = "2.10.1"
SBOM_FOLDER = "python-supply-chain"
SBOM_FILE = "bom.json"
# a line of `uv pip freeze` that names a released version, which pip-audit can look up
PINNED = re.compile(
    r"^([A-Za-z0-9][A-Za-z0-9._-]*)(?:\[[^\]]*\])?==([^\s;@+]+)(?:\+\S+)?$"
)
POETRY_LOCK = "poetry.lock"
RELEASE_NUMBER = re.compile(r"^\d+(\.\d+){1,2}$")
UV_PLATFORM = "uv-x86_64-unknown-linux-gnu"
UV_ARCHIVE = f"{UV_PLATFORM}.tar.gz"
UV_URL = f"https://github.com/astral-sh/uv/releases/download/{UV_VERSION}/{UV_ARCHIVE}"
SHA256_SUFFIX = ".sha256"
# installed only when the project did not install them itself
PYTEST_VERSION = "9.2.0"
COVERAGE_VERSION = "7.18.0"
TEST_TOOLS = (("pytest", PYTEST_VERSION), ("coverage", COVERAGE_VERSION))
# hash-locked install lists, compiled from the .in file beside each (QC-WF-001 criterion 17)
LOCKS = Path(__file__).resolve().parent / "locks"
LOCKED_PIN = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)==")
# what pytest of PYTEST_VERSION requires (its package metadata): an older version that the
# environment already holds is replaced, as a resolving install would have done
PYTEST_MINIMUMS = {
    "exceptiongroup": (1,), "iniconfig": (2,), "packaging": (24,), "pluggy": (1, 6),
    "pygments": (2, 15), "tomli": (2,),
}  # fmt: skip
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
relative_sources = shared.relative_sources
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


_first_line = shared.first_line
tracked_files = shared.tracked_files
root_files = shared.root_files
write_output = shared.write_output


def opt_out_reason(directory: Path, name: str = OPT_OUT_FILE) -> str | None:
    """The reason in an opt-out file, or None when the repository has no such file."""
    return shared.opt_out_reason(directory, name)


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


_require = shared.require
file_sha256 = shared.file_sha256


def published_sha256(path: Path) -> str:
    return shared.published_sha256(path, f"uv {UV_VERSION}")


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


def locked_requirements(name: str) -> list[tuple[str, str]]:
    """The entries of a lock file: each package with its marker and its hashes. A package
    has more than one entry when its version depends on the Python version."""
    entries: list[tuple[str, str]] = []
    for line in (LOCKS / f"{name}.txt").read_text(encoding="utf-8").splitlines():
        found = LOCKED_PIN.match(line)
        if found:
            entries.append((found.group(1), line))
        elif entries and line.strip().startswith("--hash="):
            entries[-1] = (entries[-1][0], entries[-1][1] + "\n" + line)
    return entries


def is_wanted(
    runner: Runner,
    uv: Path,
    directory: Path,
    environment: Mapping[str, str],
    package: str,
    minimums: Mapping[str, tuple[int, ...]],
) -> bool:
    """True when the environment lacks the package, or holds one below its minimum."""
    shown = runner(
        [str(uv), "pip", "show", "--python", str(venv_python(directory)), package],
        cwd=directory,
        env=environment,
        capture=True,
    )
    if shown.returncode != 0:
        return True
    found = re.search(r"^Version: (\d+(?:\.\d+)*)", shown.stdout, re.MULTILINE)
    if found is None or package not in minimums:
        return False
    return tuple(int(part) for part in found[1].split(".")) < minimums[package]


def locked_tool(
    runner: Runner, uv: Path, work: Path, name: str, environment: Mapping[str, str]
) -> Path:
    """Install the hash-locked tool into an environment of its own; return its command."""
    venv = work / f"{name}-venv"
    for command in (
        [str(uv), "venv", "--clear", str(venv)],
        [
            str(uv),
            "pip",
            "install",
            "--python",
            str(venv / "bin" / "python"),
            "--require-hashes",
            "--only-binary",
            ":all:",
            "-r",
            str(LOCKS / f"{name}.txt"),
        ],
    ):
        _require(runner(command, cwd=work, env=environment), f"the install of {name}")
    return venv / "bin" / name


def install_test_tools(
    runner: Runner, uv: Path, directory: Path, environment: Mapping[str, str]
) -> None:
    missing = missing_test_tools(runner, uv, directory, environment)
    if not missing:
        return
    # only what the environment lacks or holds too old, so a usable version the project chose is
    # never replaced; uv leaves out a line whose marker does not fit this machine
    python = str(venv_python(directory))
    # the minimums hold for the pytest installed here; beside a pytest of the project its own
    # dependencies stay as they are
    minimums = PYTEST_MINIMUMS if f"pytest=={PYTEST_VERSION}" in missing else {}
    wanted = [
        entry
        for package, entry in locked_requirements("test-tools")
        if is_wanted(runner, uv, directory, environment, package, minimums)
    ]
    requirements = work_dir() / "test-tools.txt"
    requirements.parent.mkdir(parents=True, exist_ok=True)
    requirements.write_text("\n".join(wanted) + "\n", encoding="utf-8")
    command = [
        str(uv), "pip", "install", "--python", python,
        "--require-hashes", "--no-deps", "--only-binary", ":all:", "-r", str(requirements),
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


def format_command(ruff: Path) -> list[str]:
    """ruff format --check on the repository, by the repository's own ruff configuration."""
    excludes = [
        argument for name in RUFF_EXCLUDES for argument in ("--extend-exclude", name)
    ]
    return [
        str(ruff),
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
    ruff = locked_tool(runner, uv, work, "ruff", job_environment(work))
    checked = runner(format_command(ruff), cwd=directory, env=job_environment(work))
    if checked.returncode != 0:
        raise JobError(
            f"ruff format --check is red (exit code {checked.returncode}); the files are in the "
            f"output above. Run 'ruff format' (ruff {RUFF_VERSION}) and commit the result, or add "
            f"{FORMAT_OFF_FILE} with the reason as its first line."
        )
    return 0


# --- supply chain ---------------------------------------------------------------------------


def sbom_dir() -> Path:
    configured = os.environ.get("PYTHON_SBOM_DIR")
    return Path(configured) if configured else temp_root() / SBOM_FOLDER


def detect_python_supply_chain(runner: Runner, directory: Path) -> Detection:
    """True in a Python project, with or without tests, unless the root opts out."""
    reason = opt_out_reason(directory, SUPPLY_CHAIN_OFF_FILE)
    if reason is not None:
        return Detection(
            False,
            "notice",
            f"not checked: {SUPPLY_CHAIN_OFF_FILE} says '{reason}'.",
        )
    files = tracked_files(runner, directory)
    roots = root_files(files)
    # setup.cfg alone cannot be installed, so it does not make a Python project here
    return Detection(
        any(name in roots for name in (PYPROJECT, SETUP_PY, UV_LOCK, POETRY_LOCK))
        or bool(requirements_of(files))
    )


def detect_supply_chain(runner: Runner, directory: Path) -> int:
    """Write the job output python_supply_chain; the step never fails the scan it belongs to."""
    try:
        detection = detect_python_supply_chain(runner, directory)
    except (JobError, OSError) as error:
        detection = Detection(
            False,
            "warning",
            f"the repository could not be read ({error}); nothing is checked.",
        )
    if detection.message:
        print(f"::{detection.level}::{SUPPLY_CHAIN_TAG} {detection.message}")
    write_output("python_supply_chain", "true" if detection.is_python else "false")
    return 0


def normalized_package(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def locked_packages(path: Path) -> tuple[list[tuple[str, str]], list[str]]:
    """Every released package of a uv.lock or poetry.lock, and the names of the others.

    A lock file holds every extra, group, workspace member and platform, so nothing has to
    be installed or resolved.
    """
    try:
        document = tomllib.loads(path.read_text(encoding="utf-8"))
        pins: list[tuple[str, str]] = []
        others: list[str] = []
        for package in document.get("package", []):
            source = package.get("source") or {}
            kind = source.get("type", "")
            if "editable" in source or "virtual" in source:
                continue  # the project itself and the members of its workspace
            if kind in ("git", "directory", "file", "url") or any(
                key in source for key in ("git", "url", "path", "directory")
            ):
                others.append(str(package["name"]))
            else:
                version = str(package["version"]).split("+")[0]
                pins.append((str(package["name"]), version))
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise JobError(f"{path.name} could not be read ({error}).") from error
    return pins, others


def resolved_packages(
    text: str, directory: Path
) -> tuple[list[tuple[str, str]], list[str]]:
    """The pins of a `uv pip compile` output, and the lines that are no released version."""
    pins: list[tuple[str, str]] = []
    others: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(("#", "--")):
            continue
        line = line.split(" ;")[0].split(" #")[0].rstrip(" \\")
        match = PINNED.match(line)
        if match:
            pins.append((match.group(1), match.group(2)))
            continue
        target = line.removeprefix("-e ").split(" @ ")[-1].rstrip("/")
        if target not in (".", f"file://{directory.as_posix()}", directory.as_posix()):
            others.append(line.split(" @ ")[0])
    return pins, others


def project_inputs(directory: Path, pyproject: Mapping[str, object]) -> list[list[str]]:
    """The `uv pip compile` arguments for what the project files declare, without a lock."""
    project = _table(pyproject, "project")
    groups = list(_table(pyproject, "dependency-groups"))
    group_options = [
        argument for name in groups for argument in ("--group", f"{PYPROJECT}:{name}")
    ]
    if project:
        return [[PYPROJECT, "--all-extras", *group_options]]
    if _table(pyproject, "tool", "poetry", "dependencies"):
        raise JobError(
            f"Poetry's dependencies are read from {POETRY_LOCK}; commit it, or add "
            f"{SUPPLY_CHAIN_OFF_FILE} with the reason as its first line."
        )
    inputs: list[list[str]] = [group_options] if groups else []
    setup_cfg = directory / SETUP_CFG
    if (directory / SETUP_PY).is_file():
        inputs.append([SETUP_PY, "--all-extras"])
    elif setup_cfg.is_file() and "install_requires" in setup_cfg.read_text(
        encoding="utf-8", errors="replace"
    ):
        inputs.append([SETUP_CFG, "--all-extras"])
    return inputs


def compile_command(
    uv: Path, arguments: Sequence[str], version: str, output: Path
) -> list[str]:
    target = ["--python-version", version] if RELEASE_NUMBER.match(version) else []
    return [
        str(uv),
        "pip",
        "compile",
        *arguments,
        "--universal",
        "--no-header",
        "--no-annotate",
        *target,
        "--output-file",
        str(output),
    ]


def dependencies(
    runner: Runner,
    uv: Path,
    directory: Path,
    files: Sequence[str],
    pyproject: Mapping[str, object],
    environment: Mapping[str, str],
) -> tuple[list[tuple[str, str]], list[str]]:
    """Every dependency the repository locks or declares, and those with no release."""
    roots = root_files(files)
    pins: list[tuple[str, str]] = []
    others: list[str] = []
    version = python_version(directory, pyproject)
    inputs: list[list[str]] = []
    if UV_LOCK in roots:
        _require(
            runner([str(uv), "lock", "--check"], cwd=directory, env=environment),
            f"the check that {UV_LOCK} matches {PYPROJECT} (uv lock --check)",
        )
    locks = [name for name in (UV_LOCK, POETRY_LOCK) if name in roots]
    for name in locks:
        found, unreleased = locked_packages(directory / name)
        pins += found
        others += unreleased
    if not locks:
        inputs = project_inputs(directory, pyproject)
    # every requirements file is resolved alone, so no file hides a pin of another
    inputs += [[name] for name in requirements_of(files)]
    output = work_dir() / "resolved.txt"
    for arguments in inputs:
        output.unlink(missing_ok=True)
        what = " ".join(arguments)
        _require(
            runner(
                compile_command(uv, arguments, version, output),
                cwd=directory,
                env=environment,
            ),
            f"the resolution of {what} (uv pip compile)",
        )
        found, unreleased = resolved_packages(
            output.read_text(encoding="utf-8"), directory
        )
        pins += found
        others += unreleased
    return pins, sorted(set(others))


def audit_layers(pins: Sequence[tuple[str, str]]) -> list[list[tuple[str, str]]]:
    """Lists with each package once, because pip-audit refuses two versions in one list."""
    versions: dict[str, set[str]] = {}
    for name, version in pins:
        versions.setdefault(normalized_package(name), set()).add(version)
    depth = max((len(found) for found in versions.values()), default=1)
    return [
        [
            (name, sorted(found)[layer])
            for name, found in sorted(versions.items())
            if layer < len(found)
        ]
        for layer in range(depth)
    ]


def audit_command(pip_audit: Path, requirements: Path, sbom: Path) -> list[str]:
    return [
        str(pip_audit),
        "--requirement",
        str(requirements),
        "--no-deps",
        "--disable-pip",
        "--progress-spinner",
        "off",
        "--format",
        "cyclonedx-json",
        "--output",
        str(sbom),
    ]


def audit(
    runner: Runner,
    uv: Path,
    pins: Sequence[tuple[str, str]],
    environment: Mapping[str, str],
    sbom: Path,
) -> int:
    """Run pip-audit over the layers and write one SBOM; return the worst exit code."""
    work = work_dir()
    merged: dict = {}
    worst = 0
    pip_audit = locked_tool(runner, uv, work, "pip-audit", environment)
    for number, layer in enumerate(audit_layers(pins)):
        requirements = work / f"audit-{number}.txt"
        requirements.write_text(
            "".join(f"{name}=={version}\n" for name, version in layer), encoding="utf-8"
        )
        part = work / f"bom-{number}.json"
        part.unlink(missing_ok=True)
        result = runner(
            audit_command(pip_audit, requirements, part), cwd=work, env=environment
        )
        worst = max(worst, result.returncode)
        if not part.is_file():
            raise JobError(
                f"pip-audit wrote no SBOM (exit code {result.returncode}); the reason is "
                "in the output above."
            )
        document = json.loads(part.read_text(encoding="utf-8"))
        listed = {
            normalized_package(component["name"])
            for component in document.get("components", [])
        }
        for name, version in layer:
            if name not in listed:
                print(
                    f"::warning::{SUPPLY_CHAIN_TAG} not checked and not in the SBOM, because "
                    f"the advisory service does not know it: {name} {version}"
                )
        if not merged:
            merged = document
            continue
        for key in ("components", "vulnerabilities"):
            merged.setdefault(key, []).extend(document.get(key, []))
    sbom.write_text(json.dumps(merged, indent=2), encoding="utf-8")
    return worst


def vulnerable_packages(sbom: Path) -> list[str]:
    """One line per vulnerability of the SBOM: the package, its version and the advisory."""
    try:
        document = json.loads(sbom.read_text(encoding="utf-8"))
        names = {
            component["bom-ref"]: f"{component['name']} {component.get('version', '')}"
            for component in document.get("components", [])
        }
        found = {
            f"{names.get(affected['ref'], affected['ref'])}: {vulnerability['id']}"
            for vulnerability in document.get("vulnerabilities", [])
            for affected in vulnerability.get("affects", [])
        }
        return sorted(found)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return []


def supply_chain(runner: Runner, directory: Path) -> int:
    files = tracked_files(runner, directory)
    pyproject = read_pyproject(directory)
    work = work_dir()
    work.mkdir(parents=True, exist_ok=True)
    uv = install_uv(runner, work)
    environment = job_environment(work)
    output = sbom_dir()
    output.mkdir(parents=True, exist_ok=True)
    sbom = output / SBOM_FILE
    sbom.unlink(missing_ok=True)
    pins, others = dependencies(runner, uv, directory, files, pyproject, environment)
    for name in others:
        print(
            f"::warning::{SUPPLY_CHAIN_TAG} not checked and not in the SBOM, because it "
            f"is no released version: {name}"
        )
    print(
        f"Checking {len(set(pins))} package version(s) with pip-audit {PIP_AUDIT_VERSION} "
        f"and uv {UV_VERSION}."
    )
    returncode = audit(runner, uv, pins, environment, sbom)
    for line in vulnerable_packages(sbom):
        print(f"::error::{SUPPLY_CHAIN_TAG} {line}")
    if returncode != 0:
        raise JobError(
            f"pip-audit is red (exit code {returncode}). Move each package named above to "
            f"a fixed version, or add {SUPPLY_CHAIN_OFF_FILE} with the reason as its "
            "first line."
        )
    listed = len(json.loads(sbom.read_text(encoding="utf-8")).get("components", []))
    print(
        f"::notice::{SUPPLY_CHAIN_TAG} no known vulnerability; the SBOM lists "
        f"{listed} package(s)."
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
    if argv[0] == "detect-supply-chain":
        return detect_supply_chain(runner, directory)
    tag = SUPPLY_CHAIN_TAG if argv[0] == "supply-chain" else TAG
    try:
        if argv[0] == "supply-chain":
            return supply_chain(runner, directory)
        if argv[0] == "run":
            return run(runner, directory)
        if argv[0] == "format":
            return format_check(runner, directory)
        return publish(runner, directory)
    except (JobError, OSError) as error:
        print(f"::error::{tag} {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

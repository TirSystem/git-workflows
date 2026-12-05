"""Steps of the C# jobs of the scoped workflow ci.yml (ADR-0020, MIL-028; ADR-0021, MIL-029).

The jobs check out the repository, fetch this file into shared-scripts/ and run one command
per step:

  csharp_tests_job.py detect    in secret-scan: write the job output csharp=true|false
  csharp_tests_job.py run       in csharp-tests: install the .NET SDK, the .NET and ASP.NET Core
                                runtimes of the target frameworks whose major differs from the
                                SDK's, and dotnet-coverage, run the tests with coverage and write
                                coverage.xml, coverage.md and coverage.svg
  csharp_tests_job.py publish   in csharp-coverage: commit the three files to the root of the
                                coverage branch, and nothing when none of them changed

The coverage files and the publish are shared with the other languages' jobs and live in
coverage_branch.py next to this file; the names this module used before are kept as aliases.
  csharp_tests_job.py detect-format
                                in secret-scan: write the job output csharp_format=true|false
  csharp_tests_job.py format    in csharp-format: install the .NET SDK and run
                                dotnet format --verify-no-changes on the target

A scoped job has no inputs, so the settings of a repository come from files at its root:

  .csharp-tests-off       the repository is not tested or format-checked; its first line says why
  .csharp-format-off      the repository is tested but not format-checked; its first line says why
  .csharp-tests-project   the relative path of the solution or project to test

Settings of the job come from the environment:

  GITHUB_OUTPUT         the file the detect steps append csharp=... and csharp_format=... to
  RUNNER_TEMP           where the SDK and the tool are installed (default the temporary folder)
  CSHARP_COVERAGE_DIR   the folder of the three coverage files (default RUNNER_TEMP/csharp-coverage)
  COVERAGE_BRANCH       the branch the files are committed to (default coverage)

Every message is printed as ::notice::, ::warning:: or ::error:: with the tag [csharp-tests]
([csharp-format] for detect-format and format); no token is printed.
"""

import importlib.util
import json
import os
import re
import shlex
import sys
import tempfile
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING

# The project files are the checked repository's own files, read after a refusal of entity
# declarations (as tools/badges.py does).
from xml.etree import ElementTree  # nosemgrep

TAG = "[csharp-tests]"
FORMAT_TAG = "[csharp-format]"
COMMANDS = ("detect", "run", "publish", "detect-format", "format")
OPT_OUT_FILE = ".csharp-tests-off"
FORMAT_OPT_OUT_FILE = ".csharp-format-off"
PROJECT_FILE = ".csharp-tests-project"
# the fetched scripts and the framework submodule are never part of the checked code
IGNORED_PREFIXES = ("framework/", "shared-scripts/")
SOLUTION_SUFFIXES = (".slnx", ".sln")
PROJECT_SUFFIX = ".csproj"
# net10.0-windows and net10.0-windows10.0.19041.0 both target Windows only
WINDOWS_TARGET = re.compile(r"-windows(\d+(\.\d+)*)?$", re.IGNORECASE)
TARGET_FRAMEWORK_ELEMENTS = ("TargetFramework", "TargetFrameworks")
TEST_SDK_PACKAGE = "Microsoft.NET.Test.Sdk"
ENTITY_DECLARATION = b"<!ENTITY"

# kept equal to the dotnet-sdk-version default of quality-checks-csharp.yml by an offline test
DEFAULT_SDK_VERSION = "10.0.401"
EXACT_VERSION = re.compile(r"^\d+\.\d+\.\d+$")
GLOBAL_JSON = "global.json"
# MSBuild imports these files into every project below them; they often set the target framework
BUILD_FILE_NAMES = ("Directory.Build.props", "Directory.Build.targets")
# net10.0, net8.0 and net10.0-windows10.0.19041.0; not netstandard2.0, netcoreapp3.1 or net48
RUNTIME_TARGET = re.compile(r"^net(\d+)\.(\d+)(-[a-z][a-z0-9.]*)?$", re.IGNORECASE)
# net5.0 is the first framework of the runtime channels; net4.x is the .NET Framework
FIRST_CHANNEL_MAJOR = 5
# a test project of a web app needs ASP.NET Core next to the .NET runtime
RUNTIMES = ("dotnet", "aspnetcore")
DOTNET_INSTALL_URL = "https://dot.net/v1/dotnet-install.sh"
COVERAGE_TOOL = "dotnet-coverage"
COVERAGE_TOOL_VERSION = "18.12.0"
WORK_FOLDER = "csharp-tests"
OUTPUT_FOLDER = "csharp-coverage"

# the C# job keeps the two push attempts of MIL-028
PUSH_ATTEMPTS = 2

SCRIPTS = Path(__file__).resolve().parent


def _load_sibling(name: str) -> ModuleType:
    """Import a script of this folder by its path, so it works wherever the folder is."""
    spec = importlib.util.spec_from_file_location(
        f"csharp_tests_job_{name}", SCRIPTS / f"{name}.py"
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"{name}.py is missing next to csharp_tests_job.py.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


if TYPE_CHECKING:
    import coverage_branch as shared
else:
    shared = _load_sibling("coverage_branch")

# C# keeps its files in the root of the coverage branch, where they have been since ADR-0020
COVERAGE_TARGET = shared.CoverageTarget(
    language="C#",
    folder=shared.ROOT_FOLDER,
    tag=TAG,
    author="csharp-coverage",
    package_label="Assembly",
)

# the names of the shared part that this module and its callers used before MIL-030
JobError = shared.JobError
CommandResult = shared.CommandResult
Runner = shared.Runner
run_command = shared.run_command
PackageCoverage = shared.PackageCoverage
Coverage = shared.Coverage
REPORT_FILE = shared.REPORT_FILE
SUMMARY_FILE = shared.SUMMARY_FILE
BADGE_FILE = shared.BADGE_FILE
COVERAGE_FILES = shared.COVERAGE_FILES
normalized_report = shared.normalized_report
read_report = shared.read_report
percent_text = shared.percent_text
badge_svg = shared.badge_svg
redact = shared.redact


def summary_markdown(coverage: Coverage) -> str:
    """The summary coverage.md of the C# coverage."""
    return shared.summary_markdown(coverage, COVERAGE_TARGET)


def write_coverage_files(report: Path, output: Path) -> Coverage:
    """Write the three coverage files from the raw report and return the coverage."""
    return shared.write_coverage_files(report, output, COVERAGE_TARGET)


@dataclass(frozen=True, slots=True)
class Detection:
    """The answer of the detect step and the message that explains it."""

    is_csharp: bool
    level: str = ""
    message: str = ""


# --- settings -------------------------------------------------------------------------------


def temp_root() -> Path:
    return Path(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir())


def work_dir() -> Path:
    return temp_root() / WORK_FOLDER


def coverage_dir() -> Path:
    configured = os.environ.get("CSHARP_COVERAGE_DIR")
    return Path(configured) if configured else temp_root() / OUTPUT_FOLDER


def _first_line(path: Path) -> str:
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.strip():
            return line.strip()
    return ""


def opt_out_reason(directory: Path, name: str = OPT_OUT_FILE) -> str | None:
    """The reason in the opt-out file, or None when the repository has no such file."""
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


def solutions_of(files: Sequence[str]) -> list[str]:
    return sorted(name for name in files if name.lower().endswith(SOLUTION_SUFFIXES))


def projects_of(files: Sequence[str]) -> list[str]:
    return sorted(name for name in files if name.lower().endswith(PROJECT_SUFFIX))


# --- project files --------------------------------------------------------------------------


def _local_name(tag: str) -> str:
    """The element name without an XML namespace (old project files have one)."""
    return tag.rsplit("}", 1)[-1]


def read_project(path: Path) -> ElementTree.Element | None:
    """The root of a project file, or None when it cannot be read or parsed."""
    try:
        data = path.read_bytes()
        if ENTITY_DECLARATION in data:
            return None
        return ElementTree.fromstring(data)
    except (OSError, ElementTree.ParseError):
        return None


def _element_texts(root: ElementTree.Element, name: str) -> list[str]:
    return [
        (element.text or "").strip()
        for element in root.iter()
        if _local_name(element.tag) == name
    ]


def target_frameworks(root: ElementTree.Element) -> list[str]:
    values: list[str] = []
    for name in TARGET_FRAMEWORK_ELEMENTS:
        for text in _element_texts(root, name):
            values += [part.strip() for part in text.split(";") if part.strip()]
    return values


def is_windows_only(path: Path) -> bool:
    """True when every target framework of the project is a Windows one; unknown counts as False."""
    root = read_project(path)
    if root is None:
        return False
    frameworks = target_frameworks(root)
    return bool(frameworks) and all(
        WINDOWS_TARGET.search(value) for value in frameworks
    )


def is_test_project(path: Path) -> bool:
    """True when the project references the test SDK or says it is a test project."""
    root = read_project(path)
    if root is None:
        return False
    for element in root.iter():
        name = _local_name(element.tag)
        if (
            name == "PackageReference"
            and (element.get("Include") or "").strip() == TEST_SDK_PACKAGE
        ):
            return True
        if name == "IsTestProject" and (element.text or "").strip().lower() == "true":
            return True
    return False


def assembly_name(path: Path) -> str:
    """The AssemblyName of the project, else its file name; an MSBuild expression is not resolved."""
    root = read_project(path)
    names = (
        []
        if root is None
        else [text for text in _element_texts(root, "AssemblyName") if text]
    )
    if names and "$(" not in names[-1]:
        return names[-1]
    return path.stem


# --- detect ---------------------------------------------------------------------------------


def detect_csharp(runner: Runner, directory: Path) -> Detection:
    reason = opt_out_reason(directory)
    if reason is not None:
        return Detection(
            False, "notice", f"not tested: {OPT_OUT_FILE} says '{reason}'."
        )
    files = tracked_files(runner, directory)
    projects = projects_of(files)
    if not solutions_of(files) and not projects:
        return Detection(False)
    if projects and all(is_windows_only(directory / name) for name in projects):
        return Detection(
            False,
            "warning",
            f"every project targets only Windows ({', '.join(projects)}), so nothing is tested on the "
            f"Linux runner; name a portable one in {PROJECT_FILE} or add {OPT_OUT_FILE}.",
        )
    return Detection(True)


def write_output(name: str, value: str) -> None:
    print(f"{name}={value}")
    target = os.environ.get("GITHUB_OUTPUT")
    if target:
        with open(target, "a", encoding="utf-8", newline="\n") as output:
            output.write(f"{name}={value}\n")


def detect(runner: Runner, directory: Path) -> int:
    """Write the job output csharp; the step never fails the scan it belongs to."""
    try:
        detection = detect_csharp(runner, directory)
    except (JobError, OSError) as error:
        detection = Detection(
            False,
            "warning",
            f"the repository could not be read ({error}); nothing is tested.",
        )
    if detection.message:
        print(f"::{detection.level}::{TAG} {detection.message}")
    write_output("csharp", "true" if detection.is_csharp else "false")
    return 0


def detect_format(runner: Runner, directory: Path) -> int:
    """Write the job output csharp_format; the step never fails the scan it belongs to.

    It repeats no message of detect: only the format opt-out file is reported here.
    """
    try:
        is_csharp = detect_csharp(runner, directory).is_csharp
    except (JobError, OSError):
        is_csharp = False
    if is_csharp:
        reason = opt_out_reason(directory, FORMAT_OPT_OUT_FILE)
        if reason is not None:
            print(
                f"::notice::{FORMAT_TAG} not checked: {FORMAT_OPT_OUT_FILE} says '{reason}'."
            )
            is_csharp = False
    write_output("csharp_format", "true" if is_csharp else "false")
    return 0


# --- run ------------------------------------------------------------------------------------


def _relative_inside(text: str) -> bool:
    path = Path(text)
    return (
        bool(text)
        and not path.is_absolute()
        and not text.startswith(("/", "\\"))
        and ".." not in path.parts
    )


def configured_target(directory: Path) -> str | None:
    path = directory / PROJECT_FILE
    if not path.is_file():
        return None
    target = _first_line(path)
    if not _relative_inside(target):
        raise JobError(
            f"{PROJECT_FILE} must name a relative path inside the repository, not '{target}'."
        )
    if not (directory / target).exists():
        raise JobError(f"{PROJECT_FILE} names '{target}', which does not exist.")
    return target


def choose_target(directory: Path, files: Sequence[str]) -> str:
    """The solution or project to test: the configured one, the only solution or the only project."""
    configured = configured_target(directory)
    if configured is not None:
        return configured
    candidates = solutions_of(files) or projects_of(files)
    if len(candidates) == 1:
        return candidates[0]
    found = ", ".join(candidates) if candidates else "none"
    raise JobError(
        f"no single solution or project to test (candidates: {found}); name one in {PROJECT_FILE}."
    )


def sdk_version(directory: Path) -> str:
    """The exact SDK version of global.json, else the default."""
    path = directory / GLOBAL_JSON
    if not path.is_file():
        return DEFAULT_SDK_VERSION
    try:
        document = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        print(
            f"::warning::{TAG} {GLOBAL_JSON} cannot be read; the SDK {DEFAULT_SDK_VERSION} is used."
        )
        return DEFAULT_SDK_VERSION
    sdk = document.get("sdk") if isinstance(document, dict) else None
    version = sdk.get("version") if isinstance(sdk, dict) else None
    if isinstance(version, str) and EXACT_VERSION.match(version.strip()):
        return version.strip()
    print(
        f"::notice::{TAG} {GLOBAL_JSON} has no exact sdk.version; the SDK {DEFAULT_SDK_VERSION} is used."
    )
    return DEFAULT_SDK_VERSION


def coverage_settings(assemblies: Sequence[str]) -> str:
    """A dotnet-coverage settings file that leaves the test assemblies out of the report."""
    lines = [
        '<?xml version="1.0" encoding="utf-8"?>',
        "<Configuration>",
        "  <CodeCoverage>",
    ]
    if assemblies:
        lines += ["    <ModulePaths>", "      <Exclude>"]
        for name in sorted(set(assemblies)):
            pattern = _xml_escape(rf".*[\\/]{re.escape(name)}\.dll$")
            lines.append(f"        <ModulePath>{pattern}</ModulePath>")
        lines += ["      </Exclude>", "    </ModulePaths>"]
    lines += ["  </CodeCoverage>", "</Configuration>"]
    return "\n".join(lines) + "\n"


def _xml_escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def excluded_assemblies(directory: Path, files: Sequence[str]) -> list[str]:
    return sorted(
        assembly_name(directory / name)
        for name in projects_of(files)
        if is_test_project(directory / name)
    )


def dotnet_environment(sdk_dir: Path) -> dict[str, str]:
    """The environment with the installed SDK first on PATH."""
    environment = dict(os.environ)
    environment["DOTNET_ROOT"] = str(sdk_dir)
    environment["PATH"] = f"{sdk_dir}{os.pathsep}{environment.get('PATH', '')}"
    environment["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"
    environment["DOTNET_NOLOGO"] = "1"
    return environment


def _require(result: CommandResult, what: str) -> None:
    if result.returncode != 0:
        raise JobError(f"{what} failed (exit code {result.returncode}).")


def _sdk_major(version: str) -> int:
    return int(version.split(".", 1)[0])


def _channel_of(framework: str) -> tuple[int, int] | None:
    match = RUNTIME_TARGET.match(framework)
    if match is None or int(match.group(1)) < FIRST_CHANNEL_MAJOR:
        return None
    return int(match.group(1)), int(match.group(2))


def _framework_files(files: Sequence[str]) -> list[str]:
    return [
        name
        for name in files
        if name.lower().endswith(PROJECT_SUFFIX) or Path(name).name in BUILD_FILE_NAMES
    ]


def runtime_channels(directory: Path, files: Sequence[str], version: str) -> list[str]:
    """The runtime channels (major.minor) the projects target besides the SDK's own major."""
    channels: set[tuple[int, int]] = set()
    for name in _framework_files(files):
        root = read_project(directory / name)
        if root is None:
            continue
        for framework in target_frameworks(root):
            channel = _channel_of(framework)
            if channel is not None and channel[0] != _sdk_major(version):
                channels.add(channel)
    return [f"{major}.{minor}" for major, minor in sorted(channels)]


def download_installer(runner: Runner, work: Path) -> Path:
    script = work / "dotnet-install.sh"
    _require(
        runner(["curl", "-fsSL", DOTNET_INSTALL_URL, "-o", str(script)]),
        "the download of dotnet-install.sh",
    )
    return script


def install_sdk(runner: Runner, script: Path, version: str, work: Path) -> Path:
    sdk_dir = work / "dotnet"
    _require(
        runner(
            [
                "bash",
                str(script),
                "--version",
                version,
                "--install-dir",
                str(sdk_dir),
                "--no-path",
            ]
        ),
        f"the install of the .NET SDK {version}",
    )
    return sdk_dir


def install_runtimes(
    runner: Runner, script: Path, sdk_dir: Path, channels: Sequence[str]
) -> None:
    """Install the .NET and ASP.NET Core runtime of each channel next to the SDK."""
    for channel in channels:
        for runtime in RUNTIMES:
            command = [
                "bash", str(script), "--runtime", runtime, "--channel", channel,
                "--install-dir", str(sdk_dir), "--no-path",
            ]  # fmt: skip
            _require(runner(command), f"the install of the {runtime} runtime {channel}")


def install_coverage_tool(runner: Runner, sdk_dir: Path, work: Path) -> Path:
    tool_dir = work / "tools"
    command = [
        str(sdk_dir / "dotnet"), "tool", "install", COVERAGE_TOOL,
        "--version", COVERAGE_TOOL_VERSION, "--tool-path", str(tool_dir),
    ]  # fmt: skip
    _require(
        runner(command, env=dotnet_environment(sdk_dir)),
        f"the install of {COVERAGE_TOOL} {COVERAGE_TOOL_VERSION}",
    )
    return tool_dir / COVERAGE_TOOL


def collect_command(tool: Path, target: str, report: Path, settings: Path) -> list[str]:
    return [
        str(tool), "collect", f"dotnet test {shlex.quote(target)} --nologo",
        "-f", "cobertura", "-o", str(report), "--settings", str(settings),
    ]  # fmt: skip


def run(runner: Runner, directory: Path) -> int:
    files = tracked_files(runner, directory)
    target = choose_target(directory, files)
    version = sdk_version(directory)
    work = work_dir()
    work.mkdir(parents=True, exist_ok=True)
    script = download_installer(runner, work)
    sdk_dir = install_sdk(runner, script, version, work)
    channels = runtime_channels(directory, files, version)
    install_runtimes(runner, script, sdk_dir, channels)
    tool = install_coverage_tool(runner, sdk_dir, work)
    settings = work / "coverage.settings.xml"
    settings.write_text(
        coverage_settings(excluded_assemblies(directory, files)),
        encoding="utf-8",
        newline="\n",
    )
    report = work / "coverage.cobertura.xml"
    report.unlink(missing_ok=True)
    if channels:
        print(
            f"Installed the {' and '.join(RUNTIMES)} runtimes {', '.join(channels)} "
            "for the target frameworks."
        )
    print(
        f"Testing {target} with the .NET SDK {version} and {COVERAGE_TOOL} {COVERAGE_TOOL_VERSION}."
    )
    result = runner(
        collect_command(tool, target, report, settings),
        cwd=directory,
        env=dotnet_environment(sdk_dir),
    )
    if result.returncode != 0:
        raise JobError(
            f"the build or a test of '{target}' failed (exit code {result.returncode})."
        )
    if not report.is_file():
        raise JobError(
            f"the tests of '{target}' passed but {COVERAGE_TOOL} wrote no report."
        )
    coverage = write_coverage_files(report, coverage_dir())
    print(
        f"::notice::{TAG} line coverage of '{target}': {coverage.covered} of {coverage.valid} lines "
        f"({coverage.percent}%); there is no minimum."
    )
    return 0


def format_command(sdk_dir: Path, target: str) -> list[str]:
    return [str(sdk_dir / "dotnet"), "format", target, "--verify-no-changes"]


def check_format(runner: Runner, directory: Path) -> int:
    """Fail when dotnet format would change a file of the target (ADR-0021)."""
    files = tracked_files(runner, directory)
    target = choose_target(directory, files)
    version = sdk_version(directory)
    work = work_dir()
    work.mkdir(parents=True, exist_ok=True)
    script = download_installer(runner, work)
    sdk_dir = install_sdk(runner, script, version, work)
    print(f"Checking the formatting of {target} with the .NET SDK {version}.")
    result = runner(
        format_command(sdk_dir, target),
        cwd=directory,
        env=dotnet_environment(sdk_dir),
    )
    if result.returncode != 0:
        raise JobError(
            f"'{target}' is not formatted as its .editorconfig asks (exit code "
            f"{result.returncode}); the files and lines are in the output above. Run "
            f"'dotnet format {target}' and commit the result."
        )
    print(f"::notice::{FORMAT_TAG} '{target}' is formatted as its .editorconfig asks.")
    return 0


# --- publish --------------------------------------------------------------------------------


def publish(runner: Runner, directory: Path) -> int:
    return shared.publish(
        runner, directory, coverage_dir(), COVERAGE_TARGET, attempts=PUSH_ATTEMPTS
    )


# --- entry point ----------------------------------------------------------------------------


def main(argv: list[str], runner: Runner = run_command) -> int:
    if len(argv) != 1 or argv[0] not in COMMANDS:
        print(
            f"::error::[configuration] usage: csharp_tests_job.py {'|'.join(COMMANDS)}"
        )
        return 1
    directory = Path.cwd()
    if argv[0] == "detect":
        return detect(runner, directory)
    if argv[0] == "detect-format":
        return detect_format(runner, directory)
    if argv[0] == "format":
        try:
            return check_format(runner, directory)
        except (JobError, OSError) as error:
            print(f"::error::{FORMAT_TAG} {error}")
            return 1
    try:
        return (
            run(runner, directory) if argv[0] == "run" else publish(runner, directory)
        )
    except (JobError, OSError) as error:
        print(f"::error::{TAG} {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

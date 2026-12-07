"""Steps of the Rust jobs of the scoped workflow ci.yml (ADR-0026, MIL-032).

The jobs check out the repository, fetch this file into shared-scripts/ and run one command
per step:

  rust_tests_job.py detect          in secret-scan: write the job output rust=true|false
  rust_tests_job.py detect-format   in secret-scan: write the job output rust_format=true|false
  rust_tests_job.py format          in rust-format: install the toolchain and run
                                    cargo fmt --all --check
  rust_tests_job.py run             in rust-tests: install the toolchain and cargo-llvm-cov, run the
                                    tests with coverage and write coverage.xml, coverage.md and
                                    coverage.svg
  rust_tests_job.py publish         in rust-coverage: commit the three files to the folder rust/ of
                                    the coverage branch, and nothing when none of them changed

The coverage files and the publish are shared with the other languages' jobs and live in
coverage_branch.py next to this file.

A scoped job has no inputs, so the settings of a repository come from files at its root:

  Cargo.toml            the project, a package or a workspace
  .rust-tests-off       the repository is not formatted-checked and not tested; its first line says why
  .rust-format-off      the repository is not format-checked; its first line says why
  rust-toolchain.toml   the channel of its [toolchain] is the toolchain (or the file rust-toolchain)

Settings of the job come from the environment:

  GITHUB_OUTPUT       the file the detect steps append to
  RUNNER_TEMP         where rustup, cargo and the downloads go (default the temporary folder)
  RUST_COVERAGE_DIR   the folder of the three coverage files (default RUNNER_TEMP/rust-coverage)
  COVERAGE_BRANCH     the branch the files are committed to (default coverage)

Every message is printed as ::notice::, ::warning:: or ::error:: with the tag [rust-tests];
no token is printed.
"""

import importlib.util
import os
import re
import sys
import tempfile
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING

TAG = "[rust-tests]"
COMMANDS = ("detect", "detect-format", "format", "run", "publish")
OPT_OUT_FILE = ".rust-tests-off"
FORMAT_OFF_FILE = ".rust-format-off"
CARGO_TOML = "Cargo.toml"
CARGO_LOCK = "Cargo.lock"
TOOLCHAIN_FILES = ("rust-toolchain.toml", "rust-toolchain")

# the tools of the jobs; they move in a release, never silently
RUSTUP_VERSION = "1.29.3"
RUSTUP_TARGET = "x86_64-unknown-linux-gnu"
RUSTUP_INIT = "rustup-init"
RUSTUP_URL = f"https://static.rust-lang.org/rustup/archive/{RUSTUP_VERSION}/{RUSTUP_TARGET}/{RUSTUP_INIT}"
SHA256_SUFFIX = ".sha256"
DEFAULT_TOOLCHAIN = "1.100.1"
COMPONENTS = ("llvm-tools", "rustfmt")
LLVM_COV_VERSION = "0.9.4"
# a toolchain name for rustup (stable, 1.100.1, nightly-2026-01-01); never an option
TOOLCHAIN_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

WORK_FOLDER = "rust-tests"
OUTPUT_FOLDER = "rust-coverage"
RUSTUP_FOLDER = "rustup"
CARGO_FOLDER = "cargo"
RAW_REPORT = "coverage.raw.xml"
SOURCE_REPORT = "coverage.source.xml"
# the test, bench and example sources are not the code that is measured
IGNORED_SOURCES = r"(^|/)(tests?|benches|examples)/"

SCRIPTS = Path(__file__).resolve().parent


def _load_sibling(name: str) -> ModuleType:
    """Import a script of this folder by its path, so it works wherever the folder is."""
    spec = importlib.util.spec_from_file_location(
        f"rust_tests_job_{name}", SCRIPTS / f"{name}.py"
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"{name}.py is missing next to rust_tests_job.py.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


if TYPE_CHECKING:
    import coverage_branch as shared
else:
    shared = _load_sibling("coverage_branch")

COVERAGE_TARGET = shared.CoverageTarget(
    language="Rust",
    folder="rust",
    tag=TAG,
    author="rust-coverage",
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
require = shared.require


@dataclass(frozen=True, slots=True)
class Detection:
    """The answer of a detect step and the message that explains it."""

    is_rust: bool
    level: str = ""
    message: str = ""


# --- settings -------------------------------------------------------------------------------


def temp_root() -> Path:
    return Path(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir())


def work_dir() -> Path:
    return temp_root() / WORK_FOLDER


def coverage_dir() -> Path:
    configured = os.environ.get("RUST_COVERAGE_DIR")
    return Path(configured) if configured else temp_root() / OUTPUT_FOLDER


# --- detect ---------------------------------------------------------------------------------


def detect_rust(runner: Runner, directory: Path) -> Detection:
    reason = shared.opt_out_reason(directory, OPT_OUT_FILE)
    if reason is not None:
        return Detection(
            False, "notice", f"not tested: {OPT_OUT_FILE} says '{reason}'."
        )
    return Detection(CARGO_TOML in root_files(tracked_files(runner, directory)))


def detect_rust_format(runner: Runner, directory: Path) -> Detection:
    """True where rust-tests runs, unless the root has .rust-format-off."""
    detection = detect_rust(runner, directory)
    if not detection.is_rust:
        # not a Cargo project, or .rust-tests-off already said why
        return detection
    reason = shared.opt_out_reason(directory, FORMAT_OFF_FILE)
    if reason is not None:
        return Detection(
            False,
            "notice",
            f"not format-checked: {FORMAT_OFF_FILE} says '{reason}'.",
        )
    return Detection(True)


def _detect_step(runner: Runner, directory: Path, output: str, check, what: str) -> int:
    """Write one job output; a step never fails the scan it belongs to."""
    try:
        detection = check(runner, directory)
    except (JobError, OSError) as error:
        detection = Detection(
            False,
            "warning",
            f"the repository could not be read ({error}); nothing is {what}.",
        )
    if detection.message:
        print(f"::{detection.level}::{TAG} {detection.message}")
    write_output(output, "true" if detection.is_rust else "false")
    return 0


def detect(runner: Runner, directory: Path) -> int:
    return _detect_step(runner, directory, "rust", detect_rust, "tested")


def detect_format(runner: Runner, directory: Path) -> int:
    return _detect_step(
        runner, directory, "rust_format", detect_rust_format, "format-checked"
    )


# --- toolchain ------------------------------------------------------------------------------


def toolchain_channel(directory: Path) -> str:
    """The toolchain of the repository's toolchain file, else the pinned default."""
    for name in TOOLCHAIN_FILES:
        path = directory / name
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        channel = ""
        if "[toolchain]" in text:
            try:
                channel = str(
                    tomllib.loads(text).get("toolchain", {}).get("channel", "")
                )
            except tomllib.TOMLDecodeError as error:
                raise JobError(f"{name} is not valid TOML ({error}).") from error
        else:
            words = text.split()
            channel = words[0] if words else ""
        if not channel:
            continue
        if not TOOLCHAIN_NAME.match(channel):
            raise JobError(
                f"{name} names the toolchain '{channel}', which is not a toolchain name."
            )
        return channel
    return DEFAULT_TOOLCHAIN


def tool_environment(work: Path, channel: str) -> dict[str, str]:
    """The environment of rustup and cargo: their files in work, the chosen toolchain."""
    environment = dict(os.environ)
    cargo_bin = work / CARGO_FOLDER / "bin"
    environment["RUSTUP_HOME"] = str(work / RUSTUP_FOLDER)
    environment["CARGO_HOME"] = str(work / CARGO_FOLDER)
    environment["RUSTUP_TOOLCHAIN"] = channel
    environment["PATH"] = f"{cargo_bin}{os.pathsep}{environment.get('PATH', '')}"
    return environment


def install_rustup(runner: Runner, work: Path, environment: Mapping[str, str]) -> None:
    """Download rustup-init, check it against its published SHA-256 and run it."""
    binary = work / RUSTUP_INIT
    checksum = work / f"{RUSTUP_INIT}{SHA256_SUFFIX}"
    for url, path in ((RUSTUP_URL, binary), (f"{RUSTUP_URL}{SHA256_SUFFIX}", checksum)):
        require(
            runner(["curl", "-fsSL", url, "-o", str(path)]),
            f"the download of {path.name}",
        )
    if shared.file_sha256(binary) != shared.published_sha256(
        checksum, f"rustup {RUSTUP_VERSION}"
    ):
        raise JobError(
            f"the SHA-256 of {RUSTUP_INIT} does not match its release {RUSTUP_VERSION}; "
            "nothing is run."
        )
    binary.chmod(0o755)
    require(
        runner(
            [
                str(binary), "-y", "--no-modify-path", "--profile", "minimal",
                "--default-toolchain", "none",
            ],
            env=environment,
        ),
        f"the install of rustup {RUSTUP_VERSION}",
    )  # fmt: skip


def install_toolchain(
    runner: Runner, work: Path, channel: str, environment: Mapping[str, str]
) -> None:
    components = [argument for name in COMPONENTS for argument in ("--component", name)]
    rustup = work / CARGO_FOLDER / "bin" / "rustup"
    require(
        runner(
            [
                str(rustup), "toolchain", "install", channel, "--profile", "minimal",
                "--no-self-update", *components,
            ],
            env=environment,
        ),
        f"the install of the toolchain {channel}",
    )  # fmt: skip


def prepare_toolchain(
    runner: Runner, directory: Path
) -> tuple[Path, str, dict[str, str]]:
    """Install rustup and the toolchain; return the work folder, the channel and the environment."""
    channel = toolchain_channel(directory)
    work = work_dir()
    work.mkdir(parents=True, exist_ok=True)
    environment = tool_environment(work, channel)
    install_rustup(runner, work, environment)
    install_toolchain(runner, work, channel, environment)
    return work, channel, environment


# --- format ---------------------------------------------------------------------------------


def format_command(cargo: Path) -> list[str]:
    return [str(cargo), "fmt", "--all", "--check"]


def format_check(runner: Runner, directory: Path) -> int:
    work, channel, environment = prepare_toolchain(runner, directory)
    cargo = work / CARGO_FOLDER / "bin" / "cargo"
    print(f"Checking the formatting with rustfmt of the toolchain {channel}.")
    checked = runner(format_command(cargo), cwd=directory, env=environment)
    if checked.returncode != 0:
        raise JobError(
            f"cargo fmt --check is red (exit code {checked.returncode}); the files are in the "
            f"output above. Run 'cargo fmt' (toolchain {channel}) and commit the result, or add "
            f"{FORMAT_OFF_FILE} with the reason as its first line."
        )
    return 0


# --- run ------------------------------------------------------------------------------------


def install_llvm_cov_command(cargo: Path) -> list[str]:
    return [
        str(cargo), "install", "cargo-llvm-cov", "--locked", "--version", LLVM_COV_VERSION,
    ]  # fmt: skip


def llvm_cov_command(cargo: Path, report: Path, locked: bool) -> list[str]:
    return [
        str(cargo), "llvm-cov", "--workspace", *(["--locked"] if locked else []),
        "--ignore-filename-regex", IGNORED_SOURCES, "--cobertura", "--output-path", str(report),
    ]  # fmt: skip


def run(runner: Runner, directory: Path) -> int:
    locked = CARGO_LOCK in root_files(tracked_files(runner, directory))
    work, channel, environment = prepare_toolchain(runner, directory)
    cargo = work / CARGO_FOLDER / "bin" / "cargo"
    require(
        runner(install_llvm_cov_command(cargo), env=environment),
        f"the install of cargo-llvm-cov {LLVM_COV_VERSION}",
    )
    print(
        f"Testing with the toolchain {channel} and cargo-llvm-cov {LLVM_COV_VERSION}."
    )
    raw = work / RAW_REPORT
    raw.unlink(missing_ok=True)
    tested = runner(
        llvm_cov_command(cargo, raw, locked), cwd=directory, env=environment
    )
    if tested.returncode != 0:
        raise JobError(
            f"the build or a test failed (exit code {tested.returncode}); the failing tests are "
            "named in the summary of cargo test above."
        )
    if not raw.is_file():
        raise JobError("the tests passed but cargo llvm-cov wrote no report.")
    report = work / SOURCE_REPORT
    report.write_bytes(relative_sources(raw.read_bytes(), directory))
    coverage = shared.write_coverage_files(report, coverage_dir(), COVERAGE_TARGET)
    print(
        f"::notice::{TAG} line coverage: {coverage.covered} of {coverage.valid} lines "
        f"({coverage.percent}%); there is no minimum."
    )
    return 0


# --- publish --------------------------------------------------------------------------------


def publish(runner: Runner, directory: Path) -> int:
    return shared.publish(runner, directory, coverage_dir(), COVERAGE_TARGET)


# --- entry point ----------------------------------------------------------------------------


def main(argv: list[str], runner: Runner = run_command) -> int:
    if len(argv) != 1 or argv[0] not in COMMANDS:
        print(f"::error::[configuration] usage: rust_tests_job.py {'|'.join(COMMANDS)}")
        return 1
    directory = Path.cwd()
    if argv[0] == "detect":
        return detect(runner, directory)
    if argv[0] == "detect-format":
        return detect_format(runner, directory)
    try:
        if argv[0] == "format":
            return format_check(runner, directory)
        if argv[0] == "run":
            return run(runner, directory)
        return publish(runner, directory)
    except (JobError, OSError) as error:
        print(f"::error::{TAG} {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

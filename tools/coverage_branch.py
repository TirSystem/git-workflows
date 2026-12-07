"""The coverage files of a test job and their publish to the branch coverage (MIL-030).

Every language's test job of the scoped workflow ci.yml (C# in ADR-0020, Python, C and C++,
and Rust later) uses this module for the part that does not depend on the language:

  write_coverage_files   write coverage.xml (the Cobertura report, normalised so the same
                         coverage gives the same bytes), coverage.md (the summary) and
                         coverage.svg (the badge of tools/badges.py)
  publish                commit the three files to one folder of the coverage branch and push

The branch holds one set of the three files per language: C# in its root, where they have been
since ADR-0020, and every other language in a folder of its own (python/, cpp/, rust/). A publish
adds or replaces the three files of its own folder and leaves every other file as it is, so two
jobs of different languages may publish in the same run; a push rejected because the branch moved
is fetched again, the files are applied on top and the push is retried a bounded number of times.

COVERAGE_BRANCH in the environment names the branch (default coverage). No token is printed.
"""

import hashlib
import html
import importlib.util
import os
import re
import shutil
import subprocess
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from types import ModuleType
from typing import Protocol

# The coverage report is the checked repository's own file, read after tools/badges.py has
# refused entity declarations in it.
from xml.etree import ElementTree  # nosemgrep

REPORT_FILE = "coverage.xml"
SUMMARY_FILE = "coverage.md"
BADGE_FILE = "coverage.svg"
COVERAGE_FILES = (REPORT_FILE, SUMMARY_FILE, BADGE_FILE)
BADGE_LABEL = "coverage"
# Two parts of a report change when the coverage does not: the root timestamp, and the
# order of the <package> elements, because the test projects run in parallel.
REPORT_TIMESTAMP = re.compile(rb'(<coverage\b[^>]*?\stimestamp=")[^"]*(")')
# an attribute value may hold ">", so a start tag is read one quoted value at a time
_TAG_BODY = rb"""(?:[^>"']|"[^"]*"|'[^']*')*"""
REPORT_PACKAGES = re.compile(
    rb"(<packages(?:\s" + _TAG_BODY + rb")?(?<!/)>)(.*?)(</packages>)", re.DOTALL
)
REPORT_PACKAGE = re.compile(
    rb"<package\b(" + _TAG_BODY + rb")(?:/>|>.*?</package>)", re.DOTALL
)
SOURCE_ELEMENT = re.compile(rb"<source>([^<]*)</source>")
PACKAGE_NAME = re.compile(rb"""\sname=(?:"([^"]*)"|'([^']*)')""")

DEFAULT_COVERAGE_BRANCH = "coverage"
REFUSED_BRANCHES = ("main", "master", "HEAD", "")
ROOT_FOLDER = ""
# the folder of one language on the branch: one lower-case path segment
LANGUAGE_FOLDER = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
# Each rejected push means another job has published in between, and each job publishes once,
# so one attempt per language that may publish in the same run (four) and one to spare.
DEFAULT_PUSH_ATTEMPTS = 5
# git diff --quiet exits 1 when there is a difference
DIFFERENCE_FOUND = 1
# git ls-remote --exit-code exits 2 when the remote has no such ref
REF_NOT_FOUND = 2
CREDENTIALS_IN_URL = re.compile(r"://[^/@\s]+@")

SCRIPTS = Path(__file__).resolve().parent


def _load_sibling(name: str) -> ModuleType:
    """Import a script of this folder by its path, so it works wherever the folder is."""
    spec = importlib.util.spec_from_file_location(
        f"coverage_branch_{name}", SCRIPTS / f"{name}.py"
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"{name}.py is missing next to coverage_branch.py.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


badges = _load_sibling("badges")


class JobError(RuntimeError):
    """A failure of a step; the message is printed as an ::error:: and the step is red."""


@dataclass(frozen=True, slots=True)
class CommandResult:
    """The exit code and, when captured, the output of a command."""

    returncode: int
    stdout: str = ""
    stderr: str = ""


class Runner(Protocol):
    """Runs one command; every subprocess of a job goes through it."""

    def __call__(
        self,
        command: Sequence[str],
        *,
        cwd: Path | None = None,
        env: Mapping[str, str] | None = None,
        capture: bool = False,
    ) -> CommandResult: ...


def run_command(
    command: Sequence[str],
    *,
    cwd: Path | None = None,
    env: Mapping[str, str] | None = None,
    capture: bool = False,
) -> CommandResult:
    """Run a command without a shell; the output goes to the log unless it is captured."""
    completed = subprocess.run(  # nosemgrep
        list(command),
        cwd=cwd,
        env=None if env is None else dict(env),
        text=True,
        capture_output=capture,
        check=False,
    )
    return CommandResult(
        completed.returncode, completed.stdout or "", completed.stderr or ""
    )


@dataclass(frozen=True, slots=True)
class PackageCoverage:
    """The line coverage of one package (an assembly, a Python package) of the report."""

    name: str
    covered: int
    valid: int


@dataclass(frozen=True, slots=True)
class Coverage:
    """The line coverage of the whole report and of each package."""

    covered: int
    valid: int
    percent: int
    packages: tuple[PackageCoverage, ...]


@dataclass(frozen=True, slots=True)
class CoverageTarget:
    """Where and as whom one language's job publishes its coverage.

    language is the name in the summary heading and the commit message ("C#"), folder the
    folder on the branch ("" for the root, "python"), tag the log prefix ("[csharp-tests]"),
    author the commit name ("csharp-coverage") and package_label the heading of the first
    column of the summary ("Assembly").
    """

    language: str
    folder: str
    tag: str
    author: str
    package_label: str

    def __post_init__(self) -> None:
        if self.folder != ROOT_FOLDER and not LANGUAGE_FOLDER.match(self.folder):
            raise ValueError(
                f"the coverage folder '{self.folder}' must be empty or one lower-case name."
            )

    @property
    def commit_message(self) -> str:
        return f"Update the {self.language} coverage [skip ci]"

    @property
    def email(self) -> str:
        return f"{self.author}@invalid"

    @property
    def paths(self) -> tuple[str, ...]:
        """The paths of the three files on the branch."""
        return tuple(branch_path(self.folder, name) for name in COVERAGE_FILES)


# the fetched scripts and the framework submodule are never part of the checked code
IGNORED_PREFIXES = ("framework/", "shared-scripts/")


def first_line(path: Path) -> str:
    """The first line of a file that is not blank, stripped."""
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.strip():
            return line.strip()
    return ""


def opt_out_reason(directory: Path, name: str) -> str | None:
    """The reason in an opt-out file, or None when the repository has no such file."""
    path = directory / name
    if not path.is_file():
        return None
    return first_line(path) or "no reason given"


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


def write_output(name: str, value: str) -> None:
    """Print a job output and append it to the file GITHUB_OUTPUT names, when it is set."""
    print(f"{name}={value}")
    target = os.environ.get("GITHUB_OUTPUT")
    if target:
        with open(target, "a", encoding="utf-8", newline="\n") as output:
            output.write(f"{name}={value}\n")


SHA256_HEX = re.compile(r"^[0-9a-f]{64}$")


def require(result: CommandResult, what: str) -> None:
    """Raise a JobError that names the step when a command did not succeed."""
    if result.returncode != 0:
        raise JobError(f"{what} failed (exit code {result.returncode}).")


def published_sha256(path: Path, subject: str) -> str:
    """The SHA-256 a release publishes in a checksum file (the first word of the file)."""
    words = path.read_text(encoding="utf-8", errors="replace").split()
    digest = words[0].lower() if words else ""
    if not SHA256_HEX.match(digest):
        raise JobError(f"the checksum file of {subject} holds no SHA-256.")
    return digest


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def branch_path(folder: str, name: str) -> str:
    return f"{folder}/{name}" if folder else name


# --- the report, the summary and the badge --------------------------------------------------


def _package_name(package: re.Match[bytes]) -> bytes:
    name = PACKAGE_NAME.search(package.group(1))
    if name is None:
        return b""
    return name.group(1) if name.group(1) is not None else name.group(2)


def _sorted_packages(packages: re.Match[bytes]) -> bytes:
    # each block keeps the text before it (its indentation), so the layout is unchanged
    body = packages.group(2)
    blocks: list[tuple[bytes, bytes]] = []
    start = 0
    for package in REPORT_PACKAGE.finditer(body):
        blocks.append((_package_name(package), body[start : package.end()]))
        start = package.end()
    ordered = sorted(blocks, key=lambda block: block[0])
    return b"".join(
        (
            packages.group(1),
            *(text for _, text in ordered),
            body[start:],
            packages.group(3),
        )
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


def normalized_report(data: bytes) -> bytes:
    """The report with its root timestamp set to 0 and its packages in order of name.

    The same coverage then gives the same bytes; everything else in the report is kept.
    """
    stamped = REPORT_TIMESTAMP.sub(rb"\g<1>0\g<2>", data, count=1)
    return REPORT_PACKAGES.sub(_sorted_packages, stamped)


def _package_coverage(package: ElementTree.Element) -> PackageCoverage:
    # a line can be listed by several classes of one file (partial classes); count it once
    hits: dict[tuple[str, str], bool] = {}
    for cls in package.iter("class"):
        filename = cls.get("filename", "")
        for lines in cls.findall("lines"):
            for line in lines.findall("line"):
                key = (filename, line.get("number", ""))
                hits[key] = hits.get(key, False) or int(line.get("hits", "0") or 0) > 0
    return PackageCoverage(package.get("name", ""), sum(hits.values()), len(hits))


def read_report(path: Path) -> Coverage:
    """The coverage of a Cobertura report; the total is the one badges.py reads."""
    try:
        percent: int = badges.read_coverage(path)
    except badges.ConfigurationError as error:
        raise JobError(str(error)) from error
    root = ElementTree.fromstring(path.read_bytes())
    covered, valid = root.get("lines-covered"), root.get("lines-valid")
    if covered is None or valid is None:
        raise JobError(
            f"the report '{path.as_posix()}' has no lines-covered and lines-valid."
        )
    packages = sorted(
        (_package_coverage(package) for package in root.iter("package")),
        key=lambda item: item.name,
    )
    return Coverage(int(covered), int(valid), percent, tuple(packages))


def percent_text(covered: int, valid: int) -> str:
    """The rounded percentage of covered lines, or n/a when there is no line."""
    if valid == 0:
        return "n/a"
    fraction = Decimal(covered) * 100 / Decimal(valid)
    return f"{int(fraction.quantize(Decimal(1), rounding=ROUND_HALF_UP))}%"


def _cell(text: str) -> str:
    return text.replace("|", "\\|")


def summary_markdown(coverage: Coverage, target: CoverageTarget) -> str:
    """The summary coverage.md: the total and one row per package."""
    lines = [
        f"# {target.language} coverage",
        "",
        f"Line coverage: **{coverage.percent}%** ({coverage.covered} of {coverage.valid} lines).",
        "",
        f"| {target.package_label} | Lines covered | Lines valid | Coverage |",
        "| --- | ---: | ---: | ---: |",
    ]
    lines += [
        f"| {_cell(item.name)} | {item.covered} | {item.valid} | {percent_text(item.covered, item.valid)} |"
        for item in coverage.packages
    ]
    return "\n".join(lines) + "\n"


def badge_svg(percent: int) -> str:
    """The coverage badge of badges.py with its default colour limits."""
    color: str = badges.coverage_color(
        percent, badges.DEFAULT_COVERAGE_WARN, badges.DEFAULT_COVERAGE_GOOD
    )
    svg: str = badges.render(BADGE_LABEL, f"{percent}%", color)
    return svg


def write_coverage_files(
    report: Path, output: Path, target: CoverageTarget
) -> Coverage:
    """Write the three coverage files from the raw report and return the coverage."""
    output.mkdir(parents=True, exist_ok=True)
    report_path = output / REPORT_FILE
    report_path.write_bytes(normalized_report(report.read_bytes()))
    coverage = read_report(report_path)
    (output / SUMMARY_FILE).write_text(
        summary_markdown(coverage, target), encoding="utf-8", newline="\n"
    )
    (output / BADGE_FILE).write_text(
        badge_svg(coverage.percent), encoding="utf-8", newline="\n"
    )
    return coverage


# --- publish --------------------------------------------------------------------------------


def coverage_branch(runner: Runner) -> str:
    """The branch of COVERAGE_BRANCH; a default branch or an invalid name is refused."""
    branch = os.environ.get("COVERAGE_BRANCH", DEFAULT_COVERAGE_BRANCH)
    if branch in REFUSED_BRANCHES:
        raise JobError(f"COVERAGE_BRANCH '{branch}' must not be a default branch.")
    if (
        runner(["git", "check-ref-format", "--branch", branch], capture=True).returncode
        != 0
    ):
        raise JobError(f"COVERAGE_BRANCH '{branch}' is not a valid branch name.")
    return branch


def redact(text: str) -> str:
    """The text with any credentials of a URL replaced."""
    return CREDENTIALS_IN_URL.sub("://***@", text)


def _git(runner: Runner, directory: Path, *args: str) -> CommandResult:
    return runner(["git", "-C", str(directory), *args], capture=True)


def _git_required(runner: Runner, directory: Path, *args: str) -> CommandResult:
    result = _git(runner, directory, *args)
    if result.returncode != 0:
        raise JobError(f"git {args[0]} failed: {redact(result.stderr.strip())}")
    return result


def is_coverage_path(path: str) -> bool:
    """True for a coverage file in the root of the branch or in one language folder."""
    folder, _, name = path.rpartition("/")
    return name in COVERAGE_FILES and (
        folder == ROOT_FOLDER or bool(LANGUAGE_FOLDER.match(folder))
    )


def remote_branch_exists(runner: Runner, directory: Path, branch: str) -> bool:
    result = _git(
        runner,
        directory,
        "ls-remote",
        "--exit-code",
        "--heads",
        "origin",
        f"refs/heads/{branch}",
    )
    if result.returncode == REF_NOT_FOUND:
        return False
    if result.returncode != 0:
        raise JobError(f"the remote cannot be read: {redact(result.stderr.strip())}")
    return True


def fetch_branch(runner: Runner, directory: Path, branch: str) -> bool:
    """Fetch the branch and refuse it when it holds anything but coverage files."""
    if not remote_branch_exists(runner, directory, branch):
        return False
    _git_required(
        runner,
        directory,
        "fetch",
        "--quiet",
        "origin",
        f"+refs/heads/{branch}:refs/remotes/origin/{branch}",
    )
    listed = _git_required(
        runner, directory, "ls-tree", "-r", "--name-only", f"origin/{branch}"
    ).stdout
    foreign = sorted(
        name for name in listed.splitlines() if name and not is_coverage_path(name)
    )
    if foreign:
        raise JobError(
            f"the branch '{branch}' holds files other than {', '.join(COVERAGE_FILES)} in its "
            f"root or in a language folder ({', '.join(foreign)}); it is not a coverage branch, "
            "so nothing is written."
        )
    return True


def open_worktree(
    runner: Runner, directory: Path, worktree: Path, branch: str, exists: bool
) -> None:
    if exists:
        _git_required(
            runner, directory,
            "worktree", "add", "--quiet", "--detach", str(worktree), f"origin/{branch}",
        )  # fmt: skip
        return
    _git_required(
        runner, directory,
        "worktree", "add", "--quiet", "--detach", str(worktree), "HEAD",
    )  # fmt: skip
    _git_required(runner, worktree, "checkout", "--quiet", "--orphan", branch)
    # the new branch starts empty: none of the files of HEAD is kept
    _git_required(runner, worktree, "rm", "-rfq", "--ignore-unmatch", ".")


def stage_files(
    runner: Runner, worktree: Path, source: Path, target: CoverageTarget
) -> bool:
    """Copy the three files into the target's folder and stage only them; True when one changed."""
    folder = worktree / target.folder if target.folder else worktree
    folder.mkdir(parents=True, exist_ok=True)
    for name in COVERAGE_FILES:
        shutil.copyfile(source / name, folder / name)
    _git_required(runner, worktree, "add", "--", *target.paths)
    result = _git(runner, worktree, "diff", "--cached", "--quiet")
    if result.returncode not in (0, DIFFERENCE_FOUND):
        raise JobError(f"git diff failed: {redact(result.stderr.strip())}")
    return result.returncode == DIFFERENCE_FOUND


def commit_files(runner: Runner, worktree: Path, target: CoverageTarget) -> None:
    _git_required(
        runner, worktree,
        "-c", f"user.name={target.author}", "-c", f"user.email={target.email}",
        "commit", "--quiet", "-m", target.commit_message,
    )  # fmt: skip


def _refetch(runner: Runner, directory: Path, worktree: Path, branch: str) -> bool:
    """Move the worktree to the fetched branch; False when the branch is still missing."""
    if not fetch_branch(runner, directory, branch):
        return False
    _git_required(runner, worktree, "reset", "--quiet", "--hard", f"origin/{branch}")
    return True


def push_files(
    runner: Runner,
    directory: Path,
    worktree: Path,
    branch: str,
    exists: bool,
    source: Path,
    target: CoverageTarget,
    attempts: int,
) -> int:
    """Commit and push; a rejected push is fetched again, re-applied and retried."""
    committed = False
    for attempt in range(1, attempts + 1):
        if not committed:
            if stage_files(runner, worktree, source, target):
                commit_files(runner, worktree, target)
                committed = True
            elif exists:
                print("Coverage is current; nothing to commit.")
                return 0
        pushed = _git(
            runner, worktree, "push", "--quiet", "origin", f"HEAD:refs/heads/{branch}"
        )
        if pushed.returncode == 0:
            print(
                f"::notice::{target.tag} published the coverage to the branch {branch}."
            )
            return 0
        if attempt == attempts:
            raise JobError(
                f"the push to '{branch}' failed {attempts} times, so the coverage is not "
                f"published; the last answer was: {redact(pushed.stderr.strip())}"
            )
        print(
            f"::warning::{target.tag} the push to '{branch}' was rejected; fetching it again "
            f"and retrying once (attempt {attempt + 1} of {attempts})."
        )
        if _refetch(runner, directory, worktree, branch):
            # the own files are applied again on top of what the other job published
            exists, committed = True, False
    return 0


def missing_files(source: Path) -> list[str]:
    return [name for name in COVERAGE_FILES if not (source / name).is_file()]


def publish(
    runner: Runner,
    directory: Path,
    source: Path,
    target: CoverageTarget,
    attempts: int = DEFAULT_PUSH_ATTEMPTS,
) -> int:
    """Commit the three files of source to the target's folder of the coverage branch.

    Nothing is committed when they are unchanged; no other file of the branch is changed.
    """
    if attempts < 1:
        raise ValueError("attempts must be at least 1.")
    branch = coverage_branch(runner)
    missing = missing_files(source)
    if missing:
        raise JobError(
            f"{', '.join(missing)} missing in '{source.as_posix()}'; run the tests first."
        )
    exists = fetch_branch(runner, directory, branch)
    worktree = Path(tempfile.mkdtemp(prefix=f"{target.author}-"))
    try:
        open_worktree(runner, directory, worktree, branch, exists)
        return push_files(
            runner, directory, worktree, branch, exists, source, target, attempts
        )
    finally:
        _git(runner, directory, "worktree", "remove", "--force", str(worktree))
        shutil.rmtree(worktree, ignore_errors=True)

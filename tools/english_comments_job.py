"""Steps of the English comments job of the scoped workflow ci.yml (ADR-0019 amendment of 2026-12-03, MIL-026).

The job checks out the repository with its history, fetches this file into shared-scripts/ and
runs one command per step:

  english_comments_job.py install   create a virtual environment with the pinned language detector
  english_comments_job.py run       check the comments the pull request adds, tell the author in
                                    one comment on the pull request, and set the outcome

It runs the same check (tools/english_comments.py) and the same report
(tools/english_comments_report.py) as the reusable workflow english-comments.yml, with the same
defaults (the threshold and the minimum of words of ADR-0012). A scoped job has no inputs, so the
settings come from files at the root of the checked repository:

  .english-comments-off       the repository is not checked; its first line says why
  .english-comments-exclude   one path pattern per line (* and ** are wildcards), # starts a comment
  .english-comments-words     one allowed word per line, # starts a comment

Settings of the job come from the environment:

  ENGLISH_COMMENTS_MODE   "report" (default): a finding, a setting error or a failed install is a
                          warning and the job ends green; "block": each of them fails the job
  ENGLISH_COMMENTS_VENV   the virtual environment (default /tmp/english-comments-venv)
  BASE_REF                the base branch of the pull request
  FINDINGS_FILE           where the check writes its findings (default
                          /tmp/english-comments-findings.json); the report reads it
  PR_NUMBER and the other settings of english_comments_report.py; without PR_NUMBER nobody is told

Every message is printed as ::notice::, ::warning:: or ::error:: with the tag [english-comments];
no token and no source text other than the comment line of a finding is printed.
"""

import os
import subprocess
import sys
from pathlib import Path

TAG = "[english-comments]"
OPT_OUT_FILE = ".english-comments-off"
EXCLUDE_FILE = ".english-comments-exclude"
WORDS_FILE = ".english-comments-words"
# the fetched scripts are never checked as source of the repository
ALWAYS_EXCLUDED = "shared-scripts/**"
DEFAULT_VENV = "/tmp/english-comments-venv"
DEFAULT_FINDINGS_FILE = "/tmp/english-comments-findings.json"
MODES = ("report", "block")
LANGID_REQUIREMENT = "langid==1.1.6"
# one numpy pin per Python range, so that pip finds a wheel and does not compile numpy
NUMPY_SPLIT_VERSION = (3, 11)
NUMPY_BELOW_SPLIT = "numpy==2.1.3"
NUMPY_FROM_SPLIT = "numpy==2.4.6"
INSTALL_TIMEOUT_SECONDS = 600
# hash-locked install lists, compiled from the .in file beside each (QC-WF-001 criterion 17)
LOCKS = Path(__file__).resolve().parent / "locks"
# exit codes of tools/english_comments.py
CHECK_PASSED = 0
CHECK_FOUND = 1
CHECK_SETTING_ERROR = 2

SCRIPTS = Path(__file__).resolve().parent


class JobError(RuntimeError):
    """A setting of the job that cannot be used."""


def mode() -> str:
    value = os.environ.get("ENGLISH_COMMENTS_MODE", "report").strip().lower() or "report"
    if value not in MODES:
        raise JobError(f"ENGLISH_COMMENTS_MODE must be one of {', '.join(MODES)}, not '{value}'.")
    return value


def venv_dir() -> Path:
    return Path(os.environ.get("ENGLISH_COMMENTS_VENV") or DEFAULT_VENV)


def venv_python(venv: Path) -> Path:
    return venv / "bin" / "python"


def numpy_requirement(version: tuple[int, int]) -> str:
    return NUMPY_FROM_SPLIT if version >= NUMPY_SPLIT_VERSION else NUMPY_BELOW_SPLIT


def _setting_lines(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    return [line.split("#", 1)[0].strip() for line in text.splitlines() if line.split("#", 1)[0].strip()]


def opt_out_reason(directory: Path) -> str | None:
    """The reason in the opt-out file, or None when the repository is checked."""
    path = directory / OPT_OUT_FILE
    if not path.is_file():
        return None
    lines = _setting_lines(path)
    return lines[0] if lines else "no reason given"


def exclude_patterns(directory: Path) -> list[str]:
    path = directory / EXCLUDE_FILE
    return [ALWAYS_EXCLUDED] + (_setting_lines(path) if path.is_file() else [])


def words_file(directory: Path) -> str:
    path = directory / WORDS_FILE
    return str(path) if path.is_file() else ""


def check_command(python: Path, directory: Path, base_ref: str, findings_file: str, annotation: str) -> list[str]:
    return [
        str(python),
        str(SCRIPTS / "english_comments.py"),
        "check",
        "--directory", str(directory),
        "--scope", "changed",
        "--base", f"origin/{base_ref}",
        "--exclude", ",".join(exclude_patterns(directory)),
        "--allowed-words", words_file(directory),
        "--output", findings_file,
        "--annotation", annotation,
    ]


def write_summary(text: str) -> None:
    target = os.environ.get("GITHUB_STEP_SUMMARY")
    if target:
        with open(target, "a", encoding="utf-8", newline="\n") as summary:
            summary.write(f"### English comments\n\n{text}\n")


def finish(job_mode: str, problem: str) -> int:
    """Report a problem: a warning and green in report mode, an error and red in block mode."""
    if job_mode == "report":
        print(f"::warning::{TAG} {problem} The job is report-only and ends green.")
        write_summary(f"{problem} Report-only: the job ends green.")
        return 0
    print(f"::error::{TAG} {problem}")
    write_summary(problem)
    return 1


def not_checked(reason: str) -> int:
    print(f"::notice::{TAG} not checked: {OPT_OUT_FILE} says '{reason}'.")
    write_summary(f"Not checked: `{OPT_OUT_FILE}` says: {reason}")
    return 0


def install(directory: Path) -> int:
    job_mode = mode()
    reason = opt_out_reason(directory)
    if reason is not None:
        return not_checked(reason)
    venv = venv_dir()
    requirements = [LANGID_REQUIREMENT, numpy_requirement(sys.version_info[:2])]
    try:
        subprocess.run([sys.executable, "-I", "-m", "venv", "--clear", str(venv)], check=True, timeout=INSTALL_TIMEOUT_SECONDS)  # nosemgrep
        pip = [str(venv_python(venv)), "-I", "-m", "pip", "install", "--quiet", "--require-hashes"]
        # langid is a source package: build it with the locked setuptools, not with whatever
        # pip would fetch into an isolated build environment
        for options in (
            ["--only-binary", ":all:", "-r", str(LOCKS / "build.txt")],
            ["--no-build-isolation", "-r", str(LOCKS / "english-comments.txt")],
        ):
            subprocess.run([*pip, *options], check=True, timeout=INSTALL_TIMEOUT_SECONDS)  # nosemgrep
    except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
        return finish(job_mode, f"The language detector could not be installed ({type(error).__name__}).")
    print(f"Installed {' '.join(requirements)} in {venv}.")
    return 0


def tell_author(findings_file: str) -> None:
    """Write or update the one comment on the pull request; a failure never fails the job."""
    if not os.environ.get("PR_NUMBER"):
        return
    environment = dict(os.environ, FINDINGS_FILE=findings_file)
    result = subprocess.run(  # nosemgrep
        [sys.executable, str(SCRIPTS / "english_comments_report.py")], env=environment, check=False
    )
    if result.returncode != 0:
        print(f"::warning::{TAG} the comment on the pull request could not be written; the findings are in this log.")


def run(directory: Path) -> int:
    job_mode = mode()
    reason = opt_out_reason(directory)
    if reason is not None:
        return not_checked(reason)
    python = venv_python(venv_dir())
    if not python.is_file():
        return finish(job_mode, "The language detector is not installed, so nothing was checked.")
    base_ref = os.environ.get("BASE_REF", "").strip()
    if not base_ref:
        return finish(job_mode, "BASE_REF is empty: the job runs on pull requests only.")
    findings_file = os.environ.get("FINDINGS_FILE") or DEFAULT_FINDINGS_FILE
    annotation = "warning" if job_mode == "report" else "error"
    code = subprocess.run(check_command(python, directory, base_ref, findings_file, annotation), check=False).returncode  # nosemgrep
    if code == CHECK_SETTING_ERROR:
        return finish(job_mode, "The check could not run with the settings of this repository (see the line above).")
    tell_author(findings_file)
    if code == CHECK_PASSED:
        write_summary("All comments the pull request adds are in English.")
        return 0
    if code == CHECK_FOUND:
        return finish(job_mode, "The pull request adds comments that do not look like English (listed above).")
    return finish(job_mode, f"The check ended with exit code {code}.")


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in ("install", "run"):
        print("usage: english_comments_job.py install|run", file=sys.stderr)
        return 2
    try:
        directory = Path.cwd()
        return install(directory) if argv[0] == "install" else run(directory)
    except JobError as error:
        print(f"::error::{TAG} [configuration] {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

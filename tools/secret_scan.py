"""Steps of the credential scan, the first job of the scoped workflow ci.yml (ADR-0019, MIL-021).

The workflow checks out the repository with its whole history, fetches this file into
shared-scripts/ and runs one command per step:

  secret_scan.py install   download the pinned Gitleaks release, verify its sha256 and
                           take the binary out of the archive
  secret_scan.py run       scan the commits the event adds, print every finding without its
                           value, and fail when there is one

What is scanned follows the event: a pull request scans the commits from its base to HEAD, a
push scans the commits from the one before to the one after, and a manual start (or an event
that this script does not know) scans the whole history. A finding that is accepted is kept in
the baseline file of the repository (a Gitleaks JSON report, by default .gitleaks-baseline.json);
the fingerprints in a .gitleaksignore file are read by Gitleaks itself.

No value is ever printed, put on a command line or kept: Gitleaks runs with --redact, only the
rule, the file, the line and a short commit are read from its report, and the report is deleted.

Settings are fixed by the ADR; only the paths and the mode come from the environment:
  SECRET_SCAN_HOME         where the binary goes (default .gitleaks)
  SECRET_SCAN_BIN          the gitleaks command, for tests (default <home>/gitleaks)
  SECRET_SCAN_REPORT       where the JSON report is written (default gitleaks-report.json)
  SECRET_SCAN_BASELINE     the baseline file (default .gitleaks-baseline.json)
  SECRET_SCAN_REPORT_ONLY  "true": print every finding as a warning and end green, to count
                           the findings of a repository before the scan blocks anything

Every failure is printed as ::error::[category] message.
"""

import hashlib
import json
import os
import platform
import re
import stat
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path
from typing import Any, NoReturn  # Any: Gitleaks and event JSON have no fixed shape

GITLEAKS_VERSION = "8.30.1"
GITLEAKS_SHA256 = "551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"
ARCHIVE_NAME = f"gitleaks_{GITLEAKS_VERSION}_linux_x64.tar.gz"
GITLEAKS_URL = f"https://github.com/gitleaks/gitleaks/releases/download/v{GITLEAKS_VERSION}/{ARCHIVE_NAME}"
BINARY_NAME = "gitleaks"
LEAKS_EXIT_CODE = 2
DOWNLOAD_TIMEOUT_SECONDS = 120
SUMMARY_LIMIT = 50
COMMIT_PATTERN = re.compile(r"[0-9a-f]{7,64}")
ZERO_COMMIT = re.compile(r"0{7,64}")


def fail(category: str, message: str) -> NoReturn:
    """Print a categorised error and exit with code 1."""
    print(f"::error::[{category}] {message}")
    sys.exit(1)


def home_dir() -> str:
    return os.environ.get("SECRET_SCAN_HOME", ".gitleaks")


def binary_path() -> str:
    return os.path.join(home_dir(), BINARY_NAME)


def gitleaks_command() -> str:
    return os.environ.get("SECRET_SCAN_BIN") or binary_path()


def report_path() -> str:
    return os.environ.get("SECRET_SCAN_REPORT", "gitleaks-report.json")


def baseline_path() -> str:
    return os.environ.get("SECRET_SCAN_BASELINE", ".gitleaks-baseline.json")


def report_only() -> bool:
    return os.environ.get("SECRET_SCAN_REPORT_ONLY", "").lower() == "true"


def check_platform() -> None:
    """Only Linux x86_64 has a recorded checksum; anything else is a configuration error."""
    system, machine = platform.system(), platform.machine()
    if system != "Linux" or machine not in ("x86_64", "AMD64"):
        fail("configuration", f"Gitleaks {GITLEAKS_VERSION} is supported on Linux x86_64 only, not {system} {machine}.")


def download(url: str, target: str) -> None:
    """Fetch ``url`` into the file ``target``; a network failure is a tool error."""
    try:
        with urllib.request.urlopen(url, timeout=DOWNLOAD_TIMEOUT_SECONDS) as response:  # fixed https URL
            data = response.read()
        with open(target, "wb") as handle:
            handle.write(data)
    except OSError as error:
        fail("tool", f"{url} cannot be downloaded: {error}")


def sha256_of(path: str) -> str:
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def extract_binary(archive: str, target: str) -> None:
    """Write the member ``gitleaks`` of the archive to ``target``; nothing else is extracted."""
    try:
        with tarfile.open(archive, "r:gz") as bundle:
            member = bundle.extractfile(BINARY_NAME)
            if member is None:
                fail("tool", f"The Gitleaks archive has no file named {BINARY_NAME}.")
            with open(target, "wb") as handle:
                handle.write(member.read())
    except (OSError, KeyError, tarfile.TarError) as error:
        fail("tool", f"The Gitleaks archive cannot be read: {error}")


def install() -> None:
    """Download the pinned release, verify its checksum, take the binary out and make it executable."""
    check_platform()
    os.makedirs(home_dir(), exist_ok=True)
    archive = os.path.join(home_dir(), ARCHIVE_NAME)
    download(GITLEAKS_URL, archive)
    actual = sha256_of(archive)
    if actual != GITLEAKS_SHA256:
        os.remove(archive)
        fail("tool", f"The Gitleaks download has sha256 {actual}, expected {GITLEAKS_SHA256}; the archive is removed.")
    target = binary_path()
    extract_binary(archive, target)
    os.remove(archive)
    os.chmod(target, os.stat(target).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def load_event() -> dict[str, Any]:
    """Return the event payload the runner provides, or an empty one when there is none."""
    path = os.environ.get("GITHUB_EVENT_PATH")
    if not path:
        return {}
    try:
        with open(path, encoding="utf-8") as handle:
            event = json.load(handle)
    except (OSError, ValueError) as error:
        fail("tool", f"The event file {path} cannot be read: {error}")
    return event if isinstance(event, dict) else {}


def commit_or_fail(value: object, what: str) -> str:
    """Return ``value`` when it is a commit id; event data is untrusted and never reaches git otherwise."""
    if not isinstance(value, str) or not COMMIT_PATTERN.fullmatch(value):
        fail("configuration", f"The {what} in the event is not a commit id.")
    return value


def scan_range(event_name: str, event: dict[str, Any]) -> tuple[str, str]:
    """Return the git log range to scan and a sentence saying why."""
    if event_name == "pull_request":
        base = commit_or_fail(event.get("pull_request", {}).get("base", {}).get("sha"), "base commit")
        return f"{base}..HEAD", f"the commits of the pull request, from {base[:12]} to HEAD"
    if event_name == "push":
        before = event.get("before")
        after = commit_or_fail(event.get("after"), "head commit")
        if isinstance(before, str) and ZERO_COMMIT.fullmatch(before):
            return after, f"the whole history up to {after[:12]} (a new branch has no commit before it)"
        before = commit_or_fail(before, "commit before the push")
        return f"{before}..{after}", f"the commits of the push, from {before[:12]} to {after[:12]}"
    return "--all", "the whole history"


def scan_command(log_options: str) -> list[str]:
    command = [
        gitleaks_command(),
        "git",
        "--no-banner",
        "--redact",
        "--exit-code",
        str(LEAKS_EXIT_CODE),
        "--report-format",
        "json",
        "--report-path",
        report_path(),
        f"--log-opts={log_options}",
    ]
    if Path(baseline_path()).is_file():
        command += ["--baseline-path", baseline_path()]
    return command


def load_findings(path: str) -> list[dict[str, Any]]:
    """Return the findings of the report; the report is deleted whatever it holds."""
    try:
        with open(path, encoding="utf-8") as handle:
            findings = json.load(handle)
    except (OSError, ValueError) as error:
        fail("tool", f"The Gitleaks report {path} cannot be read: {error}")
    finally:
        Path(path).unlink(missing_ok=True)
    return [item for item in findings if isinstance(item, dict)] if isinstance(findings, list) else []


def describe(finding: dict[str, Any]) -> tuple[str, str, int, str]:
    """Return the rule, the file, the line and a short commit of a finding; its value is never read."""
    return (
        str(finding.get("RuleID", "unknown")),
        str(finding.get("File", "unknown")),
        int(finding.get("StartLine") or 1),
        str(finding.get("Commit", ""))[:8],
    )


def print_finding(finding: dict[str, Any], level: str) -> None:
    rule, file, line, commit = describe(finding)
    where = f" (commit {commit})" if commit else ""
    print(
        f"::{level} file={file},line={line}::[finding] {rule}: a credential is in this file{where}; its value is not shown"
    )


def write_summary(findings: list[dict[str, Any]], reason: str) -> None:
    """Append a short table to the job summary when the runner provides one."""
    target = os.environ.get("GITHUB_STEP_SUMMARY")
    if not target:
        return
    lines = ["## Credential scan", "", f"Scanned {reason}: {len(findings)} finding(s); no value is shown.", ""]
    if findings:
        lines += ["| Rule | File | Line | Commit |", "| --- | --- | --- | --- |"]
        for finding in findings[:SUMMARY_LIMIT]:
            rule, file, line, commit = describe(finding)
            lines.append(f"| `{rule}` | {file} | {line} | {commit} |")
        if len(findings) > SUMMARY_LIMIT:
            lines.append(f"| | {len(findings) - SUMMARY_LIMIT} more in the log | | |")
    with open(target, "a", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def run() -> None:
    """Scan, print every finding without its value and fail when there is one."""
    log_options, reason = scan_range(os.environ.get("GITHUB_EVENT_NAME", ""), load_event())
    print(f"Gitleaks {GITLEAKS_VERSION} scans {reason}.")
    command = scan_command(log_options)
    try:
        # The command is a list of constants and values checked above; no shell runs it, and its
        # output is captured and dropped so that nothing Gitleaks prints can reach the log.
        completed = subprocess.run(command, check=False, capture_output=True)  # nosemgrep
    except OSError as error:
        fail("tool", f"Gitleaks cannot be started: {error}")
    if completed.returncode not in (0, LEAKS_EXIT_CODE):
        Path(report_path()).unlink(missing_ok=True)
        fail("tool", f"Gitleaks exited with code {completed.returncode}; run it locally on the same range to see why.")
    findings = load_findings(report_path()) if completed.returncode == LEAKS_EXIT_CODE else []
    write_summary(findings, reason)
    level = "warning" if report_only() else "error"
    for finding in findings:
        print_finding(finding, level)
    print(f"{len(findings)} finding(s).")
    if findings and not report_only():
        fail(
            "finding",
            f"{len(findings)} credential(s) found; rotate each one and remove it, "
            f"or accept it in {baseline_path()} (a Gitleaks report) or .gitleaksignore.",
        )


def main(argv: list[str]) -> None:
    commands = {"install": install, "run": run}
    if len(argv) != 2 or argv[1] not in commands:
        fail("configuration", "usage: secret_scan.py install|run")
    commands[argv[1]]()


if __name__ == "__main__":
    main(sys.argv)

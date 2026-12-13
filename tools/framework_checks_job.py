#!/usr/bin/env python3
"""Steps of the job `framework-checks` of .gitea/scoped_workflows/ci.yml (ADR-0028, MIL-041).

The workflow checks out the repository, fetches this folder into shared-scripts/ and runs one
command per step:

  framework_checks_job.py fetch   get the submodule `framework` with its own submodules; in the
                                  framework itself, the submodule `qc`
  framework_checks_job.py run     run the framework's check-workflows.sh, check-baseline.sh and
                                  check-reviews.sh on the repository; all three run, and the job
                                  is red when one is

A repository without the framework, and a check that its framework version does not have, are
named with the reason and do not fail.

Only `fetch` gets the token (TOKEN_FOR_GITEA_REPO). The framework is fetched from its fixed
address on the instance, not from the address in .gitmodules, and the token is sent to the
instance only. SOURCE_REPOSITORY names the repository that is checked.

Every failure is printed as ::error::[framework-checks] message.
"""

import importlib.util
import os
import shutil
import sys
import tempfile
from collections.abc import Mapping
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING

SCRIPTS = Path(__file__).resolve().parent


def _load_sibling(name: str) -> ModuleType:
    """Import a script of this folder by its path, so it works wherever the folder is."""
    spec = importlib.util.spec_from_file_location(
        f"framework_checks_job_{name}", SCRIPTS / f"{name}.py"
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"{name}.py is missing next to framework_checks_job.py.")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # a dataclass looks its module up here
    spec.loader.exec_module(module)
    return module


if TYPE_CHECKING:
    import coverage_branch as shared
    import sync_milestones as sync
else:
    shared = _load_sibling("coverage_branch")
    sync = _load_sibling("sync_milestones")

JobError = shared.JobError
Runner = shared.Runner

TAG = "[framework-checks]"
COMMANDS = ("fetch", "run")
TOKEN = "TOKEN_FOR_GITEA_REPO"
FRAMEWORK_REPOSITORY = "TirSystem/sqa-qc-framework"
FRAMEWORK_DIR = "framework"
CHECKLISTS_DIR = "qc"
CHECKLISTS_PATH = "TirSystem/sqa-qc-checklists.git"
WORKFLOW_CHECK = "check-workflows.sh"
CHECKS = (WORKFLOW_CHECK, "check-baseline.sh", "check-reviews.sh")

# the tools of the workflow check; they move in a release, never silently
ACTIONLINT_VERSION = "1.7.12"
ACTIONLINT_ARCHIVE = f"actionlint_{ACTIONLINT_VERSION}_linux_amd64.tar.gz"
ACTIONLINT_URL = (
    "https://github.com/rhysd/actionlint/releases/download/"
    f"v{ACTIONLINT_VERSION}/{ACTIONLINT_ARCHIVE}"
)
ACTIONLINT_SHA256 = "8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8"
PYYAML_VERSION = "6.0.3"
WORK_FOLDER = "framework-checks"


def work_dir() -> Path:
    return Path(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir()) / WORK_FOLDER


def is_framework() -> bool:
    repository = os.environ.get("SOURCE_REPOSITORY", "")
    return repository.lower() == FRAMEWORK_REPOSITORY.lower()


def submodule_name(runner: Runner, directory: Path) -> str | None:
    """Return the name of the submodule at framework/, or None when .gitmodules has none."""
    if not (directory / ".gitmodules").is_file():
        return None
    result = runner(
        [
            "git",
            "config",
            "--file",
            ".gitmodules",
            "--get-regexp",
            r"^submodule\..*\.path$",
        ],
        cwd=directory,
        capture=True,
    )
    for line in result.stdout.splitlines():
        key, _, path = line.partition(" ")
        if path.strip() == FRAMEWORK_DIR:
            return key.removeprefix("submodule.").removesuffix(".path")
    return None


def git_environment(token: str) -> dict[str, str]:
    """Let git reach the instance over HTTPS with the token, and send the token nowhere else."""
    prefix = sync.https_prefix()
    environment = dict(os.environ)
    environment.update(
        {
            "GIT_CONFIG_COUNT": "2",
            "GIT_CONFIG_KEY_0": f"url.{prefix}.insteadOf",
            "GIT_CONFIG_VALUE_0": sync.SSH_PREFIX,
            "GIT_CONFIG_KEY_1": f"http.{prefix}.extraheader",
            "GIT_CONFIG_VALUE_1": f"Authorization: token {token}",
        }
    )
    return environment


def fetch(runner: Runner, directory: Path) -> int:
    if is_framework():
        name, path, address = CHECKLISTS_DIR, CHECKLISTS_DIR, CHECKLISTS_PATH
    else:
        found = submodule_name(runner, directory)
        if found is None:
            print(
                f"::notice::{TAG} nothing to fetch: this repository has no framework submodule."
            )
            return 0
        name, path, address = found, FRAMEWORK_DIR, sync.FRAMEWORK_PATH
    token = os.environ.get(TOKEN, "")
    if not token:
        raise JobError(
            f"the secret {TOKEN} is not set, so the framework cannot be fetched. A pull request "
            "from a fork gets no secret."
        )
    environment = git_environment(token)
    shared.require(
        runner(
            ["git", "config", f"submodule.{name}.url", sync.https_prefix() + address],
            cwd=directory,
            env=environment,
        ),
        f"setting the address of the submodule {path}",
    )
    shared.require(
        runner(
            ["git", "submodule", "update", "--init", "--recursive", "--depth=1", path],
            cwd=directory,
            env=environment,
        ),
        f"the fetch of the submodule {path}",
    )
    return 0


def install_tools(runner: Runner, work: Path) -> dict[str, str]:
    """Install actionlint and PyYAML for the workflow check; return the settings that name them."""
    archive = work / ACTIONLINT_ARCHIVE
    shared.require(
        runner(["curl", "-fsSL", ACTIONLINT_URL, "-o", str(archive)]),
        f"the download of {ACTIONLINT_ARCHIVE}",
    )
    if shared.file_sha256(archive) != ACTIONLINT_SHA256:
        raise JobError(
            f"the SHA-256 of {ACTIONLINT_ARCHIVE} does not match the recorded one; nothing is "
            "unpacked."
        )
    shared.require(
        runner(["tar", "-xzf", str(archive), "-C", str(work), "actionlint"]),
        f"the unpacking of actionlint {ACTIONLINT_VERSION}",
    )
    venv = work / "venv"
    for command in (
        [sys.executable, "-m", "venv", str(venv)],
        [
            str(venv / "bin" / "pip"),
            "install",
            "--quiet",
            "--disable-pip-version-check",
            f"PyYAML=={PYYAML_VERSION}",
        ],
    ):
        shared.require(runner(command), f"the installation of PyYAML {PYYAML_VERSION}")
    return {
        "ACTIONLINT": str(work / "actionlint"),
        "PYTHON": str(venv / "bin" / "python"),
    }


def checks_environment(tools: Mapping[str, str]) -> dict[str, str]:
    environment = dict(os.environ)
    environment.pop(TOKEN, None)
    environment.update(tools)
    return environment


def run(runner: Runner, directory: Path) -> int:
    if is_framework():
        folder = directory / "scripts"
    elif submodule_name(runner, directory) is None:
        print(
            f"::notice::{TAG} skipped: this repository has no framework submodule, so its "
            "workflows, security baseline and review records are not checked."
        )
        return 0
    else:
        folder = directory / FRAMEWORK_DIR / "scripts"
        if not folder.is_dir():
            raise JobError(
                "framework/scripts is missing; the framework was not fetched."
            )
    present = [name for name in CHECKS if (folder / name).is_file()]
    for name in CHECKS:
        if name not in present:
            print(
                f"::notice::{TAG} {name} skipped: the framework of this repository does not have "
                "it yet; move the submodule to a release that has it."
            )
    if not present:
        return 0
    tools: dict[str, str] = {}
    if WORKFLOW_CHECK in present:
        work = work_dir()
        shutil.rmtree(work, ignore_errors=True)
        work.mkdir(parents=True)
        tools = install_tools(runner, work)
    environment = checks_environment(tools)
    failed = []
    for name in present:
        print(f"=== {name}", flush=True)
        script = (folder / name).relative_to(directory).as_posix()
        if (
            runner(["bash", script, "."], cwd=directory, env=environment).returncode
            != 0
        ):
            failed.append(name)
    if failed:
        raise JobError(
            f"red: {', '.join(failed)}. Each finding is printed above its script's name."
        )
    print(f"::notice::{TAG} {len(present)} check(s) passed.")
    return 0


def main(argv: list[str], runner: Runner = shared.run_command) -> int:
    if len(argv) != 1 or argv[0] not in COMMANDS:
        print(
            f"::error::[configuration] usage: framework_checks_job.py {'|'.join(COMMANDS)}"
        )
        return 1
    step = fetch if argv[0] == "fetch" else run
    try:
        return step(runner, Path.cwd())
    except (JobError, OSError) as error:
        print(f"::error::{TAG} {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

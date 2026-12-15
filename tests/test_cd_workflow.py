"""Checks that cd.yml and the script tools/cd_pipeline.py agree, and that every CD job is well formed."""

import re
from pathlib import Path
from typing import Any  # YAML documents have no fixed shape

import pytest
from workflow_source import (
    CD_WORKFLOW,
    CI_WORKFLOW,
    REPO_ROOT,
    load_script,
    load_workflow,
)

SCRIPT = REPO_ROOT / "tools" / "cd_pipeline.py"
cd = load_script(SCRIPT, "cd_pipeline")


def needs_of(job: dict[str, Any]) -> list[str]:
    needs = job.get("needs", [])
    return [needs] if isinstance(needs, str) else list(needs)


def test_cd_workflow_outputs_and_conditions_use_only_the_job_names_of_the_script() -> None:
    jobs = load_workflow(CD_WORKFLOW)["jobs"]
    assert set(jobs["changes"]["outputs"]) == set(cd.JOB_NAMES)
    used: set[str] = set()
    for job in jobs.values():
        used |= set(re.findall(r"needs\.changes\.outputs\.(\w+)", str(job.get("if", ""))))
    assert used == set(cd.JOB_NAMES)


def test_cd_workflow_outputs_come_from_the_plan_step() -> None:
    changes = load_workflow(CD_WORKFLOW)["jobs"]["changes"]
    step_ids = {step.get("id") for step in changes["steps"]}
    for name, expression in changes["outputs"].items():
        assert expression == f"${{{{ steps.plan.outputs.{name} }}}}"
    assert "plan" in step_ids


def is_pull_request_only(job: dict[str, Any]) -> bool:
    """A job whose `if` limits it to pull requests never reports a status on a push."""
    return "gitea.event_name == 'pull_request'" in str(job.get("if", ""))


def reads_a_job_output(job: dict[str, Any]) -> bool:
    """A job whose `if` reads another job's output runs only where that output says so."""
    return re.search(r"needs\.[\w-]+\.outputs\.", str(job.get("if", ""))) is not None


def runs_only_in_some_repositories(jobs: dict[str, dict[str, Any]], key: str) -> bool:
    """A job that reads a job's output, or needs such a job, is skipped in the other repositories."""
    job = jobs[key]
    return reads_a_job_output(job) or any(runs_only_in_some_repositories(jobs, need) for need in needs_of(job))


def always_reports_a_push_status(jobs: dict[str, dict[str, Any]], key: str) -> bool:
    return not is_pull_request_only(jobs[key]) and not runs_only_in_some_repositories(jobs, key)


def test_cd_script_waits_for_the_push_jobs_of_ci_yml() -> None:
    ci = load_workflow(CI_WORKFLOW)
    jobs = ci["jobs"]
    names = [job["name"] for key, job in jobs.items() if always_reports_a_push_status(jobs, key)]
    assert sorted(cd.CI_JOBS) == sorted(names)
    assert cd.CI_EVENT == "push"
    assert ci["name"] == "CI"


def test_cd_script_does_not_wait_for_the_pull_request_only_english_comments_job() -> None:
    job = load_workflow(CI_WORKFLOW)["jobs"]["english-comments"]
    assert is_pull_request_only(job)
    assert job["name"] not in cd.CI_JOBS


def test_cd_script_does_not_wait_for_the_csharp_jobs_that_run_only_in_a_csharp_repository() -> None:
    jobs = load_workflow(CI_WORKFLOW)["jobs"]
    for key in (
        "csharp-tests",
        "csharp-coverage",
        "csharp-format",
        "csharp-supply-chain",
        "python-supply-chain",
    ):
        assert runs_only_in_some_repositories(jobs, key)
        assert jobs[key]["name"] not in cd.CI_JOBS


def test_cd_script_does_not_wait_for_the_python_jobs_that_run_only_in_a_python_repository() -> None:
    jobs = load_workflow(CI_WORKFLOW)["jobs"]
    for key in ("python-tests", "python-coverage"):
        assert runs_only_in_some_repositories(jobs, key)
        assert jobs[key]["name"] not in cd.CI_JOBS


def test_every_cd_job_has_permissions_timeout_and_runner() -> None:
    for name, job in load_workflow(CD_WORKFLOW)["jobs"].items():
        assert job.get("permissions"), name
        assert isinstance(job.get("timeout-minutes"), int), name
        assert job.get("runs-on"), name


def test_every_cd_job_after_changes_waits_for_the_ci() -> None:
    jobs = load_workflow(CD_WORKFLOW)["jobs"]
    assert needs_of(jobs["changes"]) == []
    assert needs_of(jobs["wait-for-ci"]) == ["changes"]
    publishing = [name for name in jobs if name not in ("changes", "wait-for-ci")]
    assert publishing
    for name in publishing:
        assert {"changes", "wait-for-ci"} <= set(needs_of(jobs[name])), name


def test_cd_workflow_job_names_match_their_keys() -> None:
    for key, job in load_workflow(CD_WORKFLOW)["jobs"].items():
        assert job["name"] == key


def test_cd_release_job_checks_the_validation_status_once_without_waiting() -> None:
    release = load_workflow(CD_WORKFLOW)["jobs"]["release"]
    env = {}
    for step in release["steps"]:
        env.update(step.get("env", {}))
    assert env["VALIDATION_CONTEXT"] == "CI / validate (push)"
    assert env["RELEASE_VALIDATION_WAIT_SECONDS"] == "0"


def test_cd_workflow_has_one_concurrency_group_per_commit_and_cancels_nothing() -> None:
    """A shared group dropped a pending run when two newer pushes came in quick succession."""
    concurrency = load_workflow(CD_WORKFLOW)["concurrency"]
    assert isinstance(concurrency, dict)
    assert "gitea.sha" in concurrency["group"]
    assert concurrency["cancel-in-progress"] is False


def test_cd_wait_step_passes_the_settings_the_script_reads() -> None:
    wait_job = load_workflow(CD_WORKFLOW)["jobs"]["wait-for-ci"]
    env = next(step["env"] for step in wait_job["steps"] if "env" in step)
    assert set(env) == {
        "GITEA_API_URL",
        "SOURCE_REPOSITORY",
        "CD_SHA",
        "CD_EVENT",
        "CD_CI_WAIT_SECONDS",
        "GITEA_TOKEN",
    }


def test_a_manual_start_is_a_dry_run_of_every_publishing_job_by_default() -> None:
    workflow = load_workflow(CD_WORKFLOW)
    triggers = workflow.get("on") or workflow.get(True)
    assert triggers["workflow_dispatch"]["inputs"]["dry_run"]["default"] is True
    settings = {
        "release": "RELEASE_DRY_RUN",
        "publish-wiki": "WIKI_DRY_RUN",
        "sync-metadata": "METADATA_DRY_RUN",
        "sync-milestones": "DRY_RUN",
    }
    for key, name in settings.items():
        values = [
            step["env"][name]
            for step in workflow["jobs"][key]["steps"]
            if name in step.get("env", {})
        ]
        assert len(values) == 1, key
        # empty on a push, where the script applies
        assert "inputs.dry_run" in values[0], key


def test_the_python_supply_chain_job_reads_only_and_keeps_its_sbom() -> None:
    jobs = load_workflow(CI_WORKFLOW)["jobs"]
    job = jobs["python-supply-chain"]
    assert job["permissions"] == {"contents": "read"}
    assert "python_supply_chain == 'true'" in job["if"]
    assert "python_supply_chain" in jobs["secret-scan"]["outputs"]
    upload = job["steps"][-1]
    assert upload["with"]["name"] == "sbom-python"


@pytest.mark.parametrize("path", [CI_WORKFLOW, CD_WORKFLOW], ids=["ci", "cd"])
def test_only_a_job_that_pushes_keeps_the_token_in_its_checkout(path: Path) -> None:
    """A job runs code of the repository or of a pull request; the token is not left on disk for it."""
    for name, job_ in load_workflow(path)["jobs"].items():
        kept = [
            step.get("with", {}).get("persist-credentials", True)
            for step in job_["steps"]
            if str(step.get("uses", "")).startswith("actions/checkout@")
        ]
        assert set(kept) <= {name.endswith("-coverage")}, name


def test_a_newer_run_of_a_pull_request_cancels_the_older_one() -> None:
    concurrency = load_workflow(CI_WORKFLOW)["concurrency"]
    assert concurrency["cancel-in-progress"] is True
    # a push keeps one group per commit: cd.yml waits for the statuses of each
    assert "pull_request' && gitea.ref || gitea.sha" in concurrency["group"]

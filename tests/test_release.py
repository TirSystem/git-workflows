"""Offline tests for tools/release.py and its jobs in ci.yml and cd.yml (ADR-0017, ADR-0019)."""

import pytest
import yaml

from workflow_source import (
    CD_WORKFLOW,
    CI_WORKFLOW,
    REPO_ROOT,
    job_of,
    load_script,
    load_workflow,
    step_of,
    triggers_of,
)

release = load_script(REPO_ROOT / "tools" / "release.py", "release")
cd_pipeline = load_script(REPO_ROOT / "tools" / "cd_pipeline.py", "cd_pipeline")
FRAMEWORK_CHANGELOG = REPO_ROOT / "tests" / "fixtures" / "framework-changelog.md"

SHA = "a" * 40
CONTEXT = "CI / validate (push)"

CHANGELOG = """# Changelog

## [Unreleased]

### Added

- Something later.

## [1.1.0] - 2026-11-01

### Added

- A workflow.

## [1.0.0] - 2026-10-20

### Breaking

- The first stable interface.

### Added

- First release.

## [0.9.0] - 2026-10-01

### Added

- A preview.
"""


class FakeGitea:
    """Answers the calls of the release script and records every call."""

    def __init__(self, tip=SHA, status="success", tags=(), context=CONTEXT, default_branch="main"):
        self.tip = tip
        self.status = status
        self.tags = list(tags)
        self.context = context
        self.default_branch = default_branch
        self.calls = []
        self.writes = []
        self.status_reads = 0

    def __call__(self, url, method="GET", headers=None, body=None):
        path = url.split("?")[0]
        relative = path.rsplit("/repos/o/r", 1)[-1]
        self.calls.append((method, relative))
        if method != "GET":
            self.writes.append((method, relative, body))
            return None
        if relative == "":
            return {"default_branch": self.default_branch}
        if path.endswith(f"/branches/{self.default_branch}"):
            return {"commit": {"id": self.tip}}
        if path.endswith(f"/commits/{SHA}/statuses"):
            if not url.endswith("&page=1"):
                return []
            self.status_reads += 1
            status = self.status
            if isinstance(status, list):
                status = status.pop(0) if len(status) > 1 else status[0]
            if status is None:
                return []
            return [{"context": self.context, "status": status}]
        if path.endswith("/tags"):
            return [{"name": name} for name in self.tags] if "page=1" in url else []
        raise AssertionError(f"unexpected request {method} {url}")


@pytest.fixture
def env(tmp_path, monkeypatch):
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(CHANGELOG, encoding="utf-8")
    values = {
        "GITEA_API_URL": "https://git.example/api/v1",
        "SOURCE_REPOSITORY": "o/r",
        "RELEASE_CREDENTIALS": "t" * 40,
        "RELEASE_VERSION": "1.1.0",
        "RELEASE_SHA": SHA,
        "RELEASE_DRY_RUN": "false",
        "CHANGELOG_FILE": str(changelog),
        "RELEASE_VALIDATION_WAIT_SECONDS": "0",
    }
    for key, value in values.items():
        monkeypatch.setenv(key, value)
    monkeypatch.delenv("RELEASE_BRANCH", raising=False)
    monkeypatch.delenv("RELEASE_EVENT", raising=False)
    monkeypatch.delenv("VALIDATION_CONTEXT", raising=False)
    return monkeypatch


class Clock:
    """A clock that only moves when the script sleeps, so a wait takes no real time."""

    def __init__(self):
        self.now = 0
        self.sleeps = []

    def monotonic(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds


def run(gitea, clock=None):
    clock = clock or Clock()
    return release.main(request=gitea, sleep=clock.sleep, clock=clock.monotonic)


def test_green_commit_with_entry_creates_release_and_major_tag(env):
    gitea = FakeGitea(tags=["v1.0.0", "v1"])
    assert run(gitea) == 0
    methods = [(m, p) for m, p, _ in gitea.writes]
    assert methods == [("POST", "/releases"), ("DELETE", "/tags/v1"), ("POST", "/tags")]
    release_body = gitea.writes[0][2]
    assert release_body["tag_name"] == "v1.1.0"
    assert release_body["target_commitish"] == SHA
    assert "### Added" in release_body["body"] and "A workflow." in release_body["body"]
    assert gitea.writes[2][2]["tag_name"] == "v1" and gitea.writes[2][2]["target"] == SHA


def test_first_release_creates_the_major_tag_without_deleting(env):
    env.setenv("RELEASE_VERSION", "1.0.0")
    gitea = FakeGitea(tags=["v0.9.0"])
    assert run(gitea) == 0
    assert [(m, p) for m, p, _ in gitea.writes] == [("POST", "/releases"), ("POST", "/tags")]
    assert gitea.writes[1][2]["tag_name"] == "v1"


def test_failed_validation_run_creates_no_tag(env):
    gitea = FakeGitea(status="failure")
    with pytest.raises(release.WorkflowError) as error:
        run(gitea)
    assert error.value.category == "validation"
    assert "failure, not success" in str(error.value)
    assert gitea.writes == []


def test_missing_validation_run_creates_no_tag(env):
    gitea = FakeGitea(status=None)
    with pytest.raises(release.WorkflowError) as error:
        run(gitea)
    assert error.value.category == "validation"
    assert "No validation run" in str(error.value)
    assert gitea.writes == []


def test_commit_that_is_not_the_tip_is_refused(env):
    gitea = FakeGitea(tip="b" * 40)
    with pytest.raises(release.WorkflowError) as error:
        run(gitea)
    assert error.value.category == "validation"
    assert "not the tip" in str(error.value)
    assert gitea.writes == []


def test_version_without_changelog_entry_is_refused(env):
    env.setenv("RELEASE_VERSION", "1.2.0")
    gitea = FakeGitea()
    with pytest.raises(release.WorkflowError) as error:
        run(gitea)
    assert error.value.category == "validation"
    assert gitea.writes == []


def test_existing_tag_is_never_moved(env):
    gitea = FakeGitea(tags=["v1.1.0", "v1.0.0", "v1"])
    with pytest.raises(release.WorkflowError) as error:
        run(gitea)
    assert error.value.category == "validation"
    assert "already exists" in str(error.value)
    assert gitea.writes == []


def test_older_patch_does_not_move_the_major_tag(env):
    env.setenv("RELEASE_VERSION", "1.0.0")
    gitea = FakeGitea(tags=["v1.1.0", "v1"])
    assert run(gitea) == 0
    assert [(m, p) for m, p, _ in gitea.writes] == [("POST", "/releases")]


def test_dry_run_is_the_default_and_writes_nothing(env, capsys):
    env.delenv("RELEASE_DRY_RUN")
    gitea = FakeGitea(tags=["v1.0.0", "v1"])
    assert run(gitea) == 0
    assert gitea.writes == []
    assert {method for method, _ in gitea.calls} == {"GET"}
    assert "Dry run" in capsys.readouterr().out


def test_dry_run_of_a_zero_version_says_there_is_no_major_tag(env, capsys):
    env.setenv("RELEASE_VERSION", "0.9.0")
    env.setenv("RELEASE_DRY_RUN", "true")
    gitea = FakeGitea()
    assert run(gitea) == 0
    assert gitea.writes == []
    assert "no major tag for a 0.x release" in capsys.readouterr().out


@pytest.mark.parametrize("version", ["v1.0.0", "1.0", "1.0.0-rc1"])
def test_malformed_version_is_a_configuration_error(env, version):
    env.setenv("RELEASE_VERSION", version)
    with pytest.raises(release.WorkflowError) as error:
        run(FakeGitea())
    assert error.value.category == "configuration"


@pytest.mark.parametrize("token", ["  ", None])
def test_missing_token_names_the_secret_and_has_no_fallback(env, token):
    if token is None:
        env.delenv("RELEASE_CREDENTIALS")
    else:
        env.setenv("RELEASE_CREDENTIALS", token)
    env.setenv("GITHUB_TOKEN", "x" * 40)
    env.setenv("GITEA_TOKEN", "x" * 40)
    gitea = FakeGitea()
    with pytest.raises(release.WorkflowError) as error:
        run(gitea)
    assert error.value.category == "configuration"
    assert error.value.detail == "TOKEN_FOR_GITEA_RELEASE is missing or empty."
    assert gitea.calls == []


def test_default_branch_comes_from_the_api(env):
    gitea = FakeGitea(default_branch="trunk", tags=["v1.0.0", "v1"])
    assert run(gitea) == 0
    assert ("GET", "/branches/trunk") in gitea.calls
    assert gitea.writes[0][:2] == ("POST", "/releases")


def test_release_branch_overrides_the_default_branch(env):
    env.setenv("RELEASE_BRANCH", "other")
    gitea = FakeGitea(default_branch="other")
    assert run(gitea) == 0
    assert ("GET", "") not in gitea.calls


def test_repository_without_a_default_branch_is_an_api_error(env):
    gitea = FakeGitea(default_branch="")
    with pytest.raises(release.WorkflowError) as error:
        run(gitea)
    assert error.value.category == "api"


def test_default_context_is_the_scoped_validation_status(env):
    assert release.DEFAULT_CONTEXT == "CI / validate (push)"
    gitea = FakeGitea(context="Validate / validate (push)")
    with pytest.raises(release.WorkflowError) as error:
        run(gitea)
    assert "No validation run" in str(error.value)


def test_scoped_status_has_the_source_repository_as_prefix(env):
    gitea = FakeGitea(context="TirSystem/git-workflows: CI / validate (push)")
    assert run(gitea) == 0


def test_prefixed_status_that_is_not_green_stops_the_release(env):
    gitea = FakeGitea(context="TirSystem/git-workflows: CI / validate (push)", status="failure")
    with pytest.raises(release.WorkflowError) as error:
        run(gitea)
    assert "failure, not success" in str(error.value)


def test_a_context_that_only_ends_alike_is_not_the_validation_status(env):
    gitea = FakeGitea(context="Other CI / validate (push)")
    with pytest.raises(release.WorkflowError) as error:
        run(gitea)
    assert "No validation run" in str(error.value)


def test_validation_context_can_be_overridden(env):
    env.setenv("VALIDATION_CONTEXT", "Other / check (push)")
    gitea = FakeGitea(context="Other / check (push)")
    assert run(gitea) == 0


def test_both_changelog_formats_give_the_notes_through_the_script(env):
    gitea = FakeGitea()
    assert run(gitea) == 0
    assert "A workflow." in gitea.writes[0][2]["body"]

    env.setenv("RELEASE_VERSION", "0.18.0")
    env.setenv("CHANGELOG_FILE", str(FRAMEWORK_CHANGELOG))
    gitea = FakeGitea()
    assert run(gitea) == 0
    page = gitea.writes[0][2]
    assert page["tag_name"] == "v0.18.0"
    assert page["body"].startswith("## 0.18.0 (2026-10-28)")
    assert "Wiki page `Artifacts`" in page["body"] and "broken link" not in page["body"]


def test_framework_changelog_without_an_entry_is_refused(env):
    env.setenv("RELEASE_VERSION", "0.19.0")
    env.setenv("CHANGELOG_FILE", str(FRAMEWORK_CHANGELOG))
    gitea = FakeGitea()
    with pytest.raises(release.WorkflowError) as error:
        run(gitea)
    assert error.value.category == "validation"
    assert gitea.writes == []


def test_zero_version_makes_no_major_tag(env, capsys):
    env.setenv("RELEASE_VERSION", "0.9.0")
    gitea = FakeGitea(tags=["v0.8.0", "v0"])
    assert run(gitea) == 0
    assert [(m, p) for m, p, _ in gitea.writes] == [("POST", "/releases")]
    assert "no major tag for a 0.x release" in capsys.readouterr().out


def test_plan_tags_major_rule():
    assert release.plan_tags([], (0, 9, 0)) == ("v0.9.0", None, False)
    assert release.plan_tags([], (1, 0, 0)) == ("v1.0.0", "v1", True)
    assert release.plan_tags(["v1.1.0", "v1"], (1, 0, 1)) == ("v1.0.1", "v1", False)
    assert release.plan_tags(["v1.1.0"], (2, 0, 0)) == ("v2.0.0", "v2", True)
    assert release.plan_tags(["v1.0.0", "v2.0.0"], (1, 0, 1)) == ("v1.0.1", "v1", True)
    assert release.plan_tags(["v1.1.0", "v2.0.0"], (1, 0, 1)) == ("v1.0.1", "v1", False)


def test_calls_made_are_listed_in_api_calls(env):
    gitea = FakeGitea(tags=["v1.0.0", "v1"])
    assert run(gitea) == 0
    shapes = {
        "": "",
        "/branches/main": "/branches/{branch}",
        f"/commits/{SHA}/statuses": "/commits/{sha}/statuses",
        "/tags/v1": "/tags/{tag}",
    }
    made = {(method, shapes.get(path, path)) for method, path in gitea.calls}
    assert made == set(release.API_CALLS)


def release_job():
    return job_of(CD_WORKFLOW, "release")


def release_step():
    return step_of(release_job(), "Check and publish the release")


def release_check_job():
    return job_of(CI_WORKFLOW, "release-check")


def changelog_step():
    return step_of(release_check_job(), "Check the changelog")


def test_cd_workflow_runs_on_a_push_to_the_default_branch_by_hand_and_on_a_schedule():
    triggers = triggers_of(load_workflow(CD_WORKFLOW))
    assert list(triggers) == ["push", "workflow_dispatch", "schedule"]
    assert triggers["push"] == {"branches": ["main"]}
    assert "pull_request" not in triggers


def test_release_job_runs_only_when_the_changelog_changed_and_after_the_ci():
    job = release_job()
    assert job["if"] == "needs.changes.outputs.release == 'true'"
    assert job["needs"] == ["changes", "wait-for-ci"]
    assert cd_pipeline.RELEASE_PATHS == ("CHANGELOG.md",)


def test_release_step_runs_the_release_script_and_keeps_the_secret():
    step = release_step()
    assert "if" not in step
    assert step["run"] == "python3 shared-scripts/tools/release.py"
    assert step["env"]["RELEASE_CREDENTIALS"] == "${{ secrets.TOKEN_FOR_GITEA_RELEASE }}"
    assert "changelog.py" not in step["run"]


def test_changelog_check_is_a_ci_job_that_needs_only_the_credential_scan():
    job = release_check_job()
    assert job["name"] == "release-check"
    assert job["needs"] == "secret-scan"
    assert "if" not in job
    run = changelog_step()["run"]
    assert "python3 shared-scripts/tools/changelog.py check" in run
    assert "CHANGELOG.md" in run and "exit 0" in run


def test_changelog_check_uses_no_secret_and_no_release_env():
    job = release_check_job()
    assert "env" not in changelog_step()
    assert "secrets." not in str(job)
    assert "RELEASE_" not in str(job)
    assert "release.py" not in changelog_step()["run"]


def test_old_per_repository_workflow_is_gone():
    assert not (REPO_ROOT / ".gitea" / "workflows" / "release.yml").exists()


def test_release_job_has_read_permission_and_a_fixed_name():
    job = release_job()
    assert job["name"] == "release"
    assert job["permissions"] == {"contents": "read"}
    assert job["runs-on"] == "ubuntu-latest"
    assert job["timeout-minutes"] == 15


def test_release_check_job_has_read_permission_and_a_fixed_name():
    job = release_check_job()
    assert job["permissions"] == {"contents": "read"}
    assert job["runs-on"] == "ubuntu-light"
    assert job["timeout-minutes"] == 5


@pytest.mark.parametrize("job", [release_job, release_check_job], ids=["release", "release-check"])
def test_jobs_fetch_the_script_at_v4(job):
    steps = job()["steps"]
    fetch = [step for step in steps if "with" in step and "repository" in step["with"]]
    assert [(s["with"]["repository"], s["with"]["ref"], s["with"]["path"]) for s in fetch] == [
        ("TirSystem/git-workflows", "v4", "shared-scripts")
    ]


def test_release_script_is_run_from_the_fetched_copy():
    assert release_step()["run"] == "python3 shared-scripts/tools/release.py"


def test_token_is_only_in_the_env_of_the_release_step_and_never_in_a_command():
    steps = release_job()["steps"]
    holders = [step for step in steps if "secrets." in str(step)]
    assert holders == [release_step()]
    assert holders[0]["env"]["RELEASE_CREDENTIALS"] == "${{ secrets.TOKEN_FOR_GITEA_RELEASE }}"
    assert all("secrets." not in step.get("run", "") for step in steps)
    assert all("RELEASE_CREDENTIALS" not in step.get("run", "") for step in steps)


def test_release_job_has_no_fallback_token():
    text = yaml.safe_dump(release_job())
    assert "github.token" not in text and "gitea.token" not in text
    assert not [line for line in text.splitlines() if "secrets." in line and "||" in line]
    assert text.count("secrets.") == 1


def test_release_step_passes_the_settings_the_script_reads():
    env = release_step()["env"]
    assert env == {
        "GITEA_API_URL": "${{ gitea.api_url }}",
        "SOURCE_REPOSITORY": "${{ gitea.repository }}",
        "RELEASE_CREDENTIALS": "${{ secrets.TOKEN_FOR_GITEA_RELEASE }}",
        "RELEASE_DRY_RUN": "${{ inputs.dry_run || 'false' }}",
        "RELEASE_EVENT": "${{ gitea.event_name }}",
        "RELEASE_SHA": "${{ gitea.sha }}",
        "VALIDATION_CONTEXT": CONTEXT,
        "RELEASE_VALIDATION_WAIT_SECONDS": "0",
    }


def test_release_step_names_the_status_the_ci_validate_job_reports():
    ci_names = [job["name"] for job in load_workflow(CI_WORKFLOW)["jobs"].values()]
    context = release_step()["env"]["VALIDATION_CONTEXT"]
    assert context == f"{load_workflow(CI_WORKFLOW)['name']} / validate (push)"
    assert "validate" in ci_names
    assert release.DEFAULT_CONTEXT == context


def test_version_is_read_from_the_changelog_when_none_is_given(env):
    env.delenv("RELEASE_VERSION")
    gitea = FakeGitea(tags=["v1.0.0", "v1"])
    assert run(gitea) == 0
    assert gitea.writes[0][2]["tag_name"] == "v1.1.0"


def test_changelog_without_a_released_version_stops_before_any_write(env, tmp_path):
    empty = tmp_path / "EMPTY.md"
    empty.write_text("# Changelog\n\n## [Unreleased]\n", encoding="utf-8")
    env.delenv("RELEASE_VERSION")
    env.setenv("CHANGELOG_FILE", str(empty))
    gitea = FakeGitea()
    with pytest.raises(release.WorkflowError) as error:
        run(gitea)
    assert error.value.category == "validation"
    assert gitea.writes == []


def test_pending_validation_is_waited_for_and_then_releases(env):
    env.setenv("RELEASE_VALIDATION_WAIT_SECONDS", "600")
    gitea = FakeGitea(status=["pending", "pending", "success"])
    clock = Clock()
    assert run(gitea, clock) == 0
    assert clock.sleeps == [release.VALIDATION_POLL_SECONDS] * 2
    assert gitea.status_reads == 3
    assert gitea.writes[0][1] == "/releases"


def test_validation_that_is_not_reported_yet_is_waited_for(env):
    env.setenv("RELEASE_VALIDATION_WAIT_SECONDS", "600")
    gitea = FakeGitea(status=[None, "success"])
    assert run(gitea) == 0
    assert gitea.status_reads == 2


def test_validation_that_stays_pending_stops_the_release_after_the_limit(env):
    env.setenv("RELEASE_VALIDATION_WAIT_SECONDS", "45")
    gitea = FakeGitea(status="pending")
    clock = Clock()
    with pytest.raises(release.WorkflowError) as error:
        run(gitea, clock)
    assert error.value.category == "validation"
    assert "still pending after 45 seconds" in str(error.value)
    assert sum(clock.sleeps) == 45
    assert gitea.writes == []


def test_validation_that_never_appears_stops_the_release_after_the_limit(env):
    env.setenv("RELEASE_VALIDATION_WAIT_SECONDS", "30")
    gitea = FakeGitea(status=None)
    with pytest.raises(release.WorkflowError) as error:
        run(gitea)
    assert "No validation run" in str(error.value) and "after waiting 30 seconds" in str(error.value)
    assert gitea.writes == []


def test_validation_that_ends_red_stops_the_release_without_waiting(env):
    env.setenv("RELEASE_VALIDATION_WAIT_SECONDS", "600")
    gitea = FakeGitea(status=["pending", "failure"])
    clock = Clock()
    with pytest.raises(release.WorkflowError) as error:
        run(gitea, clock)
    assert "failure, not success" in str(error.value)
    assert len(clock.sleeps) == 1
    assert gitea.writes == []


@pytest.mark.parametrize("value", ["soon", "-5", "1.5"])
def test_wait_must_be_a_whole_number_of_seconds(env, value):
    env.setenv("RELEASE_VALIDATION_WAIT_SECONDS", value)
    with pytest.raises(release.WorkflowError) as error:
        run(FakeGitea())
    assert error.value.category == "configuration"
    assert "RELEASE_VALIDATION_WAIT_SECONDS" in str(error.value)


def test_default_wait_is_ten_minutes(env):
    env.delenv("RELEASE_VALIDATION_WAIT_SECONDS")
    gitea = FakeGitea(status="pending")
    clock = Clock()
    with pytest.raises(release.WorkflowError):
        run(gitea, clock)
    assert sum(clock.sleeps) >= 600


def test_newest_entry_that_is_already_tagged_is_a_green_no_op(env, capsys):
    env.delenv("RELEASE_VERSION")
    gitea = FakeGitea(tags=["v1.1.0", "v1.0.0", "v1"])
    assert run(gitea) == 0
    assert gitea.writes == []
    assert gitea.status_reads == 0
    assert "Nothing to release" in capsys.readouterr().out


def test_a_version_named_by_hand_that_is_already_tagged_is_still_refused(env):
    gitea = FakeGitea(tags=["v1.1.0"])
    with pytest.raises(release.WorkflowError) as error:
        run(gitea)
    assert "already exists" in str(error.value)


def test_a_push_that_is_no_longer_the_tip_is_skipped_without_error(env, capsys):
    env.delenv("RELEASE_VERSION")
    env.setenv("RELEASE_EVENT", "push")
    gitea = FakeGitea(tip="b" * 40)
    assert run(gitea) == 0
    assert gitea.writes == []
    assert "has its own run" in capsys.readouterr().out


def test_a_run_by_hand_from_a_commit_that_is_not_the_tip_is_refused(env):
    env.delenv("RELEASE_VERSION")
    env.setenv("RELEASE_EVENT", "workflow_dispatch")
    gitea = FakeGitea(tip="b" * 40)
    with pytest.raises(release.WorkflowError) as error:
        run(gitea)
    assert "not the tip" in str(error.value)


@pytest.fixture
def no_changelog(env, tmp_path):
    """A checkout without CHANGELOG.md, with the settings cd.yml passes: no version, no file name."""
    folder = tmp_path / "repository"
    folder.mkdir()
    env.chdir(folder)
    env.delenv("CHANGELOG_FILE")
    env.delenv("RELEASE_VERSION")
    return env


@pytest.mark.parametrize("token", ["t" * 40, ""])
def test_repository_without_a_changelog_has_nothing_to_release(no_changelog, capsys, token):
    no_changelog.setenv("RELEASE_CREDENTIALS", token)
    gitea = FakeGitea()
    assert release.main(request=gitea) == 0
    assert gitea.calls == []
    assert "Nothing to release: this repository has no CHANGELOG.md." in capsys.readouterr().out


def test_changelog_that_cannot_be_read_is_a_configuration_error(no_changelog, tmp_path):
    (tmp_path / "repository" / "CHANGELOG.md").mkdir()
    with pytest.raises(release.WorkflowError, match="Cannot read CHANGELOG.md") as error:
        release.main(request=FakeGitea())
    assert error.value.category == "configuration"


def test_repository_with_a_changelog_still_needs_the_token(no_changelog, tmp_path):
    (tmp_path / "repository" / "CHANGELOG.md").write_text(CHANGELOG, encoding="utf-8")
    no_changelog.setenv("RELEASE_CREDENTIALS", "")
    with pytest.raises(release.WorkflowError, match="TOKEN_FOR_GITEA_RELEASE") as error:
        release.main(request=FakeGitea())
    assert error.value.category == "configuration"


@pytest.mark.parametrize(
    ("setting", "value"), [("RELEASE_VERSION", "1.1.0"), ("CHANGELOG_FILE", "CHANGELOG.md")]
)
def test_named_version_or_changelog_without_the_file_is_an_error(no_changelog, setting, value):
    no_changelog.setenv(setting, value)
    gitea = FakeGitea()
    with pytest.raises(release.WorkflowError, match="Cannot read CHANGELOG.md"):
        release.main(request=gitea)
    assert gitea.writes == []


def test_a_commit_without_statuses_has_no_validation_run() -> None:
    def request(url: str, headers: dict[str, str]) -> dict[str, None]:
        return None

    assert release.find_validation("https://host/api/v1/repos/o/r", {}, request, SHA, CONTEXT) == (None, None)

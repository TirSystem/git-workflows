# Review Record: the workflow change of MIL-026 task 5

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-131 |
| CrossReference | [MIL-026], [ADR-0019], [QC-WF-001], [QC-YML-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-03 | Proposed | Jens Tirsvad Nielsen | S01 | Initial version; verdict proposed, S01 decides by merging the pull request | [b037a37] |

---

## Artifact Under Review

- Instance reviewed: the workflow change of task 5 of [MIL-026]: the new job `english-comments` of `.gitea/scoped_workflows/ci.yml` and its header comment, the job `english-comments` removed from `.gitea/workflows/validate-workflows.yml`, and the new settings file `.english-comments-exclude` that takes over that job's `exclude` input
- Checklist used: [QC-WF-001], with [QC-YML-001] through its criterion 1
- Scope: delta review of the lines changed in the two workflow files; the other four jobs of `ci.yml` are not changed and not reviewed again
- Language and domain: n/a (source code)
- Language reviewer: none
- Mode: supervised, not independent (the AI wrote the change, the tests by the `python-developer` agent, and reviewed it; S01 decides)
- Review date: 2026-12-03

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | The file meets the YAML checklist ([QC-YML-001]) | Pass | Both files parse with PyYAML 6.0.3 (the safe loader of `tools/validate_repo.py`) without a duplicate key; 2 spaces, LF, one final newline; no coerced scalar (`report` is a plain string); no secret in the file; no embedded program text beyond one command per step; the header comment of `ci.yml` names the new job and the amendment of [ADR-0019]. `tests/test_validate_repo.py::test_own_scoped_workflows_have_no_findings` runs the repository's validation on `ci.yml`. |
| 2 | The file is in `.gitea/workflows/` or `.github/workflows/` with the extension `.yml` or `.yaml`, and the same workflow does not exist in both directories | Pass | `ci.yml` is a scoped workflow in `.gitea/scoped_workflows/`, the place [ADR-0019] records for it; `validate-workflows.yml` stays in `.gitea/workflows/`. No copy in `.github/`. |
| 3 | The file declares `name`, `on` and `jobs`; `on` lists explicit events and, where it matters, `branches` or `paths` | Pass | Unchanged triggers; the new job limits itself to `pull_request` with its `if`. |
| 4 | A header comment states the purpose, the triggers, the inputs, the secrets it needs, what it changes outside the repository, and the decision or milestone it implements | Pass | The header now names `english-comments`, its status, that it runs on pull requests only and reports without blocking, and [ADR-0019] and [MIL-026]. It writes one comment on the pull request with the run's token; no secret. |
| 5 | Every job and step has a descriptive `name`, unique within its job | Pass | `english-comments`; steps "Check out the repository with its history", "Fetch the shared script", "Install the language detector", "Check the comments the pull request adds and tell the author". |
| 6 | The file passes `actionlint` (or the project's workflow validation test) and the tool version is stated | Pass | The project's validation test (`tools/validate_repo.py`, PyYAML 6.0.3) and the offline tests of the job pass; see criterion 24. |
| 7 | Every job declares `permissions` explicitly with the least access that works | Pass | `contents: read`, `issues: write`, `pull-requests: write`, the permissions of the reusable workflow's job; the write access is on this job only. A test keeps the two equal. |
| 8 | Every action used is pinned to a full commit SHA or an exact release tag, never to a branch | Pass | `actions/checkout@v4.2.2`, like the other jobs. The shared script is fetched at the moving major tag `v4` of this organisation under its release process. |
| 9 | No secret is written in the file; a secret is read as `secrets.NAME`, passed to a step through `env:` | Pass | No secret: `REPORT_TOKEN` is `gitea.token`, passed through `env:` of the step; a test asserts that the job has no `secrets.`. |
| 10 | Untrusted text is never interpolated into a `run:` script; it is passed through `env:` | Pass | The pull request number, author and base branch reach the script through `env:` only; the `run:` lines hold no `${{ }}`. |
| 11 | A trigger that gives a run secrets or a write token on code from a fork or an untrusted branch does not check out or execute that code | Pass | `pull_request`, not `pull_request_target`; the job executes only the shared script fetched from `TirSystem/git-workflows`, not code of the pull request. |
| 12 | A workflow that changes state outside the repository is started by hand or by a protected branch | N-A | The job changes no state outside the pull request; it writes or updates its one comment there, like the reusable workflow. |
| 13 | The token has only the scope the job needs, and the host's built-in token is used where it is enough | Pass | The run's token, as the amendment of [ADR-0019] decided from the probe of task 2. |
| 14 | Every job sets `runs-on` to an explicit label and `timeout-minutes` | Pass | `ubuntu-latest`, 15 minutes (the reusable workflow's value). |
| 15 | `concurrency` is set where two runs would conflict | Pass | No group is set, like the other jobs of `ci.yml`. Two runs of one pull request do not conflict in their result: each checks the same diff, and the report updates the one comment it finds. One narrow race is left: two runs of a pull request that has no comment yet, finishing within the same seconds, could each write one. The effect is a second comment, not a wrong result; a group for `ci.yml` would change all five jobs in every repository and is not part of [MIL-026]. |
| 16 | Triggers are filtered so the workflow runs only for the changes it concerns | Pass | The job skips pushes; the check itself reads only the comments the pull request adds (`--scope changed`). |
| 17 | Tools and dependencies are installed at pinned versions in one place | Pass | `langid` and `numpy` are pinned in `tools/english_comments_job.py`; a test keeps them equal to the reusable workflow's defaults (task 4). |
| 18 | A dependency cache is used where the install is slow enough to matter | N-A | Optional; the whole probe run of task 2 took about 45 seconds, install included. |
| 19 | A failing step names the tool, the file and the reason in its log | Pass | The script prints `::warning::[english-comments] ...` (or `::error::` in block mode), and each finding as `file:line`. |
| 20 | A `run:` block is within the limit on embedded program text; a longer script is a file | Pass | Each step runs one command; the steps are `tools/english_comments_job.py`. |
| 21 | Logic used by more than one workflow or repository is a reusable workflow or a composite action | Pass | A scoped job reaches every repository without a caller ([ADR-0019]); its logic is one script file shared with the reusable workflow, which stays for existing callers. |
| 22 | Every workflow feature used is verified on the instance that runs it, and the host and version are recorded | Pass | Gitea 1.27.3. The facts the job relies on (`gitea.event.pull_request.*`, `gitea.base_ref`, `gitea.api_url`, the checkout of the base branch, the comment with `gitea.token`, the skip on a push) were verified by the probe of task 2 on `repo-foundry`, recorded in [MIL-026]. The full job is read back after the merge (criterion 3 of [MIL-026]). |
| 23 | A reusable workflow states how a caller pins it and the script it fetches | N-A | Optional, and `ci.yml` is scoped, not reusable; it fetches its scripts at `v4`, as the header says. |
| 24 | A static test of the repository's workflows exists and runs on every pull request | Pass | `tests/test_workflows.py` and `tests/test_validate_repo.py`, run by `validate-workflows.yml`; the new job has its own tests in `tests/test_english_comments_job.py`, and `tests/test_cd_workflow.py` checks that `CD` waits for the jobs that run on a push. |
| 25 | A release workflow publishes a checksum for each release artifact | N-A | Not a release workflow. |
| 26 | A deployment workflow has a dry run, an approval step and a rollback path | N-A | Not a deployment workflow. |

## Language and Domain Results

n/a (source code).

## Overall Verdict

Go, proposed. No mandatory criterion fails. The review is not independent; S01 decides by merging
the pull request. The note under criterion 15 is kept as a known limit: a duplicate comment is
possible in a narrow race on the first run of a pull request.

## Action Items

None: no criterion fails and the verdict has no condition.

---

[MIL-026]: ../../milestones/mil-026-english-comments-in-ci.md
[ADR-0019]: ../../adr/adr-0019-ci-and-cd-scoped-workflows.md
[QC-WF-001]: ../../../framework/qc/code/qc-workflow.md
[QC-YML-001]: ../../../framework/qc/code/qc-yaml.md
[b037a37]: https://git.tirsystem.com/TirSystem/git-workflows/commit/b037a37cbac6673b077d041e4ea0e48a6bc449df

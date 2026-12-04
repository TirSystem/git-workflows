# Review Record: the workflow change of MIL-028 task 5

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-135 |
| CrossReference | [MIL-028], [ADR-0020], [QC-WF-001], [QC-YML-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-05 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version; verdict Go in autonomous mode, the pull request merged by the AI when its checks are green; open to challenge by S01 in the run summary | [14bf51b] |

---

## Artifact Under Review

- Instance reviewed: the workflow change of task 5 of [MIL-028]: in `.gitea/scoped_workflows/ci.yml` the header comment, the output `csharp` and the step `csharp` of `secret-scan`, and the new jobs `csharp-tests` and `csharp-coverage`; the tests that pin them in `tests/test_validate_repo.py` and `tests/test_cd_workflow.py`
- Checklist used: [QC-WF-001], with [QC-YML-001] through its criterion 1
- Scope: delta review of the lines changed in `ci.yml`; the jobs `validate`, `opengrep`, `release-check` and `english-comments` are not changed and not reviewed again
- Language and domain: n/a (source code)
- Language reviewer: none
- Mode: autonomous, not independent (the AI wrote the change, the tests by the `python-developer` agent, and reviewed it; S01 can challenge it in the run summary)
- Review date: 2026-12-05

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | The file meets the YAML checklist ([QC-YML-001]) | Pass | `ci.yml` parses with the safe loader of `tools/validate_repo.py` without a duplicate key; 2 spaces, LF, one final newline; no coerced scalar; no secret; one command per `run:`; the header comment names the two jobs, [ADR-0020] and [MIL-028]. `tests/test_validate_repo.py::test_own_scoped_workflows_have_no_findings` runs the repository's validation on it. |
| 2 | The file is in `.gitea/workflows/` or `.github/workflows/` with the extension `.yml` or `.yaml`, and the same workflow does not exist in both directories | Pass | A scoped workflow in `.gitea/scoped_workflows/`, the place [ADR-0019] records for it; no copy in `.github/`. |
| 3 | The file declares `name`, `on` and `jobs`; `on` lists explicit events and, where it matters, `branches` or `paths` | Pass | Triggers unchanged; `csharp-tests` limits itself with `needs.secret-scan.outputs.csharp == 'true'`, `csharp-coverage` and the upload step to a push to `refs/heads/main`. |
| 4 | A header comment states the purpose, the triggers, the inputs, the secrets it needs, what it changes outside the repository, and the decision or milestone it implements | Pass | The header says the two jobs run only in a C# repository, that `csharp-tests` has a read-only token, that `csharp-coverage` alone writes, on a push to `main`, to the branch `coverage`, that `cd.yml` does not wait for them, and names [ADR-0020] and [MIL-028]. No secret. |
| 5 | Every job and step has a descriptive `name`, unique within its job | Pass | Job names `csharp-tests` and `csharp-coverage`, with no space (the runner's DNS alias; a test now checks every job name); the steps "Find out whether the repository is a C# project", "Build and test with coverage", "Keep the coverage files for csharp-coverage", "Get the coverage files of csharp-tests", "Commit the coverage to the branch coverage". |
| 6 | The file passes `actionlint` (or the project's workflow validation test) and the tool version is stated | Pass | The project's validation test (`tools/validate_repo.py`, PyYAML 6.0.3) and the full offline suite pass: 1358 tests. |
| 7 | Every job declares `permissions` explicitly with the least access that works | Pass | `secret-scan` stays `contents: read`; `csharp-tests` `contents: read`; `csharp-coverage` `contents: write`, the only job that writes and the only access it needs to push the branch. Tests pin each set exactly. |
| 8 | Every action used is pinned to a full commit SHA or an exact release tag, never to a branch | Pass | `actions/checkout@v4.2.2`, `actions/upload-artifact@v3.2.1`, `actions/download-artifact@v3.1.0`. The shared script is fetched at the moving major tag `v4` of this organisation under its release process; the script is in `v4` since 4.4.0 (`3d28748`). |
| 9 | No secret is written in the file; a secret is read as `secrets.NAME`, passed to a step through `env:` | Pass | No secret; tests assert that neither job has `secrets.`. `publish` pushes with the token the checkout of the run leaves. |
| 10 | Untrusted text is never interpolated into a `run:` script; it is passed through `env:` | Pass | The `run:` lines hold no `${{ }}`; `${{ runner.temp }}` appears only in the `with: path` of the artifact steps. |
| 11 | A trigger that gives a run secrets or a write token on code from a fork or an untrusted branch does not check out or execute that code | Pass | `pull_request`, not `pull_request_target`. `csharp-tests` executes the pull request's code (its build and tests) on a read-only token with no secret; `csharp-coverage`, which has the write token, runs on a push to `main` only and executes no code of the repository, only `csharp_tests_job.py publish` from `TirSystem/git-workflows` (a test checks that it is its only command). |
| 12 | A workflow that changes state outside the repository is started by hand or by a protected branch | Pass | The only state changed is the branch `coverage` of the same repository, from a push to the protected branch `main`. |
| 13 | The token has only the scope the job needs, and the host's built-in token is used where it is enough | Pass | The run's token in both jobs; task 1 of [MIL-028] showed that it can push a branch with `contents: write`. |
| 14 | Every job sets `runs-on` to an explicit label and `timeout-minutes` | Pass | `ubuntu-latest`; 30 minutes for `csharp-tests`, 10 for `csharp-coverage`. |
| 15 | `concurrency` is set where two runs would conflict | Pass | No group, like the other jobs of `ci.yml`. Two pushes to `main` close together could each publish: `publish` fetches the branch again and tries once more after a rejected push ([ADR-0020]), and an unchanged result commits nothing. A group for `ci.yml` would change every job in every repository and is not part of [MIL-028]. |
| 16 | Triggers are filtered so the workflow runs only for the changes it concerns | Pass | The jobs run only when the detection finds a C# project; in any other repository both are `skipped` and nothing is installed. |
| 17 | Tools and dependencies are installed at pinned versions in one place | Pass | The SDK (from `global.json`, else 10.0.401) and `dotnet-coverage` 18.12.0 are pinned in `tools/csharp_tests_job.py`; a test keeps the SDK default equal to `quality-checks-csharp.yml`'s. |
| 18 | A dependency cache is used where the install is slow enough to matter | N-A | Optional; task 1 measured about 30 s for the SDK and 5 s for the tool. |
| 19 | A failing step names the tool, the file and the reason in its log | Pass | The script prints `::error::[csharp-tests] ...` with the target, and the build and test output of `dotnet test`. |
| 20 | A `run:` block is within the limit on embedded program text; a longer script is a file | Pass | Each `run:` is one command of `tools/csharp_tests_job.py`. |
| 21 | Logic used by more than one workflow or repository is a reusable workflow or a composite action | Pass | A scoped job reaches every repository without a caller ([ADR-0019]); its logic is one script file. |
| 22 | Every workflow feature used is verified on the instance that runs it, and the host and version are recorded | Pass | Gitea 1.27.3 and act_runner v6.0.1. Task 1 of [MIL-028] verified on `repo-foundry`: a `skipped` status satisfies the required pattern, the SDK and the tool install, and `contents: write` pushes a branch. A job output read by a later job's `if` and the v3 artifact actions are used here for the first time in a scoped workflow; the full jobs are read back in task 7 (criterion 8 of [MIL-028]), in one C# repository and one that is not. |
| 23 | A reusable workflow states how a caller pins it and the script it fetches | N-A | Optional, and `ci.yml` is scoped, not reusable; it fetches its scripts at `v4`, as the header says. |
| 24 | A static test of the repository's workflows exists and runs on every pull request | Pass | `tests/test_validate_repo.py` pins the shape and the permissions of `secret-scan`, `csharp-tests` and `csharp-coverage`; `tests/test_cd_workflow.py` derives the jobs `CD` waits for from `ci.yml` and checks that the two C# jobs are not among them. |
| 25 | A release workflow publishes a checksum for each release artifact | N-A | Not a release workflow. |
| 26 | A deployment workflow has a dry run, an approval step and a rollback path | N-A | Not a deployment workflow. |

## Language and Domain Results

n/a (source code).

## Overall Verdict

Go. No mandatory criterion fails. The review is not independent. Note for criterion 6 of [MIL-028]
(no old test had to change): two existing tests were changed, only to admit the new jobs.
`test_own_ci_workflow_has_the_documented_shape` gets the two names at the end of its pinned list, and
`test_cd_script_waits_for_the_push_jobs_of_ci_yml` now leaves out jobs that run only in some
repositories. No assertion about an existing job was removed or weakened, so the behaviour that
criterion protects is still checked. This is a stand-in judgement, recorded for S01.

## Action Items

None: no criterion fails and the verdict has no condition.

---

[MIL-028]: ../../milestones/mil-028-csharp-tests-in-ci.md
[ADR-0020]: ../../adr/adr-0020-csharp-tests-in-ci.md
[ADR-0019]: ../../adr/adr-0019-ci-and-cd-scoped-workflows.md
[QC-WF-001]: ../../../framework/qc/code/qc-workflow.md
[QC-YML-001]: ../../../framework/qc/code/qc-yaml.md
[14bf51b]: https://git.tirsystem.com/TirSystem/git-workflows/commit/14bf51b4548a8fea34eba74d1054056f3dc52bf6

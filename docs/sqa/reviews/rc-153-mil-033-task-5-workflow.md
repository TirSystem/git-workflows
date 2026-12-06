# Review Record: the workflow change of MIL-033 task 5

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-153 |
| CrossReference | [MIL-033], [ADR-0023], [QC-WF-001], [QC-YML-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-06 | Deprecated | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version; verdict Go in autonomous mode, the pull request merged by the AI when its checks are green; open to challenge by S01 in the run summary | [13d9f15] |
| 2026-12-07 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Criterion 14 and the action item: the job runs on `ubuntu-heavy` after its first run failed on the light runner; verdict Go | [4c68e64] |

---

## Artifact Under Review

- Instance reviewed: the workflow change of task 5 of [MIL-033]: in `.gitea/scoped_workflows/ci.yml` the header comment, the output `csharp_supply_chain` and the step `csharp-supply-chain` of `secret-scan`, and the new job `csharp-supply-chain`; the tests that pin them in `tests/test_validate_repo.py` and `tests/test_cd_workflow.py`
- Checklist used: [QC-WF-001], with [QC-YML-001] through its criterion 1
- Scope: delta review of the lines changed in `ci.yml`; the other jobs are not changed and not reviewed again
- Language and domain: n/a (source code)
- Language reviewer: none
- Mode: autonomous, not independent (the AI wrote the change and the tests and reviewed it; S01 can challenge it in the run summary)
- Review date: 2026-12-06

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | The file meets the YAML checklist ([QC-YML-001]) | Pass | `ci.yml` parses with the safe loader of `tools/validate_repo.py` without a duplicate key; 2 spaces, LF, one final newline; no coerced scalar; no secret; one command per `run:`; the header comment names the job, [ADR-0023] and [MIL-033]. |
| 2 | The file is in `.gitea/workflows/` or `.github/workflows/` with the extension `.yml` or `.yaml`, and the same workflow does not exist in both directories | Pass | A scoped workflow in `.gitea/scoped_workflows/`, the place [ADR-0019] records for it; no copy in `.github/`. |
| 3 | The file declares `name`, `on` and `jobs`; `on` lists explicit events and, where it matters, `branches` or `paths` | Pass | Triggers unchanged; `csharp-supply-chain` limits itself with `needs.secret-scan.outputs.csharp_supply_chain == 'true'`. |
| 4 | A header comment states the purpose, the triggers, the inputs, the secrets it needs, what it changes outside the repository, and the decision or milestone it implements | Pass | The header says the job runs in a C# repository without `.csharp-supply-chain-off`, what it does (locked restore, scan, SBOM kept as the artifact `sbom`), and names [ADR-0023] and [MIL-033]; the job has a read-only token and changes nothing outside the run. |
| 5 | Every job and step has a descriptive `name`, unique within its job | Pass | Job name `csharp-supply-chain`, with no space (the runner's DNS alias; a test checks every job name); the steps "Check out the repository", "Fetch the shared script", "Restore, write the SBOM and scan for vulnerable packages" and "Keep the SBOM" are unique. |
| 6 | The file passes `actionlint` (or the project's workflow validation test) and the tool version is stated | Pass | The project's validation test (`tools/validate_repo.py`, PyYAML 6.0.3) and the full offline suite pass: 1604 tests. |
| 7 | Every job declares `permissions` explicitly with the least access that works | Pass | `csharp-supply-chain` `contents: read`; `secret-scan` stays `contents: read`. Tests pin the set exactly. |
| 8 | Every action used is pinned to a full commit SHA or an exact release tag, never to a branch | Pass | `actions/checkout@v4.2.2`, `actions/upload-artifact@v3.2.1` (version 4 of the artifact actions is not supported by this git host). The shared script is fetched at the moving major tag `v4` of this organisation under its release process. |
| 9 | No secret is written in the file; a secret is read as `secrets.NAME`, passed to a step through `env:` | Pass | No secret; a test asserts that the job has no `secrets.`. |
| 10 | Untrusted text is never interpolated into a `run:` script; it is passed through `env:` | Pass | The `run:` line holds no `${{ }}`; `${{ runner.temp }}` appears only in the `with: path` of the artifact step. |
| 11 | A trigger that gives a run secrets or a write token on code from a fork or an untrusted branch does not check out or execute that code | Pass | `pull_request`, not `pull_request_target`. The job restores the pull request's projects (which can run MSBuild targets) on a read-only token with no secret, as `csharp-tests` already does. |
| 12 | A workflow that changes state outside the repository is started by hand or by a protected branch | N-A | The job changes no state outside the run; the SBOM is a run artifact. |
| 13 | The token has only the scope the job needs, and the host's built-in token is used where it is enough | Pass | The run's token with `contents: read`. |
| 14 | Every job sets `runs-on` to an explicit label and `timeout-minutes` | Pass | `ubuntu-heavy`, 20 minutes. First choice was `ubuntu-latest`; the first run in a C# repository (the shop's pull request 52) failed there because the light runner has no ICU library, so the .NET SDK aborts before the restore. The label is now `ubuntu-heavy` like `csharp-tests` and `csharp-format`, and the test of the heavy runner lists the three jobs. |
| 15 | `concurrency` is set where two runs would conflict | N-A | The job only reads; two runs cannot conflict. |
| 16 | Triggers are filtered so the workflow runs only for the changes it concerns | Pass | The job runs only when the detection finds a C# repository without `.csharp-supply-chain-off`; elsewhere it is `skipped` and installs nothing. No `paths` filter: an advisory is published without a change in the repository. |
| 17 | Tools and dependencies are installed at pinned versions in one place | Pass | The SDK (from `global.json`, else 10.0.401) and CycloneDX 6.3.2 are pinned in `tools/csharp_tests_job.py` ([RC-152]). |
| 18 | A dependency cache is used where the install is slow enough to matter | N-A | Optional; the SDK install takes about 30 s. |
| 19 | A failing step names the tool, the file and the reason in its log | Pass | The script prints one `::error::` line per vulnerable package with project, framework, package, version, severity and advisory, and one for an out-of-date lock file ([RC-152]). |
| 20 | A `run:` block is within the limit on embedded program text; a longer script is a file | Pass | The `run:` is one command of `tools/csharp_tests_job.py`. |
| 21 | Logic used by more than one workflow or repository is a reusable workflow or a composite action | Pass | A scoped job reaches every repository without a caller ([ADR-0019]); its logic is one script file. |
| 22 | Every workflow feature used is verified on the instance that runs it, and the host and version are recorded | Pending | Gitea 1.27.3 and act_runner v6.0.1. The read-back in a C# repository and in one that is not is task 7 of [MIL-033], after the release; this record gets the result there. The artifact action and the `always()` condition are the ones `csharp-tests` already uses. |
| 23 | A reusable workflow states how a caller pins it and the script it fetches | N-A | `ci.yml` is scoped, not reusable; it fetches its scripts at `v4`, as the header says. |
| 24 | A static test of the repository's workflows exists and runs on every pull request | Pass | `tests/test_validate_repo.py` pins the shape, the permissions, the timeout, the single command and the SBOM upload (always, last step, exact name and path) of `csharp-supply-chain`; `tests/test_cd_workflow.py` derives the jobs `CD` waits for from `ci.yml` and checks that the job is not among them. |
| 25 | A release workflow publishes a checksum for each release artifact | N-A | Not a release workflow. |
| 26 | A deployment workflow has a dry run, an approval step and a rollback path | N-A | Not a deployment workflow. |

## Language and Domain Results

n/a (source code).

## Overall Verdict

Go. No mandatory criterion fails; criterion 22 is completed by the read-back of task 7. The review is not
independent. Note for criterion 6 of [MIL-033] (no old test had to change): three existing tests were
changed, only to admit the new job. The job list of `test_own_ci_workflow_has_the_documented_shape`, the
outputs of `test_own_ci_secret_scan_detects_csharp_with_a_read_only_token` and the tuple of jobs that `CD`
does not wait for each gained one entry. No assertion about an existing job was removed or weakened, so the
behaviour that criterion protects is still checked. This is a stand-in judgement, recorded for S01.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Record the host and version of the first runs of `csharp-supply-chain` in a C# repository and in one that is not (criterion 22, task 7); the label was already changed to `ubuntu-heavy` after the first run | S05 | 2026-12-18 |

---

[MIL-033]: ../../milestones/mil-033-csharp-supply-chain-in-ci.md
[ADR-0023]: ../../adr/adr-0023-csharp-supply-chain-in-ci.md
[ADR-0019]: ../../adr/adr-0019-ci-and-cd-scoped-workflows.md
[RC-152]: ./rc-152-mil-033-commands.md
[QC-WF-001]: ../../../framework/qc/code/qc-workflow.md
[QC-YML-001]: ../../../framework/qc/code/qc-yaml.md
[13d9f15]: https://git.tirsystem.com/TirSystem/git-workflows/commit/13d9f159feb5993029495b517872ebffabcbaf17
[4c68e64]: https://git.tirsystem.com/TirSystem/git-workflows/commit/4c68e641ce9714bb8e75479c7e627a1e41d3db4c

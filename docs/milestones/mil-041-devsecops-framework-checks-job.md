# Every pull request is checked for its workflows, security baseline and review records

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-041 |
| CrossReference | [BC-001], [US-001], [PP-001], [MIL-021], [MIL-040], [ADR-0019], [ADR-0028], [RC-197] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-18 | Deprecated | Jens Tirsvad Nielsen | S01 | Criterion 6 accepted as a deviation | [71496ff] |
| 2026-12-18 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | The framework run of task 4 read; Go in RC-197 | [7d3d4fc] |

---

## Purpose

Decide how the scoped `CI` runs the three static checks of the framework (workflows, security
baseline, review records) on every pull request of a repository that has the framework. This is task 6
of the milestone MIL-015 (DevSecOps controls) of the repository `TirSystem/sqa-and-qc`, which S01
asked to have built on 2026-12-13.

The checks are the scripts `check-workflows.sh`, `check-baseline.sh` and `check-reviews.sh` of the
framework. The job script that fetches the framework and runs them is a file of this repository, and a
scoped workflow is read live from `main` while its scripts come from the tag `v4` ([ADR-0019]). So the
script is released before the workflow calls it.

## Deliverable

- The decision: [ADR-0028] (the job `framework-checks`).
- `tools/framework_checks_job.py` with the commands `fetch` and `run`, with offline tests.
- After a release holds the script: the job in `ci.yml`, its tests, the README, the adoption rules,
  the wiki pages in three languages and the changelog entry.

Not in this milestone: the checks themselves (framework), the release date (MIL-015 of
`sqa-and-qc`), and the recorded negative runs and reviews of MIL-015 tasks 7 and 8.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The decision is recorded and reviewed before the script is written | [ADR-0028] has a `Go` review (RC) | The script comes first |
| 2 | The job runs the three checks and a finding fails it | Offline tests show that all three run even when one fails, and that the job then ends red; a recorded run rejects a workflow without `permissions` | A check is not run, or a finding leaves the job green |
| 3 | A skipped repository is told why | Offline tests: a repository without the framework, and a framework version without a script, each get a notice that names the reason | A repository or a check is skipped silently |
| 4 | The token reaches only the fetch of the framework | The job has `contents: read`, keeps no credential from the checkout, gives the repository token to the fetch step only, and fetches the framework from the fixed address of this organisation | The token is in the environment of a check, or goes to an address the repository chooses |
| 5 | No repository turns red from the order of the merges | The workflow merges only after `v4` holds the script | The workflow names a script `v4` does not have |
| 6 | Released safely | The three checks are run on the repositories of the instance before the release, each that would turn red is fixed first, and the release type follows `guides/release-process.md` | A repository turns red on the day of the release without being known |

## Evidence of task 4

Read on 2026-12-18. The job was released in 4.21.0 (2026-12-15).

- **A recorded run** (criterion 2): the script of `v4` in a Linux container. A copy of `sqa-and-qc` with
  a workflow without `permissions` ended red in `check-workflows.sh`; the other two checks still ran.
- **The repositories with the checks:** `sqa-and-qc` (framework v0.35.0) and the framework pass all
  three. Every other repository pins a framework older than v0.34.0, which has no check scripts, so
  its checks are skipped with a notice and cannot turn it red.
- **In CI, this repository:** run 13293, job green, all three checks skipped (pin v0.33.1).
- **In CI, the framework:** run 13337 (job 35105, green, read on 2026-12-18): the job knows the
  framework and runs all three checks; each finds nothing to check there (no workflow, no Security
  Baseline, no review records). The run was started by an empty pull request (framework #191).

### Deviation accepted by S01 on 2026-12-18

Criterion 6: no trial of the checks on the repositories is recorded between RC-186 (local checkouts,
2026-12-13) and release 4.21.0. The run after the release found nothing that turns red.

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-021], release 4.0.0 (delivered) | The scoped `CI` this milestone extends |
| The check scripts of the framework (merged, not yet tagged) | The checks the job runs; MIL-015 of `sqa-and-qc` tags the framework |
| S01 | Decides when the release that carries the script is made (criterion 5) |

## Traceability

| Business Case objective / KPI / user story | Reference |
| --- | --- |
| O4 (shared quality-check workflows) | [BC-001] |
| User stories | [US-001] (no new story: the tasks are technical) |

## Ownership

| Role | Stakeholder ID (SA) |
| --- | --- |
| Owner | S05 |
| Approving reviewer | S01 |

## Target Date

2026-12-24, proposed by the author: inside the plan window, whose last decision is 2026-12-26
([PP-001]). The script is ready first; the workflow waits for the release.

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Record the decision | Write and review [ADR-0028] (criterion 1). | No | |
| 2 | Add the job script | `fetch` and `run` in `tools/framework_checks_job.py`, with tests and a recorded run in a container (criteria 2, 3 and 4). | No | |
| 3 | Wire the workflow | After the release: the job in `ci.yml`, tests, README, adoption rules, wiki pages and changelog entry (criteria 4 and 5). | No | |
| 4 | Release and read it back | Run the checks on the repositories, release, and read the job back in this repository and in the framework (criterion 6). | No | |

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[MIL-040]: ./mil-040-devsecops-supply-chain-and-dry-run.md
[ADR-0019]: ../adr/adr-0019-ci-and-cd-scoped-workflows.md
[ADR-0028]: ../adr/adr-0028-framework-checks-in-ci.md
[RC-197]: ../sqa/reviews/rc-197-mil-041-read-back.md
[71496ff]: https://git.tirsystem.com/TirSystem/git-workflows/commit/71496ff69b167095ae9550c517c3336ebc4a4013
[7d3d4fc]: https://git.tirsystem.com/TirSystem/git-workflows/commit/7d3d4fc88768ca37c3d976460cab3b44f45c7899

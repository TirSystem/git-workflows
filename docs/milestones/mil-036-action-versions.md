# The workflows use the current versions of the actions

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-036 |
| CrossReference | [BC-001], [US-001], [MIL-021], [ADR-0020], [ADR-0023] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-18 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Evidence of task 2: the job pair is green on all four runners | [9154871] |
| 2026-12-20 | Proposed | Jens Tirsvad Nielsen | S01 | Evidence of task 5: the CI of three repositories is green after release 4.23.0 | [9011a07] |

---

## Purpose

Decide whether the workflows of this repository move from `actions/checkout@v4.2.2`,
`actions/upload-artifact@v3.2.1` and `actions/download-artifact@v3.1.0` to the current releases, and
make the move with no repository turning red because of it.

The three versions were chosen when [ADR-0020] wrote that `upload-artifact@v3.2.1` is "the version this
instance supports". S01 asked on 2026-12-09 whether every action should move to the newest version.
A trial on the scratch repository `ci-readback-scratch` the same day (Gitea 28.3.0, runner 6.2.0, run 12853)
used `actions/checkout@v7.0.1`, `actions/upload-artifact@v7.0.2` and `actions/download-artifact@v8.0.2`:
10 of 12 jobs passed on `rootless-runner`, `tirsystem-runner-light` and `tirsystem-runner-pc-light`; the two
that failed on the PC runner were lost to timeouts of its connection to the instance (a final log flush and
an artifact listing), not to the versions. So the old limit no longer holds on this instance.

## Deliverable

- The rule, recorded as an amendment of [ADR-0020]: the pins are `actions/checkout@v7.0.1`,
  `actions/upload-artifact@v7.0.2` and `actions/download-artifact@v8.0.2`, each an exact release tag
  (QC-WF-001 criterion 8), with the trial of 2026-12-09 as evidence.
- Every pin in `.gitea/` (the scoped workflows `ci.yml` and `cd.yml`, the reusable workflows and the
  workflow that validates them), the expectation in `tests/test_validate_repo.py`, and the examples in
  `guides/` and the wiki pages that show a pin.
- One try of the job pair of `csharp-tests` and `csharp-coverage` with the new pins on the scratch
  repository before the merge, on a server runner and on both PC runners.
- A minor release with the entry under Changed, and the CI of three repositories read back after it.

Not in this milestone: the templates of the framework (`framework/templates/ci/` still pins
`actions/checkout@v4.2.2`; they belong to `TirSystem/sqa-qc-framework` and change there, as `AGENTS.md`
says), the workflows inside other repositories, a caller that pins an older major tag of these workflows
(it keeps the pins of that version), the runner images, and the runner configuration.

## Evidence of task 2

Run 13361 on `ci-readback-scratch`, branch `probe-job-pair`, on 2026-12-18: 12 pairs of an upload job
and a download job with `checkout@v7.0.1`, `upload-artifact@v7.0.2` and `download-artifact@v8.0.2`.
All 24 jobs are green, so criterion 3 is met.

| Runner | Green jobs |
| --- | --- |
| `rootless-runner` | 6 |
| `tirsystem-runner-light` | 3 |
| `tirsystem-runner-heavy` | 5 |
| `tirsystem-runner-pc-light` | 7 |
| `tirsystem-runner-pc-heavy` | 3 |

## Evidence of task 5

Read on 2026-12-20, after release 4.23.0 (2026-12-18).

- **Release** (criterion 6): the release page of `v4.23.0` is published, and `v4` and `v4.23.0` are the
  release commit `f50f0cc`.
- **CI after the release** (criterion 5): every job read is green.

| Repository | Reading | Result |
| --- | --- | --- |
| `chimney-wise` (C#) | Run 13405, `main` at `5130c9a` | Green, with `csharp-tests` to `csharp-coverage`; the logs show `checkout@v7.0.1`, `upload-artifact@v7.0.2` and `download-artifact@v8.0.2` |
| `repo-foundry` (another repository) | Run 13409, `main` at `e090b67` | Green, with the same three pins in the C# jobs |
| `git-workflows` | `main` at `86f981b`, merged after the release | Green |

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The decision is recorded and reviewed before any workflow changes | The amendment of [ADR-0020] has a `Go` review (RC) with the trial as evidence | A workflow changes first |
| 2 | No old pin is left in this repository's workflows | A search of `.gitea/`, `tests/`, `guides/` and `docs/wiki/` finds no `checkout@v4`, `upload-artifact@v3`, `upload-artifact@v4`, `download-artifact@v3` or `download-artifact@v4` outside review records and the changelog; `validate-workflows` passes | An old pin remains, or a pin is not an exact tag or commit |
| 3 | The artifact hand-over works with the new pair on every kind of runner | On the scratch repository the steps of `csharp-tests` and `csharp-coverage` (upload in one job, download in the next) give 12 of 12 green jobs spread over `rootless-runner`, `tirsystem-runner-light`, `tirsystem-runner-pc-light` and `tirsystem-runner-pc-heavy`; a job lost to the PC connection is run again and named | A job fails on the action itself |
| 4 | The offline tests pass | `python -m pytest` passes, with the changed expectation | A test is removed or weakened to pass |
| 5 | After the release, three repositories keep a green CI | The CI of a C# repository (the hand-over of `csharp-tests` to `csharp-coverage`), of another repository with a `ci.yml` run, and of this repository is green on a commit made after the release | A job turns red because of an action; then a patch release restores the old pins the same day and this milestone is `No-Go` |
| 6 | The change is released as a minor version by the changelog | The entry is under Changed, and `v4` and the new `v4.MINOR.0` are the release commit | No entry, or the tag did not move |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-021] (delivered) | The scoped workflows `ci.yml` and `cd.yml` that hold most of the pins |
| [ADR-0020], [ADR-0023] | The pins of the C# jobs and the artifact hand-over between them |
| S01's edit of `ci.yml` (`runs-on` labels, not yet committed in the main checkout on 2026-12-09) | Task 3 changes lines of the same file; S01 commits that edit first, or it is handed over, so the two do not conflict |
| S01 | Accepts this plan |

## Traceability

| Business Case objective / KPI / user story | Reference |
| --- | --- |
| O4 (shared quality-check and release workflows, versioned) | [BC-001] |
| The pipeline shows its order as CI and CD | [US-001] (US-001.25, US-001.26) |

## Ownership

| Role | Stakeholder ID (SA) |
| --- | --- |
| Owner | S05 |
| Approving reviewer | S01 |

## Target Date

2026-12-16 — proposed by the author, a week from 2026-12-09; the Business Case sets no deadline and the date is
inside the plan window, whose last decision is 2026-12-26 ([PP-001]).

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Decide and record | Write the amendment of [ADR-0020] that replaces the pins of the three actions with `checkout@v7.0.1`, `upload-artifact@v7.0.2` and `download-artifact@v8.0.2`, with the trial of 2026-12-09 (run 12853) as evidence and the two PC timeouts named as not caused by the versions. Review it before any workflow changes; S01's acceptance of this plan accepts the rule of the Deliverable. | No | |
| 2 | Try the job pair on the scratch repository | Run the steps of `csharp-tests` and `csharp-coverage` with the new pins on `ci-readback-scratch`, enough times to reach all four kinds of runner (criterion 3). The PC light runner reuses a downloaded action (`offline_mode`), so this also puts the three new versions in its cache and in that of the PC heavy runner before the release. | No | |
| 3 | Change the pins | Replace the pins in `.gitea/scoped_workflows/ci.yml` and `cd.yml`, the reusable workflows and `validate-workflows.yml`, the expectation at `tests/test_validate_repo.py` that reads the upload action, and the examples in `guides/` and the three-language wiki pages; start from `main` after S01's edit of `ci.yml` is in it. | No | |
| 4 | Describe it | The changelog entry under Changed (what changed and that a caller on an older major tag keeps its pins) and the wiki pages that show a pin. | No | |
| 5 | Release and read it back | Merging the changelog entry releases a minor version; then read the CI of a C# repository, of another repository and of this one on a commit made after the release (criterion 5). On a red job caused by an action, release a patch that restores the old pins and stop. | No | |

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[ADR-0020]: ../adr/adr-0020-csharp-tests-in-ci.md
[ADR-0023]: ../adr/adr-0023-csharp-supply-chain-in-ci.md
[9154871]: https://git.tirsystem.com/TirSystem/git-workflows/commit/9154871560ecfbca842eecdc351925238a10ace6
[9011a07]: https://git.tirsystem.com/TirSystem/git-workflows/commit/9011a07e9ca6f0c13252c8970bbc98293e7e0fa5

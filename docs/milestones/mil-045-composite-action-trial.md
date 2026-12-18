# A job's steps can live in their own composite action: a trial with the credential scan

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-045 |
| CrossReference | [BC-001], [US-001], [PP-001], [MIL-021], [MIL-044], [ADR-0019], [RC-198] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-18 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version; S01 asked in chat on 2026-12-18 to split `ci.yml` and `cd.yml` into underlying YAML files and to plan the trial; Go in RC-198, accepted by S01 in chat | [aee16e0] |

---

## Purpose

`ci.yml` of the scoped `CI` ([ADR-0019]) holds about twenty jobs, each with its rules and its steps in
one file. S01 asked on 2026-12-18 whether the files can be split: the scoped file keeps the rules and
dependencies, and a file of its own holds what each job does. This milestone tries that with one job,
`secret-scan`, before anything live changes.

The form tried is a composite action, `actions/<job>/action.yml`: `needs`, `if`, `runs-on`,
`permissions`, `timeout-minutes` and `outputs` stay in the scoped file, and the steps move. A reusable
workflow (`workflow_call`) is not tried: it would move the job itself and may change the status names
that `CD` and the branch protection read.

Questions that are S01's to decide. The author's recommendations:

1. **Scope.** Recommendation: `secret-scan` only. The other jobs and `cd.yml` are a later milestone,
   planned only on a Go.
2. **Where it is tried.** Recommendation: the action on a branch of this repository that is not merged,
   called by a workflow of `TirSystem/ci-readback-scratch`. Nothing on `main` changes.
3. **The moved tag.** A caller would name the major tag `v4`, and the PC runners keep downloaded
   actions (`offline_mode`). Recommendation: move a tag of a small action in the scratch repository,
   never a tag of this repository.
4. **What a failure of criterion 3 means.** Recommendation: No-Go for calling the action by a moving
   tag; the shared scripts keep their checkout step and no job is split until another way is tried.

## Deliverable

- The action `actions/secret-scan/action.yml` on a trial branch.
- The read-back in the scratch repository, and a written verdict in this document with a review.

Not in this milestone: a change to `ci.yml` or `cd.yml`, a merge of the action, a release, or a split
of any other job.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The action scans as the job does | In the scratch repository a made-up credential makes the job red with the finding named by file and line, and a clean commit leaves it green | Another result |
| 2 | The action reaches the shared scripts without a checkout step of their own | The log shows `tools/secret_scan.py` run from the downloaded action | The scripts must be fetched separately |
| 3 | A moved tag is picked up | On a runner with `offline_mode`, a run after the tag moved executes the new commit | The old commit runs |
| 4 | A stuck or red step can still be found | The log shows where the action is and which of its commands failed; what is lost against today is written down | A failing command cannot be told from the log |
| 5 | The status name is unchanged | The status reads `<workflow> / secret-scan (<event>)`, with no extra level | The name gains a level |
| 6 | The verdict is recorded | Go or No-Go for the further split, with what it would cost, reviewed (RC) | No record |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-044] (delivered) | `secret-scan` only scans, so the action has one thing to do |
| `TirSystem/ci-readback-scratch` | The place of the trial |
| The PC runners | They have `offline_mode` on, which criterion 3 is about |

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
([PP-001]).

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Write the trial action | `actions/secret-scan/action.yml` on a branch, calling `tools/secret_scan.py` through the action's own path (criteria 2 and 5). | No | |
| 2 | Run it in the scratch repository | A clean and a made-up-credential run; record the log and the status name (criteria 1, 2, 4 and 5). | No | |
| 3 | Try a moved tag | A small action in the scratch repository, called by a tag; move the tag and run again on a PC runner (criterion 3). | No | |
| 4 | Record the verdict | Evidence and Go or No-Go in this document, with its review (criterion 6). | No | |

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[MIL-044]: ./mil-044-detect-job-in-ci.md
[ADR-0019]: ../adr/adr-0019-ci-and-cd-scoped-workflows.md
[RC-198]: ../sqa/reviews/rc-198-mil-045-pp-001.md
[aee16e0]: https://git.tirsystem.com/TirSystem/git-workflows/commit/aee16e0cd9258ad0db06eb51cbfaa5a9c477d58e

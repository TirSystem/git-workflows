# A released commit keeps its CI result

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-034 |
| CrossReference | [BC-001], [US-001], [MIL-021], [ADR-0017], [ADR-0019] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-07 | Deprecated | Jens Tirsvad Nielsen | S01 | Initial version; S01 asked for the fix and accepted the plan in chat on 2026-12-07; Go in RC-169 | [a1a881f] |
| 2026-12-07 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Evidence of task 4: `CD` started by hand on the released commit passes `wait-for-ci`; Go in RC-171 | [d76deec] |

---

## Purpose

Decide how `CD` reads the `CI` result of a commit that a release has tagged, so that a run of `CD`
started by hand, or run again, works on that commit and still nothing is released or published from
an unchecked one ([ADR-0019]).

Found on 2026-12-07 on the released commit `e97e7e3` of this repository (Gitea 28.3.0): the job
`CI / secret-scan (push)` succeeded at 09:38, and the push of the tags of the release made the
instance add a status of the same name with the state `skipped` and no run behind it at 09:43. The
combined commit status answers with the newest one, so `wait-for-ci` stopped with
`[validation]` (CD run 1764). `tools/release.py` reads the validation of a commit the same way.

## Deliverable

- The rule, recorded as an amendment of [ADR-0019]: a `skipped` status with no run behind it does not
  replace an earlier status of the same name; where there is no other status, it stays `skipped`.
- That rule in one place, used by the wait of `tools/cd_pipeline.py` and the validation check of
  `tools/release.py`, with offline tests.
- The release guide, the wiki pages in three languages and the changelog entry under Fixed.
- A patch release, and a `CD` started by hand on the released commit that passes `wait-for-ci`.

Not in this milestone: a change to the triggers or jobs of `ci.yml`, to which statuses `CD` waits for,
to the wait on a manual start for a commit without any status, or to branch protection.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | A status that is `skipped` and has no run behind it is passed over when an earlier status of the same name exists | Offline tests with the statuses read from `e97e7e3`: success then such a skip passes; failure then such a skip stops as `failure`; pending then such a skip is waited for | A red or unfinished run is hidden |
| 2 | Everything else stops as before: only such skips for a name, a job that skipped itself (it has a run), a red status and a missing one | An offline test for each | A commit passes that is stopped today for another reason than the tag push |
| 3 | The statuses are read completely, also when the instance answers in several pages | An offline test where the real result is on the second page | A result outside the first page is not seen |
| 4 | The scripts make only `GET` calls to read statuses and print no secret | The tests of the calls list of both scripts pass | A new write call, or a token in the log |
| 5 | The change is released as a patch version by the changelog, and `CD` started by hand on that released commit passes `wait-for-ci` | `v4` is read back on the release commit and the log of the run says the CI is green | The run stops, or `v4` did not move |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-021] (delivered) | The jobs `wait-for-ci` and `release` of `cd.yml` |
| [ADR-0017], [ADR-0019] | The rules of the validation and of the wait that the amendment narrows |
| S01 | Accepts this plan, with the rule of the Deliverable |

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

2026-12-18 — proposed by the author, eleven days from 2026-12-07; the Business Case sets no deadline and
the date is inside the plan window, whose last decision is 2026-12-26 ([PP-001]); accepted by S01 in chat on 2026-12-07.

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Decide and record | Write the amendment of [ADR-0019] with the dated statuses of `e97e7e3` as evidence, and what a job that skipped itself looks like next to a skip with no run. Review it before the scripts change; S01's acceptance of this plan accepts the rule of the Deliverable. | No | |
| 2 | Read the real CI result | One function that reads every page of the statuses of a commit and picks, for each name, the newest status that is not a skip without a run, used by `tools/cd_pipeline.py` and `tools/release.py`; offline tests for criteria 1 to 4. | No | |
| 3 | Describe it | `guides/release-process.md`, the wiki pages in three languages and the changelog entry under Fixed. | No | |
| 4 | Release a patch version and read it back | Merging the changelog entry releases it; then start `CD` by hand on that commit and read `wait-for-ci` (criterion 5). | No | |

## Evidence of task 4

Read on 2026-12-07, after release 4.17.1.

| Fact | What the read showed |
| --- | --- |
| The release | CD made `v4.17.1` from the merged changelog and moved `v4`; `v4.17.1`, `v4` and `main` are the commit `aa34c81` |
| The case | The combined status of `aa34c81` shows all four `CI / ... (push)` as `skipped` with no run, added by the push of the tags |
| `CD` started by hand | Run 1791, job `wait-for-ci`: `The CI of aa34c81 is green.`; `release` and `sync-milestones` ran |
| Not part of this milestone | In the same run `publish-wiki` stopped on a refused connection to the instance; its page was already published by the merge before |

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[ADR-0017]: ../adr/adr-0017-scoped-release-workflow.md
[ADR-0019]: ../adr/adr-0019-ci-and-cd-scoped-workflows.md
[a1a881f]: https://git.tirsystem.com/TirSystem/git-workflows/commit/a1a881fccd31cf6d399f6147623bf9725f1d5621
[d76deec]: https://git.tirsystem.com/TirSystem/git-workflows/commit/d76deec546814c09c56f695647fa765eef43d633

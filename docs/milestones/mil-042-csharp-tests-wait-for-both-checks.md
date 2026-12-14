# A C# repository's tests start after its format and supply-chain checks

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-042 |
| CrossReference | [BC-001], [US-001], [PP-001], [MIL-021], [MIL-028], [MIL-029], [MIL-033], [ADR-0021], [ADR-0023], [RC-187], [RC-188], [RC-189] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-14 | Deprecated | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version: the C# jobs of the scoped `CI` form one pipeline after `secret-scan`, asked by S01 in chat on 2026-12-14; accepted by S01 in chat on 2026-12-14 with the plan; Go in RC-187 | [2e20d1e] |
| 2026-12-14 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Evidence of task 3: two runs of `repo-foundry` show the new order; Go in RC-189 | [c725a87] |

---

## Purpose

Decide whether the C# jobs of the scoped `CI` run as one pipeline after `secret-scan`:
`csharp-format` and `csharp-supply-chain` side by side, then `csharp-tests`, then `csharp-coverage`.
Today `csharp-tests` waits for `csharp-format` only, and `csharp-supply-chain` runs beside it
([ADR-0021], [ADR-0023]). S01 asked for the pipeline on 2026-12-14.

## Deliverable

- The amendment of [ADR-0023]: `csharp-tests` starts after `csharp-supply-chain` as well.
- The changed `needs` and condition of `csharp-tests` in `ci.yml`, its tests, the README, the wiki
  pages in three languages and the changelog entry.
- A recorded run of a C# repository that shows the order.

Not in this milestone: a separate workflow file for C#, a changed runner label, a changed check, and
the jobs of the other languages.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The decision is recorded and reviewed before the workflow is changed | The amendment of [ADR-0023] has a `Go` review (RC) | The workflow changes first |
| 2 | The tests start after both checks | `needs` of `csharp-tests` names `secret-scan`, `csharp-format` and `csharp-supply-chain`; the two checks do not wait for each other | The tests start before a check has ended, or one check waits for the other |
| 3 | A red supply chain does not hide the test result | Offline test of the condition: the tests run when `csharp-supply-chain` succeeded, failed or was skipped, and do not run when it was cancelled; a failed or cancelled `csharp-format` still holds them back | A vulnerable package skips the tests, or a red format no longer does |
| 4 | No check changes its name or its result | The job names and the status names `CI / csharp-*` are the same; a red `csharp-supply-chain` still makes the run red | A required status check of a repository no longer matches, or a red check leaves the run green |
| 5 | Read back after the merge | A run in a C# repository shows `csharp-tests` starting after both checks ended, and the time the run took is recorded next to one from before | No run is read, or the order is not the one decided |

The scoped workflow is read live from `main`, so the change reaches every C# repository when it is
merged. It needs no new script and no release.

## Evidence of task 3

Read on 2026-12-14, after the merge of the change (2026-12-14 05:30 UTC). All runs are of
`repo-foundry`, on two heavy runners; times are UTC.

| Run | Event | `csharp-format` | `csharp-supply-chain` | `csharp-tests` started | First check started to tests ended |
| --- | --- | --- | --- | --- | --- |
| 13190 (after) | pull request | 05:59:54 to 06:01:12 | 05:59:58 to 06:02:23 | 06:02:24 | 383 s |
| 13197 (after) | push | 06:07:35 to 06:10:14 | 06:07:36 to 06:08:39 | 06:10:15 | 264 s |

In both runs the two checks ran side by side and the tests started after both had ended. Before the
change, six runs of the same morning (13163, 13165, 13166, 13168, 13169 and 13174) took 275 to 505
seconds; in run 13165 the tests started before `csharp-supply-chain` had ended, as the old order
allowed. Two runs after the change are too few to say what it costs in time.

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-021], release 4.0.0 (delivered) | The scoped `CI` this milestone changes |
| [MIL-028], [MIL-029] and [MIL-033] (delivered) | The jobs `csharp-tests`, `csharp-format` and `csharp-supply-chain` |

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
| 1 | Record the decision | Amend and review [ADR-0023]: the tests wait for the supply-chain check but run when it is red (criterion 1). | No | |
| 2 | Make the tests wait for both checks | `needs` and the condition of `csharp-tests` in `ci.yml`, with tests, README, wiki pages and changelog entry (criteria 2, 3 and 4). | No | |
| 3 | Read the order back | Read a run of a C# repository after the merge, and record the order and the time (criterion 5). | No | |

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[MIL-028]: ./mil-028-csharp-tests-in-ci.md
[MIL-029]: ./mil-029-csharp-format-in-ci.md
[MIL-033]: ./mil-033-csharp-supply-chain-in-ci.md
[ADR-0021]: ../adr/adr-0021-csharp-format-in-ci.md
[ADR-0023]: ../adr/adr-0023-csharp-supply-chain-in-ci.md
[RC-187]: ../sqa/reviews/rc-187-mil-042-pp-001.md
[RC-188]: ../sqa/reviews/rc-188-adr-0023-tests-wait.md
[2e20d1e]: https://git.tirsystem.com/TirSystem/git-workflows/commit/2e20d1e6d6631d5f90653270e254c7e3bef1a8b3
[RC-189]: ../sqa/reviews/rc-189-mil-042-read-back.md
[c725a87]: https://git.tirsystem.com/TirSystem/git-workflows/commit/c725a87d022368f5e594ab36875584fd4ffef2bc

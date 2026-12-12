# The jobs of the scoped CI run on the runner that fits them

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-037 |
| CrossReference | [BC-001], [US-001], [MIL-021], [MIL-036], [RC-184] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-10 | Deprecated | Jens Tirsvad Nielsen | S01 | Initial version; S01 accepted the plan in chat on 2026-12-10; Go in RC-177 | [cc1cb2d] |
| 2026-12-12 | Accepted | Jens Tirsvad Nielsen | S01 | Criterion 5 now measures the wait for a free runner (S01's decision in chat on 2026-12-12, taken after the results were read); Evidence of task 2 added; Go in RC-184 | [809cc73] |

---

## Purpose

Decide which runner label each job of the scoped `CI` uses, and make the change with the jobs still
starting. Release 4.9.0 (MIL-030 task 8) put the two C# jobs `csharp-tests` and `csharp-format` on the
runner labelled `ubuntu-heavy` (3 CPUs, 2 GB, one job at a time) and left every other job on
`ubuntu-latest`. S01 changed the labels of all 17 jobs on 2026-12-09, after the PC runners were
registered as a light and a heavy runner, and asked for a pull request: the jobs that build, test or scan
packages run on `ubuntu-heavy`, and the others on `ubuntu-light` (1 CPU, 1.5 GB, three jobs at a time).

Read on 2026-12-09 from the instance (admin API): `ubuntu-light` is a label of `tirsystem-runner-light`
and `tirsystem-runner-pc-light`, not of `rootless-runner`, which carries `ubuntu-latest`, `ubuntu-24.04`
and `ubuntu-22.04`; `ubuntu-heavy` is a label of `tirsystem-runner-heavy` and `tirsystem-runner-pc-heavy`.
A job whose label no online runner has waits and never starts, so the change is checked on the instance.

## Deliverable

- `runs-on` of the 17 jobs of `.gitea/scoped_workflows/ci.yml`: `ubuntu-heavy` for `csharp-tests`,
  `csharp-format`, `csharp-supply-chain`, `python-tests`, `cpp-tests` and `rust-tests`, and `ubuntu-light`
  for `secret-scan`, `validate`, `opengrep`, `release-check`, `english-comments`, `csharp-coverage`,
  `python-format`, `python-coverage`, `cpp-coverage`, `rust-format` and `rust-coverage`.
- The tests that pin the labels, the README requirement, the wiki pages `Home` in three languages, and
  the changelog entry of a minor release under Changed.
- A review record of the change, with the runners the instance had when it was reviewed.
- The release, and the `CI` of three repositories read back after it, with the time each job waited.

Not in this milestone: the registration or the labels of a runner (S01 decides whether `rootless-runner`
gets the label `ubuntu-light`), the settings of the PC runners, the jobs of `cd.yml` and of the reusable
workflows (they keep `ubuntu-latest`), and the pins of the actions ([MIL-036]).

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | Every job of `ci.yml` names `ubuntu-light` or `ubuntu-heavy`, the six jobs above the second | A test reads the file and asserts exactly that; no `ubuntu-latest` is left in it | A job keeps `ubuntu-latest`, or a heavy job is on the light label |
| 2 | Both labels have an online runner when the change is released | The admin API list of runners, read the day of the release, shows at least one online runner for `ubuntu-light` and one for `ubuntu-heavy` | A label has no online runner |
| 3 | The offline tests pass | `python -m pytest` passes with the changed assertions, and the wiki check passes | A test is removed or weakened to pass |
| 4 | The change is released as a minor version by the changelog | The entry is under Changed, and `v4` and the new `v4.MINOR.0` are the release commit | No entry, or the tag did not move |
| 5 | The jobs still get a runner | After the release, the `CI` of a C# repository, of another repository and of this one is green on a commit made after it, and at least 9 of 10 jobs of each label get a runner within 10 minutes of being ready (the end of the last job they need, or the creation of the run), over the runs made after both labels have their runners; runs that are a second attempt are left out | More than 1 in 10 jobs of a label waits over 10 minutes for a runner, a job never starts, or a repository's `CI` stays pending; the labels are then restored in a patch release and this milestone is `No-Go` |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-021] (delivered) | The scoped workflow `ci.yml` |
| Release 4.9.0 of MIL-030 (delivered) | The runner label `ubuntu-heavy` and the first two jobs on it |
| S01 | Accepts this plan, and decides whether `rootless-runner` gets the label `ubuntu-light` before the release |
| This milestone before [MIL-036] task 3 | Both change `ci.yml`; the pins follow from `main` after this one is merged |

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

2026-12-11 — proposed by the author, two days from 2026-12-09; the Business Case sets no deadline and the date is
inside the plan window, whose last decision is 2026-12-26 ([PP-001]).

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Change the labels | Put S01's edit of the 17 `runs-on` values in a pull request: the tests that pin the labels, the README requirement, the wiki pages `Home` in three languages, the changelog entry 4.18.0 under Changed and the review record. The runner list of the instance is read when the change is reviewed (criterion 2). | No | |
| 2 | Release and read it back | Merging the changelog entry releases the minor version; then read the `CI` of a C# repository, of another repository and of this one on a commit made after it, with the time each job waited (criteria 4 and 5). If a job waits too long, release a patch that restores the labels and stop. | No | |

## Evidence of task 2

Read on 2026-12-12 from the API of the instance.

**Release.** `v4.18.0` was published on 2026-12-10 at 11:12 (+01:00), and `v4` and `v4.18.0` are commit `36074af`. The entry of the labels is under Changed. The release was made by the `CD` run of pull request 605; the `CD` run of pull request 599 failed, because the PC light runner lost its connection during its first `CI` job.

**Green runs after the release.** This repository: run 12961. A C# repository: `chimney-wise` run 13057. Another repository: `sqa-and-qc` run 13107.

**What happened on the way.** With the PC light runner stopped, only `tirsystem-runner-light` had `ubuntu-light`. S01 added the label to `rootless-runner`; its first such job started on 2026-12-10 at 17:44 UTC.

**Wait for a free runner.** 65 `CI` runs of five repositories had finished since the release; 7 were a second attempt and are left out. The wait of a job is the time from the end of the last job it needs, or from the creation of the run, to its start.

| Runs | Label | Jobs | Median | 9 of 10 within | Over 10 minutes | Longest |
| --- | --- | --- | --- | --- | --- | --- |
| 45 after `rootless-runner` got the label (10 December 18:02 to 12 December 12:24 UTC) | `ubuntu-light` | 219 | 4 s | 7 s | 0 | 4 min |
| The same | `ubuntu-heavy` | 105 | 53 s | 9 min 6 s | 10 (9.5%) | 32 min |
| 13 before that, after the release | `ubuntu-light` | 62 | 64 s | 9 min 2 s | 3 | 11 min |
| The same | `ubuntu-heavy` | 27 | 13 s | 3 min 52 s | 0 | 4 min |

**The first wording of criterion 5 was not met.** It counted from the push, and 13 of the 45 runs, and 6 of the 13 before them, had a job that started more than 10 minutes after the run was created. That time includes the jobs a job waits for. The heavy label also has jobs that waited more than 10 minutes for a runner, all on `tirsystem-runner-heavy`; it passes the new wording by a small margin (90.5% against 90%).

**Red runs.** Three `repo-foundry` runs after the release failed. In 12986 the PC light runner could not clone an action from GitHub. In 12958 and 13053 `csharp-tests` failed on the PC heavy runner after the logged tests had passed; the cause is not established.

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[MIL-036]: ./mil-036-action-versions.md
[RC-184]: ../sqa/reviews/rc-184-mil-037-read-back.md
[cc1cb2d]: https://git.tirsystem.com/TirSystem/git-workflows/commit/cc1cb2d60f05023dd5115cd4fd084d59d5f43642
[809cc73]: https://git.tirsystem.com/TirSystem/git-workflows/commit/809cc7317e20dd5f489962ab62ef9e3ec0811505

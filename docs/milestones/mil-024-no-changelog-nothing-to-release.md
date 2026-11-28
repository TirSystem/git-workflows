# MIL-024: A repository without a changelog ends the release job green

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-024 |
| CrossReference | [BC-001], [US-001], [MIL-020], [MIL-021], [MIL-023], [RC-125] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-11-28 | Deprecated | Jens Tirsvad Nielsen | S01 | Recorded the evidence of criteria 1 to 4; for S01 to review in the pull request | [5432acf] |
| 2026-11-28 | Accepted | Jens Tirsvad Nielsen | S01 | Gate decision Go, given by S01 in chat on 2026-11-28 | [bb21793] |

---

## Purpose

Decide that a start by hand of `CD` no longer ends red on a repository that has not opted in to the
release. The changelog is the opt-in of the job `release` (`guides/adoption-rules.md`, which says
that a repository without one ends green). A manual start runs every job, and `tools/release.py`
then fails with `ERROR: [configuration] Cannot read CHANGELOG.md` (run 11135 of
`TirSystem/iac-node-forge-winui3`, recorded as follow-up work in [MIL-023]).

## Deliverable

`tools/release.py` ends green with a message that there is nothing to release when the repository
has no `CHANGELOG.md` and no version was named, before it asks for the token. Every other
configuration error stays red. Offline tests, the changelog entry, the release guide and a patch
release.

Not in this milestone: which jobs `tools/cd_pipeline.py` plans and the file `cd.yml` (both stay as
they are), and a repository whose `CHANGELOG.md` has no release heading, which has opted in and
stays red.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | In a repository without `CHANGELOG.md` and without `RELEASE_VERSION`, the script exits 0, prints that there is nothing to release, and calls no API, also when `TOKEN_FOR_GITEA_RELEASE` is missing | Offline tests pass | The script fails, calls the API or prints no message |
| 2 | A repository that opted in stays red: a `CHANGELOG.md` that cannot be read, a missing token beside a changelog, a version named by hand with no changelog, and a `CHANGELOG_FILE` that is set and does not exist | Offline tests pass for each | One of them ends green |
| 3 | `guides/release-process.md` and the changelog say what a repository without a changelog gets, no document claims otherwise, and the wiki pages in three languages are current | The offline tests pass, `python tools/build_wiki.py --check` is clean and `CI` is green | A document contradicts the behaviour, or a check fails |
| 4 | The fix is released as a patch by merging the changelog, and a `CD` started by hand on `iac-node-forge-winui3` is green | The tag, the release page and `v4` are read back, and the log of the job `release` shows the message | `v4` is not moved, or the run ends red in `release` |

## Dependencies

| Depends on | Reason |
| --- | --- |
| Release 4.1.1 of [MIL-023] (delivered 2026-11-27), not its gate decision | A manual start reaches the job `release` on such a repository only from that release |
| [MIL-020] and [MIL-021] | They define the changelog as the trigger and the job `release` of `cd.yml`, which fetches its script at `v4` |
| S01 | Merges the changelog entry, which releases and moves `v4`, and starts `CD` by hand or gives the go-ahead |

## Traceability

| Business Case objective / KPI / user story | Reference |
| --- | --- |
| O4 (the shared release workflow behaves the same in every repository, versioned) | [BC-001] |
| A manual start runs every job of the CD (US-001.26) | [US-001] |

## Ownership

| Role | Stakeholder ID (SA) |
| --- | --- |
| Owner | S05 |
| Approving reviewer | S01 |

## Target Date

2026-12-04 — proposed by the author, one week from 2026-11-27; the Business Case sets no deadline
and the date is inside the plan window; accepted by S01 in chat on 2026-11-27.

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | End the release job green where there is no changelog | In `tools/release.py`, when `CHANGELOG_FILE` is not set, `RELEASE_VERSION` is empty and nothing is at `CHANGELOG.md`, print that there is nothing to release and return 0 before the token is read. A broken link or a folder of that name still counts as present. Offline tests of criteria 1 and 2. | No | [US-001] |
| 2 | Describe it and release a patch | `guides/release-process.md`, the docstring of the script and a Fixed entry in `CHANGELOG.md`; check the README, `guides/adoption-rules.md` and the wiki pages in three languages for a claim to correct. Merging the entry releases it; then read `v4` back and start `CD` by hand on `iac-node-forge-winui3` (criteria 3 and 4). | No | |

---

## Evidence of tasks 1 and 2

Read on 2026-11-27.

| Criterion | Evidence |
| --- | --- |
| 1, 2 | The offline tests of `tests/test_release.py`, green in `CI` of pull request 407 |
| 3 | `guides/release-process.md` and the changelog entry of 4.1.2; `python tools/build_wiki.py --check` was clean and the `CI` checks of pull request 407 were green. The README and the wiki pages had no claim to correct |
| 4 | Pull request 407 merged at `2a17b79`. The tag `v4.1.2`, its release page and `v4` read back at that commit. Run 11135 of `iac-node-forge-winui3`, attempt 2, is green in all six jobs; the job `release` checks out `v4` at `2a17b79` and logs `Nothing to release: this repository has no CHANGELOG.md.` |

Attempt 2 of criterion 4 is a rerun, not a new start by hand: the API of the host answered 404 to a
dispatch of the scoped `cd.yml`. The rerun repeats the manual start of attempt 1 (the red run of
the Purpose) on the same commit `f853248`, with the scripts fetched again at `v4`.

## Gate decision

**Go**, decided by S01 in chat on 2026-11-28. Criteria 1 to 4 are met as the evidence above shows.
S01 accepts for criterion 4 the rerun of run 11135 in place of a new start by hand.

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[MIL-020]: ./mil-020-release-on-changelog-change.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[MIL-023]: ./mil-023-repository-description-length.md
[RC-125]: ../sqa/reviews/rc-125-mil-024-pp-001.md
[5432acf]: https://git.tirsystem.com/TirSystem/git-workflows/commit/5432acfe58af5d830bc3132eb67f4d9786760383
[bb21793]: https://git.tirsystem.com/TirSystem/git-workflows/commit/bb21793f6c2b04b04a1029deb40fafbbf25b4a0f

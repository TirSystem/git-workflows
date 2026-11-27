# MIL-025: The milestone sync of a project without the submodule creates no duplicates

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-025 |
| CrossReference | [BC-001], [PP-001], [MIL-019] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-11-28 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version; reviewed (RC-126), accepted by S01 in chat on 2026-11-28 | [fe3d210] |

---

## Purpose

Decide that the milestone sync of a repository without the framework submodule no longer creates a
second milestone or issue when the git host does not answer. `tools/sync_milestones.py` clones the
framework at `FRAMEWORK_TAG`, `v0.24.5`, whose `scripts/sync-project.sh` reads a failed lookup as
"does not exist". A local run in this repository on 2026-11-27 met connection timeouts and made ten
duplicate issues (394 to 403) and a duplicate MIL-015 milestone. Framework `v0.28.0` has the fix.

## Deliverable

`FRAMEWORK_TAG` and the `framework/` pin of this repository name `v0.28.0`, with the test, the
changelog entry and a patch release.

With `v0.28.0` the sync also stops at the first request the host refuses, instead of warning and
going on. The job was red in that case before and stays red.

Not in this milestone: the pins of other repositories. A repository with its own `framework/`
submodule runs its own pinned script and gets the fix only when it moves that pin.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | Without a submodule, the sync clones the framework at `v0.28.0` and prints that tag | The offline tests pass | A test fails, or another tag is cloned or printed |
| 2 | The `framework/` pin of this repository is `v0.28.0`, a release tag | `git -C framework describe --tags` prints `v0.28.0` | A pin to an older release or an unreleased commit |
| 3 | The changelog has a Fixed entry that names the duplicate milestones and issues and the stop at the first failed request | `python tools/changelog.py check` is clean and `CI` is green | The entry is missing, or a check fails |
| 4 | The fix is released as a patch by merging the changelog | The tag, the release page and `v4` are read back, and `tools/sync_milestones.py` at `v4` names `v0.28.0` | `v4` is not moved, or it still names `v0.24.5` |

## Dependencies

| Depends on | Reason |
| --- | --- |
| Framework release `v0.28.0` (published 2026-11-27) | It has the fix; a pin moves only to a released tag |
| Release 3.0.0, which delivered the scoped sync of [MIL-019], not its gate decision | It has the sync and `FRAMEWORK_TAG`, which moves only in a release of this repository |
| S01 | Merges the changelog entry, which releases and moves `v4` |

## Traceability

| Business Case objective / KPI / user story | Reference |
| --- | --- |
| O4 (the shared workflows behave the same in every repository, versioned) | [BC-001] |

## Ownership

| Role | Stakeholder ID (SA) |
| --- | --- |
| Owner | S05 |
| Approving reviewer | S01 |

## Target Date

2026-12-04 — proposed by the author, one week from 2026-11-28; the Business Case sets no deadline
and the date is inside the plan window; accepted by S01 in chat on 2026-11-28.

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Clone framework v0.28.0 for the milestone sync | Set `FRAMEWORK_TAG` in `tools/sync_milestones.py` and the tag in `tests/test_sync_milestones.py` to `v0.28.0`, and move the `framework/` pin with `bash framework/scripts/update-framework.sh v0.28.0` (criteria 1 and 2). | No | |
| 2 | Describe it and release a patch | A Fixed entry in `CHANGELOG.md`; check the sync guide and the wiki pages in three languages for a claim to correct. Merging the entry releases it; then read the tag, the release page and `v4` back (criteria 3 and 4). | No | |

---

[BC-001]: ../business-case.md
[PP-001]: ../project-plan.md
[MIL-019]: ./mil-019-scoped-milestone-sync.md
[fe3d210]: https://git.tirsystem.com/TirSystem/git-workflows/commit/fe3d210a3e5e13ff44ea5f2d851e265e21ae6da4

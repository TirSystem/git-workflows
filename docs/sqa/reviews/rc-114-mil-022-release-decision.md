# Review Record: MIL-022 release decision (RC-114)

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-114 |
| CrossReference | [MIL-022], [QC-MIL-001], [RC-113] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-11-21 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version; accepted by S01 in chat on 2026-11-21 | [75fbeb1] |

---

## Artifact Under Review

- Instance reviewed: [MIL-022], the row of 2026-11-20 (Proposed) that records the decision of task 2 and the sentence added to the task 2 row
- Checklist used: [QC-MIL-001]
- Scope: delta re-review of criteria 1, 2 and 3, reason: the release of the rename is decided (together with [MIL-021] as 4.0.0); the earlier record is [RC-113]
- Language and domain: n/a (technical type)
- Language reviewer: none
- Mode: supervised, not independent (the AI wrote the change and prepared this evidence); S01 made the decision and accepted the row in chat on 2026-11-21.
- Review date: 2026-11-21

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | A concrete deliverable is defined for every gate | Pass | The Deliverable is unchanged; task 2 now says which release carries the change. |
| 2 | Explicit Go/No-Go criteria are stated for each gate | Pass | Criterion 10 (the release is decided and read back) still holds; the decision is now "together with MIL-021 as 4.0.0", so the read-back is the 4.0.0 tag, page and major tag. |
| 3 | Dependencies on other milestones are explicitly mapped | Pass | The dependency on [MIL-021] already named the release; the decision makes task 6 wait for it. |
| 4 | Each milestone is traceable to a Business Case objective or KPI | Pass (unchanged) | Not touched by the change. |
| 5 | Milestone owner and approving reviewer are identified | Pass (unchanged) | Not touched by the change. |
| 6 | Milestone has a defined target date consistent with project constraints | Pass (unchanged) | Not touched. The release date follows [MIL-021] (2026-12-11), later than the target date 2026-11-27 of the code tasks; the plan row and the matrix state the target date of this milestone only. |

## Findings

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| F1 | The Breaking entry stays under `## [Unreleased]` until 4.0.0, so task 6 (release) closes after [MIL-021] and the target date of the code tasks is not the release date. Criterion 10 is read back at the release. | Info | Accepted |

## Overall Verdict

Go. The three criteria that the change touches pass and nothing is a blocking finding. The review is not independent: the AI wrote the change and reviewed it. S01 decided and accepted the row in chat on 2026-11-21, so the row is `Accepted` and the row before it `Deprecated`.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Read back criterion 10 (4.0.0 tag, page, major tag) at the release of [MIL-021] | S01 | at the release |

---

[MIL-022]: ../../milestones/mil-022-token-for-github-repo.md
[MIL-021]: ../../milestones/mil-021-ci-and-cd-scoped-workflows.md
[RC-113]: ./rc-113-mil-022-pp-001.md
[QC-MIL-001]: ../../../framework/qc/artifacts/qc-milestones-gateways.md
[75fbeb1]: https://git.tirsystem.com/TirSystem/git-workflows/commit/75fbeb1b583a076ee4cf617188b97267f1a2092e

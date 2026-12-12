# Review of the read-back of MIL-037

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-184 |
| CrossReference | [MIL-037], [RC-181] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-12 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version | [809cc73] |

---

## Artifact Under Review

- Instance reviewed: delta of [MIL-037]: criterion 5 and the section Evidence of task 2
- Checklist used: [QC-MIL-001]
- Scope: delta review, reason: one criterion changed and the evidence was added
- Language and domain: n/a (technical type)
- Language reviewer: none
- Mode: autonomous, not independent (the AI measured, wrote the text and reviews it); the change of criterion 5 is S01's decision in chat on 2026-12-12
- Review date: 2026-12-12

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 2 | Explicit Go/No-Go criteria are stated for each gate | Pass | Criterion 5 has a threshold, a population, a definition of the wait and a No-Go. |
| 6 | Target date consistent with project constraints | Pass | The gate is decided on 2026-12-12, one day after its date of 2026-12-11 and inside the plan window. |

The five criteria of [MIL-037]:

| # | Result | Evidence |
| --- | --- | --- |
| 1 | Pass | The test of `tests/test_validate_repo.py` pins the labels of all 17 jobs; the suite passes. |
| 2 | Pass | [RC-181] read the instance on 2026-12-10: one online runner for each label. |
| 3 | Pass | No test was removed or weakened; the assertions name the new labels. |
| 4 | Pass | `v4.18.0` and `v4` are commit `36074af`; the entry is under Changed. |
| 5 | Pass, as changed | 100% of the light jobs and 90.5% of the heavy jobs got a runner within 10 minutes; three repositories have a green run after the release. |

## Findings

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| F1 | Criterion 5 was changed after the results were known. As first written (10 minutes from the push, every job) it was not met, and its No-Go would have restored the labels. | High | S01 chose to change the criterion; the first result is kept in the evidence |
| F2 | The heavy label passes by 0.5 percentage points: 10 of 105 jobs waited over 10 minutes, up to 32 minutes. Four more jobs moved to `ubuntu-heavy`, whose runners take one job at a time. | Medium | Open: S01 decides whether to add heavy capacity |
| F3 | `csharp-tests` of `repo-foundry` failed twice on the PC heavy runner after its logged tests passed; the cause is not established. | Medium | Open |
| F4 | The PC light runner failed jobs on its connection to the server and to GitHub. | Info | Known; a setting of the PC, not of this repository |

## Overall Verdict

Go. All five criteria pass, criterion 5 only in its changed form (F1). The review is not independent.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Watch the wait for the heavy runners and decide on more capacity (F2) | S01 | 2026-12-19 |
| Find why `csharp-tests` fails on the PC heavy runner (F3) | S05 | 2026-12-19 |

---

[MIL-037]: ../../milestones/mil-037-ci-runner-labels.md
[RC-181]: ./rc-181-ci-runner-labels.md
[QC-MIL-001]: ../../../framework/qc/artifacts/qc-milestones-gateways.md
[809cc73]: https://git.tirsystem.com/TirSystem/git-workflows/commit/809cc7317e20dd5f489962ab62ef9e3ec0811505

# Review Record: MIL-031 (C and C++ tests in the scoped CI)

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-144 |
| CrossReference | [MIL-031], [RC-143], [PP-001], [QC-MIL-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-06 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version; the plan accepted by S01 in chat on 2026-12-06 with the recommended decisions | [c365448] |

---

## Artifact Under Review

- Instance reviewed: [MIL-031] (whole document)
- Checklist used: [QC-MIL-001]
- Scope: full review of [MIL-031], reason: the milestone added with the plan of [RC-143]; this record carries its own verdict because the publish workflow finds a milestone's review by an `Instance reviewed` line that starts with its ID, and [RC-143] starts with MIL-030
- Language and domain: n/a (the registry writes MIL in English, the PO language)
- Language reviewer: none
- Mode: autonomous, not independent (the AI wrote the document and reviewed it; S01 accepted the plan in chat on 2026-12-06)
- Review date: 2026-12-06

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| MIL 1 | A concrete deliverable is defined for every gate | Pass | An ADR, a script with offline tests, the jobs `cpp-tests` and `cpp-coverage` in `ci.yml`, the documents in three languages, two releases, and repositories read back; out of scope named. |
| MIL 2 | Explicit Go/No-Go criteria are stated for each gate | Pass | Eight criteria, each checked by a list, a run read back, an offline test or the host's API. |
| MIL 3 | Dependencies on other milestones are explicitly mapped | Pass | MIL-021 release 4.0.0 and task 3 of MIL-030 (the shared module). |
| MIL 4 | Each milestone is traceable to a Business Case objective or KPI | Pass | O4 and O5. |
| MIL 5 | Milestone owner and approving reviewer are identified | Pass | S05 and S01. |
| MIL 6 | Milestone has a defined target date consistent with project constraints | Pass | 2026-12-24, inside the plan window whose last decision is 2026-12-26. |

The Project Plan rows of the milestone are reviewed in [RC-143].

## Overall Verdict

Go. Every reviewed criterion passes. The review is not independent; S01 accepted the plan in chat on
2026-12-06 with the five recommended decisions.

## Action Items

None: no criterion fails and the verdict has no condition.

---

[MIL-031]: ../../milestones/mil-031-cpp-tests-in-ci.md
[RC-143]: ./rc-143-mil-030-031-032-pp-001.md
[PP-001]: ../../project-plan.md
[QC-MIL-001]: ../../../framework/qc/artifacts/qc-milestones-gateways.md
[c365448]: https://git.tirsystem.com/TirSystem/git-workflows/commit/c365448a694f689d3933f983b70337b2d2a0d8ab

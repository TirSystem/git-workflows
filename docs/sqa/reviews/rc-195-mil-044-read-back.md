# Review of the read-back of MIL-044

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-195 |
| CrossReference | [MIL-044], [RC-193], [ADR-0019] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-18 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version | [0a8ceeb] |

---

## Artifact Under Review

- Instance reviewed: [MIL-044] (the evidence of task 5 and the gate).
- Checklists used: [QC-MIL-001].
- Scope: delta re-review; the six criteria of MIL-044 against what was built, released and read.
- Language and domain: n/a (technical type).
- Language reviewer: none.
- Mode: supervised, not independent. The AI built the change and prepared this review; S01 decides.
- Review date: 2026-12-18.

## Checklist Results

The criteria are the six Go/No-Go criteria of MIL-044.

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | The decisions are recorded and reviewed first | Pass | ADR-0019 amendment, Go in RC-194. |
| 2 | `secret-scan` only scans | Pass | Offline test in `tests/test_validate_repo.py`. |
| 3 | The language jobs run exactly where they ran | Pass | Offline tests; see F1 for the C# comparison. |
| 4 | A red scan skips everything after it | Pass | Evidence of task 5: run 13299. |
| 5 | `CD` waits for `detect` | Pass | `tests/test_cd_workflow.py` and `tests/test_cd_pipeline.py`; `CI_JOBS` holds `detect`. |
| 6 | Released and read back | Pass | Evidence of task 5: runs 13297, 13298 and 13301; the extra start is timed. |

The delta of MIL-044 against [QC-MIL-001] changes no criterion, dependency, owner or date.

## Findings

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| F1 | The scratch repository had no C# project before the release, so the C# jobs are compared with what they should do, not with a run before the split. | Low | Open |
| F2 | A runner that has lost its action cache needs GitHub at job start, so a failed connection turns a job red. The cause here was the recreate of the runner container, not the split. | Low | Open |

## Overall Verdict

Go. Every criterion is `Pass`; Accepted by S01 in chat on 2026-12-18; the two low findings
stay open.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Accept or reject this review and the gate of MIL-044: accepted in chat on 2026-12-18 | S01 | Done |

---

[MIL-044]: ../../milestones/mil-044-detect-job-in-ci.md
[RC-193]: ./rc-193-mil-044-pp-001.md
[ADR-0019]: ../../adr/adr-0019-ci-and-cd-scoped-workflows.md
[QC-MIL-001]: ../../../framework/qc/artifacts/qc-milestones-gateways.md
[0a8ceeb]: https://git.tirsystem.com/TirSystem/git-workflows/commit/0a8ceeb012b1d4ce287ce5518d1507308b5dbb2c

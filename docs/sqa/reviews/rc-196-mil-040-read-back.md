# Review of the read-back of MIL-040

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-196 |
| CrossReference | [MIL-040] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-18 | Deprecated | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version | [7e9b2fd] |
| 2026-12-18 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | The results and the verdict in the form `check-reviews.sh` reads | [caa4575] |

---

## Artifact Under Review

- Instance reviewed: [MIL-040] (the evidence of its last task and the gate).
- Checklists used: [QC-MIL-001].
- Scope: delta re-review; the seven criteria against what was built, released and read.
- Language and domain: n/a (technical type).
- Language reviewer: none.
- Mode: autonomous, not independent. The AI reviewed work it took part in.
- Review date: 2026-12-18.

## Checklist Results

The criteria are those of MIL-040, not of the checklist.

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | Decisions recorded first | N-A | Deviation accepted by S01: The decision and the first scripts are in one commit (`1e5cfe8`), so the order cannot be shown. |
| 2 | Dependencies scanned, SBOM written | Pass | The recorded run of the evidence; job 34629 of the scratch repository. |
| 3 | Not checked, or says why | Pass | Offline tests. |
| 4 | A dry run writes nothing | Pass | Offline tests. |
| 5 | A manual start of `CD` changes nothing | Pass | Offline tests; no manual start was made. |
| 6 | No red repository from the merge order | N-A | Deviation accepted by S01: The merge of 2026-12-12 broke `CI` until it was reverted. |
| 7 | Released safely | N-A | Deviation accepted by S01: The scan was not tried before the release; it was tried after it. |

The delta of MIL-040 against [QC-MIL-001] changes no criterion, dependency, owner or date.

## Findings

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| F1 | Criteria 1, 6 and 7 are not met as written and cannot be met afterwards. | Medium | Accepted as deviations by S01 in chat on 2026-12-18 |
| F2 | No Python repository of the organisation with dependencies has run the job; only projects with none. | Low | Open |

## Overall Verdict

Go. The three deviations are history; S01 accepted them in chat on 2026-12-18.

---

[MIL-040]: ../../milestones/mil-040-devsecops-supply-chain-and-dry-run.md
[QC-MIL-001]: ../../../framework/qc/artifacts/qc-milestones-gateways.md
[7e9b2fd]: https://git.tirsystem.com/TirSystem/git-workflows/commit/7e9b2fd44901229d09187bca7fc389bd69227d2c
[caa4575]: https://git.tirsystem.com/TirSystem/git-workflows/commit/caa457565e8120b5fa12ea6f54ee554e224057c9

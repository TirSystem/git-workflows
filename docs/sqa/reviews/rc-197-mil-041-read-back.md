# Review of the read-back of MIL-041

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-197 |
| CrossReference | [MIL-041] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-18 | Deprecated | Jens Tirsvad Nielsen | AI as stand-in for S01 | The results in the form `check-reviews.sh` reads; the read-back of task 4 stays in F1 | [caa4575] |
| 2026-12-18 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Criterion 6 accepted as a deviation by S01; one condition left | [71496ff] |

---

## Artifact Under Review

- Instance reviewed: [MIL-041] (the evidence of its last task and the gate).
- Checklists used: [QC-MIL-001].
- Scope: delta re-review; the six criteria against what was built, released and read.
- Language and domain: n/a (technical type).
- Language reviewer: none.
- Mode: autonomous, not independent. The AI reviewed work it took part in.
- Review date: 2026-12-18.

## Checklist Results

The criteria are those of MIL-041, not of the checklist.

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | Decision recorded first | Pass | `a9ff980` comes before the script in `60f0fc2`. |
| 2 | Three checks run, a finding fails the job | Pass | Offline tests; the recorded run of the evidence. |
| 3 | A skip is told why | Pass | Offline tests; the notices in the runs read. |
| 4 | The token reaches only the fetch | Pass | The job in `ci.yml`: `contents: read`, `persist-credentials: false`, the token on the fetch step only. |
| 5 | No red repository from the merge order | Pass | `v4` was 4.20.0, which holds the script, when the job was merged (#635). |
| 6 | Released safely | N-A | Deviation accepted by S01: No record of a trial after RC-186 and before release 4.21.0. The run after the release found nothing that turns red. |

The delta of MIL-041 against [QC-MIL-001] changes no criterion, dependency, owner or date.

## Findings

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| F1 | The job has not run in the framework repository. | Medium | Open; read its next `CI` run |
| F2 | In this repository all three checks are skipped, because its framework pin (v0.33.1) is older than the scripts (v0.34.0). | Medium | Open; move the pin |
| F3 | Criterion 6 is not shown to be met before the release. | Medium | Accepted as a deviation by S01 in chat on 2026-12-18 |

## Overall Verdict

Go-with-conditions. Condition, S05, before 2026-12-24: the job is read in a `CI` run of the framework
(F1). Criterion 6 is a deviation S01 accepted on 2026-12-18 (F3).

---

[MIL-041]: ../../milestones/mil-041-devsecops-framework-checks-job.md
[QC-MIL-001]: ../../../framework/qc/artifacts/qc-milestones-gateways.md
[caa4575]: https://git.tirsystem.com/TirSystem/git-workflows/commit/caa457565e8120b5fa12ea6f54ee554e224057c9
[71496ff]: https://git.tirsystem.com/TirSystem/git-workflows/commit/71496ff69b167095ae9550c517c3336ebc4a4013

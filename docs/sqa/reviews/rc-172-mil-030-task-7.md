# Review Record: the read-back of the Python jobs and its two fixes (MIL-030 task 7)

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-172 |
| CrossReference | [MIL-030], [QC-MIL-001], [QC-WF-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-08 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version; verdict Go on the Evidence of task 7 of MIL-030 and the fixes of 4.17.2 and 4.17.3 | [c090c4b] |

---

## Artifact Under Review

- Instance reviewed: the Evidence of task 7 of [MIL-030], and the changes of the conditions of the test and coverage jobs in `.gitea/scoped_workflows/ci.yml` (pull requests 573 and 574)
- Checklist used: [QC-MIL-001]; [QC-WF-001] for the workflow
- Scope: delta review of the Go / No-Go criteria 3 to 6 and 8 to 10, and of the six changed conditions
- Language and domain: n/a (technical type)
- Language reviewer: none
- Mode: autonomous, not independent (the agent made the fixes and read them back; the AI reviewed them as stand-in for S01)
- Review date: 2026-12-08

The workflow changes were merged by S01 before this record was written.

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| MIL 3 to 6 | The jobs are skipped, red, green and publish as stated | Pass | Evidence of task 7. The untouched C# root files rest on the offline tests. |
| MIL 8 and 9 | Released, `v4` moved, C# on the heavy runner | Pass | `v4` at `v4.17.3`; run 12565 of `repo-foundry`. |
| MIL 10 | A skipped format job does not hold the tests back, a red one does | Pass | Failed twice, fixed, then runs 12611 and 12628. C# with the check opted out was not read back. |
| WF | The conditions are pinned by tests and give the jobs no new permission | Pass | `tests/test_validate_repo.py`; full suite 1724 passed. |

## Overall Verdict

Go. No reviewed criterion fails after the two fixes. The review is not independent. Stand-in
decisions: the fixes also cover the Rust jobs of MIL-032, which had the same condition; C# is
accepted on the tests and the probe runs, without a read-back of its own.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Repair the action cache of the runner `tirsystem-runner-pc-light`: the checkout failed there with `MODULE_NOT_FOUND` (jobs 24728 and 24808 of `ci-readback-scratch`) | S01 | 2026-12-18 |

---

[MIL-030]: ../../milestones/mil-030-python-tests-in-ci.md
[QC-MIL-001]: ../../../framework/qc/artifacts/qc-milestones-gateways.md
[QC-WF-001]: ../../../framework/qc/code/qc-workflow.md
[c090c4b]: https://git.tirsystem.com/TirSystem/git-workflows/commit/c090c4bde71f2ba1327a3ea8d26627b536e1f016

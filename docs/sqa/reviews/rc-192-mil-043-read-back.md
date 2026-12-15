# Review of the read-back of MIL-043

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-192 |
| CrossReference | [MIL-043], [RC-191], [ADR-0029] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-14 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version | [6f1fe50] |

---

## Artifact Under Review

- Instance reviewed: [MIL-043] (the evidence of task 5 and the gate).
- Checklists used: [QC-MIL-001].
- Scope: delta re-review; the six criteria of MIL-043 against what was built, released and read.
- Language and domain: n/a (technical type).
- Language reviewer: none.
- Mode: supervised, not independent. The AI built the change and prepared this review; S01 decides.
- Review date: 2026-12-14.

## Checklist Results

The criteria are the six Go/No-Go criteria of MIL-043.

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | Decision recorded first | Pass | ADR-0029 has a Go review (RC-190); see F1. |
| 2 | A leak fails the job | Pass | Evidence of task 3: the container probes, red with a leak and green without. |
| 3 | Only the tests are judged | Pass | Evidence of task 3: no finding from CTest, CMake or the shell. |
| 4 | The opt-out and the suppressions work | Pass | Offline tests of `tools/cpp_tests_job.py`; the probe with `.cpp-valgrind-off`. |
| 5 | Released safely | Pass | Evidence of task 1: no repository turns red. Released as 4.20.0, a minor release, as ADR-0029 sets out. |
| 6 | The job stays inside its time limit | Pass | Evidence of task 5: the job took 74 s, with about 23 s to install and 5 s to check. |

The delta of MIL-043 against [QC-MIL-001] changes no criterion, dependency, owner or date.

## Findings

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| F1 | ADR-0029 and the script are in one commit, so the history does not show that the decision came first. | Low | Open |
| F2 | That a leak turns the job red was shown in a container; the scratch repository has no leak, so no released run has been read red. | Low | Open |
| F3 | The job installs `valgrind` from the distribution's archive on each run, so an outage of the archive makes it red (stated in ADR-0029). | Low | Open |

## Overall Verdict

Go. Every criterion is `Pass`. Accepted by S01 in chat on 2026-12-14; the three low findings
stay open.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Accept or reject this review and the gate of MIL-043: accepted in chat on 2026-12-14 | S01 | Done |

---

[MIL-043]: ../../milestones/mil-043-valgrind-in-cpp-tests.md
[RC-191]: ./rc-191-mil-043-pp-001.md
[ADR-0029]: ../../adr/adr-0029-valgrind-in-cpp-tests.md
[QC-MIL-001]: ../../../framework/qc/artifacts/qc-milestones-gateways.md
[6f1fe50]: https://git.tirsystem.com/TirSystem/git-workflows/commit/6f1fe50964c79a9c3824a0786f73093d1fb8ee16

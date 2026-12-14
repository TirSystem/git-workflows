# Review of the amendment of ADR-0023: the tests wait for the supply-chain check

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-188 |
| CrossReference | [ADR-0023], [MIL-042] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-14 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version | [2e20d1e] |

---

## Artifact Under Review

- Instance reviewed: [ADR-0023] (the amendment for [MIL-042]).
- Checklists used: [QC-ADR-001].
- Scope: delta re-review of the amendment.
- Language and domain: n/a (technical type).
- Language reviewer: none.
- Mode: autonomous, not independent. The AI wrote the documents and reviewed them.
- Review date: 2026-12-14.

## Checklist Results

ADR-0023 against [QC-ADR-001]:

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | ID matches the file | Pass | ADR-0023 matches the file. |
| 2 | Context, forces and options | Pass | The amendment states what S01 asked for and what it changes. |
| 3 | Two options or a reason | Pass | Two choices for a red supply chain: block the tests, or let them run. |
| 4 | Decision is unhedged | Pass | The tests wait for the job and run when it is red. |
| 5 | Positive and negative consequences | Pass | One pipeline to read on a run; a slower run where the heavy runners are busy. |
| 6 | Quality impacts named | Pass | Performance (a slower run) and reliability (test results stay visible) are named. |
| 7 | Affected artifacts | Pass | MIL-042 and ADR-0021 are listed. |
| 8 | Status history | Pass | The earlier row is deprecated, the new one accepted; the two latest are kept. |
| 9 | Successor named | N-A | Nothing is superseded. |
| 10 | Language | Pass | Technical English. |
| 11 | Status values | Pass | Accepted. |
| 12 | Security consequences | Pass | No token, permission or input changes; the job and its check are as before. |

## Findings

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| F1 | The supply-chain check runs before the tests now, so its 20-minute timeout is the longest the tests can be held back by it. | Low | Open; MIL-042 task 3 records the time |

## Overall Verdict

Go. Every Mandatory criterion is `Pass` or `N-A`.

---

[ADR-0023]: ../../adr/adr-0023-csharp-supply-chain-in-ci.md
[MIL-042]: ../../milestones/mil-042-csharp-tests-wait-for-both-checks.md
[QC-ADR-001]: ../../../framework/qc/artifacts/qc-adr.md
[2e20d1e]: https://git.tirsystem.com/TirSystem/git-workflows/commit/2e20d1e6d6631d5f90653270e254c7e3bef1a8b3

# Review of the amendment of ADR-0023: the SBOM holds only the shipped projects

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-201 |
| CrossReference | [ADR-0023], [MIL-046] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2027-01-01 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version | [21d2587] |

---

## Artifact Under Review

- Instance reviewed: [ADR-0023] (the amendment for [MIL-046]).
- Checklists used: [QC-ADR-001].
- Scope: delta re-review of the amendment.
- Language and domain: n/a (technical type).
- Language reviewer: none.
- Mode: supervised, not independent. The AI wrote the documents; S01 decides.
- Review date: 2027-01-01.

## Checklist Results

ADR-0023 against [QC-ADR-001]:

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | ID matches the file | Pass | ADR-0023 matches the file. |
| 2 | Context, forces and options | Pass | The finding of the read-back, the trial of four ways with its commit and run, and what the tool recognises as a test project. |
| 3 | Two options or a reason | Pass | Four ways tried; three not chosen, and a fourth, marking projects in each repository, with its reason. |
| 4 | Decision is unhedged | Pass | Four numbered points; the fallback for a target that cannot be filtered is stated, not left open. |
| 5 | Positive and negative consequences | Pass | The SBOM lists only what is shipped; a solution file is written and read, and shipped code under `tests/` is left out. |
| 6 | Quality impacts named | Pass | Maintainability (no mark in each repository) and the unchanged scan are named. |
| 7 | Affected artifacts | Pass | MIL-046 is in the list and in CrossReference. |
| 8 | Status history | Pass | The earlier row is deprecated, the new one accepted; the two latest are kept, the oldest and its link are removed. |
| 9 | Successor named | N-A | Nothing is superseded. |
| 10 | Language | Pass | Technical English. |
| 11 | Status values | Pass | Accepted. |
| 12 | Security consequences | Pass | The scan still reads every project; the job writes only a solution file in its workspace and no permission changes. |

## Findings

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| F1 | The trial ran on a `.slnx` with projects at the top level only; folders and the old `.sln` are covered by the offline tests of MIL-046 task 3, not by a trial. | Low | Open |
| F2 | The amendment is accepted after the Target Date of MIL-046, 2026-12-24, and the plan window ended on 2026-12-26; S01 decides the new date. | Low | Open |

## Overall Verdict

Go. Every Mandatory criterion is `Pass` or `N-A`. S01 accepted the recommended way in chat on 2027-01-01; the
two low findings stay open.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Set a new Target Date for MIL-046 and the plan | S01 | Before task 3 starts |

---

[ADR-0023]: ../../adr/adr-0023-csharp-supply-chain-in-ci.md
[MIL-046]: ../../milestones/mil-046-sbom-shipped-projects.md
[QC-ADR-001]: ../../../framework/qc/artifacts/qc-adr.md
[21d2587]: https://git.tirsystem.com/TirSystem/git-workflows/commit/21d2587b010b9544bf13a954f884c72bd053f7f2

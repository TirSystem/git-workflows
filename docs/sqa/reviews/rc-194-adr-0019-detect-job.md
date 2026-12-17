# Review of the detect job amendment of ADR-0019

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-194 |
| CrossReference | [ADR-0019], [MIL-044] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-18 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version | [1f04458] |

---

## Artifact Under Review

- Instance reviewed: [ADR-0019] (the amendment of 2026-12-18: the Decision bullet "The detect job", the two Affected Artifacts rows and the CrossReference).
- Checklist used: [QC-ADR-001]
- Scope: delta review of the changed text only; reason: task 1 of [MIL-044] records the decision S01 took with the plan on 2026-12-18. Earlier records of [ADR-0019]: [RC-117], [RC-129].
- Language and domain: n/a (technical type)
- Language reviewer: none
- Mode: supervised, not independent (the AI wrote the amendment and this review; S01 decides)
- Review date: 2026-12-18

## Checklist Results

[ADR-0019] against [QC-ADR-001]:

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | The ID (`ADR-NNNN`, 4-digit) matches the filename number and is unique and sequential | Pass | Unchanged; an amendment, not a new ADR. |
| 2 | Context states the problem, the forces (cost, risk, constraints) and the options evaluated | Pass | The problem is in [MIL-044] and the bullet: one required check does three things. The forces named: a required check that repositories name by pattern, one more job start. |
| 3 | At least two options were considered, or the absence of alternatives is justified | Pass | Three: keep the detection in `secret-scan`, rename it, split it. |
| 4 | Decision is stated in one or two unhedged sentences and matches one of the evaluated options | Pass | "The steps ... move out of `secret-scan` into a job `detect`", the split. |
| 5 | Consequences list both Positive and Negative outcomes | Pass | The bullets name the order, the CD wait and the extra job start; the positive outcome is the single-purpose check. Stated in the bullet rather than a separate list, as the earlier amendments do. |
| 6 | Quality-attribute impacts are named where the decision affects them | Pass | Cost: one more job start, to be timed in task 5 (not yet measured). |
| 7 | Affected Artifacts are listed as links, and each is also in CrossReference | Pass | [MIL-044] and [RC-194] are in both. |
| 8 | Status changes are recorded as new Version History rows with a Change summary and Commit link; retained rows are never rewritten | Pass | A new row with `pending`; the oldest row and its link were dropped to keep the two latest rows. |
| 9 | A superseded or deprecated ADR names its successor, and the successor links back | N-A | Nothing is superseded. |
| 10 | Written in business or technical language of the domain, with no unexplained abbreviations | Pass | |
| 11 | Status is one of the allowed values in every Version History row | Pass | `Deprecated`, `Accepted`. |
| 12 | A decision that affects security names its security consequences and the Threat Model entry or Security Baseline control it touches | Pass | The bullet "Security" names them: no secret, `contents: read`, the same scripts, the trust boundary unchanged. No Threat Model entry or baseline control is touched. |

## Overall Verdict

Go. Every reviewed criterion passes. The review is not independent; S01 accepted the five choices in chat on 2026-12-18, and has not yet read the final wording of the amendment.

The statement that a red scan skips `detect` and every job after it is designed behaviour, not yet run; criterion 4 of [MIL-044] checks it in task 5.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Read the wording of the amendment and return it if it differs from the five choices | S01 | 2026-12-24 |
| Verify the red-scan skip and time the extra job start, in task 5 | S05 | 2026-12-24 |

---

[ADR-0019]: ../../adr/adr-0019-ci-and-cd-scoped-workflows.md
[MIL-044]: ../../milestones/mil-044-detect-job-in-ci.md
[RC-117]: ./rc-117-adr-0019.md
[RC-129]: ./rc-129-adr-0019-adr-0012.md
[QC-ADR-001]: ../../../framework/qc/artifacts/qc-adr.md
[1f04458]: https://git.tirsystem.com/TirSystem/git-workflows/commit/1f04458620a0bf58710442be04bf9e78b6245c63

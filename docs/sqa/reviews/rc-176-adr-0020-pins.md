# Review of the amendment of ADR-0020 and ADR-0023 (the versions of the actions, MIL-036 task 1)

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-176 |
| CrossReference | [MIL-036], [ADR-0020], [ADR-0023], [QC-ADR-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-09 | Deprecated | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version | [8b4f6e1] |
| 2026-12-18 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | F1 closed: the PC light runner ran the hand-over | [9154871] |

---

## Artifact Under Review

- Instance reviewed: the amendment of 2026-12-09 of [ADR-0020] (the pins of `checkout`, `upload-artifact` and `download-artifact`; one Negative consequence added) and the one changed pin of [ADR-0023]
- Checklist used: [QC-ADR-001]
- Scope: delta review of the changed passages, reason: task 1 of [MIL-036]; the decision must be reviewed before any workflow changes
- Language and domain: n/a (technical type)
- Language reviewer: none
- Mode: autonomous, not independent (the AI wrote the amendment and this review); S01 accepted the plan, and with it the rule of the Deliverable, in chat on 2026-12-09
- Review date: 2026-12-09

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | The ID matches the filename number and is unique and sequential | Pass | Unchanged: ADR-0020 and ADR-0023. |
| 2 | Context states the problem, the forces and the options evaluated | Pass | The amendment names the old claim ("the version this instance supports"), S01's question, and the trial that tests it. |
| 3 | At least two options were considered | Pass | Three: keep the old pins, move to `upload-artifact@v4.6.2`, move to the current releases. |
| 4 | Decision is stated unhedged and matches an evaluated option | Pass | The pins are `checkout@v7.0.1`, `upload-artifact@v7.0.2` and `download-artifact@v8.0.2`, the third option. |
| 5 | Consequences list both Positive and Negative outcomes | Pass | A Negative consequence was added: a new version is downloaded once on every runner and a failed first download turns that job red. The Positive ones are unchanged. |
| 6 | Quality-attribute impacts are named where the decision affects them | Pass | Reliability (the PC runner cache) is named; no performance change was measured. |
| 7 | Affected Artifacts are listed as links, and each is also in CrossReference | Pass | [MIL-036] and [ADR-0023] were added to both. |
| 8 | Status changes are new Version History rows with a Change summary and Commit link; retained rows are never rewritten | Pass | One new `Accepted` row in each ADR, the earlier row `Deprecated`, the oldest of ADR-0020 dropped; the commit is resolved after the commit. |
| 11 | Status is one of the allowed values in every row | Pass | `Accepted` and `Deprecated` only. |
| 12 | A decision that affects security or a trust boundary names its consequences | Pass | The trust boundary is unchanged: the three actions run with the permissions the jobs already give them. Each is pinned to an exact release tag, which a maintainer of the action could move; a commit pin was not asked for and QC-WF-001 criterion 8 accepts a tag. |

## Evidence Checked

Read on 2026-12-09 on `TirSystem/ci-readback-scratch`:

- Run 12853, branch `probe-new-actions`: 10 of 12 jobs passed; `download-2` failed on a `ListArtifacts` request that timed out and `upload-6` on a final log flush that timed out, both on `tirsystem-runner-pc-light`.
- Runs 12861, 12863, 12864 and 12867, branch `probe-job-pair`: 20, 20, 20 and 36 jobs passed on `rootless-runner`, `tirsystem-runner-light`, `tirsystem-runner-heavy` and `tirsystem-runner-pc-heavy`. Run 12866 had 17 failures from a mistake in the test file (the names of the files it checked), fixed and repeated as run 12867.
- No job of the hand-over trial reached `tirsystem-runner-pc-light`; criterion 3 of [MIL-036] stays open for that runner and is read again in task 2.

## Findings

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| F1 | The PC light runner has not yet run the hand-over of the new pair; its connection to the instance was failing during the trial. | Info | Closed: run 13361 of 2026-12-18, 7 green jobs on the PC light runner |
| F2 | The framework templates (`framework/templates/ci/`) keep `checkout@v4.2.2`. | Info | Out of scope of [MIL-036], to be proposed in the framework repository |

## Overall Verdict

Go. All criteria of the delta pass and no finding blocks the amendment. The review is not independent.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Repeat the hand-over trial on `tirsystem-runner-pc-light` before the release (F1) | S05 | 2026-12-14 |

---

[MIL-036]: ../../milestones/mil-036-action-versions.md
[ADR-0020]: ../../adr/adr-0020-csharp-tests-in-ci.md
[ADR-0023]: ../../adr/adr-0023-csharp-supply-chain-in-ci.md
[QC-ADR-001]: ../../../framework/qc/artifacts/qc-adr.md
[8b4f6e1]: https://git.tirsystem.com/TirSystem/git-workflows/commit/8b4f6e16fc01acc50801236f12ea6500574a55b5
[9154871]: https://git.tirsystem.com/TirSystem/git-workflows/commit/9154871560ecfbca842eecdc351925238a10ace6

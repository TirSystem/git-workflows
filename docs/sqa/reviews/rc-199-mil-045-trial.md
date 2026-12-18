# Review of the trial of MIL-045

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-199 |
| CrossReference | [MIL-045], [RC-198] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-18 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version | [53b4f4a] |

---

## Artifact Under Review

- Instance reviewed: [MIL-045] (the evidence, the verdict and the gate).
- Checklists used: [QC-MIL-001].
- Scope: delta re-review; the six criteria of MIL-045 against what was tried.
- Language and domain: n/a (technical type).
- Language reviewer: none.
- Mode: supervised, not independent. The AI ran the trial and prepared this review; S01 decides.
- Review date: 2026-12-18.

## Checklist Results

The criteria are those of MIL-045, not of the checklist.

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | The action scans as the job does | Pass | Runs 13348 and 13349. |
| 2 | The action reaches the shared scripts | Pass | The log of run 13349. |
| 3 | A moved tag is picked up | Fail | Runs 13352 to 13354: `pc-light` kept the old commit in 15 of 15 jobs. |
| 4 | A stuck or red step can still be found | Pass | What is lost is written down; see F2. |
| 5 | The status name is unchanged | Pass | `Trial / secret-scan (push)`. |
| 6 | The verdict is recorded | Pass | "Evidence and verdict" of MIL-045 and this record. |

The delta of MIL-045 against [QC-MIL-001] changes no criterion, dependency, owner or date.

## Findings

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| F1 | A runner with `offline_mode` keeps an old commit of a tag it has downloaded. | High | Open; blocks the split by a moving tag |
| F2 | A composite action shows as one step, so the time and status of each inner step are not seen. | Low | Open |
| F3 | The trial called the action from an ordinary workflow, not from a scoped one (F1 of RC-198). | Low | Open |

## Overall Verdict

No-Go. Criterion 3 is `Fail`: no job of `CI` or `CD` is moved into a composite action that is called
by a moving tag. Accepted by S01 in chat on 2026-12-18; no other way is planned.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Accept or reject this review: accepted in chat on 2026-12-18 | S01 | Done |

---

[MIL-045]: ../../milestones/mil-045-composite-action-trial.md
[RC-198]: ./rc-198-mil-045-pp-001.md
[QC-MIL-001]: ../../../framework/qc/artifacts/qc-milestones-gateways.md
[53b4f4a]: https://git.tirsystem.com/TirSystem/git-workflows/commit/53b4f4a94883ced2bb68b21767d9ea085525cc9d

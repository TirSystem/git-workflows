# Review Record: the MIL-028 rows of the Project Plan after ADR-0020

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-136 |
| CrossReference | [PP-001], [MIL-028], [ADR-0020], [QC-PP-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-05 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version; verdict Go in autonomous mode, the pull request merged by the AI when its checks are green; open to challenge by S01 in the run summary | [131d76a] |

---

## Artifact Under Review

- Instance reviewed: [PP-001], the Version History row of 2026-12-05 for MIL-028 task 6: the assumption, the gateway row and the scope row of [MIL-028]
- Checklist used: [QC-PP-001]
- Scope: delta review of criteria 3, 4, 5, 8, 11, 14 and 15, reason: the rows follow S01's change of decision 1 ([ADR-0020], the branch `coverage`) and the two jobs of task 5; earlier record [RC-133]
- Language and domain: n/a (the registry writes PP in English, the PO language)
- Language reviewer: none
- Mode: autonomous, not independent (the AI wrote the change and reviewed it; S01 can challenge it in the run summary)
- Review date: 2026-12-05

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| PP 3 | Every decision date lies inside the plan's window and is consistent with the linked document | Pass | Unchanged: 2026-12-18 in the plan and in [MIL-028]. |
| PP 4 | Every in-scope item of the Business Case is delivered at a named gateway | Pass | The scope row still names [MIL-028]; it now says the branch `coverage`, as [ADR-0020] decided. |
| PP 5 | Dependencies are stated, acyclic and consistent with the schedule order | Pass | The assumption now depends on the badge format of ADR-0010, not on its branch `badges`, which [ADR-0020] leaves untouched; the dependency view is unchanged. |
| PP 8 | Planning assumptions are listed with their source | Pass | The assumption names [ADR-0020] as the source of the branch `coverage`. |
| PP 11 | Each gateway's main deliverable matches the deliverable of its document | Pass | Two jobs, `csharp-tests` (read-only) and `csharp-coverage`, and the branch `coverage`, as the Deliverable of [MIL-028] says after its task 1 change. |
| PP 14 | Each gateway is linked to its issue-tracker milestone, or marked as not yet synced | Pass | The row names its issues, #446 to #452, published by `CD` after [MIL-028] was accepted. |
| PP 15 | The plan is a singleton, changes recorded in Version History | Pass | Two rows kept: the MIL-028 row of RC-133 and this one; the dropped row's commit link definition is removed. On Go this row becomes `Accepted` and the RC-133 row `Deprecated`. |

The other criteria are not affected: no gateway, date, owner, risk or diagram changed. The risk row
of [MIL-028] still holds; task 1 answered its first question.

## Language and Domain Results

n/a (see above).

## Overall Verdict

Go. Every reviewed criterion passes. The review is not independent; the change only carries S01's
decision of 2026-12-05 and the accepted [ADR-0020] into the plan.

## Action Items

None: no criterion fails and the verdict has no condition.

---

[PP-001]: ../../project-plan.md
[MIL-028]: ../../milestones/mil-028-csharp-tests-in-ci.md
[ADR-0020]: ../../adr/adr-0020-csharp-tests-in-ci.md
[RC-133]: ./rc-133-mil-028-pp-001.md
[QC-PP-001]: ../../../framework/qc/artifacts/qc-project-plan.md
[131d76a]: https://git.tirsystem.com/TirSystem/git-workflows/commit/131d76a21fb8cd24435d407f3027259dc6ffb688

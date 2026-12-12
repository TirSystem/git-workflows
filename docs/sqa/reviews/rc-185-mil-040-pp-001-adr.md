# Review of MIL-040, its plan entry, ADR-0027 and the amendment of ADR-0017

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-185 |
| CrossReference | [MIL-040], [PP-001], [ADR-0027], [ADR-0017] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-12 | Deprecated | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version | [1e5cfe8] |
| 2026-12-12 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Delta: ADR-0027 changed after the code review | [61c3f1f] |

---

## Artifact Under Review

- Instance reviewed: [MIL-040]; the delta of [PP-001] (the row, window note, Gantt lines, scope
  coverage row, dependency line, risk and link of MIL-040); [ADR-0027]; the amendment of [ADR-0017].
- Checklists used: [QC-MIL-001] for the milestone, [QC-PP-001] for the plan, [QC-ADR-001] for the
  decisions.
- Scope: full review of MIL-040 and ADR-0027; delta re-review of PP-001 and ADR-0017.
- Language and domain: n/a (technical type).
- Language reviewer: none.
- Mode: autonomous, not independent. The AI wrote the documents and reviewed them.
- Review date: 2026-12-12.

## Checklist Results

MIL-040 against [QC-MIL-001]:

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | A concrete deliverable is defined for every gate | Pass | Two decisions, three scripts with named commands and settings, then the workflow and documents; what is left out is stated. |
| 2 | Explicit Go/No-Go criteria are stated for each gate | Pass | Seven criteria, each with a Go cell, a No-Go cell and a check that decides it. |
| 3 | Dependencies on other milestones are explicitly mapped | Pass | MIL-021, MIL-030 and MIL-033 (delivered) and S01 for the release. |
| 4 | Each milestone is traceable to a Business Case objective or KPI | Pass | O4 of BC-001; US-001. |
| 5 | Milestone owner and approving reviewer are identified | Pass | S05 and S01. |
| 6 | Milestone has a defined target date consistent with project constraints | Pass | 2026-12-24, inside the plan window, which ends 2026-12-26. |

PP-001 delta against [QC-PP-001]:

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | The plan states its start date, end date and constraint | Pass | Unchanged: the window ends 2026-12-26. |
| 2 | Every milestone or gateway is listed once with its document, decision date and owner | Pass | One row for MIL-040. |
| 3 | Every decision date lies inside the plan's window and is consistent with the linked `MIL-*` document | Pass | 2026-12-24 in both. |
| 4 | Every in-scope item of the Business Case is delivered at a named gateway | Pass | No item added or dropped; one scope coverage row. |
| 5 | Dependencies between gateways are stated, acyclic and consistent with the schedule order | Pass | Only delivered releases come before it. |
| 6 | What happens on a No-Go | Pass | The plan's rule is unchanged: later windows move by the rework time. |
| 7 | Owners, reviewers and escalation roles use Stakeholder Analysis IDs | Pass | S05 and S01. |
| 8 | Planning assumptions have a source | Pass | The window note names the date as the author's proposal and S01's request. |
| 9 | Plan risks are listed with impact and a mitigation | Pass | One row for the red repositories and the merge order. |
| 10 | Open issues | Pass | None added; none contradicts the new row. |
| 11 | Main deliverable matches the milestone | Pass | The row summarises it. |
| 12 | User stories or why not | Pass | None (technical tasks). |
| 13 | Schedule and dependency views agree | Pass | Table, Gantt and dependency line give the same order; the diagram was not rendered. |
| 14 | Each gateway is linked to its issue-tracker milestone, or marked as not yet synced | Pass | Marked "Not created yet". The work is tracked by the issues of MIL-015 of `sqa-and-qc`. |
| 15 | The plan is a singleton with a history | Pass | One new row; the two latest rows are kept. |

ADR-0027 and the amendment of ADR-0017 against [QC-ADR-001]:

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | ID matches the file | Pass | ADR-0027 is the next free number and matches the file. |
| 2 | Context, forces and options | Pass | Both state the problem; ADR-0027 names the options evaluated. |
| 3 | Two options or a reason | Pass | Three options in ADR-0027. The amendment has one obvious alternative, leaving manual runs writing, which its first sentence rejects. |
| 4 | Decision is unhedged | Pass | Option 1; the amendment in two sentences. |
| 5 | Positive and negative consequences | Pass | ADR-0027 lists the gain (B05 for Python, in Context) and the negatives; ADR-0017 keeps its two lists. |
| 6 | Quality impacts named | Pass | Security (read-only token, build code, data sent out) is named. |
| 7 | Affected artifacts | Pass | Affected files are listed; the artifacts involved are in CrossReference. |
| 8 | Status history | Pass | One new row each, with Change and a pending commit. |
| 9 | Successor named | N-A | Nothing is superseded. |
| 10 | Language | Pass | SBOM is expanded in MIL-040; technical English. |
| 11 | Status values | Pass | Accepted rows; the earlier pointer row of ADR-0017 is unchanged. |
| 12 | Security consequences | Pass | The security consequences are named. The repository has no Threat Model or baseline to point to. |

## Findings

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| F1 | MIL-015 of `sqa-and-qc` releases this work at its task 9, after its reviews, while the workflows here can only merge after a release. The order of release and workflow merge needs S01's decision. | Medium | Open; MIL-040 criterion 6 holds the merge until then |
| F2 | The Python repositories that the scan would turn red are not known yet. | Medium | Open; MIL-040 task 5, before the release |

## Delta after the code review

A separate AI agent reviewed the first scripts (commit `1e5cfe8`) and found that installing a project
as `python-tests` does leaves out dependencies, so the scan could be green without reading them
(Poetry, uv workspaces, other extras and groups, local version labels, requirements files hiding each
other), and that fine repositories could turn red. ADR-0027 and the script were changed: nothing is
installed. Criteria 2, 4 and 5 of [QC-ADR-001] still pass for the new decision. The reported layouts
were run in a `python:3.13` container on 2026-12-12: the workspace, the extras and groups, the
`poetry.lock` and the stale lock turn red, and a `setup.py` project is green with its SBOM. The fixes
were not reviewed again by another agent.

## Overall Verdict

Go. All criteria assessed pass. F1 and F2 do not block the decisions or the scripts; criteria 6 and 7
of MIL-040 hold the workflows and the release until they are closed.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Decide when the release that carries the scripts is made | S01 | 2026-12-24 |
| Try the scan on the Python repositories before the release | S05 | 2026-12-24 |

---

[MIL-040]: ../../milestones/mil-040-devsecops-supply-chain-and-dry-run.md
[PP-001]: ../../project-plan.md
[ADR-0027]: ../../adr/adr-0027-python-supply-chain-in-ci.md
[ADR-0017]: ../../adr/adr-0017-scoped-release-workflow.md
[QC-MIL-001]: ../../../framework/qc/artifacts/qc-milestones-gateways.md
[QC-PP-001]: ../../../framework/qc/artifacts/qc-project-plan.md
[QC-ADR-001]: ../../../framework/qc/artifacts/qc-adr.md
[1e5cfe8]: https://git.tirsystem.com/TirSystem/git-workflows/commit/1e5cfe87681e14c85e235a77cd7638f1fa603f4e
[61c3f1f]: https://git.tirsystem.com/TirSystem/git-workflows/commit/61c3f1ff83ef4739fd4f27e93dd03c059e478e42

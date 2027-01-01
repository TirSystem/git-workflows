# Review of MIL-047 and the plan delta

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-204 |
| CrossReference | [MIL-047], [PP-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2027-01-01 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version | [ce69ebb] |

---

## Artifact Under Review

- Instance reviewed: [MIL-047]; the delta of [PP-001] (the MIL-047 entries and the window note).
- Checklists used: [QC-MIL-001] for the milestone, [QC-PP-001] for the plan.
- Scope: full review of MIL-047; delta re-review of PP-001.
- Language and domain: n/a (technical type).
- Language reviewer: none.
- Mode: supervised, not independent. The AI wrote the documents; S01 decides.
- Review date: 2027-01-01.

## Checklist Results

MIL-047 against [QC-MIL-001]:

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | A concrete deliverable is defined for every gate | Pass | The changed CycloneDX command, its tests and a patch release read back. |
| 2 | Explicit Go/No-Go criteria are stated for each gate | Pass | Four criteria, each with a Go cell and a No-Go cell. |
| 3 | Dependencies on other milestones are explicitly mapped | Pass | MIL-046 (released in v4.23.1) and S01. |
| 4 | Each milestone is traceable to a Business Case objective or KPI | Pass | O4 of BC-001; US-001. |
| 5 | Milestone owner and approving reviewer are identified | Pass | Owner S05, approving reviewer S01. |
| 6 | Milestone has a defined target date consistent with project constraints | Pass | 2027-01-08. It is after 2026-12-26; S01 accepted the date with the plan, and the plan says so. |

PP-001 delta against [QC-PP-001]:

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | The plan states its start date, end date and the constraint it must fit | Pass | The start date and the constraint are unchanged; the window note now names the decision of MIL-047 on 2027-01-08. |
| 2 | Every milestone or gateway is listed once with its document, decision date and owner | Pass | One table row, one window note, two Gantt lines, a scope coverage row, a dependency line and the link. |
| 3 | Every decision date lies inside the plan's window and is consistent with the dates in the linked `MIL-*` document | Pass | 2027-01-08 in both documents; the window note records it beside MIL-007's January dates. |
| 4 | Every in-scope item of the Business Case is delivered at a named gateway (scope coverage) | Pass | MIL-047 has its own scope coverage row. |
| 5 | Dependencies between gateways are stated, acyclic and consistent with the schedule order | Pass | MIL-046 comes before MIL-047. |
| 6 | The plan states what happens to later gateways and to the end date when a gateway is No-Go | Pass | The rule is unchanged. |
| 7 | Owners, reviewers and escalation roles use Stakeholder Analysis IDs and match the governance RACI | Pass | S05 and S01. |
| 8 | Planning assumptions are listed with their source, and a changed baseline is recorded with its reason | Pass | The window note names the author's date, S01's request and acceptance of 2027-01-01. |
| 9 | Plan risks are listed with impact and a mitigation, and trace to Business Case risks where they come from there | Pass | No new risk: the change only sets a name, and criterion 4 of MIL-047 reads it back. |
| 10 | Open issues are listed, and none contradicts a statement elsewhere in the plan | Pass | None added. |
| 11 | Each gateway's main deliverable is stated and matches the deliverable of its `MIL-*` document | Pass | The row matches. |
| 12 | Gateways that deliver user stories name them, and those that do not say why | Pass | None (technical tasks). |
| 13 | The schedule view (table, Gantt) and the dependency view agree with each other | Pass | They agree; the diagram was not rendered. |
| 14 | Each gateway is linked to its issue-tracker milestone, or marked as not yet synced | Pass | Marked "Not created yet". The dry run of `sync-project.sh --milestone MIL-047` lists one Milestone and two Issues. |
| 15 | The plan is a singleton: one Project Plan per project, changes recorded in Version History | Pass | The two latest rows are kept. |

## Findings

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| F1 | That the tool's default subject is the solution's file name comes from reading the source of CycloneDX 6.3.2; it is seen working only at the read-back (criterion 4). | Low | Open |

## Overall Verdict

Go. Every criterion is `Pass`. S01 accepted the plan and its target date in chat on 2027-01-01; the low
finding stays open.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Accept or reject MIL-047: accepted in chat on 2027-01-01 | S01 | Done |

---

[MIL-047]: ../../milestones/mil-047-sbom-subject-name.md
[PP-001]: ../../project-plan.md
[QC-MIL-001]: ../../../framework/qc/artifacts/qc-milestones-gateways.md
[QC-PP-001]: ../../../framework/qc/artifacts/qc-project-plan.md
[ce69ebb]: https://git.tirsystem.com/TirSystem/git-workflows/commit/ce69ebb76599994a3c2581e22493210d5e3e066b

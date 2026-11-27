# Review Record: the schedule that never runs, MIL-023 task 4 (RC-121)

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-121 |
| CrossReference | [MIL-023], [ADR-0019], [US-001], [UC-001], [QC-MIL-001], [QC-ADR-001], [QC-US-001], [QC-UC-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-11-27 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version; accepted by S01 in chat on 2026-11-27 | [52383ec] |

---

## Artifact Under Review

- Instance reviewed: [MIL-023] (the answer of task 4 and the decision); [ADR-0019] (the amendment in the Decision); [US-001] (one acceptance criterion of US-001.26); [UC-001] (the brief and its stories)
- Checklists used: [QC-MIL-001], [QC-ADR-001], [QC-US-001], [QC-UC-001]
- Scope: delta review of the changed text only; reason: the daily schedule of the scoped `CD` never starts a run, and S01 decided in chat on 2026-11-27 to document the manual start. This closes the action item of [RC-119]
- Language and domain: n/a (technical types)
- Language reviewer: none
- Mode: supervised, not independent (the AI wrote the changes and prepared this evidence); accepted by S01 in chat on 2026-11-27
- Review date: 2026-11-27

## Checklist Results

[MIL-023] against [QC-MIL-001]:

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | A concrete deliverable is defined for every gate | Pass | Unchanged; the added section is the answer that task 4 and criterion 6 ask for. |
| 2 | Explicit Go/No-Go criteria are stated for each gate | Pass | Criterion 6 is met: the answer and its evidence are written in the milestone. The log of the host was not read, and the section says so; the documentation quoted is that of the 28.x series, not of 28.3.0 itself. |
| 4 | Each milestone is traceable to a Business Case objective or KPI | Pass | Unchanged. |

[ADR-0019] against [QC-ADR-001]:

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 5 | Consequences list both Positive and Negative outcomes | Pass | The amendment names what is lost: what no push published needs a manual start. |
| 8 | Status changes are recorded as new Version History rows with a Change summary and Commit link; retained rows are never rewritten | Pass | One new `Proposed` row; the commit link follows the commit. |
| 11 | Status is one of `Proposed`, `Accepted`, `Rejected`, `Deprecated` or `Superseded by ADR-NNNN`, and every Version History row uses only these | Pass | |

[US-001] against [QC-US-001]:

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 3 | Clear, testable acceptance criteria are included | Pass | The criterion of US-001.26 now starts from a manual start, which can be tried; the schedule could not. |

[UC-001] against [QC-UC-001]:

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | Consists of a single, concise paragraph summarizing only the primary success scenario | Pass | One paragraph; the report of a description outside the range is a step of the same run. |
| 10 | Naming of actors and use case title is consistent with the corresponding Use Case Diagram and User Stories | Pass | Actor and title unchanged; US-001.27 added to the stories of the use case. |
| 12 | Use case is written from the actor's goal perspective, free of UI or implementation detail | Pass | |

## Overall Verdict

Go. The graded criteria pass and the changed texts agree with each other and with the answer in [MIL-023]. The review is not independent. The `schedule` trigger stays declared in `cd.yml` with a comment, as decided; the offline tests still require it.

## Action Items

None: no criterion fails and the verdict has no condition.

---

[MIL-023]: ../../milestones/mil-023-repository-description-length.md
[ADR-0019]: ../../adr/adr-0019-ci-and-cd-scoped-workflows.md
[US-001]: ../../user-stories.md
[UC-001]: ../../use-cases/uc-001/uc.md
[RC-119]: ./rc-119-us-001-27.md
[QC-MIL-001]: ../../../framework/qc/artifacts/qc-milestones-gateways.md
[QC-ADR-001]: ../../../framework/qc/artifacts/qc-adr.md
[QC-US-001]: ../../../framework/qc/artifacts/qc-user-story.md
[QC-UC-001]: ../../../framework/qc/artifacts/qc-use-case.md
[52383ec]: https://git.tirsystem.com/TirSystem/git-workflows/commit/52383ec582210d22fcb5de4519b8502033065ad0

# Review Record: task 8 and criterion 9 of MIL-030

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-158 |
| CrossReference | [MIL-030], [QC-MIL-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-06 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version; the plan accepted by S01 in chat on 2026-12-06 | [8103291] |

---

## Artifact Under Review

- Instance reviewed: [MIL-030] (the Version History row of task 8, task 8 and criterion 9)
- Checklist used: [QC-MIL-001]
- Scope: delta review of [MIL-030] for criteria 1, 2 and 3 of the checklist, reason: a task and a Go/No-Go criterion added at S01's request
- Language and domain: n/a (MIL is in English, the PO language)
- Language reviewer: none
- Mode: autonomous, not independent (the AI wrote the change and reviewed it; S01 accepted the plan, shown as the dry run of `sync-project.sh`, in chat on 2026-12-06)
- Review date: 2026-12-06

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| MIL 1 | A concrete deliverable | Pass | Two `runs-on` values in `ci.yml`, the tests that pin them, the documents in three languages and a changelog entry. |
| MIL 2 | Explicit Go/No-Go criteria | Pass | Criterion 9 is checked by the file, a test and a run read back from the host. |
| MIL 3 | Dependencies mapped | Pass | Unchanged. The read-back needs the release that fixes CD on the light runner. |

## Overall Verdict

Go. Every reviewed criterion passes. The review is not independent. The task is outside the Python
scope of the milestone and is recorded there only because it changes the same `ci.yml` in the same
release train.

## Action Items

None: no criterion fails and the verdict has no condition.

---

[MIL-030]: ../../milestones/mil-030-python-tests-in-ci.md
[QC-MIL-001]: ../../../framework/qc/artifacts/qc-milestones-gateways.md
[8103291]: https://git.tirsystem.com/TirSystem/git-workflows/commit/8103291f0ee6758692a3ac0b1eaf8688b1622844

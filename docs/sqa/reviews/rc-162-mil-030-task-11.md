# Review Record: the Python format job and its descriptions (MIL-030 task 11)

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-162 |
| CrossReference | [MIL-030], [ADR-0024], [PP-001], [QC-WF-001], [QC-PP-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-06 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version; verdict Go in autonomous mode, the pull request merged by the AI when its checks are green and the commands are released | [26079ea] |

---

## Artifact Under Review

- Instance reviewed: task 11 of [MIL-030]: the job `python-format`, the step `python-format` of `secret-scan` and the order of `python-tests` in `.gitea/scoped_workflows/ci.yml`, the README, `guides/adoption-rules.md`, the six wiki pages, the changelog, the tests, and the MIL-030 row of [PP-001]
- Checklist used: [QC-WF-001]; [QC-PP-001] for the plan row
- Scope: delta review of `ci.yml` and of [PP-001], reason: a job and a step added and the `needs` of `python-tests` changed
- Language and domain: n/a (workflow and plan are English; the wiki pages in Danish and Bahasa Malaysia were written by the agent and read by the AI, with no native reviewer)
- Language reviewer: none
- Mode: autonomous, not independent (the agent wrote the change; the AI reviewed it as stand-in for S01)
- Review date: 2026-12-06

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| WF 5 | Job names have no space | Pass | `python-format`. |
| WF 20 | The logic is a file, not a long `run:` block | Pass | Each step runs one command of `tools/python_tests_job.py`. |
| Permissions | Least privilege | Pass | `python-format` has `contents: read` and no upload; `python-coverage` is unchanged. |
| Pinning | Actions pinned to exact versions | Pass | `actions/checkout@v4.2.2`; ruff 0.17.0 and uv 0.13.13 are pinned in the script. |
| Order and behaviour (MIL-030 criterion 10) | A skipped format job does not hold the tests back, a red one does | Pass | `python-tests` needs both jobs with `always()`, `secret-scan` success and the format result `success` or `skipped`; pinned by tests, as `csharp-tests` is. |
| Docs (criterion 7) | README, adoption rules, wiki pages in three languages and the changelog describe the job and `.python-format-off` | Pass | `build_wiki.py --check` and the changelog check clean. |
| PP 2, 3, 5, 13, 14, 15 | Row, dates, dependency, views, issues and Version History | Pass | The MIL-030 row names ADR-0024 and issues #525 to #527; two history rows kept. |

Full suite: passed.

## Overall Verdict

Go. No reviewed criterion fails. The review is not independent. The job fetches the script at `v4`,
so this pull request is merged only after the release (4.10.0) that holds the commands and `v4`
points at it, and after the repositories that ruff would reformat have `.python-format-off`
(decision 4 of [ADR-0024]). Stand-in note: the Danish and Bahasa Malaysia text has no native reader.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Read the Danish and Bahasa Malaysia wiki text of the Python format check | S01 | 2026-12-22 |

---

[MIL-030]: ../../milestones/mil-030-python-tests-in-ci.md
[ADR-0024]: ../../adr/adr-0024-python-format-in-ci.md
[PP-001]: ../../project-plan.md
[QC-WF-001]: ../../../framework/qc/code/qc-workflow.md
[QC-PP-001]: ../../../framework/qc/artifacts/qc-project-plan.md
[26079ea]: https://git.tirsystem.com/TirSystem/git-workflows/commit/26079ead305242eedd4b38482532cd79875e1b4b

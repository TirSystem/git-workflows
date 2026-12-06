# Review Record: the Python test jobs and their descriptions (MIL-030 task 6)

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-157 |
| CrossReference | [MIL-030], [ADR-0022], [PP-001], [RC-156], [QC-WF-001], [QC-PP-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-06 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version; verdict Go in autonomous mode, the pull request merged by the AI when its checks are green and the script is released; open to challenge by S01 in the run summary | [e49ecdc] |

---

## Artifact Under Review

- Instance reviewed: task 6 of [MIL-030]: the jobs `python-tests` and `python-coverage` and the step `python` of `secret-scan` in `.gitea/scoped_workflows/ci.yml`, the README, `guides/adoption-rules.md`, the six wiki pages, the changelog, the tests, and the MIL-030 row, risk row and Version History of [PP-001] (commit [bb4c580])
- Checklist used: [QC-WF-001]; [QC-PP-001] for the plan rows
- Scope: delta review of `ci.yml` and of [PP-001], reason: two jobs and a step added to the scoped CI
- Language and domain: n/a (workflow and plan are English; the wiki pages in Danish and Bahasa Malaysia were written by the agent and read by the AI, with no native reviewer)
- Language reviewer: none
- Mode: autonomous, not independent (the agent wrote the change; the AI reviewed it as stand-in for S01)
- Review date: 2026-12-06

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| WF 5 | Job names have no space | Pass | `python-tests`, `python-coverage`. |
| WF 20 | The logic is a file, not a long `run:` block | Pass | Each step runs one command of `tools/python_tests_job.py`. |
| Permissions | Least privilege | Pass | `python-tests` has `contents: read`; only `python-coverage` has `contents: write`, on a push to `main`, and it runs no code of the repository. |
| Pinning | Actions pinned to exact versions | Pass | `actions/checkout@v4.2.2`, `upload-artifact@v3.2.1`, `download-artifact@v3.1.0`, as the C# jobs. |
| Order and behaviour (MIL-030 criterion 6) | Earlier jobs keep their names, order and behaviour | Pass | The diff adds lines only; `tests/test_validate_repo.py` and `tests/test_cd_workflow.py` changed only to list the new jobs and prove `CD` does not wait for them. |
| Docs (criterion 7) | README, adoption rules, wiki pages in three languages and the changelog describe the jobs, the opt-out file and where the result is kept | Pass | `build_wiki.py --check` and the changelog check clean; the adoption row's condition is checkable from the repository. |
| PP 2, 3, 5, 13, 14, 15 | Row, dates, dependency, views, issues and Version History | Pass | The MIL-030 row names ADR-0022 and issues #480 to #486; two history rows kept. |

Full suite: 1586 passed.

## Overall Verdict

Go. No reviewed criterion fails. The review is not independent. The jobs fetch the script at `v4`,
so this pull request is merged only after the release that holds `tools/python_tests_job.py` and
`v4` points at it. Stand-in note: the Danish and Bahasa Malaysia text has no native reader.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Read the Danish and Bahasa Malaysia wiki text of the Python jobs | S01 | 2026-12-22 |

---

[MIL-030]: ../../milestones/mil-030-python-tests-in-ci.md
[ADR-0022]: ../../adr/adr-0022-python-tests-in-ci.md
[PP-001]: ../../project-plan.md
[RC-156]: ./rc-156-mil-030-python-script.md
[QC-WF-001]: ../../../framework/qc/code/qc-workflow.md
[QC-PP-001]: ../../../framework/qc/artifacts/qc-project-plan.md
[bb4c580]: https://git.tirsystem.com/TirSystem/git-workflows/commit/bb4c580b2d18cf44316bd255613712b41464bbcc
[e49ecdc]: https://git.tirsystem.com/TirSystem/git-workflows/commit/e49ecdcf61bf8ab1762a6fa2360028d1e6f1a485

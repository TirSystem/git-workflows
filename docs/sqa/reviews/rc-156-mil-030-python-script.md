# Review Record: the Python tests script (MIL-030 task 4) and its ADR-0022 amendment

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-156 |
| CrossReference | [MIL-030], [ADR-0022], [RC-147], [RC-148], [QC-PY-001], [QC-ADR-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-06 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version; verdict Go in autonomous mode, the pull request merged by the AI when its checks are green; open to challenge by S01 in the run summary | [6ce452c] |

---

## Artifact Under Review

- Instance reviewed: task 4 of [MIL-030]: the new `tools/python_tests_job.py` and `tests/test_python_tests_job.py` (commit [169ec7a]), and the Version History row of 2026-12-06 of [ADR-0022] (decision steps 2, 3, 4 and 6)
- Checklist used: [QC-PY-001]; [QC-ADR-001] for the amendment
- Scope: full review of the new script and its tests; delta review of [ADR-0022], reason: the script made four steps of the decision exact
- Language and domain: n/a (source code; ADR is technical IT English)
- Language reviewer: none
- Mode: autonomous, not independent (the code and tests by the `python-developer` agent; the ADR change and the review by the AI as stand-in for S01)
- Review date: 2026-12-06

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| PY 1 | PEP 8 casing | Pass | |
| PY 2 | Names state purpose | Pass | |
| PY 3 | Formatter and linter | Pass | `ruff check` and `ruff format --check` clean on both files. |
| PY 4 | Every signature typed | Pass | |
| PY 5 | No swallowed exceptions | Pass | Every failed step raises the shared `JobError` with the step named; an unreadable `pyproject.toml` stops the run before any install. |
| PY 8 | Docstrings | Pass | |
| PY 11 | Tests for new behaviour | Pass | 103 offline tests with a fake runner and real git on temporary repositories: detection, the version choice, the install plan per project shape, every red case (an install step, a SHA-256 mismatch, a failed test, exit 5 naming `.python-tests-off`), identical bytes across runs, and the publish to `python/` beside the C# files. Full suite 1554 passed; the script at 98 % line coverage. |
| PY 12 | `mypy --strict` | Pass | Clean on both files. |
| PY 14 | One place per piece of knowledge | Pass with note | The report, summary, badge and publish come from `tools/coverage_branch.py`. Four small helpers (`_first_line`, `opt_out_reason`, `tracked_files`, `write_output`) are copied from `tools/csharp_tests_job.py`; moving them into the shared module is left for MIL-031, which needs them a third time. |
| PY 16 | SOLID | Pass | |
| ADR 8 | Status changes as new rows | Pass | A new row, `Accepted` on this Go; the row before becomes `Deprecated`. |
| ADR 12 | Security consequences | Pass | Unchanged in substance; a `.python-version` word that is not a version is refused, so it cannot be passed to `uv` as an option. |

Pinned versions: `uv` 0.13.13 (its published SHA-256 compared before unpacking), `pytest` 9.2.0 and
`coverage` 7.18.0 (the latest releases on PyPI, neither yanked, on 2026-12-06). `coverage` 7.18.0
needs Python 3.11 or later; task 1 found no project below 3.11.

## Overall Verdict

Go. No reviewed criterion fails. The review is not independent.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Move the four copied helpers into `tools/coverage_branch.py` when the C and C++ script needs them | S05 | 2026-12-24 |

---

[MIL-030]: ../../milestones/mil-030-python-tests-in-ci.md
[ADR-0022]: ../../adr/adr-0022-python-tests-in-ci.md
[RC-147]: ./rc-147-mil-030-shared-coverage.md
[RC-148]: ./rc-148-adr-0022-mil-030.md
[QC-PY-001]: ../../../framework/qc/code/qc-programming-python.md
[QC-ADR-001]: ../../../framework/qc/artifacts/qc-adr.md
[169ec7a]: https://git.tirsystem.com/TirSystem/git-workflows/commit/169ec7aa64717fd22bf9c53e18a8c2b4c98eed0e
[6ce452c]: https://git.tirsystem.com/TirSystem/git-workflows/commit/6ce452c28ff7c2963ea12fe6658db8a44d0b9e3a

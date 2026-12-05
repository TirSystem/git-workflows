# Review Record: the shared publish of the coverage (MIL-030 task 3)

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-147 |
| CrossReference | [MIL-030], [ADR-0020], [QC-PY-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-06 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version; verdict Go in autonomous mode, the pull request merged by the AI when its checks are green; open to challenge by S01 in the run summary | [7c21bdf] |

---

## Artifact Under Review

- Instance reviewed: task 3 of [MIL-030]: the new `tools/coverage_branch.py`, the changed `tools/csharp_tests_job.py` and the new `tests/test_coverage_branch.py` (commit [867c93a])
- Checklist used: [QC-PY-001]
- Scope: full review of the new module and its tests; delta review of `tools/csharp_tests_job.py`, reason: the publish to the branch `coverage`, the summary and the badge moved out of it into a module every language's job uses
- Language and domain: n/a (source code)
- Language reviewer: none
- Mode: autonomous, not independent (the code and tests by the `python-developer` agent, reviewed by the AI as stand-in for S01)
- Review date: 2026-12-06

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| PY 1 | PEP 8 casing | Pass | `CoverageTarget`, `write_coverage_files`, `DEFAULT_PUSH_ATTEMPTS`. |
| PY 2 | Names state purpose | Pass | |
| PY 3 | Formatter and linter | Pass | `ruff check` and `ruff format --check` clean on the three files. |
| PY 4 | Every signature typed | Pass | |
| PY 5 | No swallowed exceptions | Pass | A failed step raises `JobError`; a refused folder or attempt count raises `ValueError`. |
| PY 8 | Docstrings | Pass | The module docstring states the branch layout: C# in the root, each other language in its own folder. |
| PY 11 | Tests for new behaviour | Pass | 38 new offline cases against a bare repository: folders kept by a publish of another language, a foreign file refused with nothing pushed, the retry when another language pushed first, the token absent from the last error, and the C# job publishing next to a `python/` folder. 192 passed in the two test files; full suite 1450 passed. |
| PY 12 | `mypy --strict` | Pass | Clean on the three files. |
| PY 14 | One place per piece of knowledge | Pass | The publish, summary and badge are defined once; `csharp_tests_job.py` keeps thin wrappers and aliases so its tests and command line are unchanged. |
| PY 16 | SOLID | Pass | The language-specific parts (label, folder, author) are a `CoverageTarget` value given to the shared code. |

Criterion 6 of [MIL-030]: `tests/test_csharp_tests_job.py` is unchanged and its 154 tests pass.

## Overall Verdict

Go. No reviewed criterion fails. The review is not independent. Stand-in decision: the C# job keeps
two push attempts, not the new default of five, because two existing C# tests check the exact count
and criterion 6 forbids changing an old test for another reason; two attempts cover C# racing one
other language in the same run. Raising it is a one-line change for the ADR of task 2 to decide.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Decide in the ADR of task 2 whether the C# job moves to five push attempts | S01 | 2026-12-08 |

---

[MIL-030]: ../../milestones/mil-030-python-tests-in-ci.md
[ADR-0020]: ../../adr/adr-0020-csharp-tests-in-ci.md
[QC-PY-001]: ../../../framework/qc/code/qc-programming-python.md
[867c93a]: https://git.tirsystem.com/TirSystem/git-workflows/commit/867c93a47a6e108b91572d52cff7d907356f1110
[7c21bdf]: https://git.tirsystem.com/TirSystem/git-workflows/commit/7c21bdf8c262051745a7448ded4e0586979821cb

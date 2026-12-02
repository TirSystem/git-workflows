# Review Record: the code of MIL-026 task 4

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-130 |
| CrossReference | [MIL-026], [ADR-0019], [QC-PY-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-03 | Proposed | Jens Tirsvad Nielsen | S01 | Initial version; verdict proposed, S01 decides by merging the pull request | [66ab9a8] |

---

## Artifact Under Review

- Instance reviewed: the source code of task 4 of [MIL-026]: the new `tools/english_comments_job.py`, the option `--annotation` of `tools/english_comments.py`, and the new `tests/test_english_comments_job.py`
- Checklist used: [QC-PY-001]
- Scope: full review of the new script and its tests; delta review of the lines changed in `tools/english_comments.py`
- Language and domain: n/a (source code)
- Language reviewer: none
- Mode: supervised, not independent (the AI wrote the script and the tests, the tests by the `python-developer` agent, and reviewed them; S01 decides)
- Review date: 2026-12-03

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | Packages, modules, functions, variables, classes and constants follow PEP 8 casing (`snake_case`, `PascalCase`, `UPPER_SNAKE`) | Pass | `english_comments_job`, `opt_out_reason`, `JobError`, `OPT_OUT_FILE`. |
| 2 | Names state purpose in the domain's language; no unexplained abbreviations, no single-letter names outside tiny scopes | Pass | `venv` is the name Python itself uses. |
| 3 | Code is produced by the project's formatter and passes its linter with no unexplained suppressions | Pass | `ruff check` passes on the three files, with no suppression. |
| 4 | Every function and method signature is type-annotated, including `-> None` | Pass | |
| 5 | No bare `except:`, no swallowed exceptions; specific exceptions are raised and the cause is kept (`raise ... from`) | Pass, with a note | The install catches `OSError`, `CalledProcessError` and `TimeoutExpired` by name and reports each (its type) as a warning in report mode or an error in block mode: report-only is the decision of [ADR-0019], not a swallowed error. A failed report step is printed as a warning, as the reusable workflow's `continue-on-error` does. |
| 6 | No mutable default arguments and no shadowed builtins | Pass | |
| 7 | Files, locks and connections are managed with context managers | Pass | The step summary is written in a `with` block; the settings files are read with `read_text`. |
| 8 | Public modules, classes and functions have docstrings that say what, not how | Pass | The module docstring states the commands, the three files and the environment; functions whose name does not say it all have one. |
| 9 | Logging uses `logging`, not `print`; no secrets or personal data in log output | Pass, with a note | `print` writes the workflow commands (`::warning::`, `::notice::`) that the runner reads from stdout, as every script under `tools/` does; the existing code wins (rule 1 of the conventions). No token is printed: a test sets a sentinel `REPORT_TOKEN` and checks every output. |
| 10 | Classes and operations trace to the Design Class Diagram they implement; deviations are recorded | N-A | The project has no Design Class Diagram; the script follows the decision of [ADR-0019] (amendment of 2026-12-03). |
| 11 | Tests exist for new behaviour, are named for the behaviour, and do not depend on order or the network | Pass | 76 new tests; `subprocess` is replaced by a fake, so no venv, pip or network is used. They cover the opt-out, the two settings files, both modes for each outcome, the report step, the step summary, the numpy boundary at Python 3.11, the defaults and pins shared with the reusable workflow (criterion 6), `--annotation`, and that no token is printed. All 1235 tests pass; the tests of [MIL-013] are unchanged. |
| 12 | Type checker runs in strict mode without errors; `Any` is justified in a comment | Pass | `mypy --strict` on the new script and the new test file: no issues. No `Any`. |
| 13 | Dependencies are declared and pinned in the project's dependency file, none unused | Pass | `langid==1.1.6` and the two numpy pins equal those of the reusable workflow and `tests/requirements.txt`; a test keeps them equal. No new dependency. |
| 14 | Each piece of knowledge is defined in one place; code is merged only where it expresses the same knowledge | Pass, with a note | The threshold and the minimum of words are not passed by the job, so the defaults of `tools/english_comments.py` apply. The pins exist in the script and in the reusable workflow, which is not changed (S01, 2026-12-03); a test ties them together instead. |
| 15 | Imports point inward; no import cycles | Pass | The script imports the standard library only and calls the two scripts as processes. |
| 16 | SOLID holds | Pass | One module, one reason to change: the steps of the job. The mode is read in one function and applied in one (`finish`). |
| 17 | Source is laid out in the layers and folders of the clean architecture folder structure | N-A | The repository keeps its scripts flat in `tools/` and its tests flat in `tests/`; the existing layout wins (rule 1). |
| 18 | File and folder names are English, contain no space and no character outside letters, digits, `-`, `_` and `.`, and follow the casing of the language for files | Pass | `english_comments_job.py`, `test_english_comments_job.py`. |

## Overall Verdict

Go, proposed. No mandatory criterion fails. The review is not independent; S01 decides by merging
the pull request. Two limits were found and kept as designed: a `#` in a settings line starts a
comment, and an invalid `ENGLISH_COMMENTS_MODE` fails the job even in a repository that opted out
(the mode is set by `ci.yml`, not by a repository).

## Action Items

None: no criterion fails and the verdict has no condition.

---

[MIL-026]: ../../milestones/mil-026-english-comments-in-ci.md
[ADR-0019]: ../../adr/adr-0019-ci-and-cd-scoped-workflows.md
[QC-PY-001]: ../../../framework/qc/code/qc-programming-python.md
[66ab9a8]: https://git.tirsystem.com/TirSystem/git-workflows/commit/66ab9a8070cef4aa9a5e6696b11de6f53e828a6a

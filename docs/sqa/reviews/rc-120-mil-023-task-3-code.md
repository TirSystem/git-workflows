# Review Record: the code of MIL-023 task 3 (RC-120)

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-120 |
| CrossReference | [MIL-023], [US-001], [QC-PY-001], [RC-119] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-11-26 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version; accepted by S01 in chat on 2026-11-26 | [51fd9cf] |

---

## Artifact Under Review

- Instance reviewed: the source code of task 3 of [MIL-023] (user story US-001.27 of [US-001]): `tools/sync_github_metadata.py` and `tests/test_sync_github_metadata.py`
- Checklist used: [QC-PY-001]
- Scope: delta review of the lines the change adds or alters; the rest of both files is unchanged and not graded
- Language and domain: n/a (source code)
- Language reviewer: none
- Mode: supervised, not independent (the AI wrote the code and prepared this evidence); accepted by S01 in chat on 2026-11-26
- Review date: 2026-11-26

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | Packages, modules, functions, variables, classes and constants follow PEP 8 casing (`snake_case`, `PascalCase`, `UPPER_SNAKE`) | Pass | `META_DESCRIPTION_MAXIMUM`, `DESCRIPTION_MINIMUM`, `HOST_ADDED_TEXT`, `description_range`, `warn_about_description`, `TestDescriptionWarning`. |
| 2 | Names state purpose in the domain's language; no unexplained abbreviations, no single-letter names outside tiny scopes | Pass | |
| 3 | Code is produced by the project's formatter and passes its linter with no unexplained suppressions | Pass, with a note | The repository has no formatter or linter configuration. The script was formatted as `ruff format --line-length 79` writes it before the change and still is; `ruff check` passes on it; no suppression. The test file does not match any width of that formatter, before or after; added lines are at most 88 characters. `ruff check` reports two findings in its imports (unused `json`, order) that were there before. The first read found added comments past the width of the script; fixed. |
| 4 | Every function and method signature is type-annotated, including `-> None` | Pass, after a fix | The first read found the new functions, the new tests and the altered `main` without annotations; all are annotated now. The unchanged functions of the script and the older tests have none. |
| 5 | No bare `except:`, no swallowed exceptions; specific exceptions are raised and the cause is kept (`raise ... from`) | Pass | The added `try` has only `finally`: the warning is printed and the error of the mirrors goes on (`test_checks_before_failing_on_several_mirrors`). |
| 6 | No mutable default arguments and no shadowed builtins | Pass | |
| 7 | Files, locks and connections are managed with context managers | N-A | The change opens none. |
| 8 | Public modules, classes and functions have docstrings that say what, not how | Pass | Both new functions and the module text say what is reported. `main` had none before. |
| 9 | Logging uses `logging`, not `print`; no secrets or personal data in log output | Pass, with a note | The added `print` writes the `::warning::` line that the job log takes from standard output; it is the output of the script, as its other lines are, and no script in `tools/` uses `logging`. Neither a token nor the description text is printed (`test_copies_a_description_outside_the_range_unchanged`). A reader who takes the criterion as "no `print` at all" would grade it `Fail`. |
| 10 | Classes and operations trace to the Design Class Diagram they implement; deviations are recorded | N-A | The project has no Design Class Diagram and task 3 of [MIL-023] needs no use case. |
| 11 | Tests exist for new behaviour, are named for the behaviour, and do not depend on order or the network | Pass | 17 new test cases against a fake API: 20 and 21 characters, the maximum and one above it, once where the GitHub limit is the smaller and once where the Gitea limit is; empty; with, without, invalid and several mirrors; the copy unchanged. All 1148 tests of the repository pass; the script has 96% coverage, the missing lines being its entry point. |
| 12 | Type checker runs in strict mode without errors; `Any` is justified in a comment | N-A (optional, deferred) | `mypy --strict` on the script reports errors from the functions without annotations and the calls to them, none inside the two new functions. The `Any` in the tests has its comment. |
| 13 | Dependencies are declared and pinned in the project's dependency file, none unused | N-A | No dependency added; the script uses the standard library. |
| 14 | Each piece of knowledge (a business rule, constant, format, validation or query) is defined in one place; code is merged only where it expresses the same knowledge, not where it merely looks alike | Pass | The limits and the text each host adds are defined once; the guides describe them and the tests state the expected numbers on their own. |
| 15 | Imports point inward: business-rule modules import no framework, database, UI or delivery-mechanism code, and there are no import cycles | Pass | No import added to the script. |
| 16 | SOLID holds: a class or module has one reason to change; new behaviour is added by extension, not by editing a type test in several places; subclasses honour the contract of their base; protocols are narrow; high-level code depends on protocols or abstract types and receives its implementations | Pass, with a note | `description_range` takes any host of the table. Another host needs its added text in `HOST_ADDED_TEXT` and the repository it serves in `warn_about_description`; the comment said one entry was enough and was corrected. Task 3 of [MIL-023] asks for the one table, which it has. |
| 17 | Source is laid out in the layers and folders of the clean architecture folder structure (`domain`, `application`, `infrastructure`, `presentation` packages under `src/`, and `unit`, `integration` and `e2e` under `tests/`), in `snake_case`, and imports between the layers point inward | N-A | No file added or moved; the scripts of the workflows are in `tools/` as before. |
| 18 | File and folder names are English, contain no space and no character outside letters, digits, `-`, `_` and `.`, and follow the casing of the language for files | N-A | No source file added or renamed. |

## Other findings

- With a GitHub `owner/name` longer than 125 characters the maximum is below the minimum, and the warning would give a range that nothing fits (for example `21 to 6`). No repository of the organization is near it; the formula is that of [MIL-023] and is not changed here.
- OpenGrep was not run for this review; the `CI` of the pull request runs it.
- The warning was not seen in a real run: `cd.yml` fetches the script at `v4`, so it runs only after the release (task 7 of [MIL-023]).

## Overall Verdict

Go. No mandatory criterion fails; criteria 3, 9 and 16 pass with a note and criterion 4 after a fix made during the review. The review is not independent: the AI wrote the code and reviewed it.

## Action Items

None: no criterion fails and the verdict has no condition.

---

[MIL-023]: ../../milestones/mil-023-repository-description-length.md
[US-001]: ../../user-stories.md
[RC-119]: ./rc-119-us-001-27.md
[QC-PY-001]: ../../../framework/qc/code/qc-programming-python.md
[51fd9cf]: https://git.tirsystem.com/TirSystem/git-workflows/commit/51fd9cf3e4b5076ea1732e3549a83e213abb74cd

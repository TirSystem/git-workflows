# Review of MIL-046 task 3: the SBOM holds only the shipped projects

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-202 |
| CrossReference | [MIL-046], [ADR-0023] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2027-01-01 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version | [6836b4c] |

---

## Artifact Under Review

- Instance reviewed: task 3 of [MIL-046]: the solution of the shipped projects that CycloneDX reads, in `tools/csharp_tests_job.py`, and its tests in `tests/test_csharp_tests_job.py`
- Checklist used: [QC-PY-001]
- Scope: delta review of the two files, reason: the command `supply-chain` changes as the amendment of [ADR-0023] of 2027-01-01 decides
- Language and domain: n/a (source code)
- Language reviewer: none
- Mode: supervised, not independent (the AI wrote the code and the tests and reviewed them itself; no second agent or person reviewed them); S01 gave `Go` in chat on 2027-01-01, after the merge
- Review date: 2027-01-01

## Checklist Results

| # | Criterion | Level | Status | Evidence/Notes |
| --- | --- | --- | --- | --- |
| 1 | PEP 8 casing | Mandatory | Pass | `SHIPPED_SOLUTION`, `plan_sbom_input`, `SbomInput`, `TestSbomOfShippedProjects`. |
| 2 | Names state purpose | Mandatory | Pass | `is_left_out_of_sbom`, `unread_projects`, `shipped_solution_text`. |
| 3 | Formatter and linter | Mandatory | Pass | `ruff check` and `ruff format --check` clean on the script, with no new suppression. The test file was not formatted on `main` and is left so. |
| 4 | Every signature typed | Mandatory | Pass | |
| 5 | No swallowed exceptions | Mandatory | Pass | A solution that cannot be written or read raises `OSError`, which `main` prints as red; an `.slnx` that cannot be parsed gives no project and a warning. |
| 6 | No mutable defaults, no shadowed builtins | Mandatory | Pass | The defaults are a string, an empty tuple and `None`. |
| 7 | Context managers | Mandatory | Pass | `write_text` closes the file; the generated solution is removed in a `finally`. |
| 8 | Docstrings | Optional | Pass | Each new function and class has one. |
| 9 | Logging, no secrets | Mandatory | Pass | The script prints workflow commands, as the rest of it does; only repository paths are printed. |
| 10 | Traces to the design | Mandatory | N-A | A plain technical task with no design class diagram; the design is the amendment of [ADR-0023]. |
| 11 | Tests for new behaviour | Mandatory | Pass | 14 new offline cases: the filtered solution, a subfolder, `.sln`, a folder target, nothing to leave out, a single project, only test projects, a project the script cannot keep (two), an unreadable solution, an existing file, removal after a failure, escaping, Windows targeting. |
| 12 | `mypy --strict` | Optional | Pass | Clean on the script. |
| 13 | Dependencies pinned | Optional | N-A | Only the standard library is used. |
| 14 | One place per piece of knowledge | Mandatory | Pass | `is_test_project`, `target_projects` and `_solution_entries` are reused. |
| 15 | Imports point inward | Mandatory | Pass | `html` is the only new import. |
| 16 | SOLID | Mandatory | Pass | Choosing the input, writing its text and announcing it are separate functions. |
| 17 | Layers and folders | Mandatory | N-A | The scripts live in `tools/`; the repository has no layers. |
| 18 | File names | Mandatory | Pass | No new file in the code. |

Criteria of [MIL-046]: every test that existed passes unchanged. `python -m pytest tests` with
`tests/test_english_comments.py` left out runs 1776 passed and 1 skipped.

## Evidence Checked

- `git diff` of the two files; `pytest` (1776 passed, 1 skipped), `ruff check`, `ruff format --check tools/csharp_tests_job.py`, `mypy --strict tools/csharp_tests_job.py`.
- Not run: the English-comment check, because `langid` is not installed on this PC; CI runs it. No run of the changed job on a runner; the trial of task 1 ran the same kind of solution, and task 5 reads the release back.

## Findings

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| F1 | A solution with an `.fsproj`, `.vbproj` or other unread project, or a project outside the repository, would have lost it from the SBOM, because the generated solution holds only the `.csproj` files the script reads. | Medium | Fixed: the target is not filtered and a warning names the project; tests cover it |
| F2 | A solution that cannot be parsed, or lists no project, was left unfiltered without the warning that [ADR-0023] requires. | Low | Fixed: a warning; a test covers it |
| F3 | The first version imported `xml.sax` only to escape a path, next to the one XML import the file explains. | Info | Fixed: `html.escape`; a test covers the escaping |
| F4 | `tests/` is matched by case and only at the repository root, as [ADR-0023] words it. A test project without the test SDK under `Tests/`, or under `sub/tests/`, stays in the SBOM. | Low | Open: S01 decides whether the decision is widened |

## Overall Verdict

Go. No Mandatory criterion fails; F1 to F3 are fixed, F4 is a question about the decision, not the code.
The review is not independent. S01 recorded `Go` in chat on 2027-01-01; the open finding stays open.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Decide whether F4 widens [ADR-0023] | S01 | Before task 5 releases |

---

[MIL-046]: ../../milestones/mil-046-sbom-shipped-projects.md
[ADR-0023]: ../../adr/adr-0023-csharp-supply-chain-in-ci.md
[QC-PY-001]: ../../../framework/qc/code/qc-programming-python.md
[6836b4c]: https://git.tirsystem.com/TirSystem/git-workflows/commit/6836b4c77f154575324edc8a38d3b355501a67b8

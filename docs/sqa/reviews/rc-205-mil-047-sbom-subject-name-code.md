# Review of MIL-047 task 1: the SBOM names the product

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-205 |
| CrossReference | [MIL-047], [ADR-0023] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2027-01-01 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version | [1754f78] |

---

## Artifact Under Review

- Instance reviewed: task 1 of [MIL-047]: `--set-name` for the generated solution, in `tools/csharp_tests_job.py`, and its tests in `tests/test_csharp_tests_job.py`
- Checklist used: [QC-PY-001]
- Scope: delta review of the two files, reason: the CycloneDX command of `supply-chain` changes for a filtered target; [ADR-0023] is unchanged
- Language and domain: n/a (source code)
- Language reviewer: none
- Mode: supervised, not independent (the AI wrote the code and the tests and reviewed them itself); S01 gave `Go` in chat on 2027-01-01, after the merge
- Review date: 2027-01-01

## Checklist Results

| # | Criterion | Level | Status | Evidence/Notes |
| --- | --- | --- | --- | --- |
| 1 | PEP 8 casing | Mandatory | Pass | `sbom_subject`, `subject`, `name`. |
| 2 | Names state purpose | Mandatory | Pass | `sbom_subject` says what the value is. |
| 3 | Formatter and linter | Mandatory | Pass | `ruff check` clean on both files and `ruff format --check` on the script, with no new suppression. The command list keeps its existing `# fmt: skip`. The test file was not formatted on `main` and is left so. |
| 4 | Every signature typed | Mandatory | Pass |  |
| 5 | No swallowed exceptions | Mandatory | Pass | No exception handling is added or changed. |
| 6 | No mutable defaults, no shadowed builtins | Mandatory | Pass | The new default is an empty string. |
| 7 | Context managers | Mandatory | N-A | No new resource. |
| 8 | Docstrings | Optional | Pass | `sbom_subject` has one. |
| 9 | Logging, no secrets | Mandatory | Pass | Nothing new is printed. |
| 10 | Traces to the design | Mandatory | N-A | A plain technical task with no design class diagram; the design is [MIL-047]. |
| 11 | Tests for new behaviour | Mandatory | Pass | The command has `--set-name` for a filtered solution, a subfolder and a folder target, and none for an unfiltered one or a single project; three cases cover the name rule (`.sln`, a dotted name with a backslash, a dotted folder). The existing test of the unfiltered command passes unchanged. |
| 12 | `mypy --strict` | Optional | Pass | `mypy --strict` clean on the script. |
| 13 | Dependencies pinned | Optional | N-A | Only the standard library is used. |
| 14 | One place per piece of knowledge | Mandatory | Pass | `SOLUTION_SUFFIXES` is reused. |
| 15 | Imports point inward | Mandatory | Pass | No new import. |
| 16 | SOLID | Mandatory | Pass | Naming the subject is its own function. |
| 17 | Layers and folders | Mandatory | N-A | The scripts live in `tools/`; the repository has no layers. |
| 18 | File names | Mandatory | Pass | No new file in the code. |

Criteria of [MIL-047]: 1 and 2 are met by the tests above. 3 waits for `CI`, 4 for the release.

## Evidence Checked

- `git diff` of the two files; `python -m pytest tests` with `tests/test_english_comments.py` left out (1779 passed, 1 skipped), `ruff check`, `ruff format --check tools/csharp_tests_job.py`, `mypy --strict tools/csharp_tests_job.py`.
- Not run: the English-comment check, because `langid` is not installed on this PC; CI runs it. No run of the changed job on a runner: that CycloneDX 6.3.2 takes `--set-name` comes from reading its source, and task 2 reads it back.

## Findings

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| F1 | A folder target that is not filtered keeps its old command. From the source of CycloneDX 6.3.2 a plain folder is searched only for `packages.config` files, so its SBOM may be empty. Not tried, and not changed by this task. | Low | Open: S01 decides whether it gets a task |

## Overall Verdict

Go. No Mandatory criterion fails; F1 concerns behaviour outside this change. The review is not independent. S01 recorded `Go` in chat on 2027-01-01; the open finding stays open.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Decide whether F1 is tried and planned | S01 | With the release of task 2 |

---

[MIL-047]: ../../milestones/mil-047-sbom-subject-name.md
[ADR-0023]: ../../adr/adr-0023-csharp-supply-chain-in-ci.md
[QC-PY-001]: ../../../framework/qc/code/qc-programming-python.md
[1754f78]: https://git.tirsystem.com/TirSystem/git-workflows/commit/1754f78ae256341ca35197ef54d6b770f32c3572

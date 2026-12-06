# Review Record: the supply-chain commands for C# (MIL-033 task 3)

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-152 |
| CrossReference | [MIL-033], [ADR-0023], [QC-PY-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-06 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version; verdict Go in autonomous mode, the pull request merged by the AI when its checks are green; open to challenge by S01 in the run summary | [50887f0] |

---

## Artifact Under Review

- Instance reviewed: task 3 of [MIL-033]: the commands `detect-supply-chain` and `supply-chain` in `tools/csharp_tests_job.py`, their tests in `tests/test_csharp_tests_job.py` and the changelog entry (commit [3f00ce9])
- Checklist used: [QC-PY-001]
- Scope: delta review of `tools/csharp_tests_job.py` and its test file, reason: two commands added as [ADR-0023] decides, and `detect-format` now shares its code with `detect-supply-chain`
- Language and domain: n/a (source code)
- Language reviewer: none
- Mode: autonomous, not independent (the AI wrote the code and the tests and reviewed them as stand-in for S01)
- Review date: 2026-12-06

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| PY 1 | PEP 8 casing | Pass | `Vulnerability`, `check_supply_chain`, `read_vulnerabilities`, `SBOM_TOOL_VERSION`. |
| PY 2 | Names state purpose | Pass | `uses_lock_files`, `restore_command`, `install_sbom_tool`, `vulnerable_command`. |
| PY 3 | Formatter and linter | Pass | `ruff check` clean on both files; `ruff format` applied to the script, which was formatted before. The test file was not formatted on `main` before this change and is left so, rather than reformatting lines of other tasks. |
| PY 4 | Every signature typed | Pass | |
| PY 5 | No swallowed exceptions | Pass | Each failed step raises `JobError`, which `main` prints as `::error::[csharp-supply-chain]`; a report that is not JSON, of another version or naming an error is red, not ignored. |
| PY 8 | Docstrings | Pass | The module docstring lists the two commands, the opt-out file and `CSHARP_SBOM_DIR`; the misplaced paragraph about `coverage_branch.py` inside the command list is moved after it. |
| PY 11 | Tests for new behaviour | Pass | 29 new offline cases: the detection with each opt-out file and `GITHUB_OUTPUT`; the order restore, SBOM, scan; locked and plain restore and their errors; two vulnerable packages named and red even with exit code 0; four unreadable reports; a warning of the report; a failed scan, a missing SBOM, an old SBOM removed, the SBOM folder setting, the configured target and SDK, a failed SDK install, and no token on any command line. 183 passed in the file; full suite 1479 passed. |
| PY 12 | `mypy --strict` | Pass | Clean on the script. |
| PY 14 | One place per piece of knowledge | Pass | The detection of a second C# job is one helper, `_detect_with_opt_out`, used by `detect-format` and `detect-supply-chain`; the target, SDK install and environment are the existing functions; the CycloneDX version is one constant. |
| PY 16 | SOLID | Pass | Each step is a small function; the report parser is independent of the runner and tested through `main`. |

Criterion 6 of [MIL-033]: every existing test passes; one changed, the test of the usage line, which
lists the commands and so must name the two new ones (MIL-029 changed it the same way).

## Overall Verdict

Go. No reviewed criterion fails. The review is not independent.

## Action Items

None: no criterion fails and the verdict has no condition.

---

[MIL-033]: ../../milestones/mil-033-csharp-supply-chain-in-ci.md
[ADR-0023]: ../../adr/adr-0023-csharp-supply-chain-in-ci.md
[QC-PY-001]: ../../../framework/qc/code/qc-programming-python.md
[3f00ce9]: https://git.tirsystem.com/TirSystem/git-workflows/commit/3f00ce98aa682c8bbb9e470a980b76730a4d82a8
[50887f0]: https://git.tirsystem.com/TirSystem/git-workflows/commit/50887f0e714f96facf87dece4d41b9b8681b0a5c

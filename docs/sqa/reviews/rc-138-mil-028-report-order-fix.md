# Review Record: the package order fix of the C# coverage report (MIL-028 task 7)

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-138 |
| CrossReference | [MIL-028], [ADR-0020], [QC-PY-001], [QC-ADR-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-05 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version; verdict Go in autonomous mode, the pull request merged by the AI when its checks are green; open to challenge by S01 in the run summary | [a56de40] |

---

## Artifact Under Review

- Instance reviewed: the second fix found by the read-back of task 7 of [MIL-028]: `normalized_report` of `tools/csharp_tests_job.py` (with `REPORT_PACKAGES`, `REPORT_PACKAGE`, `PACKAGE_NAME`, `_package_name`, `_sorted_packages`) and its tests in `tests/test_csharp_tests_job.py`, and the Version History row of 2026-12-05 of [ADR-0020] (decision step 6)
- Checklist used: [QC-PY-001]; [QC-ADR-001] for the amendment
- Scope: delta review of the changed function and the one changed passage of [ADR-0020], reason: a defect seen on `TirSystem/repo-foundry` `main` (run 11787): a re-run of the same push made a second commit on the branch `coverage` (`03d80a8` after `1e4d9bc`) although the coverage was unchanged, because the Cobertura report lists its packages in another order on each run (the test projects run in parallel)
- Language and domain: n/a (source code; ADR is technical IT English)
- Language reviewer: none
- Mode: autonomous, not independent (the AI wrote the ADR change and reviewed both; the code and tests by the `python-developer` agent)
- Review date: 2026-12-05

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| PY 1 | PEP 8 casing | Pass | `_sorted_packages`, `_package_name`; constants `REPORT_PACKAGES`, `REPORT_PACKAGE`, `PACKAGE_NAME`. |
| PY 2 | Names state purpose | Pass | |
| PY 3 | Formatter and linter | Pass | `ruff check` and `ruff format --check` clean on both changed files. |
| PY 4 | Every signature typed | Pass | `re.Match[bytes]` in, `bytes` out. |
| PY 5 | No swallowed exceptions | Pass | No exception path is added; a package without a name sorts as an empty name. |
| PY 8 | Docstrings | Pass | The docstring of `normalized_report` and the comment on `REPORT_TIMESTAMP` now name both unstable parts. |
| PY 11 | Tests for new behaviour | Pass | 8 new tests (11 cases): the two package orders seen on `repo-foundry`, exact bytes after sorting, one package, no packages (4 forms), equal names keep their order, a self-closing package, the report still read as before, and an end-to-end run whose three files are the same bytes. Five fail without the fix. Full suite 1393 passed. Checked on the two real reports of `1e4d9bc` and `03d80a8` (1,174,883 bytes each): equal after normalising, in 0.05 s. |
| PY 12 | `mypy --strict` | Pass | Clean on the script. |
| PY 14 | One place per piece of knowledge | Pass | The normalising stays in `normalized_report`, the one function `run` calls. |
| PY 16 | SOLID | Pass | Finding a package's name and ordering the blocks are separate functions. |
| ADR 2 | Context states the problem, the forces and the options | Pass | Step 6 says the packages are put in order of name, beside the zeroed timestamp, so the same coverage gives the same bytes. |
| ADR 8 | Status changes are new Version History rows | Pass | A new row, `Accepted` on this Go; the row before becomes `Deprecated`, the oldest is dropped. |
| ADR 12 | Security consequences named | Pass | Unchanged: the change reorders bytes of a file the job writes; no new input, permission or download. |

The other criteria of [QC-PY-001] are not affected by the change.

## Language and Domain Results

n/a.

## Overall Verdict

Go. No reviewed criterion fails. The review is not independent. The reorder works on the raw bytes
and keeps the layout, so a reader of `coverage.xml` sees the report as the tool wrote it, with only the
package order and the timestamp changed.

## Action Items

None: no criterion fails and the verdict has no condition.

---

[MIL-028]: ../../milestones/mil-028-csharp-tests-in-ci.md
[ADR-0020]: ../../adr/adr-0020-csharp-tests-in-ci.md
[QC-PY-001]: ../../../framework/qc/code/qc-programming-python.md
[QC-ADR-001]: ../../../framework/qc/artifacts/qc-adr.md
[a56de40]: https://git.tirsystem.com/TirSystem/git-workflows/commit/a56de40d4a2111ef329cfe980e187684f2d81a9f

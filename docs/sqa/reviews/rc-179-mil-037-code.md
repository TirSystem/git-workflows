# Review of MIL-037 task 3: the supply-chain target and Windows targeting

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-179 |
| CrossReference | [MIL-037], [ADR-0023] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-09 | Proposed | Jens Tirsvad Nielsen | S01 | Initial version | [16f40de] |

---

## Artifact Under Review

- Instance reviewed: task 3 of [MIL-037]: `.csharp-supply-chain-project`, the projects of a target and `EnableWindowsTargeting` in `tools/csharp_tests_job.py`, and their tests in `tests/test_csharp_tests_job.py`
- Checklist used: [QC-PY-001]
- Scope: delta review of the two files, reason: the command `supply-chain` changes as the amendment of [ADR-0023] of 2026-12-09 decides
- Language and domain: n/a (source code)
- Language reviewer: none
- Mode: supervised, not independent (the AI wrote the code and the tests; a correctness review and a review against the Python rules were made by two separate AI agents, not by a person); S01 reviews the change in the working tree before the commit, so the row stays `Proposed` until S01's verdict
- Review date: 2026-12-09

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| PY 1 | PEP 8 casing | Pass | `SUPPLY_CHAIN_PROJECT_FILE`, `supply_chain_target`, `TestSupplyChainTarget`. |
| PY 2 | Names state purpose | Pass | `target_projects`, `windows_projects`, `supply_chain_environment`; the boolean parameter is `targets_windows`, renamed in the review. |
| PY 3 | Formatter and linter | Pass | `ruff check` clean on both files and `ruff format --check` clean on the script. The test file was not formatted on `main` and is left so; some new test lines pass 100 characters, as many old ones do. |
| PY 4 | Every signature typed | Pass | |
| PY 5 | No swallowed exceptions | Pass | A bad root file is a `JobError` naming it; a `.sln` that cannot be read is an `OSError`, which `main` prints as red; an `.slnx` that cannot be parsed has no projects, as `read_project` already does for project files. |
| PY 6 | No mutable defaults, no shadowed builtins | Pass | The new default is a string. |
| PY 8 | Docstrings | Pass | The module docstring names the file and Windows targeting; each new public function has one. |
| PY 11 | Tests for new behaviour | Pass | 26 new offline cases: the file and its four kinds of bad path; `.slnx` with folders, backslashes and a path outside the repository; `.sln` with a solution folder and a drive path; a project, a folder and `.`; a framework in a project, among several, or in a `Directory.Build.props` above it and not beside it; the three environments with and without a Windows project; locked mode kept; `format` and `choose_target` keep the test target; a bad file red before anything is installed. |
| PY 12 | `mypy --strict` | Pass | Clean on the script. |
| PY 14 | One place per piece of knowledge | Pass | `configured_target` takes the file name instead of being copied; the environment is built once and passed to the three steps. |
| PY 16 | SOLID | Pass | Each step is a small function; the target, the projects and the environment are independent of the runner. |

Criterion 2 of [MIL-037]: every test that existed passes unchanged; `python -m pytest` runs 1750 tests,
all green, with the new ones in it.

## Evidence Checked

- `git diff` of the two files; `python -m pytest` (1750 passed), `ruff check`, `ruff format --check tools/csharp_tests_job.py`, `mypy --strict tools/csharp_tests_job.py`.
- A correctness review of the diff by a separate agent found no bug; its findings are below.

## Findings

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| F1 | A drive path in a `.sln` (`C:\work\O.csproj`) counted as a project inside the repository, so a root `Directory.Build.props` for Windows could name it. | Low | Fixed: such a path is outside the repository; a test covers it |
| F2 | The test of "nothing changes" would have passed if an environment were `None`. | Low | Fixed: the helper asserts that all three have one |
| F3 | A `TargetFramework` with a `Condition` (for example only on Windows) counts as Windows, and every `Directory.Build.*` above a project counts, not only the nearest. The setting is then added where MSBuild would not need it; it only lets the SDK restore the Windows targeting packs. | Info | Accepted: the decision says "set in its own file or above it", and a false positive leaves the check correct |
| F4 | Only `.csproj` projects count, as in the rest of the script; a Windows `.vbproj` or `.fsproj` gets no setting. | Info | Accepted: the job is for C# |
| F5 | A repository in which every project targets only Windows is still skipped by the detection, so the file does not reach it. | Info | Out of scope of [MIL-037], named in its Deliverable |

## Overall Verdict

Go. No reviewed criterion fails; the two low findings are fixed. The review is not independent.

## Action Items

None: no criterion fails and the verdict has no condition.

---

[MIL-037]: ../../milestones/mil-037-supply-chain-target.md
[ADR-0023]: ../../adr/adr-0023-csharp-supply-chain-in-ci.md
[QC-PY-001]: ../../../framework/qc/code/qc-programming-python.md
[16f40de]: https://git.tirsystem.com/TirSystem/git-workflows/commit/16f40de60348574a35318e6bf348d8afd226b8ab

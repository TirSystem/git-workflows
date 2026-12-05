# Review Record: the runtimes fix of the C# tests job (MIL-028 task 7)

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-137 |
| CrossReference | [MIL-028], [ADR-0020], [QC-PY-001], [QC-ADR-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-05 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version; verdict Go in autonomous mode, the pull request merged by the AI when its checks are green; open to challenge by S01 in the run summary | [4a00b36] |

---

## Artifact Under Review

- Instance reviewed: the fix found by the read-back of task 7 of [MIL-028]: `tools/csharp_tests_job.py` (`runtime_channels`, `download_installer`, `install_runtimes`, the changed `install_sdk` and `run`) with its tests in `tests/test_csharp_tests_job.py`, and the Version History row of 2026-12-05 of [ADR-0020] (decision step 2 and one negative consequence)
- Checklist used: [QC-PY-001]; [QC-ADR-001] for the amendment
- Scope: delta review of the changed functions and the two changed passages of [ADR-0020], reason: a defect seen on `TirSystem/repo-foundry` pull request 296 (SDK 11.0.100, tests on `net10.0`: "You must install or update .NET"); S01 chose the fix in chat on 2026-12-05
- Language and domain: n/a (source code; ADR is technical IT English)
- Language reviewer: none
- Mode: autonomous, not independent (the AI wrote the ADR change and reviewed both; the code and tests by the `python-developer` agent)
- Review date: 2026-12-05

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| PY 1 | PEP 8 casing | Pass | `runtime_channels`, `install_runtimes`, `download_installer`; constants `BUILD_FILE_NAMES`, `RUNTIME_TARGET`, `FIRST_CHANNEL_MAJOR`, `RUNTIMES`. |
| PY 2 | Names state purpose | Pass | A channel is the `major.minor` of `dotnet-install.sh --channel`. |
| PY 3 | Formatter and linter | Pass | `ruff check` and `ruff format --check` clean on the script. |
| PY 4 | Every signature typed | Pass | |
| PY 5 | No swallowed exceptions | Pass | An unreadable project file is skipped through `read_project`, as the detection does; a failed install raises `JobError` naming the runtime and channel. |
| PY 8 | Docstrings | Pass | The module docstring says what `run` installs; the new public functions have docstrings. |
| PY 9 | Output and secrets | Pass | One line names the runtimes installed; no token is involved. |
| PY 11 | Tests for new behaviour | Pass | 14 new test functions (24 cases): channels from `Directory.Build.props`, `.targets` and `.csproj`, Windows targets, equal majors, sorting, ignored frameworks and folders, unreadable files, the install order with one script download, and a failed install. Full suite 1382 passed. Checked on the real `repo-foundry` checkout: `['10.0']` with SDK 11.0.100, none with 10.0.401. |
| PY 12 | `mypy --strict` | Pass | Clean on the script. |
| PY 14 | One place per piece of knowledge | Pass | The target frameworks are read by the existing `target_frameworks`; the script is downloaded once and used for the SDK and the runtimes. |
| PY 16 | SOLID | Pass | Finding the channels and installing them are separate functions; `run` only orders them. |
| ADR 2 | Context states the problem, the forces and the options | Pass | Step 2 says which runtimes are installed, from which files, and why (an SDK of a newer major builds for an older target, but its tests need that target's runtime). |
| ADR 5 | Consequences list Positive and Negative outcomes | Pass | One negative consequence added: the extra downloads, and the runtime is the latest patch of its channel, not pinned. |
| ADR 8 | Status changes are new Version History rows | Pass | A second row, `Accepted` on this Go; the first row becomes `Deprecated`. |
| ADR 12 | Security consequences named | Pass | The runtimes come from Microsoft's download sites through the same `dotnet-install.sh` as the SDK, in the read-only job; the trust boundary of the ADR's Security paragraph is unchanged. |

The other criteria of [QC-PY-001] are not affected by the change.

## Language and Domain Results

n/a.

## Overall Verdict

Go. No reviewed criterion fails. The review is not independent. Stand-in note: the runtimes are not
pinned to an exact patch (the latest of the channel); a test host runs on any patch of its major, and
pinning would need a version per channel that nothing in the repository states.

## Action Items

None: no criterion fails and the verdict has no condition.

---

[MIL-028]: ../../milestones/mil-028-csharp-tests-in-ci.md
[ADR-0020]: ../../adr/adr-0020-csharp-tests-in-ci.md
[QC-PY-001]: ../../../framework/qc/code/qc-programming-python.md
[QC-ADR-001]: ../../../framework/qc/artifacts/qc-adr.md
[4a00b36]: https://git.tirsystem.com/TirSystem/git-workflows/commit/4a00b36d4787750d70008b889b7697bb5fc70ef7

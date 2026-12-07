# Review Record: the Rust jobs and their read-back (MIL-032 tasks 3 to 6)

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-166 |
| CrossReference | [MIL-032], [ADR-0026], [PP-001], [QC-WF-001], [QC-MIL-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-07 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version; verdict Go in autonomous mode: the script, the jobs, their documents and the read-back of tasks 3 to 6 | [2bae97a] |

---

## Artifact Under Review

- Instance reviewed: [MIL-032] tasks 3 to 6: `tools/rust_tests_job.py`, the shared helpers of `tools/coverage_branch.py`, the two steps `rust` and `rust-format` of `secret-scan` and the jobs `rust-format`, `rust-tests` and `rust-coverage` in `.gitea/scoped_workflows/ci.yml`, the README, `guides/adoption-rules.md`, the six wiki pages, the changelog, the tests, and the Evidence of task 6 of [MIL-032]
- Checklist used: [QC-WF-001]; [QC-MIL-001] for the milestone
- Scope: delta review of `ci.yml` (two steps and three jobs added) and of [MIL-032] (criteria 3 to 9)
- Language and domain: n/a (workflow and milestone are English; the wiki pages in Danish and Bahasa Malaysia were written by the agent and read by the AI, with no native reviewer)
- Language reviewer: none
- Mode: autonomous, not independent (the agent wrote the change; the AI reviewed it as stand-in for S01)
- Review date: 2026-12-07

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| WF 5 | Job names have no space | Pass | `rust-format`, `rust-tests`, `rust-coverage`. |
| WF 20 | The logic is a file, not a long `run:` block | Pass | Each step runs one command of `tools/rust_tests_job.py`. |
| Permissions | Least privilege | Pass | `rust-format` and `rust-tests` have `contents: read`; `rust-coverage` has `contents: write`, runs only on a push to `main` and runs no code of the repository; pinned by tests. |
| Pinning | Actions and tools pinned to exact versions | Pass | `actions/checkout@v4.2.2`, `upload-artifact@v3.2.1`, `download-artifact@v3.1.0`; `rustup` 1.29.3 (its SHA-256 is checked), the toolchain 1.100.1 and `cargo-llvm-cov` 0.9.4 are pinned in the script. |
| MIL 3 | In a repository that is not a Cargo project the jobs install nothing | Pass | Scratch pull request 6 (README only) and `TirSystem/git-workflows` itself: the three jobs are `skipped`; offline tests of the detection, including `.rust-tests-off` and `.rust-format-off`. |
| MIL 4 | A failed build or test is red and named; passing tests give the coverage in the log | Pass | Scratch pull request 8: `rust-tests` green with `line coverage: 6 of 9 lines (67%)`; offline tests of the failed build and test paths. A failing test of a Rust crate was not read back on the host; the offline tests cover the red exit. |
| MIL 5 | The folder `rust/` of the branch `coverage` after two pushes; a pull request writes nothing | Pass | After the first push to `main` the branch has `rust/coverage.xml`, `.md` and `.svg` and keeps `python/` and `cpp/`; a second push with the same coverage logged `Coverage is current; nothing to commit.` and left the head `581d00d` unchanged; `rust-coverage` is `skipped` on every pull request. |
| MIL 6 | Every earlier job keeps its name, order and behaviour | Pass | The existing tests of `ci.yml` pass unchanged; the full suite of 1701 tests is green. |
| MIL 7 | Documents describe the jobs | Pass | `build_wiki.py --check` and `changelog.py check` are clean. |
| MIL 8 | Two releases and the jobs seen working | Pass | 4.15.0 (script, tag `v4.15.0` = `v4`) then 4.16.0 (jobs, tag `v4.16.0` = `v4`); the jobs ran in one Cargo repository and were skipped in one that is not. Release 4.16.1 fixed a defect of the C and C++ job found by the read-back (tag `v4.16.1` = `v4`). |
| MIL 9 | A red `rust-format` skips the tests; a skipped one does not | Pass | Scratch pull request 7 (a badly formatted crate): `rust-format` red with the message naming `.rust-format-off`, `rust-tests` and `rust-coverage` `skipped`; pull request 8: `rust-format` green, `rust-tests` run; offline tests of the conditions. A skipped `rust-format` (the opt-out file) was covered by the offline tests only. |

Full suite: passed.

## Overall Verdict

Go. No reviewed criterion fails. The review is not independent. Stand-in note: the Danish and Bahasa
Malaysia text has no native reader.

Finding of the read-back, fixed in release 4.16.1: `cpp-tests` failed on the runner whose label
`ubuntu-latest` is the image `ubuntu-24.04` (gcc 13), because gcovr stopped on the probe that CMake
builds with `--coverage`; it passed on the other runner. The two runners of the instance map the same
label to different images; the Rust jobs ran on both.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Read the Danish and Bahasa Malaysia wiki text of the Rust tests | S01 | 2026-12-22 |
| Decide whether the two runners should map `ubuntu-latest` to the same image | S01 | 2026-12-22 |

---

[MIL-032]: ../../milestones/mil-032-rust-tests-in-ci.md
[ADR-0026]: ../../adr/adr-0026-rust-tests-in-ci.md
[PP-001]: ../../project-plan.md
[QC-WF-001]: ../../../framework/qc/code/qc-workflow.md
[QC-MIL-001]: ../../../framework/qc/artifacts/qc-milestones-gateways.md
[2bae97a]: https://git.tirsystem.com/TirSystem/git-workflows/commit/2bae97a54c811c4bf80d94231c64f37372ae6213

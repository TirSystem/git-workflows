# Rust tests with coverage in the scoped CI

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-032 |
| CrossReference | [BC-001], [US-001], [MIL-021], [MIL-028], [MIL-030], [ADR-0010], [ADR-0019], [ADR-0020], [ADR-0026] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-07 | Deprecated | Jens Tirsvad Nielsen | S01 | Plan extended as S01 asked in chat on 2026-12-06: a format job `rust-format` before the tests, the chain `secret-scan`, `rust-format`, `rust-tests`, `rust-coverage`; evidence of task 1: 145 repositories scanned, no Cargo project; ADR-0026 records the decisions; Go in RC-165 | [02ab431] |
| 2026-12-07 | Accepted | Jens Tirsvad Nielsen | S01 | Evidence of task 6: the script (4.15.0), the jobs (4.16.0) and a fix of cpp-tests found by the read-back (4.16.1) released and read back in a scratch repository; Go in RC-166 | [2bae97a] |

---

## Purpose

Decide how the scoped `CI` (`.gitea/scoped_workflows/ci.yml`) tests a Rust repository and keeps its
coverage, the Rust part of S01's request of 2026-12-05 (scoped test jobs for Python, C, C++ and
Rust, as [MIL-028] made for C#).

No workflow of this repository builds, lints or tests Rust today. A scan of all 138 repositories of the instance on 2026-12-06 found no repository with `Cargo.toml` in the root. The job is therefore planned to be ready for the first Rust project, and its read-back needs a scratch repository; task 1 checks it again.

Five questions are S01's to decide (a sixth, the format check, S01 asked for in chat). The author's recommendations:

1. **What counts as a Rust project.** Recommendation: the root has `Cargo.toml` (a package or a
   workspace), and no file `.rust-tests-off`.
2. **How the job installs and runs the tests.** Recommendation: the toolchain of
   `rust-toolchain.toml` (or `rust-toolchain`), else a pinned stable version, installed with
   `rustup` and the `llvm-tools` component; `cargo llvm-cov` (pinned) runs `cargo test --workspace`
   with `--locked` when `Cargo.lock` is tracked, and writes the Cobertura report.
3. **Where the result is kept.** Recommendation: the branch `coverage`, folder `rust/`, through the
   module [MIL-030] shares.
4. **What blocks a merge.** Recommendation: a failed build or test makes the job red; coverage is
   reported with no minimum. `cargo clippy` is not part of it: it is a lint milestone of its own if
   S01 wants one (`cargo fmt` is question 6).
5. **Minor or major release.** Recommendation: a minor release after task 1 has found which Rust
   repositories of the instance it would turn red, and those are fixed or opted out first.
6. **A format check before the tests (added at S01's request in chat, 2026-12-06).** Recommendation: a job
   `rust-format` runs `cargo fmt --all --check` after `secret-scan`, opt-out `.rust-format-off`
   (`.rust-tests-off` turns off both), and `rust-tests` waits for it as `python-tests` waits for
   `python-format` ([ADR-0024]); the chain is `secret-scan`, `rust-format`, `rust-tests`, `rust-coverage`.

The job's names have no space (`rust-format`, `rust-tests`, `rust-coverage`; `QC-WF-001` criterion 5).

## Deliverable

- The decisions, recorded as an ADR: the detection, the toolchain, the coverage tool, what blocks a
  merge, the opt-out file and the folder `rust/`.
- A script under `tools/` that finds the Cargo project, installs the toolchain, runs the tests with
  coverage and publishes through the shared module of [MIL-030], with offline tests.
- The jobs `rust-format` (read-only), `rust-tests` (read-only) and `rust-coverage` (`contents: write`, a push to `main` only) in
  `ci.yml`, after `secret-scan`, both skipped in a repository that is not a Cargo project.
- The README, `guides/adoption-rules.md`, the wiki pages in three languages, the project plan row and
  the changelog.
- Two releases, as in [MIL-028]: the script, then the jobs.

Not in this milestone: `cargo clippy`, cross-compiling, a matrix of toolchains, a
coverage minimum, and a cache of the build between runs.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The Rust repositories of the instance, and those the job would turn red, are known before the job is released | A list from task 1, read on 2026-12-06 or later, each with the result of the job's command and its time | The job is released without the list |
| 2 | S01 has decided questions 1 to 5, and the ADR records the decisions | The ADR is `Accepted` with a `Go` review before the script is written | The script is written before the decision |
| 3 | In a repository that is not a Cargo project, or has `.rust-tests-off`, the jobs install nothing and are green or skipped, and a pull request there can still be merged | A run read back on a repository that is not Rust, and offline tests of the opt-out file | The job installs a toolchain there, turns red, or blocks a merge |
| 4 | A failed build or test makes the job red and the log names the failing test; passing tests leave it green with the line coverage in the log | Offline tests, and two runs read back on a scratch repository (one red, one green) | A failure is green, or the log names no test |
| 5 | On a push to `main` the folder `rust/` of the branch `coverage` gets the three files, a run with the same coverage commits nothing, a pull request writes nothing and runs with a read-only token, and no token is printed | The branch read back after two pushes, and the log of a pull request run | Any of these fails |
| 6 | Every job of `ci.yml` that existed before keeps its name, its order and its behaviour | The existing tests pass unchanged | An old test had to change |
| 7 | The README, `guides/adoption-rules.md`, the wiki pages in three languages and the changelog describe the jobs | `python tools/build_wiki.py --check` is clean and `CI` is green | A document contradicts the behaviour |
| 8 | Both changes are released by merging their changelog entries, and the jobs are seen working in one Cargo repository and skipped in one that is not | The tags, the release pages and the major tag, the runs and the branch `coverage` read back | A release or a run is missing |
| 9 | A red `rust-format` skips `rust-tests` and `rust-coverage`, and a skipped one (`.rust-format-off`) does not hold them back | Offline tests of the conditions, and a red and a green run read back on a scratch repository | The tests run after a red format check, or a skipped one skips them |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-021], release 4.0.0 (delivered 2026-11-22) | The scoped `ci.yml` and the job `secret-scan` |
| [MIL-030], task 3 | The shared module that publishes to a folder of the branch `coverage` |
| S01 | Decides questions 1 to 5, provides a scratch repository if task 1 finds no Rust project to read back on, and merges the changelog entries |
| S03 | The runner: `rustup`, the toolchain and `cargo-llvm-cov` must install on it in a time a pull request can wait for |

## Traceability

| Business Case objective / KPI / user story | Reference |
| --- | --- |
| O4 (shared quality-check workflows), O5 (code metrics and coverage) | [BC-001] |
| User stories | [US-001] (no new story: the tasks are technical) |

## Ownership

| Role | Stakeholder ID (SA) |
| --- | --- |
| Owner | S05 |
| Approving reviewer | S01 |

## Target Date

2026-12-26, proposed by the author: after the shared module of [MIL-030], and the last decision of
the plan window ([PP-001]). The Business Case sets no deadline.

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Find the Rust repositories | List every Rust repository of the instance; for each, run the recommended install and `cargo llvm-cov` on its `main` in the runner image and record the result and the time, including the toolchain install (criterion 1). Read only. | No | |
| 2 | Decide and record | With the list of task 1 and S01's decisions on questions 1 to 5, write the ADR; review it and wait for S01 to accept it (criterion 2). | No | |
| 3 | Write the script | Under `tools/`, the script that finds the Cargo project, installs the toolchain, checks the format, runs the tests with coverage and publishes through the shared module, with offline tests for criteria 3 to 5 and 9. | No | |
| 4 | Release the script | The changelog entry; merging it releases a minor version; read the tag, the release page and the major tag back. | No | |
| 5 | Add the jobs and describe them | The jobs `rust-format`, `rust-tests` and `rust-coverage` in `ci.yml` after `secret-scan`; the README, `guides/adoption-rules.md`, the wiki pages in three languages, the project plan row and the changelog entry (criteria 6 and 7). | No | |
| 6 | Release the jobs and read them back | Merging the changelog entry releases the second version; read the tag, the release page and the major tag back, then the jobs in one Cargo repository (a scratch one if task 1 finds none) and in one that is not, and the branch `coverage` after two pushes (criteria 5 and 8). | No | |


## Evidence of task 1

Read on 2026-12-07 with the API of the instance (the root of the default branch of each repository)
and runs in the runner image `docker.gitea.com/runner-images:ubuntu-latest` (Ubuntu 26.04, root).

| Fact | What the read showed |
| --- | --- |
| Repositories scanned | 145 |
| With `Cargo.toml`, `Cargo.lock` or a toolchain file in the root | None |
| Repositories the job would turn red | None; no repository is opted out before the release |
| Tools of the image | `curl`; no `rustup`, `cargo` or `rustc` |
| The install | `rustup-init` 1.29.3 (SHA-256 published beside it), toolchain 1.100.1 with the minimal profile, `llvm-tools` and `rustfmt` in about 20 s; `cargo install cargo-llvm-cov --locked` in about 30 s |
| The decided command | `cargo llvm-cov --workspace --locked --cobertura` ran green on a one-crate project (6 of 9 lines with the inline test counted, Cobertura written); `cargo fmt --all --check` ran green |
| A version found to fail | `cargo-llvm-cov` 0.8.5 stopped with "not found object files" against 1.100.1; 0.9.4 works, so it is pinned |
| Read-back of the jobs | Needs a scratch Cargo repository (task 6) |

## Evidence of task 6

Read on 2026-12-07. Release 4.15.0 (the script, tag `v4.15.0` at `48fbad4`), release 4.16.0 (the jobs,
tag `v4.16.0` at `cfb7285`) and release 4.16.1 (a fix of `cpp-tests`, tag `v4.16.1` at `71283aa`) each
have the major tag `v4` on their commit. The scratch repository is `TirSystem/ci-readback-scratch`.

| Fact | What the read showed |
| --- | --- |
| A repository that is not Rust | Pull request 6 (a README change): `rust-format`, `rust-tests` and `rust-coverage` are `skipped`; `TirSystem/git-workflows` shows the same |
| A badly formatted crate | Pull request 7: `rust-format` red with `cargo fmt --check is red` and the hint about `.rust-format-off`; `rust-tests` and `rust-coverage` `skipped` |
| A formatted crate with a passing test | Pull request 8: `rust-format` and `rust-tests` green with `line coverage: 6 of 9 lines (67%); there is no minimum.`; `rust-coverage` `skipped` on the pull request |
| The first push to `main` | The branch `coverage` has `rust/coverage.xml`, `rust/coverage.md` and `rust/coverage.svg` as `rust-coverage`, and keeps `python/` and `cpp/`; `rust/coverage.md` reads 67% (6 of 9 lines, one row `src`) |
| A second push with the same coverage | `rust-coverage` green with `Coverage is current; nothing to commit.`; the head of the branch `coverage` unchanged (`581d00d`) |
| Runners | The Rust jobs ran on both runners: `tirsystem-runner-light` (the image `ubuntu-24.04`) and `tirsystem-runner-pc-light` (the image `ubuntu-latest`) |
| Defects found while reading back | `cpp-tests` failed on the runner with the image `ubuntu-24.04` (gcc 13): with `--coverage` the compiler probe of CMake leaves a `.gcno` whose source is gone and gcovr stopped with exit code 64. Reproduced in both images and fixed in release 4.16.1 (`--exclude-directories` for `CMakeFiles/<version>/`) |
| Not read back | A failing Rust test on the host (covered by offline tests), and a skipped `rust-format` through `.rust-format-off` (offline tests only) |
| Runner trouble not caused by the jobs | Two re-runs of a check failed on the PC runner with `Cannot find module .../dist/index.js` while it was updating its cached `actions/checkout`; the next run passed |

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[MIL-028]: ./mil-028-csharp-tests-in-ci.md
[MIL-030]: ./mil-030-python-tests-in-ci.md
[ADR-0010]: ../adr/adr-0010-code-metrics-badges-contract.md
[ADR-0019]: ../adr/adr-0019-ci-and-cd-scoped-workflows.md
[ADR-0020]: ../adr/adr-0020-csharp-tests-in-ci.md
[ADR-0024]: ../adr/adr-0024-python-format-in-ci.md
[ADR-0026]: ../adr/adr-0026-rust-tests-in-ci.md
[02ab431]: https://git.tirsystem.com/TirSystem/git-workflows/commit/02ab43137e3b82d212c38a6f92661096018d3207
[2bae97a]: https://git.tirsystem.com/TirSystem/git-workflows/commit/2bae97a54c811c4bf80d94231c64f37372ae6213

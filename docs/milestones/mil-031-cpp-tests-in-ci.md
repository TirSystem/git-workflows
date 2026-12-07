# C and C++ tests with coverage in the scoped CI

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-031 |
| CrossReference | [BC-001], [US-001], [MIL-021], [MIL-028], [MIL-030], [ADR-0010], [ADR-0019], [ADR-0020], [ADR-0025] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-07 | Deprecated | Jens Tirsvad Nielsen | S01 | Evidence of task 1: 145 repositories scanned, no CMake project, so none turns red; ADR-0025 records decisions 1 to 5; Go in RC-163 | [e08dbf5] |
| 2026-12-07 | Accepted | Jens Tirsvad Nielsen | S01 | Evidence of task 6: the script (4.13.0) and the jobs (4.14.0) released and read back in a scratch repository; Go in RC-164 | [a9bcd9f] |

---

## Purpose

Decide how the scoped `CI` (`.gitea/scoped_workflows/ci.yml`) builds and tests a C or C++
repository and keeps its coverage, the C and C++ part of S01's request of 2026-12-05 (scoped test
jobs for Python, C, C++ and Rust, as [MIL-028] made for C#). C and C++ share one milestone because
they share the build system, the test runner and the coverage tool.

Today the reusable `quality-checks-cpp.yml` formats and lints C and C++ at exact tool versions, but
builds and tests nothing. A scan of all 138 repositories of the instance on 2026-12-06 found no active repository with `CMakeLists.txt`, a `Makefile` or `meson.build` in the root; the only one, `TirSystem/repo-foundry-c` (a `Makefile`), is archived. The job is therefore planned to be ready for the next C or C++ project, and its read-back needs a scratch repository; task 1 checks it again.

Five questions are S01's to decide. The author's recommendations:

1. **What counts as a C or C++ project.** Recommendation: the root has `CMakeLists.txt` that calls
   `enable_testing()` (or includes `CTest`), and no file `.cpp-tests-off`. A project built with
   `make` or `meson` is left out with a notice, because neither has one way to run its tests and
   measure them; it is a later milestone if task 1 finds such projects worth it.
2. **How the job builds and runs the tests.** Recommendation: the compilers and CMake of the runner
   image, at the versions `quality-checks-cpp.sh` pins where it pins them; configure with
   `-DCMAKE_BUILD_TYPE=Debug` and `--coverage`, build, `ctest --output-on-failure`, then `gcovr`
   (pinned) writes the Cobertura report of the project's own sources, leaving out the test sources and
   the build folder.
3. **Where the result is kept.** Recommendation: the branch `coverage`, folder `cpp/`, through the
   module [MIL-030] shares (`coverage.xml`, `coverage.md`, `coverage.svg`).
4. **What blocks a merge.** Recommendation: a failed configure, build or test makes the job red;
   coverage is reported with no minimum.
5. **Minor or major release.** Recommendation: a minor release after task 1 has found which C and C++
   repositories of the instance it would turn red, and those are fixed or opted out first.

The job's names have no space (`cpp-tests`, `cpp-coverage`; `QC-WF-001` criterion 5).

## Deliverable

- The decisions, recorded as an ADR: the detection, the build, the test runner, the coverage tool,
  what blocks a merge, the opt-out file and the folder `cpp/`.
- A script under `tools/` that finds the CMake project, builds and tests it with coverage, and
  publishes through the shared module of [MIL-030], with offline tests.
- The jobs `cpp-tests` (read-only) and `cpp-coverage` (`contents: write`, a push to `main` only) in
  `ci.yml`, after `secret-scan`, both skipped in a repository that is not a CMake project with tests.
- The README, `guides/adoption-rules.md`, the wiki pages in three languages, the project plan row and
  the changelog.
- Two releases, as in [MIL-028]: the script, then the jobs.

Not in this milestone: projects built with `make` or `meson`, cross-compiling, Windows-only projects,
sanitizers, a coverage minimum, and a change to `quality-checks-cpp.yml`.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The C and C++ repositories of the instance, and those the job would turn red, are known before the job is released | A list from task 1, read on 2026-12-06 or later, each with its build system and the result of the job's command | The job is released without the list |
| 2 | S01 has decided questions 1 to 5, and the ADR records the decisions | The ADR is `Accepted` with a `Go` review before the script is written | The script is written before the decision |
| 3 | In a repository that is not a CMake project with tests, or has `.cpp-tests-off`, the jobs install nothing and are green or skipped, and a pull request there can still be merged | A run read back on a repository that is not C or C++, and offline tests of the opt-out file | The job builds there, turns red, or blocks a merge |
| 4 | A failed build or test makes the job red and the log names the failing test; passing tests leave it green with the line coverage in the log | Offline tests, and two runs read back on a scratch repository (one red, one green) | A failure is green, or the log names no test |
| 5 | On a push to `main` the folder `cpp/` of the branch `coverage` gets the three files, a run with the same coverage commits nothing, a pull request writes nothing and runs with a read-only token, and no token is printed | The branch read back after two pushes, and the log of a pull request run | Any of these fails |
| 6 | Every job of `ci.yml` that existed before keeps its name, its order and its behaviour | The existing tests pass unchanged | An old test had to change |
| 7 | The README, `guides/adoption-rules.md`, the wiki pages in three languages and the changelog describe the jobs | `python tools/build_wiki.py --check` is clean and `CI` is green | A document contradicts the behaviour |
| 8 | Both changes are released by merging their changelog entries, and the jobs are seen working in one CMake repository and skipped in one that is not | The tags, the release pages and the major tag, the runs and the branch `coverage` read back | A release or a run is missing |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-021], release 4.0.0 (delivered 2026-11-22) | The scoped `ci.yml` and the job `secret-scan` |
| [MIL-030], task 3 | The shared module that publishes to a folder of the branch `coverage` |
| S01 | Decides questions 1 to 5, provides a scratch repository if task 1 finds no CMake project to read back on, and merges the changelog entries |
| S03 | The runner: the compilers, CMake and `gcovr` must be on the image or install on it |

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

2026-12-24, proposed by the author: after the shared module of [MIL-030]. The Business Case sets no
deadline, and the date is inside the plan window, whose last decision is 2026-12-26 ([PP-001]).

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Find the C and C++ repositories | List every C and C++ repository of the instance with its build system and whether it has tests; for each CMake project with tests, run the recommended build, `ctest` and `gcovr` on its `main` in the runner image and record the result and the time (criterion 1). Read only. | No | |
| 2 | Decide and record | With the list of task 1 and S01's decisions on questions 1 to 5, write the ADR; review it and wait for S01 to accept it (criterion 2). | No | |
| 3 | Write the script | Under `tools/`, the script that finds the CMake project, builds and tests it with coverage and publishes through the shared module, with offline tests for criteria 3 to 5. | No | |
| 4 | Release the script | The changelog entry; merging it releases a minor version; read the tag, the release page and the major tag back. | No | |
| 5 | Add the jobs and describe them | The jobs `cpp-tests` and `cpp-coverage` in `ci.yml` after `secret-scan`; the README, `guides/adoption-rules.md`, the wiki pages in three languages, the project plan row and the changelog entry (criteria 6 and 7). | No | |
| 6 | Release the jobs and read them back | Merging the changelog entry releases the second version; read the tag, the release page and the major tag back, then the jobs in one CMake repository (a scratch one if task 1 finds none) and in one that is not, and the branch `coverage` after two pushes (criteria 5 and 8). | No | |


## Evidence of task 1

Read on 2026-12-07 with the API of the instance (the root of the default branch of each repository)
and a run in the runner image `docker.gitea.com/runner-images:ubuntu-latest` (Ubuntu 26.04).

| Fact | What the read showed |
| --- | --- |
| Repositories scanned | 145 |
| With `CMakeLists.txt` or `meson.build` in the root | None |
| With a `Makefile` in the root | `Tirsvad/prime-numbers-c` (active, left out by decision 1) and `TirSystem/repo-foundry-c` (archived) |
| Repositories the job would turn red | None; no repository is opted out before the release |
| Tools of the image | `gcc` and `g++` 15.2.0, `make`, `gcov`, `python3` 3.14 with `venv` and `pip`; no `cmake`, `ctest` or `gcovr` |
| The decided command | In a venv, `pip install cmake==4.5.1 gcovr==8.9`; configure with `CFLAGS`, `CXXFLAGS` and `LDFLAGS` set to `--coverage`, build, `ctest --output-on-failure --no-tests=error`, `gcovr --root . --object-directory <build>` ran green on a two-file C project (1 of 2 lines, Cobertura written) |
| Read-back of the jobs | Needs a scratch CMake repository (task 6) |


## Evidence of task 6

Read on 2026-12-07. Release 4.13.0 (the script, tag `v4.13.0` at `1243c2b`) and release 4.14.0 (the
jobs, tag `v4.14.0` at `edd88af`) each have the major tag `v4` on their commit. The scratch repository
is `TirSystem/ci-readback-scratch`.

| Fact | What the read showed |
| --- | --- |
| A repository that is not C or C++ | `TirSystem/git-workflows`: `cpp-tests` and `cpp-coverage` are `skipped` on the pull request and on the push |
| A failed test | Pull request 3: `cpp-tests` red; the log has `1 - calc (Failed)` and `::error::[cpp-tests] a test failed or ctest stopped (exit code 8)`; `cpp-coverage` `skipped` |
| Passing tests | Pull request 4: `cpp-tests` green with `line coverage: 1 of 2 lines (50%); there is no minimum.`; `cpp-coverage` `skipped` on the pull request |
| The first push to `main` | `cpp-tests` and `cpp-coverage` green; the branch `coverage` has `cpp/coverage.xml`, `cpp/coverage.md` and `cpp/coverage.svg` as `cpp-coverage`, and keeps the `python/` folder |
| A second push with the same coverage | `cpp-coverage` green and the head of the branch `coverage` unchanged (`62ebf39`) |
| Defects found while reading back | None in the jobs; the runner image has no `cmake`, so the script installs it with `pip` (decided in ADR-0025) |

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
[ADR-0025]: ../adr/adr-0025-cpp-tests-in-ci.md
[e08dbf5]: https://git.tirsystem.com/TirSystem/git-workflows/commit/e08dbf54a177d80cdfc68890558e4be95a8be06f
[a9bcd9f]: https://git.tirsystem.com/TirSystem/git-workflows/commit/a9bcd9f400a495b64c8f3bcd975e337d43984a9d

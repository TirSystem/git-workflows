# C and C++ tests are checked for memory leaks with Valgrind

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-043 |
| CrossReference | [BC-001], [US-001], [PP-001], [MIL-021], [MIL-031], [ADR-0019], [ADR-0025], [ADR-0029], [RC-192] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-14 | Deprecated | Jens Tirsvad Nielsen | S01 | Accepted by S01 in chat on 2026-12-14 with the five recommended choices; Go in RC-191. Numbered 043, as 042 is taken on another branch | [4d6ce13] |
| 2026-12-14 | Accepted | Jens Tirsvad Nielsen | S01 | Evidence of task 5: release 4.20.0 and the read-back of `cpp-tests` in the scratch repository; Go in RC-192, accepted by S01 in chat | [6f1fe50] |

---

## Purpose

Decide how the scoped `CI` checks a C or C++ repository for memory leaks with Valgrind. S01 asked on
2026-12-14 for the rule that C and C++ are checked with Valgrind, and for the job `cpp-tests` to run it.
The job ([MIL-031], [ADR-0025]) builds and tests a CMake project but looks for no leak, and the runner
images (`ubuntu-24.04`, `ubuntu-latest`) have no `valgrind`.

Five questions are S01's to decide. The author's recommendations:

1. **Where it runs.** Recommendation: in the command `run` of `tools/cpp_tests_job.py`, after the tests
   and the coverage report, on the same build. `ci.yml` does not change: the check goes live when a
   release moves `v4`, so no workflow can call a command that no release holds. It runs after `gcovr`, so
   the hit counts of the report stay those of one test run.
2. **What fails the job.** Recommendation: any memory definitely, indirectly or possibly lost, and any
   other error Valgrind reports (an invalid read, an uninitialised value). The job turns red; there is
   no report-only step.
3. **How a repository opts out or suppresses.** Recommendation: `.cpp-valgrind-off` at the root, its
   first line the reason, keeps the tests and leaves out Valgrind; a tracked `valgrind.supp` at the root
   is passed to Valgrind.
4. **How Valgrind is installed.** Recommendation: `apt-get install valgrind` in `cpp-tests` only, at the
   version of the image's distribution. The job runs as root, and no pinned wheel of Valgrind is known.
5. **Minor or major release.** The release guide calls "a changed meaning of pass or fail" breaking.
   Recommendation: a minor release, as for [ADR-0025], only if task 1 finds no repository that would turn
   red; otherwise those are fixed or opted out first, or the release is a major one.

## Deliverable

- The decisions, recorded in [ADR-0029], which extends [ADR-0025].
- The Valgrind step in `tools/cpp_tests_job.py`, with offline tests and a recorded run in a container.
- The README, `guides/adoption-rules.md`, the wiki pages in three languages and the changelog entry.
- One release.

Not in this milestone: MSVC AddressSanitizer for Windows executables (the runners are Linux), other sanitizers, `make` or `meson` projects, `quality-checks-cpp.yml`, and the
checklist and convention changes, which belong to `SQA-QC-Checklists` and `sqa-qc-framework`.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The decisions are recorded and reviewed before the script changes | The ADR has a `Go` review (RC) | The script comes first |
| 2 | A leak fails the job | A recorded run in a container: a test program that leaks turns the job red and the log names the leak; the same program without the leak is green | A leak leaves the job green, or a clean program is red |
| 3 | Only the tests are judged | The recorded run shows no finding from CMake, CTest or the Python wrapper that the `cmake` wheel installs as `ctest` | A finding in a build tool fails a repository |
| 4 | The opt-out and the suppressions work | Offline tests: `.cpp-valgrind-off` prints its reason and the tests still run; `valgrind.supp` is passed only when tracked | A repository is skipped silently |
| 5 | Released safely | The repositories of the instance with a CMake project with tests are listed, each that would turn red is fixed or opted out first, and the release type follows the release guide | A repository turns red on the day of the release without being known |
| 6 | The job stays inside its time limit | The read-back run of a C or C++ scratch repository ends inside 30 minutes, with the install and check times recorded | The job times out |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-031], releases 4.13.0 and 4.14.0 (delivered) | The job and the script this milestone extends |
| The package archive of the runner image's distribution | The install of `valgrind` on each run |
| S01 | Decides the five questions and when the release is made |

## Traceability

| Business Case objective / KPI / user story | Reference |
| --- | --- |
| O4 (shared quality-check workflows) | [BC-001] |
| User stories | [US-001] (no new story: the tasks are technical) |

## Ownership

| Role | Stakeholder ID (SA) |
| --- | --- |
| Owner | S05 |
| Approving reviewer | S01 |

## Target Date

2026-12-24, proposed by the author: inside the plan window, whose last decision is 2026-12-26
([PP-001]).

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | List the repositories | Find the CMake projects with tests on the instance and run Valgrind on each, so no repository turns red unknown (criterion 5). | No | |
| 2 | Record the decision | Write and review the ADR (criterion 1). | No | |
| 3 | Add the Valgrind step | Install and run Valgrind in `tools/cpp_tests_job.py`, with the opt-out, the suppressions, tests and a recorded run in a container (criteria 2, 3 and 4). | No | |
| 4 | Describe it | README, adoption rules, wiki pages in three languages and the changelog entry (criterion 4). | No | |
| 5 | Release and read it back | Release, and read the job back in a C or C++ scratch repository (criteria 5 and 6). | No | |

## Evidence of task 1

Read on 2026-12-14 with the API of the instance (the root of the default branch of each repository)
and runs of the job script in `docker.gitea.com/runner-images:ubuntu-24.04`.

| Fact | What the read showed |
| --- | --- |
| Repositories scanned | 150 (20 private, 2 archived, 2 empty), none unreadable |
| CMake projects with tests in the root | `TirSystem/ci-readback-scratch`, the scratch repository |
| Left out, as they build with a `Makefile` | `Tirsvad/prime-numbers-c` and `TirSystem/repo-foundry-c` (archived) |
| `cpp_tests_job.py run` on the scratch repository at `323e50f` | Green in 57 s; no memory error in 2 processes |
| Repositories the job would turn red | None; no repository is opted out before the release |

## Evidence of task 3

The job script of this branch, run on probe projects in the same image on 2026-12-14 (Valgrind 3.22.0).

| Probe | Result |
| --- | --- |
| A test that leaks 64 bytes | Red; the reports name the program and the bytes lost; 124 s with the installs |
| The same program without the leak, with a CMake and a shell test | Green; no memory error in 5 processes, so no finding from CTest, CMake or the shell (criterion 3) |
| A leak behind `PASS_REGULAR_EXPRESSION` | Red, although CTest reported every test passed |
| The leak with `.cpp-valgrind-off` | Green; the tests run and the reason is printed |

## Evidence of task 5

Released as 4.20.0 on 2026-12-14; `v4` points to `86bc687`. Read the same day in
`TirSystem/ci-readback-scratch`, commit `0151f47`, run 13244, job `cpp-tests`; times are UTC.

| Fact | What the read showed |
| --- | --- |
| Script used | `tools/cpp_tests_job.py` checked out at the tag `v4` (`86bc687`) |
| Result | Green; 1 test of 1 passed with and without Valgrind 3.22.0 |
| Valgrind | No memory error in 2 processes |
| Install of `valgrind` | About 23 s (13:41:59 to 13:42:22) |
| Check | About 5 s (13:42:22 to 13:42:27) |
| Whole job | 74 s (13:41:22 to 13:42:36), on a heavy runner |

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[MIL-031]: ./mil-031-cpp-tests-in-ci.md
[ADR-0019]: ../adr/adr-0019-ci-and-cd-scoped-workflows.md
[ADR-0025]: ../adr/adr-0025-cpp-tests-in-ci.md
[ADR-0029]: ../adr/adr-0029-valgrind-in-cpp-tests.md
[4d6ce13]: https://git.tirsystem.com/TirSystem/git-workflows/commit/4d6ce13e96dca9c4e2752ad4f480dee159213547
[RC-192]: ../sqa/reviews/rc-192-mil-043-read-back.md
[6f1fe50]: https://git.tirsystem.com/TirSystem/git-workflows/commit/6f1fe50964c79a9c3824a0786f73093d1fb8ee16

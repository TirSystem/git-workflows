# Python tests with coverage in the scoped CI

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-030 |
| CrossReference | [BC-001], [US-001], [MIL-021], [MIL-028], [MIL-031], [MIL-032], [ADR-0010], [ADR-0019], [ADR-0020], [ADR-0024] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-06 | Deprecated | Jens Tirsvad Nielsen | S01 | Evidence of task 10: `ruff format --check` on the 110 Python repositories, 84 pass and 26 would turn red (22 not opted out); ADR-0024 accepted by S01 in chat on 2026-12-06; Go in RC-161 | [f348851] |
| 2026-12-08 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Evidence of task 7: the jobs read back, two defects found and fixed (4.17.2, 4.17.3); Go in RC-172 | [c090c4b] |

---

## Purpose

Decide how the scoped `CI` (`.gitea/scoped_workflows/ci.yml`) tests a Python repository and keeps
its coverage, which S01 asked for in chat on 2026-12-05: scoped test jobs for Python, C, C++ and
Rust, as [MIL-028] made for C#. This milestone is the Python part; [MIL-031] is C and C++, and
[MIL-032] is Rust.

Today the reusable `quality-checks.yml` formats, lints and type-checks Python, but runs no test. A
Python repository that wants its tests run writes its own workflow, and many do: a scan of all 138 repositories of the instance on 2026-12-06 found 110 active repositories with a Python project file in the root, 33 of them with a workflow of their own that runs their tests (most in the organisation `Tirsvad-Udemy-100-days-of-code`). Task 1 runs their tests. A
job of `ci.yml` runs in every repository of every organisation of the instance ([ADR-0019]). Where a
branch rule requires its checks (the pattern `TirSystem/git-workflows: *`), a red Python test job
blocks the merges of that repository; elsewhere it shows red on every pull request.

Five questions are S01's to decide. The author's recommendations:

1. **What counts as a Python project.** Recommendation: the root has `pyproject.toml`, `setup.py`,
   `setup.cfg` or `requirements*.txt`, the repository tracks a test file (`test_*.py` or `*_test.py`),
   and the root has no file `.python-tests-off`. A repository with Python files but no test runs
   nothing: there is nothing to measure.
2. **How the job installs and runs the tests.** Recommendation: the Python version of
   `.python-version`, else the lowest version that `requires-python` allows, else 3.13; the
   dependencies from `uv.lock` (`uv sync`), else `pyproject.toml` with its `test` or `dev` extra,
   else `requirements*.txt`; then `pytest` with `coverage.py`, which writes the Cobertura report.
   A repository whose tests need more (a service, a secret, a display) opts out with
   `.python-tests-off`; its first line is the reason, printed in the log, as for `.csharp-tests-off`.
3. **Where the result is kept.** Recommendation: on a push to `main`, the branch `coverage`
   ([ADR-0020]), in the folder `python/` (`coverage.xml`, `coverage.md`, `coverage.svg`), so a
   repository with both C# and Python keeps both. The C# files stay in the root of the branch, where
   they are today. A pull request keeps nothing; its coverage is in the log.
4. **What blocks a merge.** Recommendation: a failed install or a failed test makes the job red;
   coverage is reported with no minimum, as for C#.
5. **Minor or major release, and the repositories that already run their tests.** The job turns red
   every Python repository whose tests fail on the runner, and runs the tests a second time where the
   repository's own workflow runs them. Recommendation: task 1 lists every Python repository of the
   instance with the result of the job's command on its `main`; those it would turn red are fixed or
   given `.python-tests-off` before the job is released, and the release is a minor one. If task 1
   finds more than S01 wants to handle first, the release is a major one instead. A repository's own
   test workflow is left alone; removing it is that repository's own change.

The job's names have no space (`python-tests`, `python-coverage`; `QC-WF-001` criterion 5).

## Deliverable

- The decisions, recorded as an ADR: the detection, the install, the coverage tool, what blocks a
  merge, the opt-out file and the folder `python/` on the branch `coverage`.
- The shared part of `tools/csharp_tests_job.py` (the publish to the branch `coverage`, the summary and
  the badge) moved to one module that every language's job uses, with its tests unchanged in
  behaviour.
- A script under `tools/` that finds the Python project, installs the Python version and the
  dependencies, runs the tests with coverage, writes the summary and the badge, and on a push to `main`
  commits them to the folder `python/` of the branch `coverage`, with offline tests.
- The jobs `python-tests` (read-only) and `python-coverage` (`contents: write`, a push to `main` only)
  in `ci.yml`, after `secret-scan`, both skipped in a repository that is not a Python project.
- The README, `guides/adoption-rules.md`, the wiki pages in three languages, the project plan row and
  the changelog.
- Two releases, as in [MIL-028]: the script first, because the job fetches the script at the major
  tag, then the job.

Not in this milestone: a coverage minimum, a comment on the pull request, a matrix of Python
versions, tests that need a service or a secret, a change to `quality-checks.yml` or
`code-metrics.yml`, and the removal of a repository's own test workflow.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The Python repositories of the instance that the job would turn red are known before the job is released | A list from task 1: each Python repository with the result of the job's command on its `main`, read on 2026-12-06 or later | The job is released without the list |
| 2 | S01 has decided questions 1 to 5, and the ADR records the decisions | The ADR is `Accepted` with a `Go` review before the script changes | The script is written before the decision |
| 3 | In a repository that is not a Python project, or has `.python-tests-off`, the jobs install nothing and are green or skipped, and a pull request there can still be merged | A run read back on a repository that is not Python, and one with the opt-out file | The job installs Python there, turns red, or blocks a merge |
| 4 | In a Python repository, a failed install or test makes the job red and the log names the failing test; passing tests leave it green with the line coverage in the log | Offline tests, and two runs read back (one red, one green) | A failure is green, or the log names no test |
| 5 | On a push to `main` the folder `python/` of the branch `coverage` gets the three files, the C# files in its root are untouched, a run with the same coverage commits nothing, a pull request writes nothing and runs with a read-only token, and no token is printed | The branch read back after two pushes, and the log of a pull request run | Any of these fails |
| 6 | Every job of `ci.yml` that existed before keeps its name, its order after `secret-scan` and its behaviour, and the C# jobs publish as before through the shared module | The existing tests pass; a C# repository's `coverage` branch read back after the change | An old test had to change for another reason than the new jobs |
| 7 | The README, `guides/adoption-rules.md`, the wiki pages in three languages and the changelog describe the jobs, the opt-out file and where the result is kept | `python tools/build_wiki.py --check` is clean and `CI` is green | A document contradicts the behaviour, or a check fails |
| 8 | Both changes are released by merging their changelog entries, and the jobs are seen working in one Python repository and skipped in one that is not | The tags, the release pages and the major tag read back through the API, and the runs and the branch `coverage` read back | A release made by hand, the major tag not moved, or a repository not read back |
| 9 | The C# build jobs run on the heavy runner (S01's request of 2026-12-06: the light runner has 1 CPU and 1.5 GB, the heavy one 3 CPUs and 2 GB) | `csharp-tests` and `csharp-format` have `runs-on: ubuntu-heavy` and every other job of `ci.yml` keeps `ubuntu-latest`, pinned by a test; a C# run after the release read back from the host shows a runner with that label | A job on a runner that does not have the label, or a test that does not pin it |
| 10 | The format check comes before the tests in the chain of each language (S01's request in chat on 2026-12-06): `secret-scan`, `csharp-format`, `csharp-tests`, `csharp-coverage`, and `secret-scan`, `python-format`, `python-tests`, `python-coverage`; a skipped format job (its opt-out file) does not hold the tests back, a red one does, and `python-format` is red only where `ruff format --check` finds a file it would change | The `needs` and `if` of the jobs pinned by tests; a C# run and a Python run read back from the host with the order of the jobs, one with a badly formatted file (tests `skipped`) and one without; the Python repositories that `python-format` would turn red known before the job is released | The tests run in a repository whose format check is red, a skipped format job blocks the tests, or a Python repository turns red that was not listed |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-021], release 4.0.0 (delivered 2026-11-22) | The scoped `ci.yml` and the job `secret-scan` the new jobs run after |
| [MIL-028], release 4.5.2 | The branch `coverage`, the publish, the summary and the badge of `tools/csharp_tests_job.py`, which become the shared module |
| [ADR-0010] | The badge format (`tools/badges.py`) |
| S01 | Decides questions 1 to 5 and merges the changelog entries |
| S03 | The runner: the Python versions and `uv` must install on it |

## Traceability

| Business Case objective / KPI / user story | Reference |
| --- | --- |
| O4 (shared quality-check workflows), O5 (code metrics and coverage) | [BC-001] |
| User stories | [US-001] (no new story: the tasks are technical; S02 sees the result in every Python repository) |

## Ownership

| Role | Stakeholder ID (SA) |
| --- | --- |
| Owner | S05 |
| Approving reviewer | S01 |

## Target Date

2026-12-22, proposed by the author: sixteen days from 2026-12-06 for two releases and a list of
repositories larger than for C#. The Business Case sets no deadline, and the date is inside the plan
window, whose last decision is 2026-12-26 ([PP-001]).

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Find the repositories it would turn red | For each Python repository of the instance (decision 1), run the recommended install and `pytest` with coverage on its `main` in the runner image, and list the result, the time and the repositories that already run their tests (criterion 1). Read only; nothing is pushed. | No | |
| 2 | Decide and record | With the list of task 1 and S01's decisions on questions 1 to 5, write the ADR. Review it and wait for S01 to accept it before the script is written (criterion 2). | No | |
| 3 | Share the publish of the coverage | Move the publish to the branch `coverage`, the summary and the badge out of `tools/csharp_tests_job.py` into one module with a folder per language, the C# files staying in the root; the C# tests pass unchanged (criterion 6). | No | |
| 4 | Write the script | Under `tools/`, the script that finds the Python project, installs it, runs `pytest` with coverage and publishes through the shared module, with offline tests for criteria 3 to 5. | No | |
| 5 | Release the script | The changelog entry; merging it releases the version decided in task 2; read the tag, the release page and the major tag back. | No | |
| 6 | Add the jobs and describe them | The jobs `python-tests` and `python-coverage` in `ci.yml` after `secret-scan`, fetching the script at the major tag; the README, `guides/adoption-rules.md`, the wiki pages in three languages, the project plan row and the changelog entry (criteria 6 and 7). | No | |
| 7 | Release the jobs and read them back | Merging the changelog entry releases the second version; read the tag, the release page and the major tag back, then the jobs in one Python repository and in one that is not, and the branch `coverage` after two pushes (criteria 5 and 8). | No | |
| 8 | Run the C# jobs on the heavy runner | In `ci.yml`, `runs-on: ubuntu-heavy` for `csharp-tests` and `csharp-format`; the tests pin it, and the README, the wiki pages in three languages and the changelog say so. After the release, read back a C# run and the runner that took it (criterion 9). Outside the Python scope, but one change to the same file and workflow. | No | |
| 9 | Chain the C# jobs | In `ci.yml`, `csharp-tests` needs `csharp-format` as well as `secret-scan` and runs when the format job is green or skipped, so the chain is `secret-scan`, `csharp-format`, `csharp-tests`, `csharp-coverage`; the tests pin it, and the README, the wiki pages in three languages and the changelog say so (criterion 10). S01's request in chat on 2026-12-06. | No | |
| 10 | Decide and find the repositories | The ADR for `python-format`: the tool (`ruff format --check`), the detection (a Python project with tests, as `python-tests`), the opt-out file `.python-format-off`, and the position in the chain. Run the command on the `main` of the 100 green Python repositories of task 1 (read only) and list the ones it would turn red, so that no repository turns red unseen (criterion 10). The ADR waits for S01 to accept it. | No | |
| 11 | Write, add and release `python-format` | The command `format` and its detection in `tools/python_tests_job.py` with offline tests; the job `python-format` in `ci.yml` after `secret-scan`, `python-tests` after it; the README, `guides/adoption-rules.md`, the wiki pages in three languages, the project plan row and the changelog entry; merging the changelog entry releases the version; read the tag, the release page and the major tag back, then a Python run with the order of the jobs, one with a badly formatted file and one without (criterion 10). | No | |

## Evidence of task 1

Run on 2026-12-06 in WSL Ubuntu 22.04, with uv 0.13.13 (checksum checked) and the Python versions it
fetches, on the archive of the `main` of each of the 110 active repositories that the scan of
2026-12-06 marked as Python. For each: the detection of decision 1, the Python version and the
install of decision 2, then `coverage run -m pytest`. Nothing was pushed. Six repositories ran at a
time, with a limit of 600 s each.

| Fact | What the run showed |
| --- | --- |
| Detected | All 110 have a project file and a test file; none has `.python-tests-off` |
| Python version | `requires-python` gave it in 109 (3.13 in 98, 3.14 in 9, 3.12 and 3.11 in one each); one had neither, so the default 3.13 |
| Install | `pip install .[dev]` in 93; `.[test]` 4, `.` with the group `dev` 4, `.` 3, `.[dev]` with `-r requirements.txt` 3, `.[test,dev]` 2; none had `uv.lock` |
| Time | Install and tests: median 2 s, 90 % within 13 s, the longest 464 s |
| Result | 100 green, 10 red |
| Own test workflows | 33 of the 110 run their tests in a workflow of their own; two of those are among the red ones |

The ten repositories the job would turn red, with the cause read from the run:

| Repository | Result | Cause |
| --- | --- | --- |
| `TirSystem/sports-club-management` | Error (exit 2) | No project file that lists its dependencies; `tests/infrastructure/test_deploy_release_workflow.py` needs `yaml`, which nothing installs |
| `Tirsvad-Udemy-100-days-of-code/018-hirst-painting` | 10 errors | The tests draw on a `tkinter` canvas; the colour `'10c'` is refused by the Tk of the runner (its own workflow runs them) |
| `Tirsvad-Udemy-100-days-of-code/029-password-manager` | Install failed | `pyproject.toml` is refused by setuptools: `project.urls.dev` must be a string (its own workflow runs the tests) |
| `Tirsvad-Udemy-100-days-of-code/048-scraping-python-org` | 1 error | A Selenium test starts Chrome, which the runner does not have |
| `Tirsvad-Udemy-100-days-of-code/074-lego-analysis-for-course` | 1 failed | The notebook test reads a data file that is not in the repository |
| `Tirsvad-Udemy-100-days-of-code/075-google-trends-data` | 1 failed | The same: a data file the notebook reads is missing |
| `Tirsvad-Udemy-100-days-of-code/078-seaborn-and-linear-regression` | 1 failed | The same: a data file the notebook reads is missing |
| `Tirsvad-Udemy-100-days-of-code/081-multivariable-regression-and-valuation-model` | 1 failed | A size limit on a written PNG: 481720 bytes against 450000 |
| `Tirsvad-Udemy-100-days-of-code/099-assignment-analyse-and-visualise-the-space-race` | No test ran (exit 5) | Its one test is skipped |
| `Tirsvad-Udemy-100-days-of-code/100-assignment-analyse-deaths-involving-police-in-the-united-states` | 11 errors | `polars` and `matplotlib` are not among the dependencies the `dev` extra installs |

What follows from it: a Python repository's run costs seconds, not the minute and a half of C#; and
decision 5 as recommended (fix them or give them `.python-tests-off` before the release, then a minor
release) needs a change in ten other repositories, one of which, `sports-club-management`, is not to
be changed from this project. Which of them are fixed, opted out, or whether the release is a major
one instead, is S01's decision before task 2.


## Evidence of task 7

Read back on 2026-12-07 and 2026-12-08 from the instance, mostly in `TirSystem/ci-readback-scratch`.
Run and job numbers are those of that repository unless another is named.

| Criterion | Seen |
| --- | --- |
| 3, not Python or opted out | The three Python jobs are `skipped` on pull request 572 of `git-workflows`, which was merged, and on run 12565 of `repo-foundry`. With `.python-tests-off` (run 12573) they are `skipped`, the run is green and the pull request can be merged |
| 4, red and green | Run 12572: `python-tests` red, the log names `tests/test_calc.py::test_add`. Job 22452: green, "line coverage: 4 of 6 lines (67%)" |
| 5, the branch `coverage` | Commits `eb12f08`, `b8697bf` and `abc0739` change only `python/`. Jobs 21052, 21168 and 22322 say "Coverage is current; nothing to commit." `python-coverage` is `skipped` on pull requests, and no token is in the logs read. No repository of the instance has both C# and Python, so the untouched root files rest on the offline tests |
| 6, the C# jobs | `repo-foundry` (`fc05fb6`) and `website-shop-tirsystem-com` (`ee15945`) have their coverage files in the root of `coverage` |
| 8, releases | The releases `v4.8.0`, `v4.9.0`, `v4.10.0`, `v4.12.0`, `v4.12.1`, `v4.17.2` and `v4.17.3` exist, and `v4` is at `v4.17.3` (`b4c99f4`) |
| 9, the heavy runner | Run 12565 of `repo-foundry`: `csharp-format` and `csharp-tests` ran on runners with the label `ubuntu-heavy` |
| 10, the order | Run 12565: `csharp-tests` started after `csharp-format` ended. Run 12611: a badly formatted file, `python-format` red and `python-tests` `skipped`. Run 12628: both format checks opted out, the Python and Rust tests and coverage jobs green |

Two defects of criterion 10 were found and fixed. Both showed only in a repository with a format
opt-out file, where the run was green:

1. The test job was skipped with the format job (run 12581, and the course repositories
   `059-blog-capstone-part-2`, `080-dr-semmelweis-handwashing-discovery` and
   `087-assignment-breakout-game`). The instance evaluates the condition of a job itself when a
   needed job is skipped, and there `needs.<job>.result == 'skipped'` is false (runs 12586 and 12587).
   Fixed in 4.17.2 (pull request 573).
2. The coverage job was then skipped after green tests (run 12608), because a job without `always()`
   is skipped when any job before it in the chain was (run 12615). Fixed in 4.17.3 (pull request 574).

Both fixes apply to the C#, Python and Rust jobs. The C# ones were not read back: the C# repositories
read here have the format check on.

## Evidence of task 10

Run on 2026-12-06 with ruff 0.17.0, read only, on the archives of the `main` of the 110 Python
repositories of task 1 (the repository's own ruff configuration where it has a `[tool.ruff]` section
or a ruff file, else the defaults): `ruff format --check .` exits 0 in 84 and 1 in 26; none exits 2.
The 26 are all of `Tirsvad-Udemy-100-days-of-code`, with 126 files in all; four of them
(`074-lego-analysis-for-course`, `075-google-trends-data`,
`081-multivariable-regression-and-valuation-model`,
`099-assignment-analyse-and-visualise-the-space-race`) have `.python-tests-off`, so 22 would turn red.
The others, with the files ruff would change: `003-treasure-island` 1, `008-caesar-cipher` 1,
`012-guess-the-number` 1, `017-quiz-game-start` 1, `023-turtle-crossing` 1, `025-weather` 1,
`037-habit-tracker` 3, `038-nutritionix` 4, `048-fill-out-form` 3, `057-blog-capstone-part-1` 7,
`058-tindog` 7, `059-blog-capstone-part-2` 6, `063-library-project` 1, `068-flask-auth` 3,
`069-blog-capstone-part-4` 12, `071-blog-for-deployment` 30,
`073-data-visualisation-programming-languages` 22, `080-dr-semmelweis-handwashing-discovery` 2,
`084-assignment-tic-tac-toe` 3, `087-assignment-breakout-game` 6,
`095-assignment-space-invaders` 1 and `098-assignment-custom-automation` 1. No repository of
`TirSystem` is among them. The decision on them is S01's, in [ADR-0024].

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[MIL-028]: ./mil-028-csharp-tests-in-ci.md
[MIL-031]: ./mil-031-cpp-tests-in-ci.md
[MIL-032]: ./mil-032-rust-tests-in-ci.md
[ADR-0010]: ../adr/adr-0010-code-metrics-badges-contract.md
[ADR-0019]: ../adr/adr-0019-ci-and-cd-scoped-workflows.md
[ADR-0020]: ../adr/adr-0020-csharp-tests-in-ci.md
[ADR-0024]: ../adr/adr-0024-python-format-in-ci.md
[f348851]: https://git.tirsystem.com/TirSystem/git-workflows/commit/f3488510f9080e60ba00d9cee0dab39cddb91f15
[c090c4b]: https://git.tirsystem.com/TirSystem/git-workflows/commit/c090c4bde71f2ba1327a3ea8d26627b536e1f016

# C# build and test with coverage in the scoped CI

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-028 |
| CrossReference | [BC-001], [US-001], [MIL-021], [MIL-026], [ADR-0010], [ADR-0019], [ADR-0020], [RC-134], [RC-137], [RC-138], [RC-142] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-05 | Deprecated | Jens Tirsvad Nielsen | S01 | Evidence of task 1; decision 1 changed by S01 to the branch `coverage`; the result committed by a second job, `csharp-coverage`, so a pull request runs with a read-only token; Go in RC-134 | [5c9be06] |
| 2026-12-05 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Evidence of task 7: the releases 4.5.0 to 4.5.2, the read-back in two C# repositories, one that is not and one with the opt-out file; two defects fixed on the way (RC-137, RC-138); Go in RC-142 | [f19c8ac] |

---

## Purpose

Decide how the scoped `CI` (`.gitea/scoped_workflows/ci.yml`) builds and tests a C# repository and
keeps its coverage, which S01 asked for in chat on 2026-12-05: a job of the scoped CI, not a reusable
workflow that each repository calls, that runs only when the repository is a C# project and keeps the
coverage result in the repository.

Today a C# repository can call the reusable `quality-checks-csharp.yml` (`dotnet format` and
`dotnet build`, no tests) and the reusable `code-metrics.yml`, which commits a coverage badge to the
branch `badges` from a Cobertura report that the caller makes itself ([ADR-0010]). Nothing runs the
tests of a C# repository unless the repository writes its own workflow. A job of `ci.yml` runs in
every repository of the organisation ([ADR-0019]), so it has to find out that a repository is a C#
project and do nothing in any other.

Four questions were S01's to decide. S01 did not answer them one by one; S01 accepted this milestone
with the author's recommendations below in chat on 2026-12-05, so they are decided:

1. **Where the result is kept.** `main` is protected, so the job cannot commit to it. Recommendation:
   on a push to `main`, commit the Cobertura report, a short Markdown summary and a coverage badge to
   the folder `csharp/` of the branch `badges`, the branch [ADR-0010] already uses, so a README can
   link to them. A pull request keeps nothing; its coverage is in the log. Changed by S01 in chat on
   2026-12-05, after task 1: the files go to the root of their own branch, `coverage`, because
   `tools/code-metrics.sh` refuses a `badges` branch that holds any file but its own four.
2. **What blocks a merge.** The checks of the scoped CI are required in every repository through the
   pattern `TirSystem/git-workflows: *`. Recommendation: a failed build or a failed test makes the job
   red; coverage is reported with no minimum. A minimum is a later change if S01 wants one.
3. **When it runs.** Recommendation: on every pull request and on a push to `main`; only the push to
   `main` keeps the result.
4. **What counts as a C# project.** Recommendation: the repository has a `.sln`, `.slnx` or `.csproj`
   outside `framework/`, and has no file `.csharp-tests-off` in its root. A project that only targets
   Windows (a target framework ending in `-windows`) cannot build on the Linux runner; it is left out
   with a warning, and the job is green when nothing is left to build.

The job's name has no space (`csharp-tests`): the runner gives the job container the job's name as a
DNS alias, and a space in it broke the DNS of the job's network on 2026-12-04 (`QC-WF-001`
criterion 5).

## Deliverable

- The decisions, recorded as [ADR-0020]: when the job runs, how a C# project is found, the coverage
  tool, what blocks a merge, and the folder and files on the branch `badges`.
- A script under `tools/` that finds the C# project, installs the exact .NET SDK (from `global.json`,
  else the default of `quality-checks-csharp.yml`), builds, runs the tests with coverage, writes the
  summary and the badge, and on a push to `main` commits them to the branch `coverage`, with offline
  tests.
- The jobs `csharp-tests` (read-only: build, test, coverage) and `csharp-coverage` (`contents: write`,
  a push to `main` only: commits the result) in `ci.yml`, after `secret-scan`, both skipped in a
  repository that is not a C# project.
- The README, `guides/adoption-rules.md`, the wiki pages in three languages, the project plan row and
  the changelog.
- Two minor releases, as in [MIL-026]: the script first, because the job fetches the script at `v4`,
  then the job.

Not in this milestone: a coverage minimum, a comment on the pull request, Windows-only projects, C++,
and a change to `quality-checks-csharp.yml` or `code-metrics.yml`.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The facts the job depends on are found out on the scratch repository: a job whose steps all skip, or a job skipped by `if:`, still satisfies the required pattern `TirSystem/git-workflows: *`; the .NET SDK and the coverage tool install on the runner image; a scoped job with `contents: write` and the token of the run can push to the branch `badges` on a push to `main` | Each fact has a run and its evidence written here, dated | A fact is assumed |
| 2 | S01 has decided questions 1 to 4, and [ADR-0020] records the decisions | ADR-0020 is `Accepted` with a `Go` review before the script changes | The script is written before the decision |
| 3 | In a repository with no `.sln`, `.slnx` or `.csproj`, or with `.csharp-tests-off`, the job installs nothing and is green (or skipped) within one minute, and a pull request there can still be merged | A run read back on a repository that is not C#, and one with the opt-out file | The job installs the SDK, turns red, or blocks a merge |
| 4 | In a C# repository, a failing build or a failing test makes the job red, and the log names the project and the failing test; passing tests leave it green with the line coverage in the log | Offline tests, and two runs read back on the scratch repository | A failure is green, or the log names no project or test |
| 5 | On a push to `main` the branch `coverage` gets `coverage.xml`, `coverage.md` and `coverage.svg`; a run with the same coverage changes nothing on the branch; a pull request writes nothing and runs with a read-only token; no token is printed | The branch read back after two pushes, and the log of a pull request run | A pull request writes to `coverage`, a second run makes an empty commit, or a token is printed |
| 6 | Every job of `ci.yml` that existed before keeps its name, its order after `secret-scan` and its behaviour | The existing tests of the scoped workflows pass unchanged | An old test had to change |
| 7 | The README, `guides/adoption-rules.md`, the wiki pages in three languages and the changelog describe the job, the opt-out file and where the result is kept | `python tools/build_wiki.py --check` is clean and `CI` is green | A document contradicts the behaviour, or a check fails |
| 8 | Both changes are released by merging their changelog entries as minor versions, and the job is seen working in one C# repository of the organisation and skipped in one that is not | The tags, the release pages and `v4` read back through the API, and the two repositories' runs and the branch `badges` read back | A release made by hand, `v4` not moved, or a repository not read back |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-021], release 4.0.0 (delivered 2026-11-22) | The scoped `ci.yml` and the job `secret-scan` the new job runs after |
| [MIL-026], release 4.3.0 (delivered 2026-12-03) | The pattern of a job of the scoped CI that fetches its script at `v4`, released in two steps |
| [ADR-0010] | The badge format (`tools/badges.py`), reused for the coverage badge |
| S01 | Decides questions 1 to 4, provides the scratch repository and merges the changelog entries |
| S03 | The runner: the .NET SDK and the coverage tool must install on it, and job names must keep their DNS working |

## Traceability

| Business Case objective / KPI / user story | Reference |
| --- | --- |
| O4 (shared quality-check workflows), O5 (code metrics and coverage) | [BC-001] |
| User stories | [US-001] (no new story: the tasks are technical; S02 sees the result in every C# repository) |

## Ownership

| Role | Stakeholder ID (SA) |
| --- | --- |
| Owner | S05 |
| Approving reviewer | S01 |

## Target Date

2026-12-18, proposed by the author: thirteen days from 2026-12-05 for two releases. The Business Case
sets no deadline, and the date is inside the plan window, whose last decision is 2026-12-26 ([PP-001]).

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Find out what the job depends on | On the scratch repository, with a temporary scoped job: whether a job skipped by `if:` and a job whose steps all skip satisfy the required pattern; installing the exact .NET SDK and the coverage tool on the runner image, with their times; pushing to `badges` with `contents: write` and the token of the run on a push to `main` (criterion 1). Needs S01 for the scratch repository. | No | |
| 2 | Decide and record | With the result of task 1 and S01's decisions on questions 1 to 4, write [ADR-0020]: the detection, the opt-out file, the SDK version, the coverage tool, what blocks a merge, and the files on `badges`. Review it and wait for S01 to accept it before the script is written (criterion 2). | No | |
| 3 | Write the script | Under `tools/`, the script that finds the C# project, installs the SDK, builds, tests with coverage, writes the summary and the badge (reusing `tools/badges.py`) and on a push to `main` commits them to the branch `coverage`, with offline tests for criteria 3 to 5. | No | |
| 4 | Release the script | The changelog entry under Added; merging it releases a minor version; read the tag, the release page and `v4` back. | No | |
| 5 | Add the job to the scoped CI | The jobs `csharp-tests` (read-only) and `csharp-coverage` (`contents: write`, a push to `main` only) in `ci.yml` after `secret-scan`, fetching the script at `v4`; the detection a step of `secret-scan`; the existing jobs otherwise unchanged (criterion 6). | No | |
| 6 | Describe it | The README, `guides/adoption-rules.md` (a row for the job), the wiki pages in three languages, the project plan row and the changelog entry (criterion 7). | No | |
| 7 | Release the job and read it back | Merging the changelog entry releases the second minor; read the tag, the release page and `v4` back, then the job in one C# repository (the result on `badges`) and in one that is not (criterion 8). | No | |


## Evidence of task 1

Run on 2026-12-05 with a temporary scoped workflow, `.gitea/scoped_workflows/probe-csharp-tests.yaml`
(pull requests 445 and 453), on `TirSystem/repo-foundry`, the scratch repository S01 chose for
MIL-026. The probe started only on a push to the branch `probe-csharp-tests`, made from `main` for
this, and its job also tested the repository name, so no other repository ran it. It built a small
solution in the run (`dotnet new sln`, `classlib`, `xunit`), one test, and pushed the report to the
branch `probe-csharp-badges`.

| Fact | What the host showed |
| --- | --- |
| The .NET SDK | `dotnet-install.sh --version 10.0.401` installed it in 38 s (job 17043) and 28 s (job 17067) on `tirsystem-runner-01` (act_runner v6.0.1, image `runner-images:ubuntu-24.04`) |
| The coverage tool | `dotnet tool install dotnet-coverage --tool-path` installed 18.12.0 in 6 s and 5 s; `libxml2` 2.9.14, which its profiler needs, is on the image |
| The solution format | On .NET 10, `dotnet new sln` writes `Probe.slnx`, so `dotnet test Probe.sln` found no project (job 17043); the detection counts `.slnx` |
| The tests with coverage | `dotnet-coverage collect "dotnet test --nologo" -f cobertura` ran the test and wrote a Cobertura report in 21 s (job 17067); the whole job took 1 min 30 s |
| What the report counts | The test assembly too: `Calc.Tests` at 100 %, so the overall line rate was 0.67 where the code under test had 0.5; the script leaves test projects out |
| A push with the token of the run | A scoped job with `contents: write` created the branch `probe-csharp-badges` with `git push` through the checkout's credentials |
| A skipped job and the required pattern | Read on this repository: the rule of `main` requires `TirSystem/git-workflows: *`, and the heads of pull requests 444 and 445 carried 11 `skipped` statuses that match it, with the combined state `success`; both were merged. A skipped `csharp-tests` therefore does not block a merge |

What follows from it: a C# repository's run costs about 1 min 30 s; a repository that is not C# runs
nothing, because both jobs are skipped. The probe branches `probe-csharp-tests` and
`probe-csharp-badges` stay in `TirSystem/repo-foundry` until S01 deletes them (deleting a branch is
S01's step).

## Evidence of task 7

Read back on 2026-12-05 through the API of `git.tirsystem.com`. The branch named `badges` in
criterion 8 and task 7 is the branch `coverage`, after decision 1 changed (Version History, RC-134).

| What | What the host showed |
| --- | --- |
| The releases | 4.5.0 (`112bba8`) records the jobs; 4.5.1 (`afff6e5`) and 4.5.2 (`e7f0fc6`) hold the two fixes below; each has its tag and release page, made by CD's `release` job on the merge of its changelog cut. `v4` moved with each and is now at `9f2d172` (4.6.0, MIL-029). The release job of the 4.5.2 cut (`b21e9b8`, run 11812) released nothing because `main` had moved on; the later run released 4.5.2 from `e7f0fc6`, so 4.5.2 also holds the first MIL-029 commands, which no job called yet |
| A repository that is not C# | `TirSystem/git-workflows` `main` `6dedca4`: `csharp-tests` and `csharp-coverage` `skipped` |
| The opt-out file (criterion 3) | `TirSystem/repo-foundry` pull request 297, a branch that only adds `.csharp-tests-off` (run 11839): `csharp-tests`, `csharp-coverage` and `csharp-format` `skipped`, combined state `success`, mergeable; closed without merging |
| A C# repository, pull request (criteria 4 and 5) | `TirSystem/website-shop-tirsystem-com` pull request 48 (job 17230): SDK 10.0.404, 79 tests (74 passed, 5 skipped), line coverage 245 of 249 (98 %). `TirSystem/repo-foundry` pull request 296 (run 11785, job 17323): SDK 11.0.100 from its `global.json`, runtimes 10.0.15, 666 tests passed, line coverage 4419 of 4999 (88 %); `csharp-coverage` `skipped`; the token shows only as `***` in the log. Both read-back pull requests (48 and 295) were closed without merging |
| A C# repository, push to `main` (criterion 5) | `TirSystem/repo-foundry` after pull request 296 merged (`54b834b`, run 11787): `csharp-coverage` created the branch `coverage` with `coverage.xml`, `coverage.md` and `coverage.svg` (`1e4d9bc`). Run again with `v4` at 4.6.0 (attempt 4, job 17565): "Coverage is current; nothing to commit.", the branch unchanged at `2a73777` |

Two defects were found and fixed on the way, each with its own review:

1. A repository that pins an SDK of a newer major than its target frameworks (SDK 11.0.100 for
   `net10.0`) built, but every test host stopped with "You must install or update .NET". The script
   now installs the runtimes of the target frameworks (ADR-0020 step 2, RC-137, release 4.5.1).
2. A second run with the same coverage committed again (`03d80a8`): the Cobertura report lists its
   packages in the order the test projects finish. The script now sorts them by name (ADR-0020 step
   6, RC-138, release 4.5.2). The first run with the fix committed the sorted report once (`2a73777`,
   attempt 3); the next committed nothing.

The badge URL `https://git.tirsystem.com/OWNER/REPO/raw/branch/coverage/coverage.svg` needs a
signed-in reader on a private repository such as `repo-foundry` (HTTP 404 without one). The branches
`csharp-tests-readback` (repo-foundry and website-shop) and `csharp-tests-off-readback`
(repo-foundry) stay until S01 deletes them.

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[MIL-026]: ./mil-026-english-comments-in-ci.md
[ADR-0010]: ../adr/adr-0010-code-metrics-badges-contract.md
[ADR-0019]: ../adr/adr-0019-ci-and-cd-scoped-workflows.md
[ADR-0020]: ../adr/adr-0020-csharp-tests-in-ci.md
[RC-134]: ../sqa/reviews/rc-134-adr-0020-mil-028.md
[RC-137]: ../sqa/reviews/rc-137-mil-028-runtimes-fix.md
[RC-138]: ../sqa/reviews/rc-138-mil-028-report-order-fix.md
[RC-142]: ../sqa/reviews/rc-142-mil-028-task-7.md
[5c9be06]: https://git.tirsystem.com/TirSystem/git-workflows/commit/5c9be064f831138ea227839934198e8efccda1ac
[f19c8ac]: https://git.tirsystem.com/TirSystem/git-workflows/commit/f19c8ac48ba2c28536d612206bd17c39f35582fd

# C# format check in the scoped CI

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-029 |
| CrossReference | [BC-001], [US-001], [MIL-021], [MIL-026], [MIL-028], [ADR-0019], [ADR-0020], [ADR-0021] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-05 | Deprecated | Jens Tirsvad Nielsen | AI as stand-in for S01 | Evidence of task 1: no C# repository of the organisation is turned red by the check, so decision 4 is a minor release; ADR-0021 records the decisions (task 2); Go in RC-140 | [f7ee0d4] |
| 2026-12-06 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Evidence of task 7: releases 4.6.0 and 4.7.0 and `v4` read back; the job red and green in a C# repository (the shop) and skipped in one that is not; every Go/No-Go criterion has its evidence; Go in RC-151 | [6d238a7] |

---

## Purpose

Decide how the scoped `CI` (`.gitea/scoped_workflows/ci.yml`) checks that the C# code of a repository
is formatted, which S01 asked for in chat on 2026-12-05: the format check is to be handled by the
scoped CI, so a C# repository no longer needs a workflow of its own for it.

Today the scoped job `csharp-tests` ([MIL-028], [ADR-0020]) builds and tests a C# repository with
coverage, but it does not check the formatting. The format check is only in the reusable
`quality-checks-csharp.yml` (`tools/quality-checks-csharp.sh`: `dotnet format --verify-no-changes`
and `dotnet build -warnaserror`), which each repository has to call from its own workflow. The job
`opengrep` of the scoped CI runs the pinned security and correctness rules of `opengrep-rules`; it
checks no formatting.

Four questions were S01's to decide. S01 accepted this milestone with the author's recommendations
below in chat on 2026-12-05, so they are decided:

1. **A job of its own, or a step of `csharp-tests`.** Recommendation: a job of its own,
   `csharp-format`, after `secret-scan` and next to `csharp-tests`, with the same detection. A
   pull request then shows the format result as its own check, `CI / csharp-format`, and a format
   error does not hide the test results. The cost is one more .NET SDK install, about 30 s per run,
   in a C# repository only ([MIL-028], evidence of task 1). The job is read-only and writes nothing.
2. **What it checks.** Recommendation: the command of `quality-checks-csharp.sh`,
   `dotnet format <target> --verify-no-changes`, on the target `csharp-tests` uses (the file
   `.csharp-tests-project`, else the only solution or project), with the exact .NET SDK of
   `global.json`. The rules are the repository's own `.editorconfig`, so a repository decides what
   counts as formatted. `dotnet build -warnaserror` is not part of it: the build is already in
   `csharp-tests`.
3. **How a repository opts out.** Recommendation: `.csharp-tests-off` turns off both jobs, because it
   says the repository is not built here; a new file `.csharp-format-off` turns off only the format
   check. Its first line is the reason, printed in the log, as for `.csharp-tests-off`.
4. **Minor or major release.** The checks of the scoped CI are required in every repository through
   the pattern `TirSystem/git-workflows: *`, so a C# repository whose code is not formatted turns red
   on its next pull request. Recommendation: a minor release, as for `csharp-tests` in [MIL-028],
   after task 1 has found which C# repositories of the organisation would turn red, and those are
   fixed or opted out first. If task 1 finds more than S01 wants to fix first, the release is a major
   one instead, and the job fetches its script at the new major tag.

The job's name has no space (`csharp-format`; `QC-WF-001` criterion 5).

## Deliverable

- The decisions, recorded as ADR-0021, or as an amendment of [ADR-0020] if S01 prefers one record
  for the C# jobs: the job, the command and its target, the opt-out files and the release.
- A command `format` in `tools/csharp_tests_job.py` that finds the target, installs the exact .NET SDK
  and runs `dotnet format --verify-no-changes`, with offline tests.
- The job `csharp-format` in `ci.yml` after `secret-scan`, read-only, skipped in a repository that is
  not a C# project.
- The README, `guides/adoption-rules.md`, the wiki pages in three languages, the project plan row and
  the changelog.
- Two releases, as in [MIL-026] and [MIL-028]: the script first, because the job fetches the script at its
  major tag, then the job.

Not in this milestone: `dotnet build -warnaserror` in the scoped CI, the formatting of other
languages, Windows-only projects, a change to `quality-checks-csharp.yml`, and the removal of the
format check from the workflows of other repositories (each repository's own change).

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The C# repositories of the organisation that the job would turn red are known before the job is released | A list from task 1: each C# repository with the result of `dotnet format --verify-no-changes` on its `main`, read on 2026-12-05 or later | The job is released without the list |
| 2 | S01 has decided questions 1 to 4, and the ADR records the decisions | The ADR is `Accepted` with a `Go` review before the script changes | The script is written before the decision |
| 3 | In a repository with no `.sln`, `.slnx` or `.csproj`, or with `.csharp-tests-off` or `.csharp-format-off`, the job installs nothing and is green or skipped, and a pull request there can still be merged | A run read back on a repository that is not C#, and offline tests of both opt-out files | The job installs the SDK there, or blocks the merge |
| 4 | In a C# repository, code that `dotnet format` would change makes the job red, and the log names the target and the files; formatted code leaves it green | Offline tests, and two runs read back on the scratch repository (one red, one green) | A formatting error leaves the job green, or the log does not say which file |
| 5 | The job is read-only and prints no token | `permissions: contents: read` in `ci.yml`, and the offline tests check that the command line has no token | The job has a write permission, or a log shows a token |
| 6 | Every job of `ci.yml` that existed before keeps its name, its order after `secret-scan` and its behaviour | The existing tests of the scoped workflows pass unchanged | An old test had to change |
| 7 | The README, `guides/adoption-rules.md`, the wiki pages in three languages and the changelog describe the job and the opt-out file | `python tools/build_wiki.py --check` is clean and `CI` is green | A document contradicts the behaviour |
| 8 | Both changes are released by merging their changelog entries, and the job is seen working in one C# repository of the organisation and skipped in one that is not | The tags, the release pages and the major tag read back through the API, and the two runs read back | A release or a run is missing |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-021], release 4.0.0 (delivered 2026-11-22) | The scoped `ci.yml` and the job `secret-scan` the new job runs after |
| [MIL-028], release 4.5.0 | The detection of a C# project, the target choice, the SDK install and the opt-out file of `tools/csharp_tests_job.py`, which the new command reuses |
| S01 | Decides questions 1 to 4, provides the scratch repository and merges the changelog entries |
| S03 | The runner: one more SDK install per C# run |

## Traceability

| Business Case objective / KPI / user story | Reference |
| --- | --- |
| O4 (shared quality-check workflows) | [BC-001] |
| User stories | [US-001] (no new story: the tasks are technical; S02 sees the result in every C# repository) |

## Ownership

| Role | Stakeholder ID (SA) |
| --- | --- |
| Owner | S05 |
| Approving reviewer | S01 |

## Target Date

2026-12-18, proposed by the author: the same date as [MIL-028], whose script and job this milestone
extends. The Business Case sets no deadline, and the date is inside the plan window, whose last
decision is 2026-12-26 ([PP-001]).

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Find the repositories it would turn red | For each C# repository of the organisation (a `.sln`, `.slnx` or `.csproj` outside `framework/`, no `.csharp-tests-off`), run `dotnet format --verify-no-changes` on its `main` with its own SDK and `.editorconfig`, and list the result and the files it would change (criterion 1). Read only; nothing is pushed. | No | |
| 2 | Decide and record | With the list of task 1 and S01's decisions on questions 1 to 4, write the ADR: the job, the command and its target, the opt-out files and the release. Review it and wait for S01 to accept it before the script changes (criterion 2). | No | |
| 3 | Write the command | The command `format` in `tools/csharp_tests_job.py`: the detection, `.csharp-format-off`, the target and the SDK install reused from `run`, then `dotnet format <target> --verify-no-changes`, with offline tests for criteria 3 to 5. | No | |
| 4 | Release the command | The changelog entry; merging it releases the version decided in task 2; read the tag, the release page and the major tag back. | No | |
| 5 | Add the job to the scoped CI | The job `csharp-format` (read-only) in `ci.yml` after `secret-scan`, fetching the script at the major tag; the existing jobs unchanged (criterion 6). | No | |
| 6 | Describe it | The README, `guides/adoption-rules.md` (a row for the job and the opt-out file), the wiki pages in three languages, the project plan row and the changelog entry (criterion 7). | No | |
| 7 | Release the job and read it back | Merging the changelog entry releases the second version; read the tag, the release page and the major tag back, then the job in one C# repository and in one that is not (criterion 8). | No | |

## Evidence of task 1

Read on 2026-12-05. The repositories of the organisation were listed through the API (17, one of them
archived), and the tree of each `main` was searched for a `.sln`, `.slnx` or `.csproj` outside
`framework/`. Three are C# projects and none has `.csharp-tests-off`. Each was cloned at its `main` and
checked on the author's PC with its own `global.json` SDK, its own `.editorconfig` and nuget.org as
the only package source (a `nuget.config` with `<clear />` beside the clones, so no source of the PC
took part):

| Repository | Commit of `main` | Target | SDK | `dotnet format --verify-no-changes` |
| --- | --- | --- | --- | --- |
| `repo-foundry` | `54b834b` | `RepoFoundry.slnx` | 11.0.100 | exit 0, 9 s |
| `sports-club-management` | `9967b8f` | `SportsClubManagement.slnx` | 10.0.404 (`10.0.401`, `latestFeature`) | exit 0, 15 s |
| `website-shop-tirsystem-com` | `ffbdf84` | `TirSystem.Shop.slnx` | 10.0.404 | exit 0, 9 s |

A control on the shop, its first `.cs` file with three spaces before `namespace`, exited 2 and named
the file and the line (`EditionDto.cs(1,1): error WHITESPACE`); the file was restored after.

What follows from it: the check turns no repository red today, so decision 4 is a minor release
([ADR-0021]). `repo-foundry` sets a Windows target framework only when `StoreBuild` is `true`, so the
Linux runner loads its projects as portable ones, as `csharp-tests` already does there.

## Evidence of task 7

Read on 2026-12-06.

- **Releases (criterion 8).** The tags `v4.6.0` (the command) and `v4.7.0` (the job) and their release
  pages exist; `v4.7.0` and the major tag `v4` both point to `ddf9d95`, the merge of pull request 476,
  whose `ci.yml` has the job `csharp-format`.
- **A C# repository, green (criteria 4 and 8).** `website-shop-tirsystem-com` pull request 50, head
  `9631522`, run 11861: `CI / csharp-format` and `CI / csharp-tests` both `success` on
  `TirSystem.Shop.slnx` with the SDK 10.0.404.
- **A C# repository, red (criterion 4).** `website-shop-tirsystem-com` pull request 51, head `40f755a`
  (one line of `EditionDto.cs` indented by three spaces), run 11939: `CI / csharp-format` is `failure`;
  the log names `EditionDto.cs(1,1): error WHITESPACE`, prints `Checking the formatting of
  TirSystem.Shop.slnx with the .NET SDK 10.0.404.` and ends with the `::error::[csharp-format]` line that
  tells the author to run `dotnet format TirSystem.Shop.slnx`. The other jobs of that run are green, so
  the red check says what is wrong. The pull request was closed unmerged.
- **A repository that is not C# (criterion 3).** git-workflows pull requests 476 and 504:
  `CI / csharp-format` is `skipped`, and 476 was merged. The opt-out files are covered by the offline
  tests of task 3.
- **Read-only, no token (criterion 5).** The released `ci.yml` gives the job `contents: read`; the offline
  tests check the command line.

Criterion 4 names a scratch repository; the shop's pull requests were used instead, as for [MIL-028],
because they are a real C# repository and the red one was closed without a merge.

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[MIL-026]: ./mil-026-english-comments-in-ci.md
[MIL-028]: ./mil-028-csharp-tests-in-ci.md
[ADR-0019]: ../adr/adr-0019-ci-and-cd-scoped-workflows.md
[ADR-0020]: ../adr/adr-0020-csharp-tests-in-ci.md
[ADR-0021]: ../adr/adr-0021-csharp-format-in-ci.md
[f7ee0d4]: https://git.tirsystem.com/TirSystem/git-workflows/commit/f7ee0d417f5703ecfd2308ff7e365a7a983279dc
[6d238a7]: https://git.tirsystem.com/TirSystem/git-workflows/commit/6d238a7d67d2b95b17a62fa9c8b628c4fca62d09

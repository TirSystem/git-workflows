# C# supply-chain checks in the scoped CI

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-033 |
| CrossReference | [BC-001], [US-001], [PP-001], [MIL-021], [MIL-028], [MIL-029], [ADR-0019], [ADR-0020], [ADR-0021], [ADR-0023] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-06 | Deprecated | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version: the locked restore, the vulnerable-package scan and the SBOM of a C# repository move to the scoped CI (S01 asked in chat on 2026-12-05: a workflow that other repositories could use lives here, not in a project's repository); decisions 1 to 4 as recommended, accepted by S01 in chat on 2026-12-06; Go in RC-149<br>Evidence of task 1: no C# repository of the organisation is turned red by the three checks, so decision 4 is a minor release; ADR-0023 records the decisions (task 2); Go in RC-150 | [17c83d5] |
| 2026-12-07 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Evidence of task 7: the commands in 4.8.0, the job in 4.11.0 and `v4` read back; the job green in a C# repository (the shop) and skipped in one that is not; the first run found that the job needs the heavy runner; Go in RC-155 | [8cd535a] |

---

## Purpose

Decide how the scoped `CI` (`.gitea/scoped_workflows/ci.yml`) checks the supply chain of a C#
repository, which S01 asked for in chat on 2026-12-05: a workflow that other repositories could use
belongs in TirSystem/git-workflows, not in a project's own repository.

Today the scoped jobs `csharp-tests` ([MIL-028], [ADR-0020]) and `csharp-format` ([MIL-029],
[ADR-0021]) build, test and check the formatting of a C# repository. Three checks have no shared
home: a restore that fails when the NuGet lock files (`packages.lock.json`) no longer match the
projects, a scan for packages with a known vulnerability (`dotnet list package --vulnerable
--include-transitive`), and a CycloneDX software bill of materials (SBOM). The shop
(`website-shop-tirsystem-com`) runs them in a workflow of its own, for its Security Baseline control
B05; any other C# repository would have to copy that workflow.

Four questions were S01's to decide. S01 accepted this milestone with the author's recommendations
below in chat on 2026-12-06, so they are decided:

1. **A job of its own.** Recommendation: a job `csharp-supply-chain`, after `secret-scan` and next to
   `csharp-tests` and `csharp-format`, with the same detection of a C# project. A pull request then
   shows the result as its own check, `CI / csharp-supply-chain`, and a vulnerable package does not
   hide the test results. The cost is one more .NET SDK install, about 30 s per run, in a C#
   repository only. The job is read-only.
2. **What it checks.** Recommendation, on the target `csharp-tests` uses (the file
   `.csharp-tests-project`, else the only solution or project) with the exact .NET SDK of
   `global.json`:
   - the restore runs with `--locked-mode` when the repository tracks a `packages.lock.json`, so a
     lock file that is out of date turns the job red; a repository with no lock file gets a plain
     restore and a notice, because using lock files is the repository's choice;
   - `dotnet list <target> package --vulnerable --include-transitive` turns the job red on any
     finding, and the log names the project, the package, its version and the advisory;
   - the CycloneDX tool, at a version pinned once in git-workflows, writes the SBOM of the target
     without its test projects, kept as the run artifact `sbom` on every run, so a reviewer can read
     it on a pull request too.
3. **How a repository opts out.** Recommendation: `.csharp-tests-off` turns off this job too, as it
   does `csharp-format`; a new file `.csharp-supply-chain-off` turns off only this job. Its first line
   is the reason, printed in the log.
4. **Minor or major release.** The checks of the scoped CI are required in every repository, so a C#
   repository with an out-of-date lock file or a vulnerable package turns red on its next pull
   request. Recommendation: a minor release, as in [MIL-028] and [MIL-029], after task 1 has found
   which C# repositories of the organisation would turn red, and those are fixed or opted out first.
   If task 1 finds more than S01 wants to fix first, the release is a major one.

The job's name has no space (`csharp-supply-chain`; `QC-WF-001` criterion 5).

## Deliverable

- The decisions, recorded as ADR-0023: the job, the three checks and their target, the pinned
  CycloneDX version, the opt-out files and the release.
- Commands `detect-supply-chain` and `supply-chain` in `tools/csharp_tests_job.py` that reuse the
  detection, the target and the SDK install, with offline tests.
- The job `csharp-supply-chain` in `ci.yml` after `secret-scan`, read-only, skipped in a repository
  that is not a C# project, keeping the SBOM as the artifact `sbom`.
- The README, `guides/adoption-rules.md`, the wiki pages in three languages, the project plan row and
  the changelog.
- Two releases, as in [MIL-028] and [MIL-029]: the script first, because the job fetches the script
  at its major tag, then the job.

Not in this milestone: a severity threshold for the scan, updating packages, signing the SBOM, other
languages, and the removal of the supply-chain workflow from the shop (the shop's own change, its
MIL-001 task 12).

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The C# repositories of the organisation that the job would turn red are known before the job is released | A list from task 1: each C# repository with the result of the locked restore and of the vulnerable-package scan on its `main`, read on 2026-12-05 or later | The job is released without the list |
| 2 | S01 has decided questions 1 to 4, and the ADR records the decisions | ADR-0023 is `Accepted` with a `Go` review before the script changes | The script is written before the decision |
| 3 | In a repository with no `.sln`, `.slnx` or `.csproj`, or with `.csharp-tests-off` or `.csharp-supply-chain-off`, the job installs nothing and is green or skipped, and a pull request there can still be merged | A run read back on a repository that is not C#, and offline tests of both opt-out files | The job installs the SDK there, or blocks the merge |
| 4 | In a C# repository, an out-of-date lock file or a vulnerable package makes the job red and the log says which; a clean repository is green and its run keeps a non-empty `sbom` artifact | Offline tests, and runs read back on the scratch repository (one red, one green with the artifact) | A finding leaves the job green, the log does not name it, or the artifact is missing |
| 5 | The job is read-only and prints no token | `permissions: contents: read` in `ci.yml`, and the offline tests check that no command line has a token | The job has a write permission, or a log shows a token |
| 6 | Every job of `ci.yml` that existed before keeps its name, its order after `secret-scan` and its behaviour | The existing tests of the scoped workflows pass unchanged | An old test had to change |
| 7 | The README, `guides/adoption-rules.md`, the wiki pages in three languages and the changelog describe the job and the opt-out file | `python tools/build_wiki.py --check` is clean and `CI` is green | A document contradicts the behaviour |
| 8 | Both changes are released by merging their changelog entries, and the job is seen working in one C# repository of the organisation and skipped in one that is not | The tags, the release pages and the major tag read back through the API, and the two runs read back | A release or a run is missing |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-021], release 4.0.0 (delivered 2026-11-22) | The scoped `ci.yml` and the job `secret-scan` the new job runs after |
| [MIL-028], release 4.5.0 | The detection of a C# project, the target choice, the SDK install and the opt-out file of `tools/csharp_tests_job.py`, which the new commands reuse |
| [MIL-029], release 4.7.0 | The pattern of a second C# job with its own detection output and opt-out file |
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

2026-12-18, proposed by the author: the same date as [MIL-028] and [MIL-029], whose script and jobs
this milestone extends. The Business Case sets no deadline, and the date is inside the plan window,
whose last decision is 2026-12-26 ([PP-001]).

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Find the repositories it would turn red | For each C# repository of the organisation (a `.sln`, `.slnx` or `.csproj` outside `framework/`, no `.csharp-tests-off`), run the restore (`--locked-mode` where a `packages.lock.json` is tracked) and `dotnet list package --vulnerable --include-transitive` on its `main` with its own SDK, and list the results (criterion 1). Read only; nothing is pushed. | No | |
| 2 | Decide and record | With the list of task 1 and S01's decisions on questions 1 to 4, write ADR-0023: the job, the checks and their target, the pinned CycloneDX version, the opt-out files and the release. Review it and wait for S01 to accept it before the script changes (criterion 2). | No | |
| 3 | Write the commands | The commands `detect-supply-chain` and `supply-chain` in `tools/csharp_tests_job.py`: the detection, `.csharp-supply-chain-off`, the target and the SDK install reused from `run`, then the restore, the scan and the SBOM, with offline tests for criteria 3 to 5. | No | |
| 4 | Release the commands | The changelog entry; merging it releases the version decided in task 2; read the tag, the release page and the major tag back. | No | |
| 5 | Add the job to the scoped CI | The job `csharp-supply-chain` (read-only) in `ci.yml` after `secret-scan`, fetching the script at the major tag and keeping the artifact `sbom`; the existing jobs unchanged (criterion 6). | No | |
| 6 | Describe it | The README, `guides/adoption-rules.md` (a row for the job and the opt-out file), the wiki pages in three languages, the project plan row and the changelog entry (criterion 7). | No | |
| 7 | Release the job and read it back | Merging the changelog entry releases the second version; read the tag, the release page and the major tag back, then the job in one C# repository (the shop's pull request that removes its own workflow) and in one that is not (criterion 8). | No | |

## Evidence of task 1

Read on 2026-12-06. The repositories of the organisation were listed through the API (17), and the
tree of each default branch was searched for a `.sln`, `.slnx` or `.csproj` and a
`packages.lock.json` outside `framework/`. Three active repositories are C# projects and none has
`.csharp-tests-off`; `repo-foundry-c` is archived and left out, as in [MIL-029]. Each was cloned at its
`main` and checked on the author's PC with its own `global.json` SDK and nuget.org as the only package
source (a `nuget.config` with `<clear />` beside the clones):

| Repository | Commit of `main` | Target | Lock files | Restore | Vulnerable scan | CycloneDX 6.3.2 |
| --- | --- | --- | --- | --- | --- | --- |
| `repo-foundry` | `1e62508` | `RepoFoundry.slnx` | 11 | `--locked-mode`, exit 0, 5 s | no finding, 4 s | exit 0, 6 s, 0 components (no package outside the tests) |
| `sports-club-management` | `9967b8f` | `SportsClubManagement.slnx` | none | plain, exit 0, 2 s | no finding, 20 s | exit 0, 8 s, 51 components |
| `website-shop-tirsystem-com` | `ffbdf84` | `TirSystem.Shop.slnx` | 10 | `--locked-mode`, exit 0, 1 s | no finding, 6 s | exit 0, 6 s, 7 components |

Controls, each undone after:

- The shop with a package added to one project and its lock file unchanged: `--locked-mode` exits 1
  with `error NU1004: The package references have changed`.
- A bare class library with `Newtonsoft.Json` 12.0.1: `dotnet list package --vulnerable
  --include-transitive` reports it (High, GHSA-5crp-9r3c-p9vr) but **exits 0**; the JSON report
  (`--format json --output-version 1`) names the project, the framework, the package, the resolved
  version, the severity and the advisory URL.
- The same package in `sports-club-management`, which treats warnings as errors: the restore itself
  fails with `error NU1903`, NuGet's own audit. A repository that does not treat warnings as errors
  passes that restore.

What follows from it: the job turns no repository red today, so decision 4 is a minor release, and the
scan's result is read from the JSON report, not from the exit code ([ADR-0023]).

## Evidence of task 7

Read on 2026-12-07.

- **Releases (criterion 8).** `v4.8.0` (tag at `1383da4`) holds the commands `detect-supply-chain` and
  `supply-chain`. The job was merged in pull request 533 and tagged by `CD` as `v4.10.0` (`7777848`),
  whose notes do not describe it, because the merge changed `CHANGELOG.md` while 4.10.0 was being
  released; `v4.11.0` (`6c4d7ea`, the release pull request 534) describes it, and the major tag `v4` points
  to `6c4d7ea`.
- **A C# repository, green (criteria 4 and 8).** `website-shop-tirsystem-com` pull request 52, head
  `9016e76`, run 12208: `CI / csharp-supply-chain` is `success` on `TirSystem.Shop.slnx` with the SDK
  10.0.404; the log says the target has no package with a known vulnerability, shows CycloneDX 6.3.2
  writing the SBOM, and the artifact `sbom` is uploaded.
- **A defect found by the read-back.** The first run, run 12185 on head `526897b`, was `failure`: the job
  was on `ubuntu-latest`, the light runner, which has no ICU library, so the .NET SDK aborted before the
  restore, and the log blamed the lock file. Pull request 535 moved the job to `ubuntu-heavy`
  ([RC-153], criterion 14); the next run is the green one above. A fix release is not needed: the scoped
  `ci.yml` is read from `main`, and the entry waits in `[Unreleased]` for the next release.
- **A repository that is not C#, skipped (criterion 3).** git-workflows pull requests 534 and 535: `CI /
  csharp-supply-chain` is `skipped`, nothing is installed, and the other checks are unchanged.
- **Not read back in a real run:** a red run from a vulnerable package or an out-of-date lock file
  (criterion 4). The offline tests of task 3 cover both ([RC-152]); the shop has no such finding, and no
  vulnerable branch was created. A first real finding will show it.

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[MIL-028]: ./mil-028-csharp-tests-in-ci.md
[MIL-029]: ./mil-029-csharp-format-in-ci.md
[ADR-0019]: ../adr/adr-0019-ci-and-cd-scoped-workflows.md
[ADR-0020]: ../adr/adr-0020-csharp-tests-in-ci.md
[ADR-0021]: ../adr/adr-0021-csharp-format-in-ci.md
[ADR-0023]: ../adr/adr-0023-csharp-supply-chain-in-ci.md
[17c83d5]: https://git.tirsystem.com/TirSystem/git-workflows/commit/17c83d5e2c545984928b48adec03bcb394bcbdb3
[RC-153]: ../sqa/reviews/rc-153-mil-033-task-5-workflow.md
[RC-152]: ../sqa/reviews/rc-152-mil-033-commands.md
[8cd535a]: https://git.tirsystem.com/TirSystem/git-workflows/commit/8cd535a1c7226001ba1a6127c76be6a50c41883e

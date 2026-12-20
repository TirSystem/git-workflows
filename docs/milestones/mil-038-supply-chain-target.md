# The supply-chain job covers the Windows-only C# projects

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-038 |
| CrossReference | [BC-001], [US-001], [PP-001], [MIL-033], [MIL-036], [ADR-0020], [ADR-0023] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-09 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version: an optional `.csharp-supply-chain-project` names the target of `csharp-supply-chain` alone, and a target with Windows projects is checked with Windows targeting enabled; the trial of task 1 (2026-12-09) as evidence; accepted by S01 in chat on 2026-12-09; Go in RC-178 | [16f40de] |
| 2026-12-20 | Proposed | Jens Tirsvad Nielsen | S01 | Evidence of task 5: release read back, `chimney-wise` and `repo-foundry` green | [9011a07] |

---

## Purpose

Decide how the job `csharp-supply-chain` ([ADR-0023], [MIL-033]) checks the packages of a C# project
that targets only Windows, and build it, so that a repository with a WinUI program gets an SBOM entry
and a vulnerability scan for every package it ships.

Today the job checks the same target as `csharp-tests`: the first line of `.csharp-tests-project`, else
the only solution or project. A repository whose Windows-only project cannot be built on the Linux
runner keeps that project out of the test target, so the job never restores it, the SBOM has none of its
packages and the scan never reads them. The first repository with such a project, `chimney-wise` (a
WinUI 3 program on .NET 10, MSIX, Native AOT), needs both for control B05 of its security baseline:
its solution `ChimneyWise.Portable.slnx` holds the four portable layers and the tests and is the test
target, and `ChimneyWise.slnx` adds `src/ChimneyWise.Presentation`
(`net10.0-windows10.0.19041.0`, Microsoft.WindowsAppSDK 2.7.2, CommunityToolkit.Mvvm 8.4.2,
Microsoft.Windows.SDK.BuildTools). S01 chose on 2026-12-09 to close the gap here, not in that
repository.

What task 1 found on 2026-12-09, in the image `mcr.microsoft.com/dotnet/sdk:10.0` (SDK 10.0.405, Linux
x64) on a read-only copy of `chimney-wise` with its lock files:

- `dotnet restore ChimneyWise.slnx` fails with NETSDK1100 ("set the EnableWindowsTargeting property to
  true"). CycloneDX 6.3.2 runs a restore of its own per project and stops with the same error (exit 5).
  `dotnet list ChimneyWise.slnx package --vulnerable --include-transitive --format json` reports the
  problem "Restore failed" (exit 1).
- With `EnableWindowsTargeting=true` in the environment of the three commands, CycloneDX writes the
  SBOM (44 packages, `Microsoft.WindowsAppSDK` and its nine parts among them) and the scan reads all six
  projects, `ChimneyWise.Presentation` included, with no finding. MSBuild reads an environment
  variable as a property, so the one setting covers the restore, CycloneDX's own restore and the scan.
- The restore in locked mode then fails with NU1004 for the Windows project: a project with
  `PublishAot` adds the runtime identifier of the machine that restores (`linux-x64` on the runner,
  `win-x64` on a developer's PC) to its `RuntimeIdentifiers`, so a lock file written on Windows never
  matches a restore on Linux. When the project's own `RuntimeIdentifiers` also names `linux-x64`, a
  lock file written on Windows (SDK 10.0.405) passes the locked restore on Linux. That is a change in
  the repository, not in the job; this milestone documents it.
- `ChimneyWise.Portable.slnx` restores in locked mode on Linux with no setting, as today.

## Deliverable

- The decision, recorded as an amendment of [ADR-0023]:
  1. An optional root file `.csharp-supply-chain-project`, read like `.csharp-tests-project` (first
     non-empty line, a relative path inside the repository that exists), names the target of
     `csharp-supply-chain` alone. Without it the job takes the target of `csharp-tests` as today.
     `csharp-tests` and `csharp-format` never read it.
  2. When a project of the supply-chain target has a Windows target framework (`-windows`, in its own
     file or in a `Directory.Build.props` or `Directory.Build.targets` above it), the restore, CycloneDX
     and the scan run with `EnableWindowsTargeting=true` in their environment, and the log says so with
     the projects named. A target with no such project runs exactly as today.
  3. A Windows-only project that publishes as Native AOT and keeps a lock file names `linux-x64` in its
     `RuntimeIdentifiers`, so its lock file passes the locked restore on the runner; the README and the
     adoption rule say so.
  4. A minor release (Added): no repository changes behaviour until it adds the file.
- `tools/csharp_tests_job.py` with the change and offline tests in `tests/test_csharp_tests_job.py`.
- The README, the row C# supply chain of `guides/adoption-rules.md`, the wiki pages in three languages
  and the changelog entry.
- A minor release, read back, and the job read back in `chimney-wise` once it adds the file.

Not in this milestone: `csharp-tests` and `csharp-format` (they still cannot build a Windows project
on the Linux runner), a repository in which every project targets only Windows (detection still skips
it with its warning, [ADR-0020]), a Windows runner, the changes in `chimney-wise` itself (the file, the
runtime identifier, its own pull request), and the pins of the actions ([MIL-036]).

## Evidence of task 5

Read on 2026-12-20.

- **Release** (criterion 7): the release page of `v4.18.0` is published and the tag exists. `v4` is now
  the later release 4.23.0, which contains it.
- **`chimney-wise`:** its pull request 59 added the file. In run 13405 on `main` (`5130c9a`)
  `csharp-supply-chain` is green, the log names `ChimneyWise.Presentation` and
  `EnableWindowsTargeting=true`, and the `sbom` artifact lists 63 components,
  `Microsoft.WindowsAppSDK` 2.7.2 among them.
- **Another C# repository:** `csharp-supply-chain` of `repo-foundry` is green in run 13409 on `main`
  (`e090b67`). Its SBOM has no component; on `dffbf13`, the last commit searched, only its test
  projects declare a NuGet package.

Observed, outside the criteria: the SBOM of `chimney-wise` also lists `xunit.v3` and `BenchmarkDotNet`,
although the README says the SBOM leaves out test projects. `--exclude-test-projects` did not leave
these projects out; neither was seen to declare `Microsoft.NET.Test.Sdk`, which is the likely reason
and is not tried.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The decision is recorded and reviewed before the script changes | The amendment of [ADR-0023] has a `Go` review (RC) with the trial of task 1 as evidence | The script changes first |
| 2 | A repository without `.csharp-supply-chain-project` and without a Windows project in its target is checked exactly as before | The existing tests of `csharp-supply-chain`, `csharp-tests` and `csharp-format` pass unchanged; a new test shows the same commands and no `EnableWindowsTargeting` | An old test had to change, or a command line or environment differs |
| 3 | The file names the target of the supply-chain job alone, and a bad file is red | Offline tests: the restore, CycloneDX and the scan use the named target while `run` and `format` keep theirs; an absolute path, a path with `..`, an empty line and a missing path are red and name the file | The job uses another target, or a bad file passes |
| 4 | A target with a Windows project is checked with Windows targeting enabled | Offline tests for a `.slnx`, a `.sln`, a `.csproj` and a framework set in `Directory.Build.props`: the three commands have `EnableWindowsTargeting=true` in their environment and a notice names the projects; a portable target has neither | A Windows project is restored without the setting, or a portable one with it |
| 5 | The job stays read-only and prints no token | `ci.yml` unchanged for the job (`contents: read`); the offline token test passes | A write permission, or a token on a command line |
| 6 | The documents describe the behaviour | README, adoption rule (C# supply chain), wiki pages in three languages and changelog agree; `python tools/build_wiki.py --check` is clean and `CI` is green | A document contradicts the behaviour |
| 7 | Released and seen working | The minor release, its page and `v4` read back; after `chimney-wise` adds the file, its `csharp-supply-chain` is green and its `sbom` artifact lists `Microsoft.WindowsAppSDK`; the job of one other C# repository stays green | A release or a run is missing, or another repository turns red |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-033], release 4.11.0 (delivered) | The job `csharp-supply-chain` and its commands, which this milestone extends |
| [ADR-0020] | The target choice and `.csharp-tests-project`, which the new file follows |
| [MIL-036] (in progress) | Its branch `mil-036-adr` also amends [ADR-0023] (the pins) and uses RC-176; whichever merges second takes the other's Version History row. Its task 3 changes the same job in `ci.yml`, which this milestone does not touch |
| `chimney-wise` | Adds `.csharp-supply-chain-project` and `linux-x64` to its Windows project in its own pull request after the release (criterion 7) |
| S01 | Accepts this plan and the amendment, merges the changelog entry |

## Traceability

| Business Case objective / KPI / user story | Reference |
| --- | --- |
| O4 (shared quality-check workflows) | [BC-001] |
| User stories | [US-001] (no new story: the tasks are technical; S02 sees the result in a C# repository with a Windows program) |

## Ownership

| Role | Stakeholder ID (SA) |
| --- | --- |
| Owner | S05 |
| Approving reviewer | S01 |

## Target Date

2026-12-16, proposed by the author: a week from 2026-12-09, as [MIL-036]. The Business Case sets no
deadline, and the date is inside the plan window, whose last decision is 2026-12-26 ([PP-001]).

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Try the checks on Linux | Run the restore, CycloneDX 6.3.2 and `dotnet list package --vulnerable` on a read-only copy of `chimney-wise` in the .NET 10 SDK image, with and without `EnableWindowsTargeting`, and the locked restore with the lock file written on Windows. Done 2026-12-09; the results are in the Purpose. | No | |
| 2 | Decide and record | Amend [ADR-0023] with decisions 1 to 4 of the Deliverable and the trial as evidence; review it before the script changes (criterion 1). | No | |
| 3 | Write the change | In `tools/csharp_tests_job.py`, the supply-chain target from `.csharp-supply-chain-project`, the Windows projects of the target (`.slnx`, `.sln`, `.csproj` and `Directory.Build.*`) and the environment of the three commands, with offline tests for criteria 2 to 5. | No | |
| 4 | Describe it | The README, the row C# supply chain of `guides/adoption-rules.md` (the file and the runtime identifier of a Native AOT project), the wiki pages in three languages, the project plan row and the changelog entry under Added (criterion 6). | No | |
| 5 | Release and read it back | Merging the changelog entry releases a minor version; read the tag, the release page and `v4` back, then the job in `chimney-wise` after its pull request adds the file and in one other C# repository (criterion 7). | No | |

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-033]: ./mil-033-csharp-supply-chain-in-ci.md
[MIL-036]: ./mil-036-action-versions.md
[ADR-0020]: ../adr/adr-0020-csharp-tests-in-ci.md
[ADR-0023]: ../adr/adr-0023-csharp-supply-chain-in-ci.md
[16f40de]: https://git.tirsystem.com/TirSystem/git-workflows/commit/16f40de60348574a35318e6bf348d8afd226b8ab
[9011a07]: https://git.tirsystem.com/TirSystem/git-workflows/commit/9011a07e9ca6f0c13252c8970bbc98293e7e0fa5

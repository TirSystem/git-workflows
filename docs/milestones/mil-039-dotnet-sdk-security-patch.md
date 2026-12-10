# The C# jobs install the patched .NET SDK

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-039 |
| CrossReference | [BC-001], [US-001], [PP-001], [MIL-007], [MIL-028], [MIL-029], [MIL-033], [MIL-036], [MIL-037], [MIL-038], [ADR-0008], [ADR-0020] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-10 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version: the default .NET SDK of the C# jobs moves from 10.0.401 to 10.0.405, the security patch of 2026-12-08; ADR-0020 says how the default follows later patches and how such a change is released; S01 asked for it in chat on 2026-12-10; accepted by S01 in chat on 2026-12-10; Go in RC-181 | [6beb45d] |

---

## Purpose

Decide whether, and how, the C# jobs move to the .NET SDK that fixes the known vulnerabilities of the
one they install today. The same decision also sets how the default follows the next patches.

Where a repository has no exact `sdk.version` in its `global.json`, the jobs install the .NET SDK
10.0.401. These are the jobs `csharp-tests`, `csharp-format` and `csharp-supply-chain` of the scoped `CI`
([MIL-028], [ADR-0020]) and the reusable workflow `quality-checks-csharp.yml` ([ADR-0008]). SDK 10.0.401
carries runtime 10.0.12 of 2026-09-08. Since then Microsoft has shipped four security releases of
.NET 10, according to its release metadata (`release-metadata/10.0/releases.json`, read on 2026-12-10):

| Runtime | Date | SDK of band 4xx | CVEs fixed |
| --- | --- | --- | --- |
| 10.0.13 | 2026-10-13 | 10.0.402 | 44 |
| 10.0.14 | 2026-10-25 | 10.0.403 | 4 |
| 10.0.15 | 2026-11-10 | 10.0.404 | 16 |
| 10.0.16 | 2026-12-08 | 10.0.405 | 23 |

The tests of a repository run on the runtime of the installed SDK, and the format check and the
supply-chain check run that SDK's tools against code from a pull request. So every C# repository that
uses the default is tested and checked on a runtime with published vulnerabilities. S01 asked on
2026-12-10 for the update.

10.0.405 is in the same feature band (4xx) as 10.0.401: the same compilers, analyzers and MSBuild
features, with fixes only. The trial of [MIL-038] task 1 (2026-12-09) already restored and scanned
`chimney-wise` with SDK 10.0.405 in the image `mcr.microsoft.com/dotnet/sdk:10.0`.

The release rules (`guides/release-process.md`) call "a raised default tool version … that can turn a
green consumer red" Breaking, which needs a major version. Whether a patch of the same band can do that
is the question task 1 answers with evidence, before the release type is chosen.

## Deliverable

- The decision, recorded as an amendment of [ADR-0020] (decision 2 names 10.0.401):
  1. The default SDK of the C# jobs and of `quality-checks-csharp.yml` is the latest SDK of its feature
     band that Microsoft has released as a security release; on 2026-12-10 that is 10.0.405. It stays
     an exact version; channels and ranges are still refused ([ADR-0008]).
  2. A move to a newer patch of the same band is a Fixed entry (a patch release, or part of the next
     release) when task 1 of its milestone finds no C# repository of the organisation that it turns
     red. A new band, a new major version or a red repository makes it Breaking.
  3. A repository with an exact `sdk.version` in `global.json` keeps its own SDK; the job does not
     override it, as today.
- `DEFAULT_SDK_VERSION` in `tools/csharp_tests_job.py` and the default of the input `dotnet-sdk-version`
  in `.gitea/workflows/quality-checks-csharp.yml` set to 10.0.405, the example in
  `tools/quality-checks-csharp.sh`, and the tests that name the version.
- The README, `guides/quality-checks-csharp.md`, the wiki pages `Home` and `QualityChecksCSharp` in three
  languages and the changelog entry.
- A release, read back, and the C# jobs read back in two C# repositories.

Not in this milestone: a new feature band (10.0.5xx) or .NET 11; an automatic update of the default (a
scheduled check or a bot); the runtimes the jobs install beside the SDK for an older target framework,
which already take the latest patch of their channel ([ADR-0020] decision 2); the `global.json` of any
other repository; the versions of `dotnet-coverage`, CycloneDX and the actions ([MIL-036]). ADRs,
milestones and review records that name 10.0.401 are history and keep it.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The effect on every C# repository is known before the change | Task 1 lists every C# repository of the organisation, says which use the default SDK and records the result of the restore, the build and test, `dotnet format --verify-no-changes` and the vulnerable-package scan with SDK 10.0.405 on its `main` | A repository that uses the default is not tried |
| 2 | The decision is recorded and reviewed before the script changes | The amendment of [ADR-0020] has a `Go` review (RC) with the release data and task 1 as evidence | The script changes first |
| 3 | Both defaults are 10.0.405 and stay equal | `DEFAULT_SDK_VERSION` and the input default are `10.0.405`; the offline test that keeps them equal passes; the install, format and supply-chain tests expect `--version 10.0.405`; no other test changed | One default differs, or an unrelated test had to change |
| 4 | A repository with its own SDK is not touched | The existing `global.json` tests pass unchanged: an exact `sdk.version` is installed instead of the default | The job installs the default where `global.json` names an exact version |
| 5 | The documents describe the behaviour | README, `guides/quality-checks-csharp.md`, wiki pages in three languages and the changelog entry name 10.0.405 and the rule of decision 2; `python tools/build_wiki.py --check` is clean and `CI` is green | A current document still names 10.0.401 as the default |
| 6 | Released and seen working | The release, its page and `v4` read back; on a commit made after the release, the CI of two C# repositories that use the default installs SDK 10.0.405 and stays green | A release or a run is missing, or a repository turns red because of the SDK |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-028], [MIL-029], [MIL-033] (delivered) | The jobs and `DEFAULT_SDK_VERSION` whose value this milestone changes |
| [MIL-007] (delivered) | `quality-checks-csharp.yml` and its input `dotnet-sdk-version` |
| [MIL-038] (merged, not released) | Its entry is in `[Unreleased]`; if decision 2 makes this one Fixed, both go out in the same release. Its trial is evidence that 10.0.405 restores and scans a WinUI repository on Linux |
| [MIL-036], [MIL-037] (in progress) | They change `ci.yml`, which this milestone does not touch; no order is needed |
| S01 | Accepts this plan and the amendment, merges the changelog entry |

## Traceability

| Business Case objective / KPI / user story | Reference |
| --- | --- |
| O4 (shared quality-check workflows) | [BC-001] |
| User stories | [US-001] (no new story: the tasks are technical; S02 sees the result in the log of a C# repository) |

## Ownership

| Role | Stakeholder ID (SA) |
| --- | --- |
| Owner | S05 |
| Approving reviewer | S01 |

## Target Date

2026-12-17, proposed by the author: a week from 2026-12-10, as a security fix should not wait longer. The
Business Case sets no deadline, and the date is inside the plan window, whose last decision is
2026-12-26 ([PP-001]).

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Try SDK 10.0.405 on the C# repositories | List every C# repository of the organisation and whether it pins its SDK in `global.json`. On a read-only copy of the `main` of each one that uses the default, run what the jobs run (the restore, the tests, `dotnet format --verify-no-changes`, the vulnerable-package scan) with SDK 10.0.405 in the SDK image, and record the results (criterion 1). | No | |
| 2 | Decide and record | Amend [ADR-0020] with decisions 1 to 3 of the Deliverable, the release data and task 1 as evidence, and the release type that decision 2 gives; review it before the script changes (criterion 2). | No | |
| 3 | Write the change | Set `DEFAULT_SDK_VERSION` in `tools/csharp_tests_job.py` and the default of `dotnet-sdk-version` in `quality-checks-csharp.yml` to 10.0.405, update the example in `tools/quality-checks-csharp.sh` and the tests that expect the version (criteria 3 and 4). | No | |
| 4 | Describe it | The README, `guides/quality-checks-csharp.md`, the wiki pages `Home` and `QualityChecksCSharp` in three languages (with their translation hashes), the project plan row and the changelog entry of the type that decision 2 gives (criterion 5). | No | |
| 5 | Release and read it back | Merging the changelog entry releases the version; read the tag, the release page and `v4` back, then the CI of two C# repositories that use the default on a commit made after the release (criterion 6). | No | |

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-007]: ./mil-007-cpp-csharp-quality-checks.md
[MIL-028]: ./mil-028-csharp-tests-in-ci.md
[MIL-029]: ./mil-029-csharp-format-in-ci.md
[MIL-033]: ./mil-033-csharp-supply-chain-in-ci.md
[MIL-036]: ./mil-036-action-versions.md
[MIL-037]: ./mil-037-ci-runner-labels.md
[MIL-038]: ./mil-038-supply-chain-target.md
[ADR-0020]: ../adr/adr-0020-csharp-tests-in-ci.md
[ADR-0008]: ../adr/adr-0008-cpp-csharp-quality-check-contract.md
[6beb45d]: https://git.tirsystem.com/TirSystem/git-workflows/commit/6beb45deac70626455e7dc7fb3e359ebf5c4e003

# ADR-0020: C# build and test with coverage as jobs of the scoped CI

## Metadata
| Key | Value |
| --- | --- |
| ID | ADR-0020 |
| CrossReference | [MIL-028], [ADR-0019], [ADR-0010], [BC-001], [MIL-036], [ADR-0023], [MIL-039], [ADR-0008] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-09 | Deprecated | Jens Tirsvad Nielsen | S01 | Amendment: the artifact actions are `upload-artifact@v7.0.2` and `download-artifact@v8.0.2`, the version `checkout@v7.0.1` is named with them (MIL-036 task 1); accepted by S01 in chat on 2026-12-09 with the plan; Go in RC-176 | [8b4f6e1] |
| 2026-12-10 | Accepted | Jens Tirsvad Nielsen | S01 | Amendment: the default SDK is 10.0.405, the latest security release of its band; how the default follows later patches and how such a move is released (MIL-039 task 2); accepted by S01 in chat on 2026-12-10 with the plan; Go in RC-182 | [6beb45d] |

Allowed Status values: `Proposed`, `Accepted`, `Rejected`, `Deprecated`, `Superseded by ADR-NNNN`.

---

## Context

[MIL-028] asks for a C# build and test with coverage in the scoped `CI` ([ADR-0019]), run only when
the repository is a C# project, with the result kept in the repository. A file of
`.gitea/scoped_workflows/` runs in every repository of the organisation, read live from `main`, and
its checks are required everywhere through the pattern `TirSystem/git-workflows: *`. Objectives O4
and O5 of [BC-001] trace to it.

S01 decided four questions with the milestone on 2026-12-05 and changed the first after task 1:

1. The result is kept on a push to `main` only, in the root of the branch `coverage`: not in the
   folder `csharp/` of `badges`, because `tools/code-metrics.sh` ([ADR-0010]) refuses a `badges`
   branch that holds any file but its own four.
2. A failed build or test makes the check red; coverage has no minimum.
3. It runs on every pull request and on a push to `main`.
4. A C# project is a `.sln`, `.slnx` or `.csproj` outside `framework/`, with no `.csharp-tests-off`;
   a project that targets only Windows is left out with a warning.

What the instance and the runner do, found out on 2026-12-05 (the evidence of task 1 in [MIL-028]):
the exact .NET SDK installs in about 30 s and `dotnet-coverage` 18.12.0 in about 5 s on the runner
image; `dotnet-coverage collect "dotnet test"` writes a Cobertura report, and counts the test
assembly too unless it is excluded; on .NET 10 `dotnet new sln` writes a `.slnx`; a scoped job with
`contents: write` can push a branch with the token of the run; a `skipped` status satisfies the
required pattern.

The forces:

- **Least privilege.** `permissions:` of a job cannot depend on the event. A job that both runs the
  tests and commits the result would run a pull request's own code with a token that can write.
- **Nothing in other repositories.** A job runs in every repository, so a repository that is not C#
  must not pay for the SDK, and its status must say that nothing ran.
- **One script, offline tests** (`QC-WF-001` criterion 20): the logic is a file under `tools/`,
  fetched at `v4` like the scripts of the other jobs.
- **A run with the same result changes nothing:** the committed files are byte for byte the same
  when the coverage is the same.

Options considered:

| Option | Why not chosen |
| --- | --- |
| One job that tests and commits | The token of every pull request run could write to the repository |
| The detection as a job of its own | One more container in every run of every repository, for a few file names |
| The detection as the first step of `csharp-tests`, the rest skipped by step | The job is never `skipped`, so a repository that is not C# shows a green test job that did nothing |
| Coverage with `coverlet.collector` (`dotnet test --collect "XPlat Code Coverage"`) | Works only where every test project references the package; `dotnet-coverage` needs nothing in the repository |
| The folder `csharp/` on the branch `badges` | Breaks `code-metrics.sh` in a repository that also uses it; changed by S01 |

## Decision

The scoped `CI` builds and tests every C# repository in a read-only job, `csharp-tests`, after a
detection step in `secret-scan`, and on a push to `main` a second job, `csharp-coverage`, commits the
coverage to the branch `coverage`; in any other repository both jobs are skipped.

**Detection.** The job `secret-scan` gets one more step, after its scan:
`python3 shared-scripts/tools/csharp_tests_job.py detect`. It reads the tracked files
(`git ls-files`), ignores everything under `framework/` and `shared-scripts/`, and writes the job
output `csharp`:

- `false` when the root has `.csharp-tests-off`, or no `.sln`, `.slnx` or `.csproj` is tracked;
- `false`, with a warning, when every `.csproj` targets only Windows (every target framework ends in
  `-windows`);
- `true` otherwise.

The step never fails the scan: an unreadable project file counts as not Windows-only.

**The job `csharp-tests`** (`name: csharp-tests`; a job's name has no space, `QC-WF-001` criterion 5)
needs `secret-scan`, runs when `needs.secret-scan.outputs.csharp == 'true'`, on a pull request and on a
push to `main`, with `contents: read` and a timeout of 30 minutes. It runs
`csharp_tests_job.py run`, which:

1. Chooses what to test: the path in `.csharp-tests-project` when the root has that file; otherwise the
   only `.slnx` or `.sln` of the repository; otherwise the only `.csproj`. Anything else is red with a
   message that names the candidates and the file `.csharp-tests-project`.
2. Installs the exact .NET SDK of `global.json` (`sdk.version`, when it is an exact `x.y.z`), else
   the default SDK, the same as the default of `quality-checks-csharp.yml`; an offline test keeps the
   two defaults equal. The default is 10.0.405 (10.0.401 until the amendment of 2026-12-10 below).
   It uses `dotnet-install.sh` into the runner's temporary folder, as `quality-checks-csharp.sh` does.
   Beside the SDK it installs the .NET and ASP.NET Core runtimes (`--runtime dotnet` and
   `--runtime aspnetcore`, the latest patch of the channel) of every target framework `net<x>.<y>`
   whose major version differs from the SDK's, read from the tracked `.csproj`,
   `Directory.Build.props` and `Directory.Build.targets` files: an SDK of a newer major version builds
   for an older target, but its tests need that target's runtime.
3. Installs `dotnet-coverage` at the pinned version 18.12.0 as a tool in a temporary folder.
4. Runs `dotnet-coverage collect "dotnet test <target> --nologo" -f cobertura` with a settings file that
   excludes the assemblies of the test projects (a `.csproj` that references `Microsoft.NET.Test.Sdk`
   or sets `IsTestProject` to `true`; the assembly name is its `AssemblyName`, else the file name).
5. Makes the check red when the build or a test fails, with `::error::` naming the target; it prints the
   line coverage (`lines-covered` of `lines-valid`, and the percentage rounded as `tools/badges.py`
   rounds it) and has no minimum.
6. Writes `coverage.xml` (the Cobertura report with its `timestamp` set to `0` and its packages in order of name, since
   the test projects run in parallel and the tool lists them in the order they finish), `coverage.md` (the
   total and one row per assembly, with no date and no commit) and `coverage.svg` (the badge of
   [ADR-0010], label `coverage`, its colours and limits), so the same coverage gives the same bytes.
7. On a push to `main` only, keeps the three files as the run artifact `csharp-coverage`
   (`actions/upload-artifact@v7.0.2`; see the amendment of 2026-12-09 below).

**The job `csharp-coverage`** (`name: csharp-coverage`) needs `csharp-tests`, runs only on a push to
`main` when `csharp-tests` succeeded, with `contents: write`. It runs none of the repository's code:
it downloads the artifact (`actions/download-artifact@v8.0.2`) and runs `csharp_tests_job.py publish`,
which commits the three files to the root of the branch `coverage` as `csharp-coverage
<csharp-coverage@invalid>` with the token of the run:

- it creates the branch as an orphan when it does not exist;
- it is red, and writes nothing, when the branch holds a file other than the three;
- it commits nothing when the files are unchanged;
- after a rejected push it fetches the branch again and tries once more.

**Statuses.** `CI / csharp-tests` and `CI / csharp-coverage`, each with the event in brackets. In a
repository that is not C#, or with `.csharp-tests-off`, both are `skipped`; on a pull request
`csharp-coverage` is `skipped`. `CD` does not wait for them; `wait-for-ci` keeps reading the four jobs
of [ADR-0019].

**Amendment of 2026-12-09 ([MIL-036]): the versions of the actions.** The text above said that
`upload-artifact@v3.2.1` was the version this instance supports, and the workflows pinned
`checkout@v4.2.2`, `upload-artifact@v3.2.1` and `download-artifact@v3.1.0`. S01 asked on 2026-12-09
whether every action should move to the newest version. Three options were weighed: keep the old
pins (they work, but they are two major versions behind, and the comment in `ci.yml` that version 4
of the artifact actions is not supported was never tested again); move to the last release of the
next generation (`upload-artifact@v4.6.2`, which `guides/code-metrics.md` already shows), which
only postpones the question; or move to the current releases. The trial on the scratch repository
`ci-readback-scratch` (Gitea 28.3.0, runner 6.2.0) decided it for the current releases: run 12853
with `checkout@v7.0.1`, `upload-artifact@v7.0.2` and `download-artifact@v8.0.2` passed 10 of 12 jobs
(the two failures were timeouts of the PC runner's connection, not of the versions), and 96 of 96
jobs of the hand-over of `csharp-tests` and `csharp-coverage` (the files of a folder uploaded in one
job and downloaded in the next, a nested file, and an upload of a missing file ignored as in
[ADR-0023]) passed on `rootless-runner`, `tirsystem-runner-light`, `tirsystem-runner-heavy` and
`tirsystem-runner-pc-heavy`. So the pins are `actions/checkout@v7.0.1`,
`actions/upload-artifact@v7.0.2` and `actions/download-artifact@v8.0.2`, each an exact release tag
(QC-WF-001 criterion 8); the upload and the download of one hand-over use the pair of this
amendment, because the formats of the old and the new generation do not meet. The comment on the
upload steps is removed. The PC light runner reuses a downloaded action, so each new version is
downloaded from GitHub once on every runner; the trial puts the three versions in those caches
before the release. [ADR-0023] keeps the version of `csharp-tests` for its upload of the SBOM, so it
moves with this amendment.

**Amendment of 2026-12-10 ([MIL-039]): the default SDK follows the security releases.** The default
was 10.0.401, which carries runtime 10.0.12 of 2026-09-08. Microsoft's release metadata of .NET 10
(read on 2026-12-10) lists four security releases since then: runtimes 10.0.13, 10.0.14, 10.0.15 and
10.0.16. They fix 44, 4, 16 and 23 CVEs; the SDKs of band 4xx are 10.0.402 to 10.0.405. A repository
without its own SDK was tested on a runtime with published vulnerabilities, and the format and
supply-chain checks ran that SDK's tools on the code of every pull request. S01 asked on 2026-12-10
for the update.

Three options were weighed:

- **Keep an exact pin and move it by hand when a security release comes out.**
- **Take a channel (`10.0`) or the latest patch at run time**, which [ADR-0008] refuses: a run could
  change result with no change of either repository, and the log would not say which SDK the default
  means.
- **Leave the default and ask each repository to pin its own SDK in `global.json`**, which leaves every
  repository without a pin exposed until it acts.

The first is chosen:

1. The default SDK of the C# jobs and of `quality-checks-csharp.yml` is the latest SDK of its feature
   band that Microsoft has released as a security release, as an exact version: 10.0.405 on
   2026-12-10. Channels and ranges are still refused ([ADR-0008]).
2. A move to a newer patch of the same band is a Fixed entry, released as a patch or as part of the next
   release, when the milestone's trial finds no C# repository of the organisation that the move turns
   red. A new band, a new major version, or a repository the trial turns red makes it Breaking
   (`guides/release-process.md`).
3. A repository with an exact `sdk.version` in `global.json` keeps its own SDK, as step 2 above says;
   the default does not override it.

The trial of [MIL-039] task 1 (2026-12-10) gives the evidence for decision 2:

- **Repositories scanned:** every repository of the six organisations the token sees, 138 active ones.
- **Five are C#; four pin their own SDK:** `sports-club-management` 10.0.401, `repo-foundry` 11.0.100,
  `chimney-wise` 10.0.405 and `website-shop-tirsystem-com` 10.0.404.
- **One uses the default:** `vl-staal/chimney-wise-excel`, with seven projects that target `net8.0`.
- **The results on it are the same with both SDKs.** On a read-only copy of its `main`, with
  `sdk:10.0.405` and `sdk:10.0.401` and runtime 8.0.34:
  - the restore and `dotnet format --verify-no-changes` pass on all seven projects;
  - the tests pass (83, 184 and 45);
  - the vulnerable-package scan reports the same two advisories in its three test projects.
- **Its jobs are already red, for another reason:** it has no solution and no `.csharp-tests-project`,
  so the target choice of step 1 stops before the SDK is installed.
- **No repository calls `quality-checks-csharp.yml`.**

So the move to 10.0.405 is a Fixed entry. It is released with the next release.

**Release.** The script is released first (a minor version), because the jobs fetch it at `v4`; the
jobs follow in the next minor version.

## Consequences

**Positive:**

- Every C# repository is built and tested on each pull request, with no workflow of its own and no
  package to add; a red build or test blocks the merge through the existing pattern.
- A pull request's code never runs with a token that can write; the job that writes runs no code of
  the repository.
- A repository that is not C# runs nothing more: both jobs are `skipped`.
- The coverage of `main` is a stable file set on its own branch, with a badge a README can show.
- A repository without its own SDK is built, tested and checked on the latest security release of
  the band, and the log still names one exact SDK (amendment of 2026-12-10).

**Negative:**

- A C# repository's run takes about 1 min 30 s longer, mostly the SDK install, on every pull request.
- The SDK and the coverage tool are downloaded from Microsoft on every run; an outage there makes the
  check red. The SDK default and the tool version are pinned and must be moved by hand.
- A repository whose SDK is of a newer major version than its target frameworks also downloads their
  .NET and ASP.NET Core runtimes on every run; the runtime is the latest patch of its channel, not
  pinned.
- A project that targets only Windows is not tested; a repository that mixes Windows-only and portable
  projects needs `.csharp-tests-project` or `.csharp-tests-off`.
- The default SDK goes out of date with every security release of .NET until it is moved; a repository
  that pins its SDK in `global.json` must move its own pin (amendment of 2026-12-10).
- `secret-scan` gets a second purpose, a detection step; its scan and its status are unchanged.
- The actions stay at the pinned versions until the next amendment; a new version is downloaded from GitHub once on every runner, and the PC runners reuse a downloaded action, so a download that fails on the first job with a new version turns that job red (amendment of 2026-12-09).

**Security:** the trust boundary is the token of the run. A pull request's code (its build and tests)
runs with `contents: read`; `contents: write` is given only to `csharp-coverage`, on a push to `main`,
which runs no code of the repository and writes only the branch `coverage`. The SDK and the tool come
from Microsoft's download sites at pinned versions. This project has no Security Baseline or Threat
Model yet, so no control or entry is named.

## Affected Artifacts

- [MIL-028] — the milestone this decision belongs to; its tasks 3 to 7 build what is decided here.
- [ADR-0019] — `ci.yml` gets two jobs and a step in `secret-scan`; the four jobs that `CD` waits for are
  unchanged, so it is not amended.
- [ADR-0010] — the badge format and `tools/badges.py` are reused; its branch `badges` is not touched.
- [MIL-036] — the milestone of the amendment of 2026-12-09, which moves the pins of the actions.
- [ADR-0023] — its upload of the SBOM uses the version of `csharp-tests`, so it follows the amendment.
- [MIL-039] — the milestone of the amendment of 2026-12-10, which moves the default SDK.
- [ADR-0008] — the contract of `quality-checks-csharp.yml` keeps the exact version and refuses a
  channel; its default moves with this amendment, so it is not amended.
- [BC-001] — objectives O4 and O5.

---

[MIL-028]: ../milestones/mil-028-csharp-tests-in-ci.md
[ADR-0019]: ./adr-0019-ci-and-cd-scoped-workflows.md
[ADR-0010]: ./adr-0010-code-metrics-badges-contract.md
[BC-001]: ../business-case.md
[MIL-036]: ../milestones/mil-036-action-versions.md
[ADR-0023]: ./adr-0023-csharp-supply-chain-in-ci.md
[MIL-039]: ../milestones/mil-039-dotnet-sdk-security-patch.md
[ADR-0008]: ./adr-0008-cpp-csharp-quality-check-contract.md
[8b4f6e1]: https://git.tirsystem.com/TirSystem/git-workflows/commit/8b4f6e16fc01acc50801236f12ea6500574a55b5
[6beb45d]: https://git.tirsystem.com/TirSystem/git-workflows/commit/6beb45deac70626455e7dc7fb3e359ebf5c4e003

# ADR-0023: C# supply-chain checks as a job of the scoped CI

## Metadata
| Key | Value |
| --- | --- |
| ID | ADR-0023 |
| CrossReference | [MIL-033], [MIL-038], [MIL-042], [MIL-046], [ADR-0021], [ADR-0020], [ADR-0019], [BC-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-14 | Deprecated | Jens Tirsvad Nielsen | AI as stand-in for S01 | Amendment: `csharp-tests` waits for this job as well as for `csharp-format`, and runs also when it is red (MIL-042 task 1); S01 accepted the plan in chat on 2026-12-14; Go in RC-188 | [2e20d1e] |
| 2027-01-01 | Accepted | Jens Tirsvad Nielsen | S01 | Amendment: the SBOM is written from a solution with only the shipped projects (MIL-046 task 2, the trial of task 1 as evidence); accepted by S01 in chat on 2027-01-01; Go in RC-201 | [21d2587] |

Allowed Status values: `Proposed`, `Accepted`, `Rejected`, `Deprecated`, `Superseded by ADR-NNNN`.

---

## Context

[MIL-033] asks for the supply-chain checks of a C# repository in the scoped `CI` ([ADR-0019]): S01
decided on 2026-12-05 that a workflow other repositories could use lives in git-workflows, not in a
project's repository. The jobs `csharp-tests` ([ADR-0020]) and `csharp-format` ([ADR-0021]) build,
test and check the formatting of a C# repository. Three checks have no shared home: a restore that
fails when the NuGet lock files no longer match the projects, a scan for packages with a known
vulnerability, and a CycloneDX software bill of materials (SBOM). The shop runs them in a workflow of
its own. A job of `ci.yml` runs in every repository and its check is required everywhere through the
pattern `TirSystem/git-workflows: *`. Objective O4 of [BC-001] traces to it.

S01 decided four questions with the milestone on 2026-12-06, as the author recommended:

1. A job of its own, `csharp-supply-chain`, next to `csharp-tests` and `csharp-format`.
2. The restore in locked mode where a `packages.lock.json` is tracked, the vulnerable-package scan
   (red on any finding) and the CycloneDX SBOM at a version pinned in git-workflows, kept as the run
   artifact `sbom` on every run.
3. `.csharp-tests-off` turns this job off too; `.csharp-supply-chain-off` turns off only this job.
4. A minor release, if task 1 finds no repository, or few enough to fix first, that the job would turn
   red; a major release otherwise.

What task 1 of [MIL-033] found on 2026-12-06 (its Evidence of task 1): the active repositories that
track a `.sln`, `.slnx` or `.csproj` outside `framework/` are still `repo-foundry`,
`sports-club-management` and `website-shop-tirsystem-com`. Two track lock files. On the `main` of each,
the restore, the scan and CycloneDX 6.3.2 pass, and the scan finds nothing. Three more facts shape the
design:

- `dotnet list package --vulnerable` exits 0 when it finds a vulnerable package; only its report says
  so. With `--format json --output-version 1` the report names the project, the framework, the
  package, its resolved version, the severity and the advisory URL.
- A restore already runs NuGet's own audit: a vulnerable package gives the warning NU1903, which fails
  the restore of a repository that treats warnings as errors. A repository that does not, or that has
  turned the audit off, passes a restore with a vulnerable package.
- An out-of-date lock file fails `dotnet restore --locked-mode` with NU1004.

The forces:

- **A clear reason on a red pull request.** A vulnerable package is different work from a failing
  test or a format error.
- **Independent of the repository's settings.** The scan must be red on a known vulnerability even
  where the repository does not treat NU1903 as an error.
- **Nothing in other repositories,** and a `skipped` check where the job does not apply.
- **One script, offline tests** (`QC-WF-001` criterion 20), reusing `csharp_tests_job.py`.
- **Least privilege.** The checks read the code; the artifact is the run's own storage.

Options considered:

| Option | Why not chosen |
| --- | --- |
| Steps of `csharp-tests` | One check for three causes; a red test hides the scan, and the SBOM depends on the tests passing |
| A reusable workflow each repository calls | Every repository needs a caller file, which is what S01 decided against |
| Rely on NuGet's audit in the restore | It is red only where the repository treats warnings as errors and keeps the audit on |
| Read the text report of `dotnet list` | Its wording is for people and may change; the JSON report is versioned |
| The SBOM only on a push to `main` | A reviewer cannot read the SBOM of a pull request |
| CycloneDX from each repository's own tool manifest | Every repository has to add and update a manifest, and versions drift apart |
| A severity threshold | Out of scope of [MIL-033]; any known vulnerability is red, as in the shop today |
| A major release | Task 1 found no repository the job turns red |

## Decision

The scoped `CI` checks the supply chain of every C# repository in a read-only job,
`csharp-supply-chain`, next to `csharp-tests` and `csharp-format`; in any other repository, or with an
opt-out file, the job is skipped.

**Detection.** The job `secret-scan` gets one more step, after `detect-format`:
`python3 shared-scripts/tools/csharp_tests_job.py detect-supply-chain`. It writes the job output
`csharp_supply_chain`: `true` when the detection of `detect` finds a C# project and the root has no
`.csharp-supply-chain-off`; `false` otherwise. When `.csharp-supply-chain-off` is found it prints a
notice with the file's first line as the reason; it prints no other message and never fails the scan.

**The job `csharp-supply-chain`** (no space, `QC-WF-001` criterion 5) needs `secret-scan`, runs when
`needs.secret-scan.outputs.csharp_supply_chain == 'true'`, on a pull request and on a push to `main`,
with `contents: read` and a timeout of 20 minutes. It runs `csharp_tests_job.py supply-chain`, which:

1. Chooses the target and installs the exact .NET SDK as `run` does.
2. Restores the target: with `--locked-mode` when the repository tracks a `packages.lock.json`, else
   plainly, with a notice that no lock file is used. A failed restore is red; with lock files the
   error tells the author to restore with `--force-evaluate` and commit the lock files.
3. Installs CycloneDX at the version pinned in the script (`6.3.2`) into the run's temporary folder,
   and writes the SBOM of the target without its test projects to
   `RUNNER_TEMP/csharp-supply-chain/bom.json`. An empty or missing file is red.
4. Runs `dotnet list <target> package --vulnerable --include-transitive --format json
   --output-version 1` and reads the report: each vulnerable package is an `::error::` line with the
   project, the framework, the package, its resolved version, the severity and the advisory URL, and
   the job is red when there is one. A report that cannot be read is red too.

The SBOM is written before the scan, so a run that is red for a vulnerability still keeps the SBOM. A
second step of the job, `if: always()`, keeps `bom.json` as the run artifact `sbom` with
`actions/upload-artifact@v7.0.2`, the version `csharp-tests` uses, and ignores a missing file.

**Statuses.** `CI / csharp-supply-chain`, with the event in brackets; `skipped` in a repository that is
not C#, or with either opt-out file. `CD` does not wait for it.

**Amendment of 2026-12-09 ([MIL-038]): the target of a repository with a Windows-only project.**
The text above checks the target of `csharp-tests`. A repository whose program targets only Windows
(a WinUI 3 program, `net10.0-windows10.0.19041.0`) cannot build that project on the Linux runner, so it
keeps the project out of its test target, and this job then never restores it: the SBOM has none of
its packages and the scan never reads them. The first such repository, `chimney-wise`, needs both for
control B05 of its security baseline. Task 1 of [MIL-038] tried the three checks on Linux on
2026-12-09 (SDK 10.0.405, CycloneDX 6.3.2, a copy of `chimney-wise` with its lock files): without
Windows targeting the restore stops with NETSDK1100, CycloneDX, which restores each project itself,
exits 5, and the scan reports "Restore failed"; with `EnableWindowsTargeting=true` in the environment
of the three commands the SBOM lists 44 packages, the Windows App SDK among them, and the scan reads
every project. MSBuild reads an environment variable as a property, so one setting reaches the
restore, CycloneDX's own restore and the scan; `-p:EnableWindowsTargeting=true` on the restore alone
leaves the other two red. Three options were weighed: name the target in `.csharp-tests-project` for
every C# job (then `csharp-tests` and `csharp-format` try to build the Windows project and turn red);
scan every tracked project, not one target (CycloneDX and the scan take one solution or project, and a
repository may keep samples or tools out of its solution on purpose); or a file of this job's own. S01
accepted the last with the plan of [MIL-038]:

1. An optional root file `.csharp-supply-chain-project` names the target of this job alone. It is read
   as `.csharp-tests-project` is: its first non-empty line, a relative path inside the repository that
   exists; any other line is red and names the file. Without it the job takes the target of
   `csharp-tests`, as before. `csharp-tests` and `csharp-format` never read it.
2. When a project of the target has a Windows target framework (`-windows`, set in its own file or in a
   `Directory.Build.props` or `Directory.Build.targets` in its folder or above it), the restore,
   CycloneDX and the scan run with `EnableWindowsTargeting=true` in their environment, and a notice
   names those projects. The projects of a target are those a `.slnx` or `.sln` lists, the `.csproj`
   itself, or the tracked projects below a folder. A target with no such project runs with the same
   command lines and environment as before.
3. A Windows-only project that publishes as Native AOT and keeps a lock file names `linux-x64` in its
   `RuntimeIdentifiers`. `PublishAot` adds the runtime identifier of the machine that restores to the
   project's list, so the runner restores with `linux-x64` where a developer's PC restored with
   `win-x64`, and the locked restore fails with NU1004; with `linux-x64` in the project's own list, a
   lock file written on Windows passed the locked restore on Linux in the trial. The job does not
   change the repository's runtime identifiers: the README and the adoption rule say what to add.
4. A minor release, under Added: no repository changes behaviour until it adds the file.

**Release.** The commands are released first, as a minor version, because the job fetches the script
at `v4`; the job follows in the next minor version.

## Amendment of 2026-12-14: the tests wait for this job

S01 asked on 2026-12-14 for the C# jobs to run as one pipeline after `secret-scan`: `csharp-format` and
`csharp-supply-chain` side by side, then `csharp-tests`, then `csharp-coverage` ([MIL-042]).

- `csharp-tests` needs `secret-scan`, `csharp-format` and `csharp-supply-chain`. The two checks do not
  wait for each other.
- A red `csharp-supply-chain` does not stop the tests: a newly published advisory must not take the test
  result away, which was the reason for a job of its own (decision 1). The run stays red.
- A cancelled `csharp-supply-chain` stops the tests, as a cancelled `csharp-format` does. A red
  `csharp-format` still stops them ([ADR-0021]).
- Not chosen: the tests are skipped when the job is red.
- The price is time: with two heavy runners, one job each, the tests start when both checks have ended.

## Amendment of 2027-01-01: the SBOM holds only the shipped projects

The read-back of [MIL-038] on 2026-12-20 found that the SBOM of `chimney-wise` (run 13405) lists `xunit.v3`
and `BenchmarkDotNet`, although step 3 above says the SBOM is of the target without its test projects.
S01 asked for a fix and accepted the plan of [MIL-046] on 2026-12-21. Task 1 tried four ways on
2026-12-22 on the branch `probe-sbom-shipped-only` of `ci-readback-scratch` (commit `deec1a1`, run 13445,
SDK 10.0.405, CycloneDX 6.3.2, `EnableWindowsTargeting=true`), on a solution with a shipped library, a
shipped Windows-only project, a classic test project, a test project with `xunit.v3` and no test SDK, and a
benchmark project:

| Way | Shipped packages | Classic `xunit` | `xunit.v3` | `BenchmarkDotNet` |
| --- | --- | --- | --- | --- |
| 1. The command as it is, `--exclude-test-projects` | Both kept | Left out | Listed | Listed |
| 2. The same command on a solution with only the shipped projects | Both kept | Left out | Left out | Left out |
| 3. One run per shipped project, the lists merged by the job | Both kept | Left out | Left out | Left out |
| 4. `--exclude-dev` | Both kept | Left out | Listed | Listed |

The tool leaves out a project only when it references `Microsoft.NET.Test.Sdk` or sets `IsTestProject`;
a test project without the test SDK and a benchmark project stay in. Its package filter
(`--exclude-filter`) names packages, so it would need a list for every repository.

Decision, as the author recommended and S01 accepted:

1. The job writes the SBOM from a solution that holds the projects of the target that are not test
   projects (a reference to `Microsoft.NET.Test.Sdk`, or `IsTestProject` set to `true`) and are not under
   `tests/`. The solution is written next to the target so that its relative paths still resolve, and is
   not committed. The command is the one of step 3, with that solution as the target.
2. The scan and the restore keep the whole target: a vulnerable test or build package runs on the runner
   and on a developer's PC, so the scan must still read it.
3. The log names every project left out. A target that cannot be filtered (a single project, or a form
   the script does not read) keeps today's command and prints a warning that names the reason; the job is
   never red for this.
4. A patch release, under Fixed.

Not chosen: one run per shipped project with a merge (more commands and a merge step, and the result has
no solution-level metadata); `--exclude-dev` (no effect in the trial); `--exclude-filter` (a list per
repository); asking every repository to mark its tests and benchmarks with `IsTestProject` (a change in
each repository, and the mark would change what `dotnet test` runs).

Not tried: a solution with folders, and the old `.sln` format; the offline tests of [MIL-046] task 3
cover both. A repository that keeps shipped code under `tests/` is not supported; the log names it.

## Consequences

**Positive:**

- Every C# repository has its lock files, its vulnerable packages and its SBOM checked on each pull
  request, with no workflow of its own; a red check blocks the merge through the existing pattern.
- The scan does not depend on the repository's warning settings.
- A reviewer can download the SBOM of any run.
- The SBOM lists what a repository ships, with no test or benchmark package, and no repository has to
  mark its projects.
- A repository can delete its own supply-chain workflow, as the shop will (its MIL-001 task 12).

**Negative:**

- A C# repository's run installs the SDK once more, about 30 s, and CycloneDX, beside
  `csharp-format`; since the amendment of 2026-12-14 the tests wait for it.
- A new advisory can turn a repository red with no change of its own; the log names the package and
  the advisory, and `.csharp-supply-chain-off` is the way out while it is fixed.
- The scan needs NuGet's vulnerability data, and the SDK and the tool come from Microsoft and nuget.org
  on every run; an outage there makes the check red.
- CycloneDX is one version for every repository; moving it is a release of git-workflows.
- Since the amendment of 2027-01-01 the job writes a solution file next to the target and reads the
  project files to choose the projects; a shipped project kept under `tests/` is left out of the SBOM,
  and the log says so.
- With Windows targeting the runner downloads the packages that only Windows uses (the Windows App
  SDK, the Native AOT runtime packs of every runtime identifier): the restore of `chimney-wise` took
  about 1.5 minutes in the trial, inside the 20 minutes of the job. A Native AOT project's lock file
  needs `linux-x64` (decision 3).

**Security:** the job runs the repository's restore (its NuGet sources and MSBuild files) with
`contents: read` only and writes only the run's artifact. The SDK and CycloneDX come at pinned
versions. This project has no Security Baseline or Threat Model yet, so no control or entry is named;
in the shop the job meets its control B05.

## Affected Artifacts

- [MIL-033] — the milestone this decision belongs to; its tasks 3 to 7 build what is decided here.
- [MIL-038] — the amendment of 2026-12-09; its tasks 3 to 5 build it.
- [ADR-0021] — the pattern of a second detection step and opt-out file; unchanged.
- [MIL-042] — the amendment of 2026-12-14; its task 2 builds it.
- [MIL-046] — the amendment of 2027-01-01; its task 3 builds it.
- [ADR-0020] — the script gets two commands, `detect-supply-chain` and `supply-chain`; its commands and
  jobs are unchanged, so it is not amended.
- [ADR-0019] — `ci.yml` gets one job; the jobs that `CD` waits for are unchanged.
- [BC-001] — objective O4.

---

[MIL-033]: ../milestones/mil-033-csharp-supply-chain-in-ci.md
[MIL-038]: ../milestones/mil-038-supply-chain-target.md
[MIL-042]: ../milestones/mil-042-csharp-tests-wait-for-both-checks.md
[MIL-046]: ../milestones/mil-046-sbom-shipped-projects.md
[ADR-0021]: ./adr-0021-csharp-format-in-ci.md
[ADR-0020]: ./adr-0020-csharp-tests-in-ci.md
[ADR-0019]: ./adr-0019-ci-and-cd-scoped-workflows.md
[BC-001]: ../business-case.md
[2e20d1e]: https://git.tirsystem.com/TirSystem/git-workflows/commit/2e20d1e6d6631d5f90653270e254c7e3bef1a8b3
[21d2587]: https://git.tirsystem.com/TirSystem/git-workflows/commit/21d2587b010b9544bf13a954f884c72bd053f7f2

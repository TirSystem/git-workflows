# ADR-0023: C# supply-chain checks as a job of the scoped CI

## Metadata
| Key | Value |
| --- | --- |
| ID | ADR-0023 |
| CrossReference | [MIL-033], [ADR-0021], [ADR-0020], [ADR-0019], [BC-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-06 | Deprecated | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version: the job `csharp-supply-chain`, its three checks and their target, the pinned CycloneDX version, the opt-out files and a minor release, after task 1 of MIL-033 found no C# repository it would turn red; Go in RC-150 | [17c83d5] |
| 2026-12-09 | Accepted | Jens Tirsvad Nielsen | S01 | The upload of the SBOM uses `actions/upload-artifact@v7.0.2`, the version of `csharp-tests` after the amendment of ADR-0020 (MIL-036 task 1); accepted by S01 in chat on 2026-12-09 with the plan; Go in RC-176 | [8b4f6e1] |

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

**Release.** The commands are released first, as a minor version, because the job fetches the script
at `v4`; the job follows in the next minor version.

## Consequences

**Positive:**

- Every C# repository has its lock files, its vulnerable packages and its SBOM checked on each pull
  request, with no workflow of its own; a red check blocks the merge through the existing pattern.
- The scan does not depend on the repository's warning settings.
- A reviewer can download the SBOM of any run.
- A repository can delete its own supply-chain workflow, as the shop will (its MIL-001 task 12).

**Negative:**

- A C# repository's run installs the SDK once more, about 30 s, and CycloneDX, in parallel with the
  other C# jobs.
- A new advisory can turn a repository red with no change of its own; the log names the package and
  the advisory, and `.csharp-supply-chain-off` is the way out while it is fixed.
- The scan needs NuGet's vulnerability data, and the SDK and the tool come from Microsoft and nuget.org
  on every run; an outage there makes the check red.
- CycloneDX is one version for every repository; moving it is a release of git-workflows.

**Security:** the job runs the repository's restore (its NuGet sources and MSBuild files) with
`contents: read` only and writes only the run's artifact. The SDK and CycloneDX come at pinned
versions. This project has no Security Baseline or Threat Model yet, so no control or entry is named;
in the shop the job meets its control B05.

## Affected Artifacts

- [MIL-033] — the milestone this decision belongs to; its tasks 3 to 7 build what is decided here.
- [ADR-0021] — the pattern of a second detection step and opt-out file; unchanged.
- [ADR-0020] — the script gets two commands, `detect-supply-chain` and `supply-chain`; its commands and
  jobs are unchanged, so it is not amended.
- [ADR-0019] — `ci.yml` gets one job; the jobs that `CD` waits for are unchanged.
- [BC-001] — objective O4.

---

[MIL-033]: ../milestones/mil-033-csharp-supply-chain-in-ci.md
[ADR-0021]: ./adr-0021-csharp-format-in-ci.md
[ADR-0020]: ./adr-0020-csharp-tests-in-ci.md
[ADR-0019]: ./adr-0019-ci-and-cd-scoped-workflows.md
[BC-001]: ../business-case.md
[17c83d5]: https://git.tirsystem.com/TirSystem/git-workflows/commit/17c83d5e2c545984928b48adec03bcb394bcbdb3
[8b4f6e1]: https://git.tirsystem.com/TirSystem/git-workflows/commit/8b4f6e16fc01acc50801236f12ea6500574a55b5

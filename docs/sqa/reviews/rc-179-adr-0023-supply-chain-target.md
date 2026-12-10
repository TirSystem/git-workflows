# Review of the amendment of ADR-0023: the target of a repository with a Windows-only project

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-179 |
| CrossReference | [ADR-0023], [MIL-038] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-09 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version | [16f40de] |

---

## Artifact Under Review

- Instance reviewed: the amendment of 2026-12-09 of [ADR-0023] (`.csharp-supply-chain-project`, Windows targeting for a target with a Windows project, the runtime identifier of a Native AOT project, the release; one Negative consequence added)
- Checklist used: [QC-ADR-001]
- Scope: delta review of the changed passages, reason: task 2 of [MIL-038]; the decision must be reviewed before the script changes
- Language and domain: n/a (technical type)
- Language reviewer: none
- Mode: supervised, not independent (the AI wrote the amendment and this review); S01 accepted the plan, and with it decisions 1 to 4 of its Deliverable, in chat on 2026-12-09
- Review date: 2026-12-09

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | The ID matches the filename number and is unique and sequential | Pass | Unchanged: ADR-0023. |
| 2 | Context states the problem, the forces and the options evaluated | Pass | The amendment names the gap (a Windows-only project kept out of the test target is never restored, written to the SBOM or scanned), the repository that needs it and its control B05, and the trial of task 1. |
| 3 | At least two options were considered | Pass | Three: the same target for every C# job, every tracked project, a file of this job's own. |
| 4 | Decision is stated unhedged and matches an evaluated option | Pass | Decisions 1 to 4; the third option. |
| 5 | Consequences list both Positive and Negative outcomes | Pass | A Negative consequence was added: the restore of the Windows packages takes longer, and a Native AOT lock file needs `linux-x64`. The Positive ones already cover the SBOM and the scan of every target. |
| 6 | Quality-attribute impacts are named where the decision affects them | Pass | Performance (about 1.5 minutes of restore in the trial, inside the job's timeout) and compatibility (the runtime identifiers of a Native AOT project) are named. |
| 7 | Affected Artifacts are listed as links, and each is also in CrossReference | Pass | [MIL-038] was added to both. |
| 8 | Status changes are new Version History rows with a Change summary and Commit link; retained rows are never rewritten | Pass | One new `Accepted` row, the row of MIL-036 `Deprecated`, the initial row of MIL-033 dropped with its link; the commit is resolved after the commit. |
| 11 | Status is one of the allowed values in every row | Pass | `Accepted` and `Deprecated` only. |
| 12 | A decision that affects security or a trust boundary names its consequences | Pass | The trust boundary is unchanged: the job still runs the repository's restore with `contents: read`. `EnableWindowsTargeting` only lets the SDK restore the Windows targeting packs from the sources the repository already uses; no token or permission is added. The new file is checked to name a path inside the repository. |

## Evidence Checked

Read on 2026-12-09, in `mcr.microsoft.com/dotnet/sdk:10.0` (SDK 10.0.405, Linux x64) on a read-only copy of `chimney-wise` with its lock files:

- `dotnet restore ChimneyWise.slnx --locked-mode`: NETSDK1100 for `ChimneyWise.Presentation` without the setting.
- CycloneDX 6.3.2 on `ChimneyWise.slnx`: exit 5 (NETSDK1100 in its own restore) without the setting; with `EnableWindowsTargeting=true` in the environment, `bom.json` of 54 KB with 44 packages, `Microsoft.WindowsAppSDK` and nine of its parts among them.
- `dotnet list ChimneyWise.slnx package --vulnerable --include-transitive --format json --output-version 1`: the problem "Restore failed" and exit 1 without the setting; six projects and no finding with it.
- `dotnet msbuild ... -getProperty:RuntimeIdentifiers` on the Windows project: `win-x86;win-x64;win-arm64;linux-x64` on Linux, with `PublishAot` `true`; the locked restore fails with NU1004. A copy whose project names `linux-x64` too, with its lock file written on Windows (`--force-evaluate`, SDK 10.0.405), passed the locked restore on Linux.
- `ChimneyWise.Portable.slnx` passed the locked restore on Linux with no setting.

## Findings

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| F1 | Whether an extra runtime identifier `linux-x64` disturbs the MSIX packaging or the Windows build of a WinUI project was not tried. | Info | For the repository that adds it (`chimney-wise`); the job does not depend on it |

## Overall Verdict

Go. All criteria of the delta pass and no finding blocks the amendment. The review is not independent.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Build and package the WinUI project with `linux-x64` added before its lock file is committed (F1) | S01 | 2026-12-16 |

---

[ADR-0023]: ../../adr/adr-0023-csharp-supply-chain-in-ci.md
[MIL-038]: ../../milestones/mil-038-supply-chain-target.md
[QC-ADR-001]: ../../../framework/qc/artifacts/qc-adr.md
[16f40de]: https://git.tirsystem.com/TirSystem/git-workflows/commit/16f40de60348574a35318e6bf348d8afd226b8ab

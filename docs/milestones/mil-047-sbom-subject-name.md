# The SBOM of a C# repository names the product

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-047 |
| CrossReference | [BC-001], [US-001], [PP-001], [MIL-046], [ADR-0023] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2027-01-01 | Deprecated | Jens Tirsvad Nielsen | S01 | Initial version: the SBOM of `csharp-supply-chain` names the product, not the generated solution; accepted by S01 in chat, Go in RC-204 | [ce69ebb] |
| 2027-01-01 | Accepted | Jens Tirsvad Nielsen | S01 | Evidence of tasks 1 and 2: release 4.23.2 read back and the SBOM of `chimney-wise` (run 102) | [392d740] |

---

## Purpose

Make the SBOM of the job `csharp-supply-chain` ([ADR-0023]) name the product it describes.

Since [MIL-046] the job gives CycloneDX 6.3.2 a generated `ShippedOnly.slnx`. The tool names the subject of
the SBOM (`metadata.component`) after the solution file it reads, so the SBOM of `chimney-wise` (run 101)
describes `ShippedOnly`, version `0.0.0`, where it described `ChimneyWise` before. A reader, or a tool that
files SBOMs by subject, cannot tell which product it belongs to.

## Deliverable

- `tools/csharp_tests_job.py`: when CycloneDX reads the generated solution, it is also given
  `--set-name` with the file name of the target without its extension, which is the tool's own default; a
  folder target gives the folder's name.
- Offline tests in `tests/test_csharp_tests_job.py`.
- The changelog entry under Fixed, and a patch release, read back.

Not in this milestone: the version of the subject (`0.0.0` for a solution, as before), the licences that
components lack, the `excluded` scope of the compiler and trimmer packages, and a change in another
repository. [ADR-0023] stands: what is left out and how does not change. The README, the adoption rule and
the wiki do not mention the subject's name.

## Evidence of tasks 1 and 2

The change was merged on 2027-01-01 (pull request 676, code review RC-205, `CI` green), which meets
criteria 1 to 3. The release `v4.23.2`, its release page and `v4` were read back the same day: all point at
commit `06453f6`.

Run 102 of `chimney-wise` (id 13625, started by hand on `main` at `e097e3d`, the commit of run 101) used
`06453f6` and is green. The subject of its SBOM (artifact `sbom`, CycloneDX 1.7) is `ChimneyWise`, version
`0.0.0`, and it holds the same 23 components as run 101, with the same versions and scopes. This meets
criterion 4.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | A filtered target keeps its name | Offline test: the CycloneDX command for a generated solution has `--set-name` with the target's name without extension | The subject is `ShippedOnly` |
| 2 | A target that is not filtered is untouched | Offline test: its CycloneDX command is as before; the existing tests of that command pass unchanged | The command differs |
| 3 | Documented | The changelog entry is under Fixed and `CI` is green | No entry, or a red run |
| 4 | Released and seen working | The patch release, its page and `v4` read back; the `sbom` artifact of a later run of `chimney-wise` has the subject `ChimneyWise` and the same components as its run 101, or the difference follows from a lock file | A release or a run is missing, or the subject is another name |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-046] (released in `v4.23.1`) | The generated solution whose name the SBOM took over |
| S01 | Accepts this plan, merges the changelog entry |

## Traceability

| Business Case objective / KPI / user story | Reference |
| --- | --- |
| O4 (shared quality-check workflows) | [BC-001] |
| User stories | [US-001] (no new story: the tasks are technical) |

## Ownership

| Role | Stakeholder ID (SA) |
| --- | --- |
| Owner | S05 |
| Approving reviewer | S01 |

## Target Date

2027-01-08, proposed by the author. It is after the plan window's last decision, 2026-12-26 ([PP-001]), so
S01 accepts the date with this plan.

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Name the subject | In `tools/csharp_tests_job.py`, give CycloneDX `--set-name` with the target's name when it reads the generated solution, with offline tests for criteria 1 and 2. | No | |
| 2 | Release and read it back | Changelog entry under Fixed; merging it releases a patch version; read the tag, the release page and `v4` back, then the SBOM of a later run of `chimney-wise` (criterion 4). | No | |

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-046]: ./mil-046-sbom-shipped-projects.md
[ADR-0023]: ../adr/adr-0023-csharp-supply-chain-in-ci.md
[ce69ebb]: https://git.tirsystem.com/TirSystem/git-workflows/commit/ce69ebb76599994a3c2581e22493210d5e3e066b
[392d740]: https://git.tirsystem.com/TirSystem/git-workflows/commit/392d74024f7ef56611bcf08f902f47026b2c57b1

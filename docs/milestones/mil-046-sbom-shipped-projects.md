# The SBOM of a C# repository holds only what it ships

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-046 |
| CrossReference | [BC-001], [US-001], [PP-001], [MIL-033], [MIL-038], [ADR-0023], [RC-201] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2027-01-01 | Deprecated | Jens Tirsvad Nielsen | S01 | Evidence of tasks 1 and 2: the trial and the amendment of ADR-0023 (RC-201) | [21d2587] |
| 2027-01-01 | Accepted | Jens Tirsvad Nielsen | S01 | Evidence of tasks 3 to 5: release 4.23.1 read back and the SBOM of `chimney-wise` (run 101) | [ce69ebb] |

---

## Purpose

Decide which projects the SBOM of the job `csharp-supply-chain` ([ADR-0023], [MIL-033]) covers, and make
the job keep to it, so that an SBOM lists what a repository ships and no more.

The job writes the SBOM with CycloneDX 6.3.2 and `--exclude-test-projects`, and the README says the SBOM
is of the target without its test projects. The read-back of [MIL-038] on 2026-12-20 found otherwise: the
SBOM of `chimney-wise` (run 13405) lists `xunit.v3` and `BenchmarkDotNet`. `xunit.v3` comes with the
project `tests/unit/ChimneyWise.Architecture.Tests` and `BenchmarkDotNet` with
`tests/benchmarks/ChimneyWise.Calculations.Benchmarks`. The likely reason is that the tool knows a test
project by `Microsoft.NET.Test.Sdk` or `IsTestProject`, which neither was seen to have; a benchmark
project is not a test project at all. This is not tried yet (task 1).

Questions that are S01's to decide. The author's recommendations:

1. **What is left out.** Recommendation: from the SBOM, every test project and every project under
   `tests/`. The folder is the one the framework gives tests and benchmarks, so no repository has to
   mark its projects.
2. **The scan.** Recommendation: unchanged, it still reads every project of the target, because a
   vulnerable test or build package runs on the runner and on a developer's PC.
3. **A repository that keeps shipped code under `tests/`.** Recommendation: not supported; the log names
   every project left out, so it shows.

## Deliverable

- The decision, recorded as an amendment of [ADR-0023], with the trial of task 1 as evidence.
- `tools/csharp_tests_job.py` with the change and offline tests in `tests/test_csharp_tests_job.py`.
- The README, the row C# supply chain of `guides/adoption-rules.md`, the wiki pages in three languages
  and the changelog entry under Fixed.
- A patch release, read back, and the SBOM of `chimney-wise` read again.

Not in this milestone: the vulnerability scan, the choice of target ([MIL-038]), the Python SBOM, and a
change in `chimney-wise` or another repository.

## Evidence of tasks 1 and 2

Task 1 ran on 2026-12-22 on the branch `probe-sbom-shipped-only` of `ci-readback-scratch` (commit
`deec1a1`, run 13445, green): the current command lists `xunit.v3` and `BenchmarkDotNet`; a solution with
only the shipped projects, and one run per shipped project with a merge, leave out both and keep the
shipped packages, the Windows-only project's among them. `--exclude-dev` changes nothing. The cause is that
the tool recognises a test project only by `Microsoft.NET.Test.Sdk` or `IsTestProject`. Task 2: the
decision is the amendment of 2027-01-01 of [ADR-0023], with a `Go` in [RC-201], which meets criterion 1.

## Evidence of tasks 3 to 5

Tasks 3 and 4 were merged on 2027-01-01 (pull requests 671 and 672). The release `v4.23.1`, its release
page and `v4` were read back the same day: all point at commit `171c2fd`.

Run 101 of `chimney-wise` (id 13599, started by hand on `main` at `e097e3d` after the release) used
`171c2fd`. Its job `csharp-supply-chain` is green, without a known vulnerability and without a warning that
the SBOM could not be filtered, and its log names the two projects left out: the benchmark project and the
architecture test project. The artifact `sbom` (CycloneDX 1.7) holds 23 components, the same names and
versions as the lock files of the five projects under `src/`, `Microsoft.WindowsAppSDK` among them. None of
the 40 packages that only the two left-out projects lock is in it, `xunit.v3` and `BenchmarkDotNet` among
them. This meets criterion 6.

Seen in the same file and not covered by this milestone's criteria:

- The subject (`metadata.component`) is `ShippedOnly`, version `0.0.0`, not the product. The name is that of
  the generated solution, so this comes from task 3 and is not fixed.
- 14 of the 23 components have no licence, and one more says `Unknown - See URL`.
- The compiler and trimmer packages are marked `excluded`.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The decision is recorded and reviewed before the script changes | The amendment of [ADR-0023] has a `Go` review (RC) with the trial as evidence | The script changes first |
| 2 | The SBOM leaves out test and benchmark projects | Offline tests: a project under `tests/` without the test SDK and a test project elsewhere are not given to CycloneDX, the other projects of the target are, and the log names what was left out | A package that only such a project declares is in the SBOM, or a shipped project's package is missing |
| 3 | The scan is unchanged | The command and environment of the scan are as before, and its existing tests pass unchanged | The scan reads fewer projects |
| 4 | A repository with nothing to leave out gets the same SBOM | The existing tests pass; a new test shows the same CycloneDX command for such a target | An old test had to change, or the command differs |
| 5 | The documents describe the behaviour | README, adoption rule, wiki pages in three languages and changelog agree; `python tools/build_wiki.py --check` is clean and `CI` is green | A document contradicts the behaviour |
| 6 | Released and seen working | The patch release, its page and `v4` read back; a later run of `chimney-wise` has a green `csharp-supply-chain`, its `sbom` artifact lists `Microsoft.WindowsAppSDK` and neither `xunit.v3` nor `BenchmarkDotNet` | A release or a run is missing, or a repository turns red |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-033] (delivered) | The job `csharp-supply-chain` and its SBOM command |
| [MIL-038] (delivered) | The target of the job, its own file and Windows targeting |
| `TirSystem/ci-readback-scratch` | The trial of task 1 runs in CI, as the author's PC has no .NET SDK and no container runtime on the path |
| S01 | Accepts this plan and the amendment, merges the changelog entry |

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

2026-12-24, proposed by the author: inside the plan window, whose last decision is 2026-12-26
([PP-001]).

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Try ways to leave the projects out | In `ci-readback-scratch`, on a C# solution with a test project without the test SDK and a benchmark project, try the SBOM of the shipped projects only (a filtered solution, or one run per project merged) and record the package lists. | No | |
| 2 | Decide and record | Amend [ADR-0023] with what is left out, how, and the trial as evidence; review it before the script changes (criterion 1). | No | |
| 3 | Write the change | In `tools/csharp_tests_job.py`, give CycloneDX only the shipped projects and name the others in the log, with offline tests for criteria 2 to 4. | No | |
| 4 | Describe it | README, adoption rule, wiki pages in three languages, project plan row and the changelog entry under Fixed (criterion 5). | No | |
| 5 | Release and read it back | Merging the changelog entry releases a patch version; read the tag, the release page and `v4` back, then the SBOM of a later run of `chimney-wise` (criterion 6). | No | |

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-033]: ./mil-033-csharp-supply-chain-in-ci.md
[MIL-038]: ./mil-038-supply-chain-target.md
[ADR-0023]: ../adr/adr-0023-csharp-supply-chain-in-ci.md
[RC-201]: ../sqa/reviews/rc-201-adr-0023-sbom-shipped-projects.md
[21d2587]: https://git.tirsystem.com/TirSystem/git-workflows/commit/21d2587b010b9544bf13a954f884c72bd053f7f2
[ce69ebb]: https://git.tirsystem.com/TirSystem/git-workflows/commit/ce69ebb76599994a3c2581e22493210d5e3e066b

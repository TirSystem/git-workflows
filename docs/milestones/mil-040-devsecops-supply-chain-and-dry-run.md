# A Python repository's dependencies are checked, and a manual CD run changes nothing by default

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-040 |
| CrossReference | [BC-001], [US-001], [PP-001], [MIL-021], [MIL-030], [MIL-033], [ADR-0017], [ADR-0019], [ADR-0027], [RC-196] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-18 | Accepted | Jens Tirsvad Nielsen | S01 | Evidence of task 5; criteria 1, 6 and 7 accepted as deviations; Go in RC-196 | [7e9b2fd] |
| 2026-12-18 | Proposed | Jens Tirsvad Nielsen | S01 | Scan of all 112 Python repositories added to the criterion 7 evidence<br>Replaces the line that named no other Python repository | [c95c2ff] |

---

## Purpose

Decide how the scoped pipeline scans the dependencies of a Python repository and writes its software
bill of materials (SBOM), and how a manual start of `cd.yml` changes nothing unless a person asks it
to. These are tasks 4 and 5 of the milestone MIL-015 (DevSecOps controls) of the repository
`TirSystem/sqa-and-qc`, which S01 asked to have built on 2026-12-12.

One fact orders the work. A file in `.gitea/scoped_workflows/` is read live from `main`, so a merge
changes every repository at once, while its scripts are fetched at the major tag `v4` and change only
at a release ([ADR-0019]). A workflow that calls a command `v4` does not have turns every repository
it runs in red, and a `cd.yml` that sets a dry-run setting `v4` does not read writes for real. So the
scripts are merged and released first, and the workflows merge after the tag holds them.

## Deliverable

- The decisions: [ADR-0027] (the job `python-supply-chain`) and the amendment of [ADR-0017] (the
  manual start of `CD` is a dry run).
- `tools/python_tests_job.py` with the commands `detect-supply-chain` and `supply-chain`, and
  `tools/publish_wiki.py` and `tools/sync_github_metadata.py` with a dry-run setting, with offline
  tests. Unset, the settings keep today's behaviour.
- After a release holds the scripts: the job in `ci.yml`, the dry run in `cd.yml`, their tests, the
  README, the adoption rules, the wiki pages in three languages and the changelog entry.

Not in this milestone: the date of the release, which MIL-015 of `sqa-and-qc` decides; Rust, C and
C++ dependencies; signing or provenance.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The decisions are recorded and reviewed before the scripts change | [ADR-0027] and the amendment of [ADR-0017] have a `Go` review (RC) | A script changes first |
| 2 | A Python repository's dependencies are scanned and its SBOM written | Offline tests show the commands; a recorded run of `pip-audit` at the pinned version rejects a package with a known vulnerability and writes a CycloneDX SBOM | A vulnerable package passes, or no SBOM is written |
| 3 | Another repository is not checked, and an opted-out one says why | Offline tests: no Python project file gives no job; `.python-supply-chain-off` gives a notice with its reason | A repository is checked or skipped silently against these |
| 4 | With the setting on, a script writes nothing and says what it would write | Offline tests of the wiki and metadata scripts: no `POST`, `PATCH`, `PUT` or `DELETE`, and the plan is printed; unset, the calls are those of today | A write under dry run, or a changed call without it |
| 5 | A manual start of `CD` changes nothing by default | `cd.yml` passes the input `dry_run` to the release, wiki, metadata and milestone jobs; a push applies as today; tests show both | A job writes on a manual start with the default input |
| 6 | No repository turns red from the order of the merges | The workflows merge only after `v4` holds the commands they call | A workflow names a command `v4` does not have |
| 7 | Released safely | Before the release, the scan is run on the Python repositories of the instance, and each that would turn red is fixed or opted out; the release type follows `guides/release-process.md` | A repository turns red on the day of the release without being known |

## Evidence of task 5

Read on 2026-12-18. The job and the dry run were released in 4.21.0 (2026-12-15).

- **A recorded run of the scan** (criterion 2): the script of `v4` in a Linux container
  (`runner-images:ubuntu-24.04`). A `requirements.txt` with `requests==2.19.1` ended red with 37
  known vulnerabilities in 3 packages (pip-audit 2.10.1) and wrote a CycloneDX SBOM of 38156 bytes.
- **In CI:** run 13298 of `ci-readback-scratch`, job `python-supply-chain` green, the SBOM kept as
  `sbom-python`.
- **Python repositories** (criterion 7, after the release): the scan below. It replaces an earlier
  reading that named only `sports-club-management`, the archived `iac-node-forge-py` and the scratch
  repository; the scoped job also runs outside the organisation `TirSystem`.

### Scan of the Python repositories of the instance

Run on 2026-12-18, after release 4.21.1.

- **Scope:** the repositories of the instance that the repository token can see, not archived, with a
  Python project file at the root: 112 (`TirSystem` 2, `Tirsvad` 2, `Tirsvad-Udemy-100-days-of-code`
  108).
- **Method:** `detect-supply-chain` and `supply-chain` of `tools/python_tests_job.py` as released in
  4.21.1, on a clone of each default branch, in a Linux container (`runner-images:ubuntu-24.04`),
  with pip-audit 2.10.1 and uv 0.13.13. It ran outside CI.
- **First run** (110 repositories, six at a time, limit 15 minutes each): 104 passed, 5 failed and 1,
  `091-assignment-convert-pdf-to-audiobook`, reached the limit without a result.
- **Second run** (the remaining 3, one at a time): `046-scraping-the-billboard` and
  `048-the-coockie-factory`, which the first run had missed, and `091` all passed; `091` took 37
  seconds with 165 packages. Why it reached the limit in the first run is not known.
- **Result:** 107 passed and 5 failed; every repository has a result.

| Repository | Vulnerable package | Outcome, merged on 2026-12-18 |
| --- | --- | --- |
| `006-a-robot-in-reeborg-s-world` | pytest 8.4.2 | Fixed (PR 30) |
| `018-hirst-painting` | pillow 12.3.0 | Fixed (PR 39) |
| `071-blog-for-deployment` | werkzeug 3.1.6 | Fixed (PR 39) |
| `092-assignment-image-colour-palette-generator` | pillow 12.3.0 | Fixed (PR 39) |
| `Tirsvad/tts` | accelerate 1.12.0, orjson 3.13.0, pillow 12.3.0, transformers 4.57.3 | Opted out with `.python-supply-chain-off` (PR 12) |

After the merges, the job `python-supply-chain` is green on `main` in the four fixed repositories and
skipped in `Tirsvad/tts`.

### Deviations accepted by S01 on 2026-12-18

- Criterion 1: the decision and the first scripts are in one commit.
- Criterion 6: PR 608 was merged on 2026-12-12 before a release held its commands, and `CI` failed in
  every repository until the revert (PR 615). The wiring that was released kept the order.
- Criterion 7: the scan was not tried before release 4.21.0, on the owner's decision of 2026-12-15.

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-021], release 4.0.0 (delivered) | The scoped `CI` and `CD` this milestone extends |
| [MIL-030], release 4.9.0 (delivered) | The install of a Python project with `uv`, which the scan reuses |
| [MIL-033], release 4.11.0 (delivered) | The same checks for C#, whose shape this follows |
| S01 | Decides when the release that carries the scripts is made (criterion 6) |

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
([PP-001]). The scripts are ready first; the workflows wait for the release.

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Record the decisions | Write [ADR-0027] and amend [ADR-0017], and review them (criterion 1). | No | |
| 2 | Add the Python supply-chain commands | `detect-supply-chain` and `supply-chain` in `tools/python_tests_job.py`, with tests and a recorded run of `pip-audit` on a vulnerable package (criteria 2 and 3). | No | |
| 3 | Add the dry-run settings | `WIKI_DRY_RUN` in `tools/publish_wiki.py` and `METADATA_DRY_RUN` in `tools/sync_github_metadata.py`, with tests (criterion 4). | No | |
| 4 | Wire the workflows | After the release: the job in `ci.yml`, the dry run in `cd.yml`, tests, README, adoption rules, wiki pages and changelog entry (criteria 5 and 6). | No | |
| 5 | Release and read it back | Try the scan on the Python repositories, fix or opt out, release, and read the job back in one repository (criterion 7). | No | |

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[MIL-030]: ./mil-030-python-tests-in-ci.md
[MIL-033]: ./mil-033-csharp-supply-chain-in-ci.md
[ADR-0017]: ../adr/adr-0017-scoped-release-workflow.md
[ADR-0019]: ../adr/adr-0019-ci-and-cd-scoped-workflows.md
[ADR-0027]: ../adr/adr-0027-python-supply-chain-in-ci.md
[RC-196]: ../sqa/reviews/rc-196-mil-040-read-back.md
[7e9b2fd]: https://git.tirsystem.com/TirSystem/git-workflows/commit/7e9b2fd44901229d09187bca7fc389bd69227d2c
[c95c2ff]: https://git.tirsystem.com/TirSystem/git-workflows/commit/c95c2ff5de12fe5a9e02fb8fbd200ca2ae2453ff

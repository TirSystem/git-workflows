# Python supply-chain checks as a job of the scoped CI

## Metadata
| Key | Value |
| --- | --- |
| ID | ADR-0027 |
| CrossReference | [MIL-040], [MIL-030], [ADR-0019], [ADR-0022], [ADR-0023], [BC-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-12 | Deprecated | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version; accepted as stand-in, autonomous mode; Go in RC-184 | [1e5cfe8] |
| 2026-12-12 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | The job installs nothing: it reads the lock files or resolves what is declared, after the code review found packages an install leaves out; accepted as stand-in, autonomous mode; Go in RC-184 | [61c3f1f] |

Allowed Status values: `Proposed`, `Accepted`, `Rejected`, `Deprecated`, `Superseded by ADR-NNNN`.

---

## Context

The scoped `CI` scans every change for secrets and checks the packages of a C# repository
([ADR-0023]). A Python repository has no dependency scan and no software bill of materials (SBOM),
which control B05 of a security baseline asks for.

Options:

1. `pip-audit`, which reads the OSV and PyPI advisories and writes a CycloneDX SBOM in the same run.
2. `cyclonedx-py` for the SBOM and a second tool for the scan: two pins and two package lists that can
   differ.
3. `osv-scanner` on lock files: many Python repositories have no lock file, so it would read ranges
   and not what is installed.

## Decision

Option 1.

- `ci.yml` gets the job `python-supply-chain`, after `secret-scan`, with `contents: read` only.
- It runs in a repository with `pyproject.toml`, `setup.py`, `uv.lock`, `poetry.lock` or a
  `requirements*.txt` at its root, with or without tests. The root file `.python-supply-chain-off` turns it off, and its
  first line is printed as the reason.
- Nothing is installed. The packages of `uv.lock` (after `uv lock --check`) and `poetry.lock` are
  read from the files, which hold every extra, group, workspace member and platform. Without a lock,
  `uv pip compile --universal` resolves `pyproject.toml` with every extra and group, or `setup.py`.
  Each `requirements*.txt` is resolved alone, so no file hides a pin of another. Poetry dependencies
  without `poetry.lock` are red. (The first version installed the project as `python-tests` does; the
  code review of 2026-12-12 showed packages that install left out.)
- `pip-audit` 2.10.1 reads the lists with `--no-deps --disable-pip`, one list per version where a
  package has several, writes `bom.json` (CycloneDX JSON) and ends red on a package with a known
  vulnerability. A package the advisory service does not know, or one from a path or a git address,
  is named in a warning. The SBOM is kept as the run artifact `sbom-python`, also when the scan is
  red, so a repository with C# and Python keeps both.
- No ignore list: a finding is fixed by moving the package, or the repository opts out with a reason.

Trial of 2026-12-12 with `pip-audit` 2.10.1: `requests==2.19.0` ended with exit code 1 and an SBOM that
names it with its vulnerabilities; `idna==3.11` ended red too, with 2 known vulnerabilities; an empty
list ended with exit code 0 and an SBOM with no component.

## Consequences

- A Python repository with a vulnerable package turns red, and a new advisory can turn it red without
  a change of its own. Before the release, the scan is tried on the Python repositories of the
  instance ([MIL-040] criterion 7), and the release type follows the release guide.
- Resolving a project that declares its dependencies in `setup.py` or computes them runs its build
  code, on a read-only token.
- The SBOM lists what is locked or declared for every platform, which is more than one installation
  holds; without a lock it names the newest versions that are allowed on the day.
- `pip-audit` sends package names and versions to the advisory service.
- The pin of `pip-audit` is kept by hand, as the pins of `ruff` and `uv` are. Its own dependencies are
  not pinned by hash.
- The script is merged and released before the workflow calls it ([MIL-040] criterion 6).

## Affected Artifacts

| Artifact | Effect |
| --- | --- |
| `tools/python_tests_job.py` | Two new commands |
| `.gitea/scoped_workflows/ci.yml` | New job and job output, after the release |
| `guides/adoption-rules.md`, README, wiki | A row for the job, after the release |

---

[MIL-040]: ../milestones/mil-040-devsecops-supply-chain-and-dry-run.md
[MIL-030]: ../milestones/mil-030-python-tests-in-ci.md
[ADR-0019]: ./adr-0019-ci-and-cd-scoped-workflows.md
[ADR-0022]: ./adr-0022-python-tests-in-ci.md
[ADR-0023]: ./adr-0023-csharp-supply-chain-in-ci.md
[BC-001]: ../business-case.md
[1e5cfe8]: https://git.tirsystem.com/TirSystem/git-workflows/commit/1e5cfe87681e14c85e235a77cd7638f1fa603f4e
[61c3f1f]: https://git.tirsystem.com/TirSystem/git-workflows/commit/61c3f1ff83ef4739fd4f27e93dd03c059e478e42

# ADR-0022: Python tests with coverage as jobs of the scoped CI

## Metadata
| Key | Value |
| --- | --- |
| ID | ADR-0022 |
| CrossReference | [MIL-030], [ADR-0020], [ADR-0019], [ADR-0010], [BC-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-06 | Deprecated | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version: decisions 1 to 4 as recommended in [MIL-030] and accepted by S01 on 2026-12-06; decision 5 by S01 in chat on 2026-12-06 after task 1 (opt out the red repositories, a minor release); Go in RC-148 | [bcb53b3] |
| 2026-12-06 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Decision steps 2, 3, 4 and 6 made exact by the script of task 4: `uv sync` gets the chosen version; `.python-version` must hold a version; the default omit list; the report's source path made relative by the Python script, so the C# bytes cannot change; Go in RC-156 | [6ce452c] |

Allowed Status values: `Proposed`, `Accepted`, `Rejected`, `Deprecated`, `Superseded by ADR-NNNN`.

---

## Context

[MIL-030] asks for the tests of every Python repository to run, with coverage, in the scoped `CI`
([ADR-0019]), in the way [ADR-0020] does it for C#. A job of `.gitea/scoped_workflows/ci.yml` runs in
every repository of every organisation of the instance, and its checks are required where a branch
rule names the pattern `TirSystem/git-workflows: *`. Objectives O4 and O5 of [BC-001] trace to it.

S01 accepted the recommendations of questions 1 to 4 with the milestone on 2026-12-06, and decided
question 5 in chat on 2026-12-06 after task 1: the repositories the job would turn red are opted out
before the release, and the release is a minor one.

What task 1 found on 2026-12-06 (the evidence of task 1 in [MIL-030]): the 110 active Python
repositories all have a project file and a test file; `requires-python` gives the version in 109;
`pip install .[dev]` is the install in 93 and none has `uv.lock`; install and tests take a median of
2 s; 100 are green, and the 10 red ones fail on a display, a browser, a missing data file, a missing
dependency or a broken `pyproject.toml`.

The forces are those of [ADR-0020]: least privilege (a pull request's code never runs with a token
that can write), nothing in other repositories, one script with offline tests (`QC-WF-001` criterion
20), and the same coverage giving the same bytes. Two are new:

- **Two languages on one branch.** A repository with both C# and Python keeps both results; the C#
  files stay where they are.
- **Many Python versions.** The runner image has one system Python; the projects ask for 3.11 to 3.14.

Options considered:

| Option | Why not chosen |
| --- | --- |
| `actions/setup-python` for the version, `pip` for the install | A second download path for each version; `uv` fetches the version and installs the dependencies in one tool, and its install is seconds |
| The system `python3` of the runner image | One version for every repository, and PEP 668 refuses a `pip install` into it |
| Coverage with `pytest-cov` | Needs a plugin in the project or a second install; `coverage run -m pytest` works with any `pytest` |
| A folder `python/` and the C# files moved to `csharp/` | Moves the badge URL of every C# repository; the C# files stay in the root |
| A major release | Not needed: task 1 found ten repositories, which are opted out before the release |

## Decision

The scoped `CI` tests every Python repository in a read-only job, `python-tests`, after a detection
step in `secret-scan`, and on a push to `main` a second job, `python-coverage`, commits the coverage to
the folder `python/` of the branch `coverage`; in any other repository both jobs are skipped. The
script is `tools/python_tests_job.py`, which publishes through `tools/coverage_branch.py`, the module
the C# job uses since task 3.

**Detection.** One more step of `secret-scan`, after the C# steps:
`python3 shared-scripts/tools/python_tests_job.py detect` writes the job output `python`. It reads the
tracked files, ignores everything under `framework/` and `shared-scripts/`, and writes `true` when the
root has `pyproject.toml`, `setup.py`, `setup.cfg` or a `requirements*.txt`, a tracked file is named
`test_*.py` or `*_test.py`, and the root has no `.python-tests-off`; otherwise `false`. With
`.python-tests-off` it prints the file's first line as the reason. The step never fails the scan.

**The job `python-tests`** needs `secret-scan`, runs when `needs.secret-scan.outputs.python == 'true'`,
on a pull request and on a push to `main`, with `contents: read` and a timeout of 30 minutes. It runs
`python_tests_job.py run`, which:

1. Installs `uv` at a pinned version from its release on GitHub, into the runner's temporary folder,
   after checking the release's SHA-256; no system install.
2. Chooses the Python version: the first word of `.python-version`, red when it is not a version; else the lowest version that
   `requires-python` of `pyproject.toml` allows (`>=`, `~=` or `==` with `3.N`); else 3.13. `uv`
   fetches it.
3. Installs the project into a virtual environment in the working copy:
   - with `uv.lock`: `uv sync --frozen --all-extras --python <version>`;
   - otherwise `uv venv`, then, when the root has `pyproject.toml` with a `[project]` table,
     `setup.py` or `setup.cfg`, `uv pip install .` with each of the extras `test`, `tests` and `dev`
     that the project defines; then `uv pip install -r` for each `requirements*.txt` of the root, in
     order of name; then the dependency groups `test` and `dev` that `pyproject.toml` defines;
   - then `pytest` and `coverage` at versions pinned in the script, unless the project already
     installed them.
   A failed install makes the check red with `::error::` naming the step.
4. Runs `coverage run -m pytest` with `MPLBACKEND=Agg` and no display. The repository's own coverage
   configuration (`.coveragerc`, `[tool.coverage]` of `pyproject.toml`, `setup.cfg` or `tox.ini`) is
   used when it has one; otherwise the script measures the repository's own files (`--source=.`) and
   omits the test files, `conftest.py`, the virtual environment, `framework/` and `shared-scripts/`.
   `coverage xml` runs with `--fail-under=0`, so a repository's own `fail_under` sets no minimum.
5. Makes the check red when a test fails or errors, with the failing tests named in the log (pytest's
   short summary), and when pytest runs no test (exit 5), with a message that names
   `.python-tests-off`. It prints the line coverage (lines covered of lines valid, rounded as
   `tools/badges.py` rounds) and has no minimum.
6. Writes `coverage.xml` (`coverage xml`, with each absolute source path inside the repository made
   relative to it by the Python script, then normalised by the shared module: the timestamp set to `0`
   and the packages in order of name), `coverage.md` (the
   total and one row per package) and `coverage.svg` (the badge of [ADR-0010]).
7. On a push to `main` only, keeps the three files as the run artifact `python-coverage`.

**The job `python-coverage`** needs `python-tests`, runs only on a push to `main` when `python-tests`
succeeded, with `contents: write`. It runs none of the repository's code: it downloads the artifact and
runs `python_tests_job.py publish`, which commits the three files to the folder `python/` of the
branch `coverage` as `python-coverage <python-coverage@invalid>`, through the shared module:

- it creates the branch as an orphan when it does not exist;
- it changes only the three files of `python/` and keeps the C# files in the root and any other
  language's folder;
- it is red, and writes nothing, when the branch holds a file that is not a coverage file of the root
  or of one language folder;
- it commits nothing when the files are unchanged;
- after a rejected push it fetches the branch again, applies its files on top and tries again, five
  attempts in all.

The C# job keeps its two attempts (a stand-in decision of RC-147): two existing C# tests check the
count, and two cover C# racing one other language in the same run.

**Statuses.** `CI / python-tests` and `CI / python-coverage`, each with the event in brackets; both
`skipped` in a repository that is not Python or has `.python-tests-off`; `python-coverage` `skipped` on
a pull request. `CD` does not wait for them.

**The repositories of task 1.** The nine red repositories of `Tirsvad-Udemy-100-days-of-code` get
`.python-tests-off`, with the cause as its first line, before the jobs are released (S01, decision 5).
`TirSystem/sports-club-management` is left to S01. A repository's own test workflow is left alone.

**Release.** The script is released first (a minor version, with the shared module of task 3), because
the jobs fetch it at `v4`; the jobs follow in the next minor version.

## Consequences

**Positive:**

- Every Python repository with tests is tested on each pull request with no workflow of its own; a red
  test blocks the merge through the existing pattern.
- One tool installs every Python version the projects ask for, in seconds for most of them.
- A repository with C# and Python keeps both results on one branch, and the C# badge URL is unchanged.
- A pull request's code never runs with a token that can write.

**Negative:**

- The 33 repositories with a test workflow of their own run their tests twice until they remove it.
- `uv`, the Python builds and the packages are downloaded on every run; an outage of GitHub or PyPI
  makes the check red. The versions of `uv`, `pytest` and `coverage` are pinned and moved by hand.
- A project whose tests need a display, a browser, a service or a secret is not tested; it opts out.
- The first version `requires-python` allows is tested, not the newest; a matrix is out of scope.

**Security:** the trust boundary is the token of the run, as in [ADR-0020]. A pull request's code (its
install, including a `setup.py`, and its tests) runs with `contents: read`; `contents: write` is given
only to `python-coverage`, on a push to `main`, which runs no code of the repository and writes only
the branch `coverage`. `uv` is checked against its published SHA-256. This project has no Security
Baseline or Threat Model yet, so no control or entry is named.

## Affected Artifacts

- [MIL-030] — the milestone this decision belongs to; tasks 4 to 7 build what is decided here.
- [ADR-0020] — the branch `coverage` now holds a folder per language beside the C# files in its root;
  the C# behaviour is unchanged, so it is not amended.
- [ADR-0019] — `ci.yml` gets two jobs and a step in `secret-scan`; the jobs `CD` waits for are
  unchanged.
- [ADR-0010] — the badge format and `tools/badges.py` are reused.
- [BC-001] — objectives O4 and O5.

---

[MIL-030]: ../milestones/mil-030-python-tests-in-ci.md
[ADR-0020]: ./adr-0020-csharp-tests-in-ci.md
[ADR-0019]: ./adr-0019-ci-and-cd-scoped-workflows.md
[ADR-0010]: ./adr-0010-code-metrics-badges-contract.md
[BC-001]: ../business-case.md
[bcb53b3]: https://git.tirsystem.com/TirSystem/git-workflows/commit/bcb53b31bbc8ba15e877d1778009bd85c6671bfa
[6ce452c]: https://git.tirsystem.com/TirSystem/git-workflows/commit/6ce452c28ff7c2963ea12fe6658db8a44d0b9e3a

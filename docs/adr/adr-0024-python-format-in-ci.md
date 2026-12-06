# ADR-0024: Python format check as a job of the scoped CI

## Metadata
| Key | Value |
| --- | --- |
| ID | ADR-0024 |
| CrossReference | [MIL-030], [ADR-0022], [ADR-0021], [ADR-0020], [ADR-0019], [BC-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-06 | Deprecated | Jens Tirsvad Nielsen | S01 | Initial version: the job `python-format` before `python-tests`, its command, detection and opt-out file, after task 10 of MIL-030 found 22 repositories it would turn red | [f348851] |
| 2026-12-06 | Accepted | Jens Tirsvad Nielsen | S01 | The four decisions accepted by S01 in chat on 2026-12-06; Go in RC-161 | [5fa0231] |

Allowed Status values: `Proposed`, `Accepted`, `Rejected`, `Deprecated`, `Superseded by ADR-NNNN`.

---

## Context

S01 asked on 2026-12-06 that the jobs of each language run as one chain, the format check before the
tests: `secret-scan`, `csharp-format`, `csharp-tests`, `csharp-coverage`, and the same for Python
(`secret-scan`, `python-format`, `python-tests`, `python-coverage`; [MIL-030] tasks 9 to 11). The C#
chain is done ([ADR-0021]). A Python repository has no format check in the scoped `CI` ([ADR-0022]
tests it only); the only one is in a reusable workflow that a repository must call itself. A job of
`ci.yml` runs in every repository and its check is required through the pattern
`TirSystem/git-workflows: *`. Objective O4 of [BC-001] traces to it.

What task 10 of [MIL-030] found on 2026-12-06: `ruff format --check .` (ruff 0.17.0, the repository's
own `pyproject.toml` or `ruff.toml` where it has a `[tool.ruff]` section, else the defaults) was run
on the archive of the `main` of the 110 Python repositories of task 1, read only:

| Result | Repositories |
| --- | --- |
| Exit 0 | 84 |
| Exit 1, files it would change | 26, all of `Tirsvad-Udemy-100-days-of-code`, 126 files in all (1 to 30 per repository) |
| Of the 26, already opted out of the tests with `.python-tests-off` | 4 (`074`, `075`, `081`, `099`) |
| Of the 26, with no `[tool.ruff]` section | 8 (the defaults of ruff apply: 88 columns, double quotes) |
| Exit 2 (a configuration error) | 0 |

So 22 repositories would turn red on their next pull request, all of them course exercises; every
other repository of the organisation passes, `sports-club-management` and `iac-node-forge-py`
included. 93 of the 110 have a `[tool.ruff]` section or a ruff file.

The forces:

- **A clear reason on a red pull request.** A format error and a failing test are different work for
  the author; the chain puts the cheap check first.
- **Nothing in other repositories.** A repository that is not Python must not pay for it, and its
  status must say that nothing ran.
- **One script, offline tests** (`QC-WF-001` criterion 20): the logic is in `tools/python_tests_job.py`,
  fetched at the major tag, and reuses its detection and its uv install.
- **No repository turns red unseen** (criterion 10 of [MIL-030]).

Options considered:

| Option | Why not chosen |
| --- | --- |
| `black --check` | A second tool; 93 of the 110 repositories already configure ruff |
| `ruff check` (lint) as well | A different scope: lint rules differ per repository and would turn many red; the format check has one answer |
| A step of `python-tests` | One check for two causes, and the tests would run before the cheap check |
| `.python-format-off` read by `format`, which then ends green | The job is never `skipped`, so a repository that opted out shows a green check that did nothing (the reason [ADR-0020] put the detection in `secret-scan`) |
| A second output written by `detect` | Changes what `detect` prints; a step of its own leaves `detect` and its tests as they are |

## Decision

The scoped `CI` checks the formatting of every Python repository that runs `python-tests`, in a
read-only job, `python-format`, which `python-tests` waits for. S01 decided the four questions below in
chat on 2026-12-06, as the author recommended.

1. **The tool:** `ruff format --check .`, ruff pinned to the version of this ADR, run through uv, as the
   install of `python-tests` does. The repository's own `pyproject.toml` or `ruff.toml` decides; where
   it has none, the defaults of ruff apply.
2. **The opt-out:** `.python-format-off` turns off only the format check, with its first line as the
   reason; `.python-tests-off` turns off both jobs, as for C#.
3. **The chain:** `python-format` needs `secret-scan`; `python-tests` needs both and runs when the
   format job is green or skipped, as `csharp-tests` does; `python-coverage` follows `python-tests`.
4. **The 22 repositories:** each gets `.python-format-off` with the reason "course exercise, not
   formatted with ruff" before the release, as the red repositories of task 1 get `.python-tests-off`
   (decision 5 of [ADR-0022]); the release is then a minor one. The alternatives are to run
   `ruff format` in each of them (22 changes in other repositories, some of 30 files), or to make the
   job report only; a major release would be needed if none is done.

**Detection.** The job `secret-scan` gets one more step after the step `detect` of [ADR-0022]:
`python3 shared-scripts/tools/python_tests_job.py detect-format`. It writes the job output
`python_format`: `true` when `detect` finds a Python project with tests and the root has no
`.python-format-off`; `false` otherwise. It never fails the scan.

**The job `python-format`** (`name: python-format`) needs `secret-scan`, runs when
`needs.secret-scan.outputs.python_format == 'true'`, on a pull request and on a push to `main`, with
`contents: read` and a timeout of 10 minutes. It runs `python_tests_job.py format`: it installs uv and
the pinned ruff, runs `ruff format --check .`, and is red when a file would change, with `::error::`
telling the author to run `ruff format`; the files are in the command's own output above.

**Statuses.** `CI / python-format`, with the event in brackets; `skipped` where the job does not run.
`CD` does not wait for it.

**Release.** The command is released first, as a minor version, because the job fetches the script at
`v4`; the job follows in the next minor version.

## Consequences

**Positive:**

- Every Python repository with tests has its formatting checked on each pull request, by its own ruff
  configuration, with no workflow of its own; a red check blocks the merge through the existing pattern.
- A format error and a failing test are two checks, and the tests do not run on code that is not formatted.
- A repository that is not Python, or that opted out, runs nothing more: the job is `skipped`.

**Negative:**

- Every Python run installs ruff once more, a few seconds (task 1: a Python repository's run costs
  seconds, not minutes).
- Changing the pinned ruff version can turn a repository red; the version moves in a release, not silently.
- 22 repositories need `.python-format-off` or a reformat before the release.
- A repository without a ruff configuration gets the defaults of ruff, which may not be the style of
  its authors.

**Security:** the job reads the code with `contents: read` and writes nothing; ruff is a pinned
package from the package index, installed by uv as in [ADR-0022]. This project has no Security
Baseline or Threat Model yet, so no control or entry is named.

## Affected Artifacts

- [MIL-030] — tasks 10 and 11 and criterion 10; this ADR is the decision of task 10.
- [ADR-0022] — the script gets two commands, `detect-format` and `format`; its commands and jobs are
  unchanged, so it is not amended.
- [ADR-0021] — the C# chain is its counterpart.
- [ADR-0019] — `ci.yml` gets one job; the four jobs that `CD` waits for are unchanged.
- [BC-001] — objective O4.

---

[MIL-030]: ../milestones/mil-030-python-tests-in-ci.md
[ADR-0022]: ./adr-0022-python-tests-in-ci.md
[ADR-0021]: ./adr-0021-csharp-format-in-ci.md
[ADR-0020]: ./adr-0020-csharp-tests-in-ci.md
[ADR-0019]: ./adr-0019-ci-and-cd-scoped-workflows.md
[BC-001]: ../business-case.md
[f348851]: https://git.tirsystem.com/TirSystem/git-workflows/commit/f3488510f9080e60ba00d9cee0dab39cddb91f15
[5fa0231]: https://git.tirsystem.com/TirSystem/git-workflows/commit/5fa0231b436e77e63c05e941ba39974bcb5757d6

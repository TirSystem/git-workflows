# ADR-0021: C# format check as a job of the scoped CI

## Metadata
| Key | Value |
| --- | --- |
| ID | ADR-0021 |
| CrossReference | [MIL-029], [ADR-0020], [ADR-0019], [BC-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-05 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version: the job `csharp-format`, its command and target, the opt-out files and a minor release, after task 1 of MIL-029 found no C# repository it would turn red; Go in RC-140 | [f7ee0d4] |

Allowed Status values: `Proposed`, `Accepted`, `Rejected`, `Deprecated`, `Superseded by ADR-NNNN`.

---

## Context

[MIL-029] asks for the format check of a C# repository in the scoped `CI` ([ADR-0019]), so a C#
repository needs no workflow of its own for it. The job `csharp-tests` ([ADR-0020]) builds and tests
a C# repository but does not check its formatting; the only format check is in the reusable
`quality-checks-csharp.yml`, which a repository must call itself. The job `opengrep` runs security
and correctness rules only. A job of `ci.yml` runs in every repository of the organisation and its
check is required everywhere through the pattern `TirSystem/git-workflows: *`. Objective O4 of
[BC-001] traces to it.

S01 decided four questions with the milestone on 2026-12-05, as the author recommended:

1. A job of its own, `csharp-format`, next to `csharp-tests`.
2. `dotnet format <target> --verify-no-changes`, with the target and the SDK of `csharp-tests` and the
   repository's own `.editorconfig`; no build.
3. `.csharp-tests-off` turns off both jobs; `.csharp-format-off` turns off only the format check.
4. A minor release, if task 1 finds no repository, or few enough to fix first, that the check would
   turn red; a major release otherwise.

What task 1 of [MIL-029] found on 2026-12-05: the repositories of the organisation that track a
`.sln`, `.slnx` or `.csproj` outside `framework/` are `repo-foundry`, `sports-club-management` and
`website-shop-tirsystem-com`; none has `.csharp-tests-off`. On the `main` of each, with its own
`global.json` SDK, its own `.editorconfig` and nuget.org as the only package source,
`dotnet format <solution> --verify-no-changes` exits 0 (in 9 s, 15 s and 9 s after the restore). A
control, one line of the shop indented by three spaces, exits 2 and names the file and the line
(`EditionDto.cs(1,1): error WHITESPACE`). The check therefore turns no repository red today.

The forces:

- **A clear reason on a red pull request.** A format error and a failing test are different work for
  the author; one check that mixes them hides which it is.
- **Nothing in other repositories.** A repository that is not C# must not pay for the SDK, and its
  status must say that nothing ran.
- **One script, offline tests** (`QC-WF-001` criterion 20): the logic is in `tools/`, fetched at the
  major tag like the scripts of the other jobs, and reuses what `csharp_tests_job.py` already does.
- **Least privilege.** The check needs to read the code only.

Options considered:

| Option | Why not chosen |
| --- | --- |
| A step of `csharp-tests` | One check for two causes; a format error stops the job before the tests, or the step needs `if: always()` and the check still mixes both |
| `.csharp-format-off` read by `format`, which then ends green | The job is never `skipped`, so a repository that opted out shows a green format check that did nothing (the reason [ADR-0020] put the detection in `secret-scan`) |
| A second output written by `detect` | Changes what `detect` prints and appends, which its existing tests check; a step of its own leaves `detect` as it is |
| `dotnet format` with `--no-restore` | The workspace needs the packages to load the projects; a restore is the same work the build does |
| Calling `quality-checks-csharp.sh` | It also builds with `-warnaserror`, which `csharp-tests` already covers, and has its own target choice and SDK default |
| A major release | Task 1 found no repository the check turns red |

## Decision

The scoped `CI` checks the formatting of every C# repository in a read-only job, `csharp-format`,
next to `csharp-tests`; in any other repository, or with an opt-out file, the job is skipped.

**Detection.** The job `secret-scan` gets one more step, after the step `detect` of [ADR-0020]:
`python3 shared-scripts/tools/csharp_tests_job.py detect-format`. It writes the job output
`csharp_format`: `true` when the detection of `detect` finds a C# project and the root has no
`.csharp-format-off`; `false` otherwise. When `.csharp-format-off` is found it prints a notice with the
file's first line as the reason, as `detect` does for `.csharp-tests-off`; it prints no other message,
so a warning of `detect` is not repeated. Like `detect`, it never fails the scan. The command `detect`,
its output `csharp` and the job `csharp-tests` are unchanged.

**The job `csharp-format`** (`name: csharp-format`; no space, `QC-WF-001` criterion 5) needs
`secret-scan`, runs when `needs.secret-scan.outputs.csharp_format == 'true'`, on a pull request and on
a push to `main`, with `contents: read` and a timeout of 15 minutes. It runs
`csharp_tests_job.py format`, which:

1. Chooses the target as `run` does: `.csharp-tests-project`, else the only `.slnx` or `.sln`, else the
   only `.csproj`.
2. Installs the exact .NET SDK as `run` does (`global.json`, else the default of
   `quality-checks-csharp.yml`); no runtime and no coverage tool.
3. Runs `dotnet format <target> --verify-no-changes`, which restores the packages and reads the
   repository's `.editorconfig`.
4. Makes the check red when the command fails, with `::error::` naming the target and telling the
   author to run `dotnet format <target>`; the files and lines are in the command's own output above.

**Statuses.** `CI / csharp-format`, with the event in brackets; `skipped` in a repository that is not
C#, or with either opt-out file. `CD` does not wait for it.

**Release.** The command is released first, as a minor version, because the job fetches the script at
`v4`; the job follows in the next minor version.

## Consequences

**Positive:**

- Every C# repository has its formatting checked on each pull request, by its own `.editorconfig`,
  with no workflow of its own; a red check blocks the merge through the existing pattern.
- A pull request shows a format error and a failing test as two checks.
- A repository that is not C#, or that opted out, runs nothing more: the job is `skipped`.
- A repository can drop the format step of its own workflow.

**Negative:**

- A C# repository's run installs the SDK once more, about 30 s of runner time, in parallel with
  `csharp-tests`.
- The SDK is downloaded from Microsoft on every run; an outage there makes the check red.
- A repository whose formatting is not enforced today turns red on its first pull request after the
  release; task 1 found none, but a new repository can be one.
- `.editorconfig` severities decide what counts: a rule set to `none` or `silent` is not checked.

**Security:** the job runs the repository's restore (its NuGet sources and MSBuild files) with
`contents: read` only, and writes nothing. The SDK comes from Microsoft's download site at a pinned
version. This project has no Security Baseline or Threat Model yet, so no control or entry is named.

## Affected Artifacts

- [MIL-029] — the milestone this decision belongs to; its tasks 3 to 7 build what is decided here.
- [ADR-0020] — the script gets two commands, `detect-format` and `format`; its commands and jobs are
  unchanged, so it is not amended.
- [ADR-0019] — `ci.yml` gets one job; the four jobs that `CD` waits for are unchanged.
- [BC-001] — objective O4.

---

[MIL-029]: ../milestones/mil-029-csharp-format-in-ci.md
[ADR-0020]: ./adr-0020-csharp-tests-in-ci.md
[ADR-0019]: ./adr-0019-ci-and-cd-scoped-workflows.md
[BC-001]: ../business-case.md
[f7ee0d4]: https://git.tirsystem.com/TirSystem/git-workflows/commit/f7ee0d417f5703ecfd2308ff7e365a7a983279dc

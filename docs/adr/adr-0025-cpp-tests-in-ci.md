# C and C++ tests with coverage as jobs of the scoped CI

## Metadata
| Key | Value |
| --- | --- |
| ID | ADR-0025 |
| CrossReference | [MIL-031], [ADR-0022], [ADR-0020], [ADR-0019], [ADR-0010], [BC-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-07 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version: decisions 1 to 5 as recommended in [MIL-031] and accepted by S01 in chat on 2026-12-06; the details of the build made exact by task 1; Go in RC-163 | [e08dbf5] |

Allowed Status values: `Proposed`, `Accepted`, `Rejected`, `Deprecated`, `Superseded by ADR-NNNN`.

---

## Context

[MIL-031] asks for the tests of a C or C++ repository to run, with coverage, in the scoped `CI`
([ADR-0019]), in the way [ADR-0020] does it for C# and [ADR-0022] for Python. A job of
`.gitea/scoped_workflows/ci.yml` runs in every repository of every organisation of the instance, and
its checks are required where a branch rule names the pattern `TirSystem/git-workflows: *`.
Objectives O4 and O5 of [BC-001] trace to it. S01 accepted the recommendations of questions 1 to 5
of the milestone in chat on 2026-12-06.

What task 1 found on 2026-12-07 (the evidence of task 1 in [MIL-031]): of the 145 repositories of the
instance, none has a `CMakeLists.txt` or a `meson.build` in the root; two have a `Makefile`, and one of
them (`TirSystem/repo-foundry-c`) is archived. The other, `Tirsvad/prime-numbers-c`, is a `make`
project, which the first decision leaves out. No repository is turned red by the job; its read-back
uses a scratch repository.

The runner image `ubuntu-latest` (`docker.gitea.com/runner-images`, Ubuntu 26.04, root) has `gcc`,
`g++`, `make`, `gcov` and `python3` with `venv` and `pip`, and has no `cmake`, `ctest` or `gcovr`. The
forces are those of [ADR-0020] and [ADR-0022]: least privilege (a pull request's code never runs with a
token that can write), nothing in other repositories, one script with offline tests (`QC-WF-001`
criterion 20), and the same coverage giving the same bytes.

Options considered:

| Option | Why not chosen |
| --- | --- |
| `apt-get install cmake` | Needs the package index on every run and a version the image decides; the PyPI wheel is one pinned version in seconds |
| `make` or `meson` projects too | Neither has one way to run its tests and measure them; a later milestone if such projects appear |
| `lcov` for the report | Needs a conversion to Cobertura; `gcovr` writes Cobertura itself |
| A new image with the tools | A second image to keep; the tools install from PyPI into the job's own folder |
| A format job for C and C++ in the chain | `quality-checks-cpp.yml` already formats and lints at exact versions; a change there is not in [MIL-031] |
| A major release | Not needed: no repository turns red |

## Decision

The scoped `CI` tests every CMake project that registers tests in a read-only job, `cpp-tests`, after a
detection step in `secret-scan`, and on a push to `main` a second job, `cpp-coverage`, commits the
coverage to the folder `cpp/` of the branch `coverage`; in any other repository both jobs are skipped.
The script is `tools/cpp_tests_job.py`, which publishes through `tools/coverage_branch.py`, the module
the C# and Python jobs use.

**Detection.** One more step of `secret-scan`, after the Python steps:
`python3 shared-scripts/tools/cpp_tests_job.py detect` writes the job output `cpp`. It ignores
everything under `framework/` and `shared-scripts/`, and writes `true` when the root has a tracked
`CMakeLists.txt` that calls `enable_testing()` or `include(CTest)` (case-insensitive), and the root has
no `.cpp-tests-off`; otherwise `false`. With `.cpp-tests-off` it prints the file's first line as the
reason; with a root `Makefile` or `meson.build` and no `CMakeLists.txt` it prints a notice that the
build system is not supported. The step never fails the scan.

**The job `cpp-tests`** needs `secret-scan`, runs when `needs.secret-scan.outputs.cpp == 'true'`, on a
pull request and on a push to `main`, with `contents: read` and a timeout of 30 minutes, on
`ubuntu-latest`. It runs `cpp_tests_job.py run`, which:

1. Checks that `cc` and `c++` are on the runner; red with a message that names the missing one.
2. Creates a virtual environment in the runner's temporary folder with `python3 -m venv`, and installs
   `cmake` and `gcovr` at the versions pinned in the script (4.5.1 and 8.9), with `pip`; no system
   install. A failed install is red with `::error::` naming the step.
3. Configures the project into a build folder of the temporary folder (never into the repository) with
   `cmake -S . -B <build> -DCMAKE_BUILD_TYPE=Debug`, with `CFLAGS`, `CXXFLAGS` and `LDFLAGS` set to
   `--coverage` in the environment, so a project that does not use a language raises no warning.
4. Builds with `cmake --build <build>` and runs `ctest --test-dir <build> --output-on-failure
   --no-tests=error`. A failed configure, build or test is red, with CTest naming the failing tests in
   the log; no registered test is red, with a message that names `.cpp-tests-off`.
5. Writes the Cobertura report with `gcovr --root . --object-directory <build>`, leaving out the
   folders `test` and `tests` and the files `test_*` and `*_test.*`, the folders `framework/` and
   `shared-scripts/` and anything outside the repository, with the source path made relative to the
   repository by the shared module. It prints the line coverage (lines covered of lines valid, rounded
   as `tools/badges.py` rounds) and has no minimum.
6. Writes `coverage.xml` (normalised by the shared module: the timestamp set to `0` and the packages in
   order of name), `coverage.md` (the total and one row per directory) and `coverage.svg` (the badge of
   [ADR-0010]).
7. On a push to `main` only, keeps the three files as the run artifact `cpp-coverage`.

**The job `cpp-coverage`** needs `cpp-tests`, runs only on a push to `main` when `cpp-tests` succeeded,
with `contents: write`. It runs none of the repository's code: it downloads the artifact and runs
`cpp_tests_job.py publish`, which commits the three files to the folder `cpp/` of the branch
`coverage` as `cpp-coverage <cpp-coverage@invalid>`, through the shared module, with the behaviour
[ADR-0022] records (orphan branch when missing, only its own three files, red on a foreign file, no
commit when unchanged, five attempts).

**The shared module** gets the function that makes the report's source path relative, moved from the
Python script (the Python script keeps the name), so the C and C++ report has the bytes of a report made
anywhere.

**Statuses.** `CI / cpp-tests` and `CI / cpp-coverage`, each with the event in brackets; both `skipped`
in a repository that is not a CMake project with tests or has `.cpp-tests-off`; `cpp-coverage`
`skipped` on a pull request. `CD` does not wait for them.

**Release.** The script is released first (a minor version, with the change of the shared module),
because the jobs fetch it at `v4`; the jobs follow in the next minor version.

## Consequences

**Positive:**

- A C or C++ CMake repository with tests is built, tested and measured on each pull request with no
  workflow of its own; a red test blocks the merge through the existing pattern.
- A repository with C#, Python and C++ keeps every result on one branch, in its own folder.
- A pull request's code never runs with a token that can write.

**Negative:**

- The packages are downloaded from PyPI on every run; an outage of PyPI makes the check red. The
  versions of `cmake` and `gcovr` are pinned and moved by hand.
- Only the compilers of the runner image are used; a project that needs another compiler, a library
  that the image lacks or a display opts out.
- A `make` or `meson` project is not tested.
- Coverage is measured with `gcov`, so a project built with `clang` only is not measured by the same
  tool chain.

**Security:** the trust boundary is the token of the run, as in [ADR-0020]. A pull request's code (its
build, including `CMakeLists.txt`, and its tests) runs with `contents: read`; `contents: write` is given
only to `cpp-coverage`, on a push to `main`, which runs no code of the repository and writes only the
branch `coverage`. This project has no Security Baseline or Threat Model yet, so no control or entry is
named.

## Affected Artifacts

- [MIL-031] — the milestone this decision belongs to; tasks 3 to 6 build what is decided here.
- [ADR-0022] — the shared module of the Python job gets the function that makes the source path
  relative; the Python behaviour is unchanged, so it is not amended.
- [ADR-0020] — the branch `coverage` holds one more folder; the C# files in its root are unchanged.
- [ADR-0019] — `ci.yml` gets two jobs and a step in `secret-scan`; the jobs `CD` waits for are
  unchanged.
- [ADR-0010] — the badge format and `tools/badges.py` are reused.
- [BC-001] — objectives O4 and O5.

---

[MIL-031]: ../milestones/mil-031-cpp-tests-in-ci.md
[ADR-0022]: ./adr-0022-python-tests-in-ci.md
[ADR-0020]: ./adr-0020-csharp-tests-in-ci.md
[ADR-0019]: ./adr-0019-ci-and-cd-scoped-workflows.md
[ADR-0010]: ./adr-0010-code-metrics-badges-contract.md
[BC-001]: ../business-case.md
[e08dbf5]: https://git.tirsystem.com/TirSystem/git-workflows/commit/e08dbf54a177d80cdfc68890558e4be95a8be06f

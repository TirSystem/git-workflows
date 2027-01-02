# Changelog

All notable changes to the shared workflows of this repository. The format and
the version rules are those of the release process (`guides/release-process.md`,
ADR-0006): one version for the whole repository, tags `vMAJOR.MINOR.PATCH`
and a moving major tag `vMAJOR`.

Each release lists its changes in these groups, in this order:

- **Breaking**: a renamed or removed workflow, input, secret name or output; a
  raised default tool version or changed default that can turn a green
  consumer red; a changed meaning of pass or fail. A release with a Breaking
  entry has a new major version.
- **Added**: a new optional input, workflow or capability.
- **Changed**: a change with no visible effect for existing callers.
- **Fixed**: a fix.

`python tools/changelog.py check` verifies the file, and
`python tools/changelog.py notes <version>` prints the text of a release page.

## [Unreleased]

## [4.23.3] - 2027-01-02

### Fixed
- Every package that `ci.yml` installs from PyPI is now locked with its hash, dependencies included
  (`tools/locks/`, `QC-WF-001` criterion 17). The versions of the named tools do not change. The test job
  installs only what the project's environment lacks, without changing a version the project installed. No
  credential, token or permission changes.

## [4.23.2] - 2027-01-01

### Fixed
- The SBOM of `csharp-supply-chain` names the product again (MIL-047). Since 4.23.1 a filtered target was
  named `ShippedOnly`, after the generated solution; CycloneDX is now given `--set-name` with the target's
  solution or folder name. What the SBOM lists does not change, and no credential, token or permission
  changes.

## [4.23.1] - 2027-01-01

### Fixed

- The SBOM of `csharp-supply-chain` lists only what a C# repository ships (MIL-046, ADR-0023). `--exclude-test-projects` knows a test project only by `Microsoft.NET.Test.Sdk` or `IsTestProject`, so a test project with `xunit.v3` and a benchmark project stayed in. CycloneDX now reads a generated `ShippedOnly.slnx` without the test projects and the projects under the root folder `tests/`, and the log names them. A target that cannot be filtered keeps the former command and prints a warning. The restore and the scan cover every project as before, and no credential, token or permission changes.

## [4.23.0] - 2026-12-18

### Changed

- The workflows use the current releases of three actions (MIL-036, ADR-0020): `actions/checkout@v7.0.1`, `actions/upload-artifact@v7.0.2` and `actions/download-artifact@v8.0.2`, in place of `checkout@v4.2.2`, `upload-artifact@v3.2.1`, `download-artifact@v3.1.0` and, in `code-metrics`, `download-artifact@v4.1.8`. The job names, inputs and outputs do not change. A runner must run actions on Node 24, which the runner images in use do. A caller on an older tag keeps that version's pins. A repository that calls `code-metrics` with `coverage-artifact` downloads with the new release what it uploads itself. Credentials: none.

## [4.22.0] - 2026-12-18

### Added

- `ci.yml` has a new job `detect`, with the status `CI / detect (<event>)` (MIL-044, ADR-0019). The steps that find out which languages a repository uses move out of `secret-scan` into it, so `secret-scan` only scans for credentials. `detect` needs `secret-scan`, publishes the same outputs, and every language job (`csharp-*`, `python-*`, `cpp-*`, `rust-*`) now needs `detect`; a red scan still skips everything after it. `CI / secret-scan` keeps its name and meaning, and the pattern `TirSystem/git-workflows: *` already requires the new status, so no rule changes. `cd.yml` waits for `CI / detect` with the four statuses it waited for. The jobs that run in a repository do not change. Credentials: none.

## [4.21.1] - 2026-12-17

### Changed

- The job `cpp-tests` of the scoped `CI` prints a notice when the tests start under Valgrind, and its last notice reads `Valgrind passed: no memory error in N process(es)`; search the log for `Valgrind` (#637). A run with no Valgrind report is red as before.

## [4.21.0] - 2026-12-15

### Added

- `CI` checks the dependencies of a Python repository (MIL-040, ADR-0027): the job `python-supply-chain` lists the dependencies of the lock files or of what the project declares, writes a CycloneDX SBOM kept as the run artifact `sbom-python` and fails on a package with a known vulnerability (pip-audit 2.10.1). It runs where the root has `pyproject.toml`, `setup.py`, `uv.lock`, `poetry.lock` or a `requirements*.txt`; `.python-supply-chain-off` turns it off. Credentials: none.
- `CI` runs the framework's checks on every pull request (MIL-041, ADR-0028): the job
  `framework-checks` checks the workflow files, the security baseline and the review records of a
  repository with the framework, and of the framework itself. It needs the secret
  `TOKEN_FOR_GITEA_REPO`. A check that the pinned framework version does not have is skipped with a
  notice.

### Changed

- A manual start of `CD` is a dry run of the release, wiki and metadata jobs too, unless `dry_run` is turned off (MIL-040, the amendment of ADR-0017); a push applies as before. The job `python-supply-chain` can turn a Python repository with a vulnerable package red; this release is a minor one on the owner's decision of 2026-12-15, without a trial of the scan on the Python repositories of the instance (MIL-040 criterion 7), and a repository that turns red fixes the package or adds `.python-supply-chain-off`.
- `CI` cancels the older run of a pull request when a newer one starts.
- Credentials: only the coverage jobs, which push, keep the run token in their checkout, and the
  milestone sync checks out with the run token in place of `TOKEN_FOR_GITEA_REPO`. A test that needs
  to fetch with git from the repository during a job no longer has a token for it.

## [4.20.0] - 2026-12-14

### Added

- The job `cpp-tests` of the scoped `CI` checks the memory of a C or C++ repository (ADR-0029, MIL-043): after the
  tests it installs `valgrind` and runs them again under it. A leak or another Memcheck error makes the job red.
  `.cpp-valgrind-off` leaves the check out and a tracked `valgrind.supp` suppresses findings. The repositories of the
  instance were listed first: none turns red. The adoption rule of "C and C++ tests" says so.

### Changed

- In a C# repository `csharp-tests` of the scoped `CI` starts after `csharp-supply-chain` as well as after `csharp-format`; the two checks run side by side. A red `csharp-supply-chain` does not stop the tests. No job or status changes its name (MIL-042, the amendment of ADR-0023). The scoped workflow is read live from `main`, so this applies without a release.

## [4.19.0] - 2026-12-14

### Added

- Commands and settings that no workflow uses yet: the dependency check of a Python repository
  (`python_tests_job.py detect-supply-chain` and `supply-chain`), a dry-run setting of
  `publish_wiki.py` and `sync_github_metadata.py`, and `framework_checks_job.py`, which runs the
  framework's checks.

### Fixed

- Credentials and tools: the check jobs create their Python environment fresh and apart from the
  files of the checked-out repository, and `sync_milestones.py` sends the git token to the git
  host only and fetches only the `framework` submodule.

## [4.18.0] - 2026-12-10

### Added

- `csharp-supply-chain` checks a C# project that targets only Windows (MIL-038, the amendment of ADR-0023 of 2026-12-09). An optional root file `.csharp-supply-chain-project` names the solution or project of this job alone, read as `.csharp-tests-project` is; a repository whose WinUI program is kept out of the test target names there the solution that holds it, and `csharp-tests` and `csharp-format` keep their target. When a project of the target has a `-windows` target framework (in its file or a `Directory.Build.*` above it), the restore, CycloneDX and `dotnet list package --vulnerable` run with `EnableWindowsTargeting=true` in their environment, and a notice names those projects; on Linux all three fail without it. A target without such a project runs exactly as before; the test target of a repository is built by `csharp-tests` on Linux and so has none, and a repository changes only when it adds the file. A Native AOT project's lock file written on Windows does not match the runner unless the project names `linux-x64` in its `RuntimeIdentifiers`; the README says so. The adoption rule C# supply chain names the file. Credentials: none.

### Changed

- The jobs of the scoped `CI` run on the runner label that fits them, instead of `ubuntu-latest`. The six jobs that build or test or scan packages (`csharp-tests`, `csharp-format`, `csharp-supply-chain`, `python-tests`, `cpp-tests` and `rust-tests`) run on `ubuntu-heavy` (3 CPUs, 2 GB, one job at a time), and the eleven others (`secret-scan`, `validate`, `opengrep`, `release-check`, `english-comments`, `csharp-coverage`, `python-format`, `python-coverage`, `cpp-coverage`, `rust-format` and `rust-coverage`) on `ubuntu-light` (1 CPU, 1.5 GB, three jobs at a time). The instance must have runners with both labels, or the jobs wait for one; on 2026-12-10 `ubuntu-light` is a label of `tirsystem-runner-light` and `tirsystem-runner-pc-light`, not of `rootless-runner`, so the light jobs wait for those two. The README and the wiki page Home say it in three languages.

### Fixed

- The C# jobs install the .NET SDK 10.0.405 (runtime 10.0.16, 2026-12-08) instead of 10.0.401 (runtime 10.0.12) where a repository's `global.json` names no exact SDK (MIL-039, the amendment of ADR-0020 of 2026-12-10). This applies to `csharp-tests`, `csharp-format` and `csharp-supply-chain` of the scoped `CI` and to the default of the input `dotnet-sdk-version` of `quality-checks-csharp.yml`. The four security releases of .NET 10 since 10.0.401 fix 87 CVEs. The default is the latest security release of its feature band, and a move to a newer patch of the same band is a Fixed entry when no C# repository of the organisation turns red: the trial of MIL-039 task 1 found none. A repository with an exact `sdk.version` in `global.json` keeps its own SDK and moves it itself. The README, `guides/quality-checks-csharp.md` and the wiki pages `Home` and `QualityChecksCSharp` in English, Danish and Bahasa Malaysia name the new default. This entry was written for the next release, but the merge that brought it was the commit that 4.18.0 tagged, so 4.18.0 holds it.

## [4.17.3] - 2026-12-08

### Fixed

- `csharp-coverage`, `python-coverage` and `rust-coverage` publish again after green tests in a repository that opted out of the format check (MIL-030 task 7, found when reading 4.17.2 back). A job without `always()` is skipped when any job before it in the chain was skipped, so the tests ran and the coverage was never kept. Each now runs on a push to `main` when its test job is green. Credentials: none.

## [4.17.2] - 2026-12-08

### Fixed

- `csharp-tests`, `python-tests` and `rust-tests` run again in a repository that opted out of the format check with `.csharp-format-off`, `.python-format-off` or `.rust-format-off` (MIL-030 task 7, found when reading the jobs back). They were skipped together with the format job and the run was green, so the repository was not tested: the host evaluates the condition of a job itself when a needed job is skipped, and there `needs.<job>.result == 'skipped'` is false. The condition now stops the tests only on a `failure` or `cancelled` format job. Such a repository's tests run from its next pull request or push, and can turn it red. Credentials: none.

## [4.17.1] - 2026-12-07

### Fixed

- A `CD` run started by hand, or run again, on a released commit no longer stops in `wait-for-ci` (MIL-034, ADR-0019). The push of the release tags adds `skipped` statuses with no run to that commit, and the combined commit status answered with them. `tools/cd_pipeline.py` and `tools/release.py` now read every status of the commit (`GET .../commits/{sha}/statuses`, see `guides/credentials.md`) through the new `tools/commit_status.py`: a `skipped` status with no run does not replace an earlier result of the same name, and a name with nothing but such skips still stops. Where two reported names match one check, one that is not a success counts.

## [4.17.0] - 2026-12-07

### Added

- Every wiki that the job `publish-wiki` publishes gets a default footer (MIL-027, ADR-0013): where `docs/wiki/` has no `_Footer.md`, `tools/publish_wiki.py` publishes the page `_Footer`, which Gitea shows below every page and which links the SQA and QC Framework. A repository's own `docs/wiki/_Footer.md` wins. A footer written by hand in a wiki is replaced at the next publish. The page counts of the log include the footer. The README, `guides/onboarding.md`, `guides/adoption-rules.md` and the wiki pages in three languages say so.

## [4.16.1] - 2026-12-07

### Fixed

- `cpp-tests` no longer fails on the runner whose label `ubuntu-latest` is the image `ubuntu-24.04` (gcc 13). With `--coverage` the compiler probe that CMake builds in `CMakeFiles/<version>/` leaves a `.gcno` whose source file is gone, and gcovr stopped on it with exit code 64. `tools/cpp_tests_job.py` now tells gcovr to skip that folder with `--exclude-directories`. Found by the read-back of the Rust jobs (MIL-032 task 6); the job passed on the other runner, whose image is newer.

## [4.16.0] - 2026-12-07

### Added

- The scoped `CI` checks the format of, builds and tests every Rust project with a root `Cargo.toml` (MIL-032 task 5, ADR-0026). Two more steps of `secret-scan` run `tools/rust_tests_job.py detect` and `detect-format` and give the job outputs `rust` and `rust_format`; the scan, the other steps and their outputs are unchanged. The job `rust-format` runs `cargo fmt --all --check`, the job `rust-tests` runs after it (a skipped format job does not hold it back) and tests with line coverage through `cargo llvm-cov`, and on a push to `main` `rust-coverage` commits the coverage to the folder `rust/` of the branch `coverage`; both test jobs have no minimum. A repository opts out with `.rust-tests-off`, or of the format check alone with `.rust-format-off`. In any other repository the three jobs are skipped.
- The README (the `CI` section, a section Rust tests and the capabilities), `guides/adoption-rules.md` (a row Rust tests) and the wiki pages `Home` and `Capabilities` in English, Danish and Bahasa Malaysia describe the jobs and the files `.rust-tests-off` and `.rust-format-off` (MIL-032 task 5).

## [4.15.0] - 2026-12-07

### Added

- `tools/rust_tests_job.py` (MIL-032 task 3, ADR-0026): the script of the Rust jobs. `detect` and `detect-format` decide from a root `Cargo.toml` and the opt-out files `.rust-tests-off` and `.rust-format-off`; `format` runs `cargo fmt --all --check`; `run` installs rustup 1.29.3 (SHA-256 checked), the toolchain of `rust-toolchain.toml` or `rust-toolchain` (default 1.100.1) and `cargo-llvm-cov` 0.9.4, runs the tests with line coverage and writes `coverage.xml`, `coverage.md` and `coverage.svg`; `publish` puts them in the `rust/` folder of the `coverage` branch. No workflow calls it yet.

### Changed

- `require`, `published_sha256` and `file_sha256` moved from `tools/python_tests_job.py` to `tools/coverage_branch.py`, so the Python and Rust scripts share them.

## [4.14.0] - 2026-12-07

### Added

- The scoped `CI` builds and tests every CMake project that enables the tests (MIL-031 task 5, ADR-0025). A fourth step of `secret-scan` runs `tools/cpp_tests_job.py detect` and gives the job output `cpp`; the scan, the other steps and their outputs are unchanged. The job `cpp-tests` runs where the root has a tracked `CMakeLists.txt` that calls `enable_testing()` or `include(CTest)` and no `.cpp-tests-off`, on every pull request and push to `main`, after `secret-scan`, with `contents: read`, a timeout of 30 minutes and the label `ubuntu-latest`: it installs `cmake` 4.5.1 and `gcovr` 8.9 with `pip`, builds a Debug build with `--coverage`, runs `ctest` and is red on a failed build or test or when no test is registered. The job `cpp-coverage` runs only on a push to `main` after green tests, with `contents: write`, and commits `coverage.xml`, `coverage.md` and `coverage.svg` to the folder `cpp/` of the branch `coverage`. Their statuses are `CI / cpp-tests` and `CI / cpp-coverage`; `CD` does not wait for them. A project built with `make` or `meson` is left out with a notice. Credentials: none.
- The README (the `CI` section, a section C and C++ tests and the capabilities), `guides/adoption-rules.md` (a row C and C++ tests) and the wiki pages `Home` and `Capabilities` in English, Danish and Bahasa Malaysia describe the jobs and the file `.cpp-tests-off` (MIL-031 task 5).

## [4.13.0] - 2026-12-07

### Added

- `tools/cpp_tests_job.py`, the script of the C and C++ test jobs (MIL-031 task 3, ADR-0025). It has three commands, `detect`, `run` and `publish`, and no workflow calls it yet; the jobs follow in the next release. `detect` writes the job output `cpp`, true when the root has a tracked `CMakeLists.txt` that calls `enable_testing()` or `include(CTest)` and no `.cpp-tests-off`; a `Makefile` or `meson.build` project is left out with a notice. `run` installs `cmake` 4.5.1 and `gcovr` 8.9 into a virtual environment with `pip`, configures a Debug build outside the repository with `--coverage`, builds, runs `ctest --output-on-failure` (red when no test is registered) and writes `coverage.xml`, `coverage.md` and `coverage.svg` with the line coverage and no minimum. `publish` commits the three files to the folder `cpp/` of the branch `coverage`. Credentials: none.

### Changed

- `tools/coverage_branch.py` now holds `relative_sources`, `tracked_files`, `root_files`, `opt_out_reason`, `first_line` and `write_output`, moved out of `tools/python_tests_job.py`, which keeps the same names; the behaviour of the Python and C# jobs is unchanged.

## [4.12.1] - 2026-12-07

### Fixed

- `tools/python_tests_job.py run` installs the project in editable mode (`uv pip install --editable`), so `python-coverage` no longer fails with "coverage-report has no valid lines" in a project with a `src` layout (MIL-030 task 7, found on `080-dr-semmelweis-handwashing-discovery`). Installed as a copy, the package ran from `site-packages`, outside the `--source=.` that `coverage run` measures, and the report had no lines of the project. Credentials: none.

## [4.12.0] - 2026-12-07

### Added

- The scoped `CI` checks the formatting of every Python repository with tests (MIL-030 task 11, ADR-0024). A second step of `secret-scan` runs `tools/python_tests_job.py detect-format` and gives the job output `python_format`; the scan, the step `detect` and its output `python` are unchanged. The job `python-format` runs where `python-tests` runs, unless the root has `.python-format-off`, on every pull request and push to `main`, with `contents: read`: it runs `ruff format --check .` with ruff 0.17.0 by the repository's own ruff configuration, and is red when a file would change. `python-tests` now needs `python-format` as well as `secret-scan`, so the chain is `secret-scan`, `python-format`, `python-tests`, `python-coverage`; a red format check skips the tests (the status of `python-tests` is then `skipped`) and a skipped one, by `.python-format-off`, does not hold them back. Its status is `CI / python-format`; `CD` does not wait for it. The 22 repositories of `Tirsvad-Udemy-100-days-of-code` that ruff would reformat have `.python-format-off`. Credentials: none.
- The README (the `CI` section, a section Python format check, the workflow table and the capabilities), `guides/adoption-rules.md` (a row Python format check), and the wiki pages `Home` and `Capabilities` in English, Danish and Bahasa Malaysia describe the job and the file `.python-format-off` (MIL-030 task 11).

### Fixed

- The job `csharp-supply-chain` of the scoped `CI` runs on the runner labelled `ubuntu-heavy`, like `csharp-tests` and `csharp-format`. On `ubuntu-latest`, the light runner, it failed in every C# repository: that runner has no ICU library, so the .NET SDK aborted before the restore and the log blamed the lock file.
- `tools/python_tests_job.py run` no longer fails the job `python-tests` in a repository that asks for `--cov` in the pytest `addopts` (MIL-030 task 7, found when reading the jobs back). With pytest-cov installed, pytest-cov measured on its own and `coverage run` was left with no data, so the tests passed and `coverage xml` stopped the job with "No data to report". The command checks whether the project installed pytest-cov and then runs `pytest --no-cov`, which leaves the measuring to `coverage run`; a project without pytest-cov is run as before. Credentials: none.

## [4.11.0] - 2026-12-06

### Added

- The scoped `CI` checks the supply chain of every C# repository (MIL-033 task 5, ADR-0023). A third step of `secret-scan` runs `tools/csharp_tests_job.py detect-supply-chain` and gives the job output `csharp_supply_chain`; the scan and the other steps and outputs are unchanged. The job `csharp-supply-chain` runs in a C# repository whose root has no `.csharp-supply-chain-off` (and no `.csharp-tests-off`), on every pull request and push to `main`, after `secret-scan`, with `contents: read`, a timeout of 20 minutes and the label `ubuntu-latest`: it restores the target in locked mode where a `packages.lock.json` is tracked, scans the direct and transitive packages for known vulnerabilities and is red on a finding or an out-of-date lock file, and it keeps the CycloneDX SBOM as the run artifact `sbom`, also when the scan is red. Its status is `CI / csharp-supply-chain`; `CD` does not wait for it. Credentials: none.
- The README (the `CI` section, a section C# supply chain, the workflow table, the diagram and the capabilities), `guides/adoption-rules.md` (a row C# supply chain and the row CI) and the wiki pages `Home` and `Capabilities` in English, Danish and Bahasa Malaysia describe the job and the file `.csharp-supply-chain-off` (MIL-033 task 6).

## [4.10.0] - 2026-12-06

### Added

- `tools/python_tests_job.py` has two more commands for a Python format check in the scoped `CI` (MIL-030 task 11, ADR-0024). `detect-format` writes the job output `python_format`: `true` in a Python repository with tests, as `detect` finds it, unless the root has `.python-format-off`, whose first line is printed as the reason; `.python-tests-off` turns off both checks. It never fails the step. `format` installs uv as `run` does (the pinned release, checked against its SHA-256) and runs `ruff format --check .` with ruff 0.17.0 through `uv tool run`, by the repository's own ruff configuration or the defaults of ruff, leaving out `framework/` and `shared-scripts/`; it installs neither the project nor its test tools. It is red when a file would change and tells the author to run `ruff format` or to add `.python-format-off`. No workflow calls them yet: the job `python-format` follows in the next minor version. The commands `detect`, `run` and `publish` are unchanged. Credentials: none.

### Changed

- In a C# repository the scoped `CI` runs its jobs in one chain: `secret-scan`, `csharp-format`, `csharp-tests`, `csharp-coverage`. `csharp-tests` now needs `csharp-format` as well as `secret-scan`, so code that is not formatted fails fast and its tests do not run (the status of `csharp-tests` is then `skipped`). When `csharp-format` is skipped, by `.csharp-format-off`, `csharp-tests` still runs; a red `secret-scan` still skips both. The jobs, their commands, statuses and opt-out files are unchanged. The README and the wiki page `Home` in three languages describe the order.

## [4.9.0] - 2026-12-06

### Added

- The scoped `CI` tests every Python repository with tests and keeps its coverage (MIL-030 task 6, ADR-0022). A step of `secret-scan` runs `tools/python_tests_job.py detect` and gives the job output `python`; the scan and the C# steps and outputs are unchanged. The job `python-tests` runs where the root has `pyproject.toml`, `setup.py`, `setup.cfg` or a `requirements*.txt`, a test file is tracked and there is no `.python-tests-off`, on every pull request and push to `main`, with `contents: read`: it installs the project with `uv` and runs `coverage run -m pytest`, and is red on a failed install or test. On a push to `main` the job `python-coverage`, with `contents: write` and running no code of the repository, commits `coverage.xml`, `coverage.md` and `coverage.svg` to the folder `python/` of the branch `coverage`; the C# files in its root are untouched. Their statuses are `CI / python-tests` and `CI / python-coverage`; `CD` does not wait for them. Credentials: none.
- The README (the `CI` section, a section Python tests, the workflow table, the diagram and the capabilities), `guides/adoption-rules.md` (a row Python tests and the row CI), and the wiki pages `Home` and `Capabilities` in English, Danish and Bahasa Malaysia describe the jobs and the file `.python-tests-off` (MIL-030 task 6).

### Changed
- The jobs `csharp-tests` and `csharp-format` of the scoped `CI` run on the runner labelled `ubuntu-heavy` (3 CPUs, 2 GB, one job at a time) instead of `ubuntu-latest`, because a .NET build and its tests do not fit the light runner (1 CPU, 1.5 GB, three jobs at a time). Every other job keeps `ubuntu-latest`, a label of the light runner. The instance must have a runner with the label `ubuntu-heavy`, or the two jobs wait for one.

## [4.8.0] - 2026-12-06

### Added

- `tools/csharp_tests_job.py` has two more commands for the supply-chain checks of a C# repository in the scoped `CI` (MIL-033 task 3, ADR-0023). `detect-supply-chain` writes the job output `csharp_supply_chain`: `true` in a C# repository, as `detect` finds it, unless the root has `.csharp-supply-chain-off`, whose first line is printed as the reason; `.csharp-tests-off` turns it off too, `.csharp-format-off` does not. It never fails the step. `supply-chain` chooses the target and installs the exact .NET SDK as `run` does, restores the target (with `--locked-mode` when a `packages.lock.json` is tracked, else plainly with a notice), writes the CycloneDX 6.3.2 SBOM of the target without its test projects to `RUNNER_TEMP/csharp-supply-chain/bom.json` (`CSHARP_SBOM_DIR` overrides the folder), and runs `dotnet list package --vulnerable --include-transitive` with its JSON report: each vulnerable package is an `::error::` line with the project, framework, package, version, severity and advisory, and the command is red when there is one, because `dotnet list` itself exits 0. No workflow calls them yet: the job `csharp-supply-chain` follows in the next minor version. The other commands are unchanged; `detect-format` now shares its code with `detect-supply-chain`, with the same output. Credentials: none.
- `tools/python_tests_job.py`, the script of the Python test jobs of the scoped `CI` (MIL-030 task 4, ADR-0022, RC-156): `detect` finds a Python project with tests (no `.python-tests-off`), `run` installs `uv` 0.13.13 (checked against its SHA-256), the Python version and the project, runs `coverage run -m pytest` and writes `coverage.xml`, `coverage.md` and `coverage.svg`, and `publish` commits them to the folder `python/` of the branch `coverage`. No job calls it yet.

### Changed

- The publish of the coverage to the branch `coverage`, the summary and the badge moved from `tools/csharp_tests_job.py` into `tools/coverage_branch.py`, shared by every language's test job (MIL-030 task 3, RC-147). The branch may now hold the three coverage files in its root (C#, as before) and in one folder per language (`python/`, `cpp/`, `rust/`); a publish changes only its own three files, and a push rejected because another job published first is retried on top of it. The C# job's command line, output, files, commit author and message are unchanged.

## [4.7.0] - 2026-12-05

### Added

- The scoped `CI` checks the formatting of every C# repository (MIL-029 task 5, ADR-0021). A second step of `secret-scan` runs `tools/csharp_tests_job.py detect-format` and gives the job output `csharp_format`; the scan, the step `detect` and its output `csharp` are unchanged. The job `csharp-format` runs where `csharp-tests` runs, unless the root has `.csharp-format-off`, on every pull request and push to `main`, with `contents: read`: it runs `dotnet format <target> --verify-no-changes` on the target of `csharp-tests` with the exact .NET SDK, by the repository's own `.editorconfig`, and is red when a file would change. Its status is `CI / csharp-format`; `CD` does not wait for it. On 2026-12-05 the three C# repositories of the organisation pass it. Credentials: none.
- The README (the `CI` section, a section C# format check, the workflow table, the diagram and the capabilities), `guides/adoption-rules.md` (a row C# format check), and the wiki pages `Home` and `Capabilities` in English, Danish and Bahasa Malaysia describe the job and the file `.csharp-format-off` (MIL-029 task 6).

## [4.6.0] - 2026-12-05

### Added

- `tools/csharp_tests_job.py` has two more commands for a C# format check in the scoped `CI` (MIL-029 task 3, ADR-0021). `detect-format` writes the job output `csharp_format`: `true` in a C# repository, as `detect` finds it, unless the root has `.csharp-format-off`, whose first line is printed as the reason; `.csharp-tests-off` turns off both. It never fails the step. `format` chooses the target as `run` does (`.csharp-tests-project`, else the only solution or project), installs the exact .NET SDK of `global.json` and runs `dotnet format <target> --verify-no-changes`, which reads the repository's own `.editorconfig`; it is red when a file would change and tells the author to run `dotnet format <target>`. No workflow calls them yet: the job `csharp-format` follows in the next minor version. The commands `detect`, `run` and `publish` are unchanged. Credentials: none.

## [4.5.2] - 2026-12-05

### Fixed

- The job `csharp-coverage` of the scoped `CI` no longer commits to the branch `coverage` when the coverage is unchanged (MIL-028 task 7, ADR-0020 decision step 6). The Cobertura report lists its packages in the order the test projects finish, which differs between runs, so a re-run of the same push on `repo-foundry` made a second commit. `tools/csharp_tests_job.py` now puts the packages of `coverage.xml` in order of name, beside the zeroed timestamp, and keeps the rest of the report as the tool wrote it. Like every scoped job it applies from the release that moves `v4`. Credentials: none.

## [4.5.1] - 2026-12-05

### Fixed

- The job `csharp-tests` of the scoped `CI` installs the .NET and ASP.NET Core runtimes of the target frameworks beside the SDK (MIL-028 task 7, ADR-0020 decision step 2). A repository that pins an SDK of a newer major version than its target frameworks (SDK 11.0.100 for `net10.0` projects) built, but every test host stopped with "You must install or update .NET", so the job was red. `tools/csharp_tests_job.py run` now reads the target frameworks of the tracked `.csproj`, `Directory.Build.props` and `Directory.Build.targets` files and installs, for each `net<x>.<y>` of another major version than the SDK, the latest patch of both runtimes of that channel with the same `dotnet-install.sh`. A repository whose SDK and target frameworks share a major version installs nothing more. Like every scoped job it applies from the release that moves `v4`. Credentials: none.

## [4.5.0] - 2026-12-05

### Added

- The scoped `CI` builds and tests every C# repository with coverage (MIL-028 task 5, ADR-0020). A step of `secret-scan` runs `tools/csharp_tests_job.py detect` and gives the job output `csharp`; the scan and its status are unchanged. The job `csharp-tests` runs in a C# repository on every pull request and push to `main`, with `contents: read`: it builds and tests the solution or project with coverage on the exact .NET SDK, prints the line coverage, and is red when the build or a test fails (no coverage minimum). On a push to `main` the job `csharp-coverage`, the only one with `contents: write`, runs no code of the repository and commits `coverage.xml`, `coverage.md` and `coverage.svg` to the branch `coverage`, or nothing when they did not change. In any other repository both jobs are `skipped`, which satisfies the required pattern, and nothing is installed. The statuses are `CI / csharp-tests` and `CI / csharp-coverage`; `CD` waits for the same four statuses as before. A C# repository whose build or tests fail on the Linux runner now has a red check on its pull requests; it opts out with `.csharp-tests-off`, whose first line gives the reason, and names its target in `.csharp-tests-project` when it has more than one. Like every scoped job it applies from its merge, before the release. The row C# tests of `guides/adoption-rules.md` says when a repository uses the jobs and when it opts out, and the row CI names them. Credentials: no new secret; the run's token pushes the branch `coverage`.
- The README (the `CI` section, a section C# tests, the workflow table and the capabilities), the wiki pages `Home` and `Capabilities` in English, Danish and Bahasa Malaysia, and the MIL-028 row of the project plan describe the two jobs, the files `.csharp-tests-off` and `.csharp-tests-project`, and the branch `coverage` with its badge (MIL-028 task 6). The number of workflows stays eight: the jobs are part of `CI`.

## [4.4.0] - 2026-12-05

### Added

- `tools/csharp_tests_job.py`, the script of the coming C# jobs of the scoped `CI` (ADR-0020, MIL-028): `detect` tells whether a repository is a C# project (a tracked `.sln`, `.slnx` or `.csproj` outside `framework/`, no `.csharp-tests-off`, not only Windows targets); `run` installs the exact .NET SDK (of `global.json`, else 10.0.401) and `dotnet-coverage` 18.12.0, builds and tests the only solution or project (or the one in `.csharp-tests-project`) with coverage, leaves the test assemblies out, and writes `coverage.xml`, `coverage.md` and `coverage.svg`; `publish` commits the three files to the branch `coverage`. No workflow calls it yet. `tools/badges.py` names its default coverage limits once.

### Changed

- The major versions `v1` and `v2` are unsupported from 2026-12-04: they get no fix and no release, security fixes included. Their tags and release pages stay, so a caller pinned to them still runs. `v4` is current and `v3` is still supported. `guides/release-process.md` has a new table of supported major versions, and `guides/upgrading.md` and its wiki pages in three languages say the same.

## [4.3.0] - 2026-12-03

### Added

- The scoped `CI` has a fifth job, `english-comments` (MIL-026 task 5, the amendment of ADR-0019 of 2026-12-03): on every pull request of every repository, after `secret-scan`, it checks the comments the pull request adds with `tools/english_comments_job.py` at `v4` and tells the author in one comment, written with the token of the run. It is report-only: a finding is a warning and the job ends green. Its status is `CI / english-comments (pull_request)`; it does not run on a push, so `CD` waits for the same four statuses as before. A repository opts out with `.english-comments-off` and sets its paths and words with `.english-comments-exclude` and `.english-comments-words`; no caller is needed. Like every scoped job it applies from its merge, before the release. This repository no longer calls the reusable workflow from `validate-workflows.yml`; its exclude moved to `.english-comments-exclude`. The reusable workflow `english-comments.yml` is not changed. The rows CI and English comments of `guides/adoption-rules.md` say when a repository uses the job and when it opts out. Credentials: no new secret; the run's token comments on the pull request.
- `guides/english-comments.md` describes the job `english-comments` of the scoped `CI` beside the reusable workflow (MIL-026 task 7): the job runs on every pull request without a caller and only reports, its three settings files (`.english-comments-off`, `.english-comments-exclude`, `.english-comments-words`) replace the inputs, and a repository calls the reusable workflow only when a finding must fail the run. The README (the `CI` and English comments sections, the workflow table and the capabilities), the wiki pages `Home`, `EnglishComments` and `Capabilities` in English, Danish and Bahasa Malaysia, and the MIL-026 row of the project plan say the same. The number of workflows stays eight: the job is part of `CI`.

### Changed

- `guides/repository-settings.md` sets the required checks of the branch rule as the pattern `TirSystem/git-workflows: *`, as the rules on the host already do, instead of naming the four `CI` checks (MIL-026 task 6). The pattern requires a new `CI` job from its merge, with no change to a rule; the guide says so, and that a repository's own workflows report without the prefix. No branch protection and no script is changed.
- `guides/release-process.md` says the branch protection requires `CI / release-check` with the other `CI` jobs through the pattern `TirSystem/git-workflows: *`, instead of asking to mark it required with "the other three" jobs, which no longer matched the five jobs of `CI` (MIL-026 task 8).

## [4.2.0] - 2026-12-03

### Added

- `tools/english_comments_job.py`, the steps of the coming English comments job of the scoped `CI` (MIL-026 task 4, the amendment of ADR-0019 of 2026-12-03). `install` puts the pinned language detector in a virtual environment; `run` checks the comments a pull request adds with `tools/english_comments.py` and tells the author with `tools/english_comments_report.py`, with the defaults of ADR-0012. A scoped job has no inputs, so the settings are files at the root of the checked repository: `.english-comments-off` (not checked; its first line says why), `.english-comments-exclude` (one path pattern per line) and `.english-comments-words` (one allowed word per line). `ENGLISH_COMMENTS_MODE=report`, the default, turns a finding, a setting error or a failed install into a warning and ends green. Nothing calls the script yet: it is released first so that `v4` has it before a later release adds the job to `ci.yml`. Credentials: no new secret; no token and no source text other than the comment line of a finding is printed.
- `tools/english_comments.py check` takes `--annotation warning` to print its findings as `::warning` instead of `::error`; the default is unchanged.

## [4.1.3] - 2026-11-28

### Fixed

- The milestone sync of a repository without the framework submodule could create duplicate milestones and issues when the git host did not answer (MIL-025). `tools/sync_milestones.py` now clones the framework release `v0.28.0`, whose `sync-project.sh` stops at the first failed request: a lookup that fails no longer reads as "does not exist", and a create or update that the host refuses ends the run instead of going on with the next one. The job was red for a refused request before and stays red; run it again to finish. A repository with its own `framework/` submodule runs its pinned script and gets the fix when it moves that pin to `v0.28.0`.

## [4.1.2] - 2026-11-27

### Fixed

- A manual start of `CD` ended red on a repository without `CHANGELOG.md`: the job `release` failed with `[configuration] Cannot read CHANGELOG.md` (MIL-024). The changelog is the opt-in, so `tools/release.py` now says that there is nothing to release and ends green, before it asks for the token or calls the API. A repository with the file stays red as before, and so does a version or a `CHANGELOG_FILE` named by hand whose changelog is missing.

## [4.1.1] - 2026-11-27

### Fixed

- A manual start of `CD` stopped in `wait-for-ci` with a `TypeError` on a repository whose tip commit has no status, so nothing after it ran and an edited description did not reach the GitHub mirror (MIL-023 task 8). Gitea answers `"statuses": null` for such a commit. `tools/cd_pipeline.py` and `tools/release.py` read it as an empty list: a manual start reports the missing `CI` statuses and goes on, and the release counts the validation run as not reported.

## [4.1.0] - 2026-11-27

### Added

- The job `sync-metadata` of the scoped `cd.yml` reports a repository description outside the length that search engines accept as `::warning::[description]` with its length and the allowed range: at least 21 characters and at most the smaller of `157 - len(name)` and `146 - len(owner/name)` of the GitHub mirror (MIL-023). The run stays green and description and topics are copied as before; a repository without a mirror is checked too. The `CD` row of `guides/adoption-rules.md` names it. Editing a description starts no run: the next push to `main` or a manual start of `CD` copies it (`guides/onboarding.md`). Credentials: no new secret; no token and no description text is printed.

### Changed

- The scoped `ci.yml` and `cd.yml` fetch their scripts at the major tag `v4` instead of `v3`. The job `sync-metadata` no longer passes `PAT_FOR_GITHUB`: the script of `v4` reads only `TOKEN_FOR_GITHUB_REPO`.

### Fixed

- Installing numpy took minutes on a job image with Python 3.14, because numpy 2.1.3 has no wheel for it and pip compiled it. `english-comments.yml` and `tests/requirements.txt` now take numpy 2.1.3 below Python 3.11 and 2.4.6 from 3.11. The input `numpy-version` defaults to empty, which picks between the two; a version a caller sets is used as before.
- The documentation and the comments said that the daily schedule of the scoped `cd.yml` runs it. It never did: Gitea does not support `schedule` in a scoped workflow. What no push published needs a manual start of `CD` (MIL-023). The trigger stays declared and nothing behaves differently.

## [4.0.0] - 2026-11-22

### Breaking

- The six scoped workflows (`validate.yml`, `opengrep.yml`, `release.yml`, `sync-milestones.yml`, `publish-wiki-pages.yml` and `sync-github-metadata.yml`) are removed and replaced by two: `ci.yml` (`CI`: `secret-scan`, then `validate`, `opengrep` and `release-check`) and `cd.yml` (`CD`: `changes`, `wait-for-ci`, then `release`, `sync-milestones`, `publish-wiki` and `sync-metadata`, each for its own paths) ([ADR-0019](docs/adr/adr-0019-ci-and-cd-scoped-workflows.md)). Scoped files are read live from `main`, so this reaches every repository of the organization at once. **The names of the status checks change**, and a branch rule that requires an old name by name waits for a check that no longer runs: `TirSystem/git-workflows: Validate / *` becomes `TirSystem/git-workflows: CI / validate (pull_request)`, `OpenGrep / *` becomes `CI / opengrep (pull_request)`, `Release / *` becomes `CI / release-check (pull_request)` (the pull request check of the changelog), and `CI / secret-scan (pull_request)` is new; `Publish wiki`, `Sync GitHub mirror metadata` and `Publish accepted milestones` become `CD / publish-wiki`, `CD / sync-metadata` and `CD / sync-milestones`, which are never required. A rule that requires `TirSystem/git-workflows: *` needs no change. To migrate, run `python tools/migrate_required_checks.py add` (a dry run; `--apply` changes) before the release and `python tools/migrate_required_checks.py remove` after it ([guide](guides/upgrading.md)). The behaviour, the scripts, the secrets and the opt-ins of every job are those of the workflow it replaces. `tools/release.py` waits for `CI / validate (push)` instead of `Validate / validate (push)`; in `CD` the job `wait-for-ci` does the waiting (600 seconds by default, the repository variable `CD_CI_WAIT_SECONDS` sets it) and a manual start of `CD` runs every job, with the milestone sync as a dry run unless `dry_run` is set to false. The scripts of both files are fetched at `v3` until a follow-up moves them to `v4`.
- The job `sync-metadata` of the scoped `cd.yml` (earlier `sync-github-metadata.yml`) reads the GitHub token from the secret `TOKEN_FOR_GITHUB_REPO` instead of `PAT_FOR_GITHUB`, with no fallback; a run without the new secret stops with `[configuration] TOKEN_FOR_GITHUB_REPO is missing or empty.` The name follows the framework template (`framework/templates/.env.example`, v0.25.0), where every token is `TOKEN_FOR_<HOST>_<USE>`. To migrate, create `TOKEN_FOR_GITHUB_REPO` in the organization settings (a new token is advised), run the workflow, then delete `PAT_FOR_GITHUB`. Until this release `cd.yml` on `main` also passes `PAT_FOR_GITHUB`, because the script it fetches at `v3` still reads that name; the release removes that line (MIL-022 task 7).

### Added

- The scoped workflow `ci.yml` (`CI`) starts with a credential scan: `secret-scan` runs a pinned Gitleaks release (`tools/secret_scan.py`, its SHA-256 checked), reads what a change adds, prints no value and, when it finds a credential, skips the three jobs after it; a finding is accepted in `.gitleaks-baseline.json` or `.gitleaksignore`. The scoped workflow `cd.yml` (`CD`) is the publishing half (`tools/cd_pipeline.py`).
- `tools/migrate_required_checks.py` moves the required status checks of the branch rules from the names of the six old scoped workflows (`Validate / *`, `OpenGrep / *`, `Release / *`) to the `CI / ...` names of `ci.yml`: a dry run by default, the phase `add` now (the new names next to the old) and the phase `remove` after the release of 4.0.0, `--apply` to change; rules with a wildcard or with status checks off are left alone (`guides/upgrading.md`, `guides/repository-settings.md`).

## [3.5.0] - 2026-11-21

### Added

- `tools/cd_pipeline.py`, the steps of the scoped `cd.yml` (ADR-0019, MIL-021): `changes` decides from the files a push changed which of the CD jobs run, and `wait` polls the commit status until the four `CI` statuses of the commit are green (a red one stops at once; a pending one stops after the wait, 600 seconds by default; a missing one stops a push but not a schedule or a manual start). Nothing calls it yet: the workflow that does follows in a later release, so no repository changes behaviour with this one. Credentials: it reads no secret; the token of the run is optional and never printed.

## [3.4.0] - 2026-11-21

### Added

- `tools/secret_scan.py`, the steps of the credential scan of the scoped `ci.yml` (ADR-0019, MIL-021): it downloads the pinned Gitleaks 8.30.1 release, checks its SHA-256, scans the commits a pull request or a push adds (the whole history on a manual start), prints each finding as rule, file and line without its value, and fails when there is one; findings accepted in `.gitleaks-baseline.json` are skipped. Nothing calls it yet: the workflow that does follows in a later release, so no repository changes behaviour with this one. Credentials: no secret is read, and no value is printed, put on a command line or kept.

### Fixed

- The scoped `sync-github-metadata.yml` on `main` passed only `TOKEN_FOR_GITHUB_REPO`, while the script it fetches at `v3` reads `PAT_FOR_GITHUB`, so every metadata run stopped with `[configuration] PAT_FOR_GITHUB is missing or empty.` It passes both organization secrets until 4.0.0 (MIL-022 task 7). Credentials: no token is added, changed or printed; the workflow reads one more existing secret.

## [3.3.6] - 2026-11-20

### Fixed

- The publish step of the scoped `sync-milestones.yml` failed with `SSL routines::wrong version number` on a runner that reaches the instance over plain `http` (`http://gitea:3000`): `sync-project.sh` of the framework built the API base as `https://<host>/api/v1`. `FRAMEWORK_TAG` in `tools/sync_milestones.py` is now `v0.24.5`, whose `sync-project.sh` takes the API base from `GITHUB_SERVER_URL` (ADR-0018: the tag moves only in a release of this repository).

## [3.3.5] - 2026-11-20

### Fixed

- The scoped `sync-milestones.yml` brought the runner down with `fork: retry: Resource temporarily unavailable`: the framework release it cloned (`v0.20.1`) started two processes for every review record for every milestone, about 4,700 in this repository. `FRAMEWORK_TAG` in `tools/sync_milestones.py` is now `v0.24.4`, whose `milestone-state.sh` makes one `grep` per milestone (ADR-0018: the tag moves only in a release of this repository).

## [3.3.4] - 2026-11-19

### Fixed

- The scoped `sync-milestones.yml` failed at the framework clone with a connection timeout to `git.tirsystem.com:443`, because a job container cannot reach the public host name. `tools/sync_milestones.py` now clones the framework (and rewrites the SSH submodule address) from `GITHUB_SERVER_URL`, the address the runner itself uses, and falls back to the public name when it is not set.

## [3.3.3] - 2026-11-10

### Fixed

- The scoped `sync-milestones.yml` failed in a repository without the framework submodule in the checkout (this one included) with exit code 141: it cloned the framework release `v0.18.0`, whose `sync-project.sh --accepted-only` fails when a milestone or review file is larger than a pipe buffer. `FRAMEWORK_TAG` in `tools/sync_milestones.py` is now `v0.20.1`, which has the fix (ADR-0018: the tag moves only in a release of this repository).

## [3.3.2] - 2026-11-09

### Fixed

- The scoped `opengrep.yml` scan of 3.3.1 failed in every repository with findings it made itself: the filtered rule files are copied to `.opengrep/selected-rules` inside the repository, and OpenGrep scanned those YAML files as source, so the run showed about a thousand findings in them and failed on the ones of severity `ERROR`. `tools/opengrep_scan.py` now passes `--exclude` for the home directory when it is inside the repository, so only the files of the repository are scanned. 3.3.1 should not be used; the major tag `v3` points to 3.3.2.

## [3.3.1] - 2026-11-09

### Fixed

- The scoped `opengrep.yml` scan is faster on a runner with few cores: `tools/opengrep_scan.py` copies only the rule files of the pinned rules that apply to a language the repository has (a rule that is generic, of an unknown language or unreadable is always kept, and the `generic` directory is used whole) and passes that copy to OpenGrep, instead of all twelve rule directories. The findings are the same on the repositories compared, and the script prints how many rule files it kept and skipped per directory (ADR-0015, MIL-016 task 8).

## [3.3.0] - 2026-11-06

### Added

- The scoped `release.yml` starts on a push to the default branch that changes `CHANGELOG.md` (ADR-0017, amended by MIL-020): the version is the newest numbered entry, and if its tag does not exist the workflow creates the tag, the release page and, from 1.0.0, moves the major tag, with no run started by hand. A newest entry whose tag exists ends green with nothing written, so an edit of the changelog that adds no entry is safe. The release waits up to ten minutes (`RELEASE_VALIDATION_WAIT_SECONDS`) for the green `Validate / validate (push)` of the same commit, which starts at the same time; a red status stops it at once. A push whose commit is no longer the tip of the default branch is skipped, because the newer commit has its own run. Starting the workflow by hand stays possible, to retry a failed release.

## [3.2.0] - 2026-11-06

### Changed

- The scoped workflow `release.yml` has no form when it is started by hand: the
  version to release is the newest numbered entry of `CHANGELOG.md`, and a
  manual run releases it after the checks. The inputs `version` and `dry_run`
  are removed; the changelog check of a pull request replaces the dry run.

## [3.1.0] - 2026-11-05

### Added

- `release.yml` also runs on a pull request as a check that writes nothing and needs no secret: the changelog follows the convention (`changelog.py check`). The status is `Release / release (pull_request)`, usable as a required check of the default branch; a repository without `CHANGELOG.md` ends green. The rule is in `guides/adoption-rules.md`, the steps in `guides/release-process.md`.

### Fixed

- The scoped `release.yml` finds the status `Validate / validate (push)` in a repository that runs the scoped `validate.yml`: Gitea reports it as `<owner>/<repository>: Validate / validate (push)`, and the script compared the bare name, so the run ended with "No validation run ... was found" on a green commit.

## [3.0.0] - 2026-10-29

### Breaking

- The reusable workflow `.gitea/workflows/publish-wiki-pages.yml` and this repository's own caller `publish-own-wiki.yml` are removed and replaced by the scoped workflow `.gitea/scoped_workflows/publish-wiki-pages.yml` (ADR-0013): it runs in every repository of an organization and a repository opts in by having `docs/wiki/`. A caller must delete its call to `publish-wiki-pages.yml@v2`, or the wiki is published twice. `v2` stays at the last 2.x release, so a caller still pinned at `@v2` keeps working.
- The repository is `TirSystem/git-workflows`; callers and scripts that name the old repository `TirSystem/github-action` must use the new name.
- The scoped workflows fetch their scripts from this repository at the major tag `v3`.
- The workflow `.gitea/workflows/release.yml` is removed and replaced by the scoped workflow `.gitea/scoped_workflows/release.yml` (ADR-0017). The secret `TOKEN_FOR_GITEA_RELEASE` (a Gitea token, scope `write:repository`, a dedicated user) is required, stored as an organization secret, with no fallback to the token of the run; a run without it ends as `[configuration]`. Callers start the workflow by hand with `version` and `dry_run` (default `true`). The guide is `guides/credentials.md` (new section) and `guides/release-process.md`.
- The Gitea secrets follow `TOKEN_FOR_<host>_<purpose>`: the scoped workflow `sync-github-metadata.yml` reads `TOKEN_FOR_GITEA_REPO` (it was `TOKEN_FOR_GITEA`), and the workflow `sync-milestones.yml` of this repository reads `TOKEN_FOR_GITEA_ISSUES`. Store the new secret in each organization before the next release; a run without it fails with `TOKEN_FOR_GITEA_REPO is missing or empty.` `TOKEN_FOR_GITEA_WIKI` and `TOKEN_FOR_GITEA_RELEASE` are unchanged.
- `sync-milestones.yml` checks out the project and the private framework submodule with `TOKEN_FOR_GITEA_REPO` (read on repositories) and publishes with `TOKEN_FOR_GITEA_ISSUES` (issues and milestones only). The first version of this rename used the narrow token for the checkout too, and the run ended with `403 Forbidden` on the submodule.
- The workflow `.gitea/workflows/sync-milestones.yml` is removed and replaced by the scoped workflow `.gitea/scoped_workflows/sync-milestones.yml` (ADR-0018). A repository that keeps a copy must delete it, or it publishes twice. The secrets are the organization secrets `TOKEN_FOR_GITEA_REPO` (read the repositories) and `TOKEN_FOR_GITEA_ISSUES` (publish), with no fallback to an older name; a run without either ends as `[configuration]`. A repository opts in by having `docs/milestones/`; one without it ends green. The guide is `guides/sync-milestones.md`.

### Changed

- The wiki of this repository follows the shared sidebar and page names (ADR-0014): translated pages are `<Page>-da` and `<Page>-ms` instead of `<Page>.da` and `<Page>.ms`, and `_Sidebar` has one English page list, `Related` and `Languages` last. The old pages stay on the wiki until they are deleted by hand.

### Added

- `sync-milestones.yml`, a scoped workflow that publishes the accepted milestones of any repository that has `docs/milestones/` as Gitea Milestones and Issues (ADR-0018): the framework scripts come from the project's `framework/` submodule or from a pinned framework release, and the log prints which; a push to the default branch that changes `docs/milestones/**` or `docs/sqa/reviews/**` publishes only milestones that are Accepted with a Go review, a manual run is a dry run unless `dry_run` is switched off, and nothing is closed or deleted. Its rule is in the [adoption rules](guides/adoption-rules.md#publish-accepted-milestones); the guide is `guides/sync-milestones.md`.
- The scoped `release.yml` reads both changelog formats (`## [1.2.0] - 2026-10-21` and `## 0.18.0 (2026-10-28)`, with `## Unreleased` or `## [Unreleased]`), reads the default branch from the API instead of assuming `main`, requires the status `Validate / validate (push)`, and makes no major tag for a `0.x` release (the major tag `vN` exists from 1.0.0). The adoption rule is in `guides/adoption-rules.md`.
- `opengrep.yml`, a scoped workflow that scans every repository with OpenGrep v1.33.0 (LGPL-2.1, a fork of Semgrep CE) and a pinned checkout of `opengrep/opengrep-rules`, without a login (ADR-0015): a finding of severity `ERROR` fails the run, the others are listed, and a repository where no tracked file is scanned is skipped. The script is `tools/opengrep_scan.py`; the guide is `guides/opengrep.md`, and its adoption rule is in `guides/adoption-rules.md`.
- `validate.yml`, a scoped workflow that checks the workflow files and the tracked shell scripts of every repository (ADR-0016): the criteria of `QC-WF-001` a script can decide (`WF-1`, `WF-2`, `WF-3`, `WF-5`, `WF-7`, `WF-8`, `WF-9`, `WF-10`, `WF-14`, `WF-20`) plus shellcheck 0.10.0.1 and shfmt 3.11.0.2; an error fails the run, `WF-5` is a warning, and a repository with nothing to check is green. The status is `Validate / validate (<event>)`. The script is `tools/validate_repo.py`; the guide is `guides/validate.md`, and its adoption rule is in `guides/adoption-rules.md`.
- `tools/gitea_cleanup.py`: a script that a person runs to delete the wiki pages a rename leaves behind (`<Page>.<code>` once `<Page>-<code>` exists), old release pages (the tags stay) and a local branch. It is a dry run unless `--apply` is given.

- The [adoption rules](guides/adoption-rules.md): for each workflow, when a repository uses it in SQA and QC. A new workflow adds its rule in the same pull request (`AGENTS.md`).

## [2.2.0] - 2026-10-21

### Added

- `english-comments.yml`, a reusable workflow that judges the language of the comments and docstrings a pull request adds, fails the run when one is not English and writes one comment on the pull request that mentions the author (ADR-0012), with the scripts `tools/english_comments.py` and `tools/english_comments_report.py`, the guide `guides/english-comments.md` and wiki pages in three languages. The scanner of `tools/count_loc.py` can return the text of the comments it finds.
- `actions/connect-wireguard`, a composite action that brings a WireGuard tunnel up on a Gitea Actions runner for a deployment, with the guide `guides/vpn-wireguard.md`. Experimental.
- `actions/connect-tailscale`, a composite action for Gitea Actions that joins a Tailscale network for a deployment (the Gitea counterpart of the marketplace action `tailscale/github-action`), with the guide `guides/vpn-tailscale.md`. Experimental.

## [2.1.1] - 2026-10-14

### Fixed

- `code-metrics.yml` could not be called as documented. Its guide, header
  comment and `tools-ref` default named `v1`, which has neither the workflow nor
  `tools/code-metrics.sh`: a call at `@v1` created no run, and a call at `@v2`
  with the defaults failed in "Validate the inputs" (exit 127). The default
  `tools-ref` of `code-metrics.yml`, `quality-checks.yml`,
  `quality-checks-cpp.yml`, `quality-checks-csharp.yml` and
  `publish-wiki-pages.yml` is now the current major (`v2`), defined once in
  `MAJOR_TAG`, and a test fails when a default differs from it or names a tag
  without the script. The guides, README and wiki pages call
  `code-metrics.yml` at `@v2`.

## [2.1.0] - 2026-10-14

### Added

- The reusable workflow `code-metrics.yml` (ADR-0010, MIL-010). It counts the
  code files and the lines of code (without comment and blank lines) of a
  repository, reads a Cobertura XML coverage report that the caller uploads as an
  artifact, and commits three SVG badges (code files, lines of code, coverage) to
  a `badges` branch. It needs `contents: write` and no secret; the inputs are
  `working-directory`, `exclude`, `coverage-report`, `coverage-artifact`,
  `coverage-warn`, `coverage-good`, `badges-branch` and `tools-ref`. See
  `guides/code-metrics.md`.

## [2.0.0] - 2026-10-14

### Breaking

- The scoped workflow `publish-wiki.yml` and the `wiki/.publish` marker are
  removed (ADR-0009, MIL-009). A repository publishes its wiki by calling the
  reusable workflow `publish-wiki-pages.yml`; one that still has the marker no
  longer publishes. The seven repositories that used the scoped workflow on
  2026-10-13 have a caller (checked on 2026-10-14). A repository that has
  `wiki/.publish` moves `wiki/` to `docs/wiki/`, copies
  `templates/ci/publish-wiki.yml` of the SQA and QC framework (0.7.0 or later)
  to `.gitea/workflows/publish-wiki.yml` and removes the marker.
- `tools/publish_wiki.py` requires `WIKI_PRUNE` (`true` or `false`) and no longer
  reads a marker; `WIKI_DIR` defaults to `docs/wiki`.

### Changed

- The README, the onboarding, troubleshooting and upgrading guides and the
  wiki pages (English, Danish, Bahasa Malaysia) no longer describe the scoped
  workflow or the marker.
- ADR-0004 is `Superseded by ADR-0009`.
- Callers of `quality-checks.yml`, `quality-checks-cpp.yml`,
  `quality-checks-csharp.yml`, `release.yml` and `publish-wiki-pages.yml` need no
  change; `v1` stays at 1.2.2 and `v2` is the new moving major tag.

## [1.2.2] - 2026-10-13

### Added

- Reusable workflow `publish-wiki-pages.yml` (ADR-0009): publishes the Markdown
  pages of a folder to the wiki of the calling repository. The call is the
  opt-in and no `wiki/.publish` marker is read. Inputs: `wiki_dir` (default
  `docs/wiki`), `prune` (`"true"` deletes wiki pages that are not in the folder,
  default `"false"`) and `tools-ref` (default `v1`); the secret
  `TOKEN_FOR_GITEA_WIKI` is declared by the workflow and passed by the caller,
  with no fallback to another token. A missing folder is a configuration error,
  and an empty folder never deletes pages. A caller template is
  `templates/ci/publish-wiki.yml` of the SQA and QC framework.
- Environment variable `WIKI_PRUNE` of `tools/publish_wiki.py`: when it is set the
  marker is not read. Without it the script behaves as before, so the scoped
  workflow is unchanged.

### Changed

- The scoped workflow `publish-wiki.yml` is deprecated. It still publishes the
  eight repositories that have `wiki/.publish` (checked on 2026-10-13) and is not
  removed in this release; it is removed, with their migration, in a later major
  release.
- The wiki of this repository moves from `wiki/` to `docs/wiki/` and is published
  through the new workflow by `publish-own-wiki.yml`. `tools/build_wiki.py`
  writes to `docs/wiki/`. No change for callers of the other workflows.
- The onboarding, credentials and troubleshooting guides and their wiki pages
  (English, Danish, Bahasa Malaysia) describe the caller, `docs/wiki/`, the
  `prune` and `wiki_dir` inputs and the two new error messages.
- Release type: this is a patch release by the owner's decision (S01, MIL-008),
  although ADR-0006 classes a new workflow as minor. Nothing is removed or
  renamed, so no caller breaks.

## [1.2.1] - 2026-10-13

### Changed

- The C++ and C# guides and their wiki pages say that `clang-tidy` and `dotnet` print
  absolute paths in the workspace of the runner (found in the adoption check,
  MIL-007 task 7).

## [1.2.0] - 2026-10-13

### Added

- Reusable workflow `quality-checks-cpp.yml` (ADR-0008): `clang-format --dry-run
  -Werror` and `clang-tidy` on the tracked C and C++ files, at exact versions
  (inputs `clang-format-version`, `clang-tidy-version`), with the inputs
  `working-directory`, `std`, `compile-commands-dir` and `tools-ref`. The
  repository needs a `.clang-format`; without a `.clang-tidy` the checks
  `clang-diagnostic-*` and `clang-analyzer-*` run, and every clang-tidy finding
  is an error (`--warnings-as-errors=*`).
- Reusable workflow `quality-checks-csharp.yml` (ADR-0008): `dotnet format
  --verify-no-changes` and `dotnet build -warnaserror` on an exact .NET SDK 10
  or later (input `dotnet-sdk-version`, default `10.0.401`), with the inputs
  `working-directory`, `project` and `tools-ref`.

## [1.1.1] - 2026-10-13

### Changed

- Every job has a `timeout-minutes` (5 to 15), so a hung step no longer holds a
  runner for the host's default limit.
- `actions/checkout` is referenced by the exact tag `v4.2.2` instead of the
  moving tag `v4`. No change for callers.
- The framework pin moves from `v0.5.2` to `v0.6.2`, and the two long `run:`
  blocks of this repository's own `sync-milestones.yml` call
  `framework/scripts/ci-publish-milestones.sh`. No change for callers of the
  shared workflows.
- The onboarding guide and its wiki pages (English, Danish, Bahasa Malaysia) say
  that a hyphen in a file name is a space in the page name, and how to link to
  it.

### Fixed

- `publish-wiki` sends a page title with spaces instead of hyphens. Gitea keeps a
  hyphen in a title literal and stored `Home-da` as `Home-da.-.md`, addressed as
  `Home%2Dda`, so links to `Home-da` led to the page list. A new page is now
  stored as `Home-da.md` and addressed as `Home-da`. Pages already created with
  the old title must be deleted by hand (the publisher does not prune them).

## [1.1.0] - 2026-10-11

### Added

- Input `tools-ref` of `quality-checks.yml` (default `v1`): the tag or branch from
  which the workflow fetches its script `tools/quality-checks.sh`.

### Changed

- `quality-checks.yml` runs the script file `tools/quality-checks.sh` instead of
  embedding about 100 lines of shell; the checks, messages and results are the
  same.

## [1.0.1] - 2026-10-11

### Changed

- Sync GitHub mirror metadata: a repository without a GitHub push mirror still
  succeeds, and the log now ends with the line `Skipped`.
- The scoped workflows fetch their scripts at the tag `v1` instead of `main`,
  so a merge to `main` reaches consumers only when it is released.

## [1.0.0] - 2026-10-10

First release. The reusable workflow can be pinned at `v1` or `v1.0.0`. The
scoped workflows are delivered by the instance from `main` and cannot be pinned.

### Added

- Workflow `release.yml`: started by hand with a version, it releases only the
  tip of `main` whose validation run is green and whose changelog entry exists,
  creates the version tag, the release page and the major tag, and does nothing
  but check until `dry_run` is set to `false`.
- Scoped workflow `sync-github-metadata.yml`: copies the description and topics
  of a Gitea repository to its GitHub push mirror on every push to `main`, by
  hand and daily at 03:17 UTC. A repository without a GitHub mirror is skipped
  successfully.
- A credential preflight before any change, and failure messages that name
  their category (`configuration`, `credentials`, `permissions`, `api`).
- Scoped workflow `publish-wiki.yml`: publishes `wiki/` to the repository wiki
  when a repository has opted in with `wiki/.publish`; the word `prune` in that
  file also deletes pages that are not in `wiki/`.
- Reusable workflow `quality-checks.yml`: `ruff`, `mypy --strict`, `shellcheck`
  and `shfmt` on the tracked Python and shell files, with the inputs
  `languages`, `working-directory` and one pinned version per tool.
- Guides for onboarding a repository, workflow credentials, troubleshooting,
  reading quality-check results and releasing, and the same pages on the wiki in
  English, Danish and Bahasa Malaysia.

### Changed

- The scripts of the scoped workflows are files under `tools/`, fetched by a
  checkout of this repository, instead of Python embedded in the YAML.
- Secrets hold the bare token as clear text: `TOKEN_FOR_GITEA`,
  `PAT_FOR_GITHUB` and `TOKEN_FOR_GITEA_WIKI`. They replace the JSON secret
  `CREDENTIALS_FOR_GITHUB`, which is no longer read.

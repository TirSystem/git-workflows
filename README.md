# 🚀 TirSystem GitHub Actions

A collection of reusable Gitea Actions workflows for DevOps professionals and software engineers working on TirSystem projects.

## 📚 Table of Contents

- [Overview](#-overview)
- [Workflows](#-workflows)
- [Requirements](#-requirements)
- [Setup](#-setup)
- [Run](#-run)
- [Tests](#-tests)
- [License](#-license)
- [Links](#-links)

## 🧭 Overview

This repository is the central collection of reusable automation for TirSystem repositories. The primary repository lives at `git.tirsystem.com` (Gitea) and is push-mirrored to GitHub.

It contains eight workflows: the scoped `CI` (a credential scan first, then the validation of the workflow files, an OpenGrep scan, the changelog check, a report of the comments that are not in English and, in a C# repository, the build and tests with coverage and the format check, and in a Python repository with tests, the tests with coverage) and the scoped `CD` (the release, the publishing of accepted milestones, the wiki pages and the description and topics of the GitHub mirror, each only for its own paths), the reusable shared quality checks for Python and shell, for C and C++ and for C#, code metrics and coverage badges, a check that comments are in English, and the repository's own validation. They are listed with their purpose and a diagram under [Workflows](#-workflows).

## 🔧 Workflows

When a repository should use each workflow in its SQA and QC is set out in the [adoption rules](guides/adoption-rules.md).

Eight workflows live in this repository. A **scoped** workflow is delivered by the instance to every repository of the TirSystem organizations and needs nothing in the repository; a **reusable** workflow is called by a repository with `uses:`; the others run only here. The diagrams are PlantUML source.

| Workflow | File | Kind | Starts on | Purpose |
| --- | --- | --- | --- | --- |
| CI | [`ci.yml`](.gitea/scoped_workflows/ci.yml) | Scoped | pull request, push to `main`, manual | The checking half of the pipeline: `secret-scan` first (Gitleaks, a finding fails the run and skips the rest), then `detect` (which languages the repository uses) beside `validate`, `opengrep`, `release-check` and, on a pull request, `english-comments` (report-only) and `framework-checks` (the framework's checks of workflows, security baseline and review records, ADR-0028) side by side; in a C# repository `csharp-tests` builds and tests with coverage, and on a push to `main` `csharp-coverage` commits the result to the branch `coverage` (ADR-0020), `csharp-format` checks the formatting with `dotnet format` (ADR-0021), and `csharp-supply-chain` checks the packages and keeps the software bill of materials (ADR-0023); in a Python repository `python-supply-chain` does the same with pip-audit (ADR-0027); in a Python repository with tests `python-format` checks the formatting with ruff (ADR-0024), then `python-tests` installs it and runs the tests with coverage, and on a push to `main` `python-coverage` commits the result to the folder `python/` of the branch `coverage` (ADR-0022); in a CMake repository that enables the tests `cpp-tests` builds and tests with coverage, and on a push to `main` `cpp-coverage` commits the result to the folder `cpp/` of the branch `coverage` (ADR-0025); in a Rust repository with a root `Cargo.toml` `rust-format` checks the formatting with `cargo fmt` and `rust-tests` builds and tests with coverage, and on a push to `main` `rust-coverage` commits the result to the folder `rust/` of the branch `coverage` (ADR-0026); the statuses are `CI / <job> (<event>)`. They replace the six scoped workflows of the versions before 4.0.0 (ADR-0019) |
| CD | [`cd.yml`](.gitea/scoped_workflows/cd.yml) | Scoped | push to `main`, manual (a dry run by default) | The publishing half of the pipeline: `changes` reads the paths of the push, `wait-for-ci` waits for the five `CI` statuses of the commit, then `release`, `sync-milestones`, `publish-wiki` and `sync-metadata` run for their own paths. The statuses are `CD / <job> (<event>)`. They replace the six scoped workflows of the versions before 4.0.0 (ADR-0019) |
| Quality checks | [`quality-checks.yml`](.gitea/workflows/quality-checks.yml) | Reusable (`workflow_call`) | a call from another repository | Runs ruff, mypy, shellcheck and shfmt on the tracked files and changes nothing |
| Quality checks C++ | [`quality-checks-cpp.yml`](.gitea/workflows/quality-checks-cpp.yml) | Reusable (`workflow_call`) | a call from another repository | Runs clang-format and clang-tidy at exact versions on the tracked C and C++ files and changes nothing |
| Quality checks C# | [`quality-checks-csharp.yml`](.gitea/workflows/quality-checks-csharp.yml) | Reusable (`workflow_call`) | a call from another repository | Runs `dotnet format` and `dotnet build` on an exact .NET SDK 10 or later and changes nothing |
| Code metrics | [`code-metrics.yml`](.gitea/workflows/code-metrics.yml) | Reusable (`workflow_call`) | a call from another repository | Counts the code files and the lines of code (without comment and blank lines), reads a Cobertura coverage report and commits three SVG badges to a `badges` branch |
| English comments | [`english-comments.yml`](.gitea/workflows/english-comments.yml) | Reusable (`workflow_call`) | a call from another repository, on a pull request | Judges the language of the comments and docstrings a pull request adds, fails the run when one is not English and writes one comment on the pull request that mentions the author. The job `english-comments` of `CI` reports the same without a caller |
| Validate workflows | [`validate-workflows.yml`](.gitea/workflows/validate-workflows.yml) | This repository only | pull request, push to `main`, manual | Parses every workflow and runs the offline tests |

### ✅ Quality checks

A reusable workflow for Python and shell, called with `uses: TirSystem/git-workflows/.gitea/workflows/quality-checks.yml@v1` (see the [guide](guides/quality-checks.md)).

#### 🔀 Workflow

```plantuml
@startuml
title Shared quality checks (reusable workflow)

autonumber

actor "Calling repository\nuses: ...quality-checks.yml@v1" as Caller
participant "Gitea Actions\nquality-checks" as Workflow
participant "PyPI" as PyPI

Caller -> Workflow: workflow_call with languages,\nworking-directory and tool versions
activate Workflow

Workflow -> Workflow: Validate the inputs
alt languages or working-directory is invalid
  Workflow --> Caller: Fail with [configuration]
end

Workflow -> Workflow: Check out the calling repository
Workflow -> PyPI: Install the pinned tools in a virtual environment\n(ruff, mypy, shellcheck-py, shfmt-py as selected)
PyPI --> Workflow: Tools installed

loop for each selected language
  Workflow -> Workflow: List tracked files
  alt no files of that language
    Workflow -> Workflow: Notice: nothing was checked
  else
    Workflow -> Workflow: Run every tool and record PASS or FAIL
  end
end

alt any tool failed
  Workflow --> Caller: Fail and list the failed tools
else
  Workflow --> Caller: All selected checks passed
end
deactivate Workflow
@enduml
```

### 🧱 Quality checks C++

A reusable workflow for C and C++, called with `uses: TirSystem/git-workflows/.gitea/workflows/quality-checks-cpp.yml@v1` (ADR-0008). The repository needs a `.clang-format`; a `.clang-tidy` and a compile database are optional.

#### 🔀 Workflow

```plantuml
@startuml
title Shared quality checks for C and C++ (reusable workflow)

autonumber

actor "Calling repository\nuses: ...quality-checks-cpp.yml@v1" as Caller
participant "Gitea Actions\nquality-checks-cpp" as Workflow
participant "PyPI" as PyPI

Caller -> Workflow: workflow_call with working-directory, std,\ncompile-commands-dir and tool versions
activate Workflow

Workflow -> Workflow: Check out the caller and the shared script
Workflow -> Workflow: Validate the inputs
alt an input is invalid or a version is not exact
  Workflow --> Caller: Fail with [configuration]
end

Workflow -> PyPI: Install clang-format and clang-tidy at the exact versions
PyPI --> Workflow: Tools installed

alt no C or C++ file is tracked
  Workflow --> Caller: Notice: nothing was checked, pass
else no .clang-format, or compile-commands-dir\nwithout compile_commands.json
  Workflow --> Caller: Fail with [configuration]
else
  Workflow -> Workflow: clang-format --dry-run -Werror on all files
  Workflow -> Workflow: clang-tidy on the C++ files (-std=std)\nand on the C files (or with the compile database)
  alt any tool failed
    Workflow --> Caller: Fail with tool, file and line in the log
  else
    Workflow --> Caller: All selected checks passed
  end
end
deactivate Workflow
@enduml
```

### 🟣 Quality checks C#

A reusable workflow for C#, called with `uses: TirSystem/git-workflows/.gitea/workflows/quality-checks-csharp.yml@v1` (ADR-0008). It installs the exact .NET SDK given by `dotnet-sdk-version` (10 or later) and needs the network for the package restore.

#### 🔀 Workflow

```plantuml
@startuml
title Shared quality checks for C# (reusable workflow)

autonumber

actor "Calling repository\nuses: ...quality-checks-csharp.yml@v1" as Caller
participant "Gitea Actions\nquality-checks-csharp" as Workflow
participant "dot.net\n(dotnet-install.sh)" as DotNet

Caller -> Workflow: workflow_call with working-directory,\nproject and dotnet-sdk-version
activate Workflow

Workflow -> Workflow: Check out the caller and the shared script
Workflow -> Workflow: Validate the inputs
alt an input is invalid or the SDK is not an exact\nstable version 10 or later
  Workflow --> Caller: Fail with [configuration]
end

Workflow -> DotNet: Install the exact .NET SDK version
DotNet --> Workflow: SDK installed

alt no C# file is tracked
  Workflow --> Caller: Notice: nothing was checked, pass
else no solution or project, or several without the project input
  Workflow --> Caller: Fail with [configuration] that names them
else
  Workflow -> Workflow: dotnet format --verify-no-changes
  Workflow -> Workflow: dotnet build -warnaserror\n(package restore needs the network)
  alt any tool failed
    Workflow --> Caller: Fail with tool, file and line in the log
  else
    Workflow --> Caller: All selected checks passed
  end
end
deactivate Workflow
@enduml
```

### 🏅 Code metrics

A reusable workflow that counts the code files and the lines of code (without comment and blank lines) of a repository and publishes them, with the test coverage, as three SVG badges on a `badges` branch, called with `uses: TirSystem/git-workflows/.gitea/workflows/code-metrics.yml@v2` (ADR-0010). It needs `contents: write` and runs no test: an earlier job of the caller produces a Cobertura XML coverage report and uploads it as an artifact ([guide](guides/code-metrics.md)).

#### 🔀 Workflow

```plantuml
@startuml
title Code metrics and coverage badges (reusable workflow)

autonumber

actor "Calling repository\nuses: ...code-metrics.yml@v2" as Caller
participant "Gitea Actions\ncode-metrics" as Workflow
participant "Branch badges\nof the caller" as Branch

Caller -> Workflow: workflow_call with working-directory, exclude,\ncoverage-report and thresholds
activate Workflow

Workflow -> Workflow: Check out the caller and the shared scripts
Workflow -> Workflow: Validate the inputs
alt an input is invalid
  Workflow --> Caller: Fail with [configuration]
end

Workflow -> Workflow: Download the coverage artifact (when given)
Workflow -> Workflow: Count code files and lines of code
alt a coverage report is given but missing or malformed
  Workflow --> Caller: Fail with [configuration] that names the file
else
  Workflow -> Workflow: Write code-files.svg, code-lines.svg\nand coverage.svg
end

Workflow -> Branch: Compare with the files of the branch
alt no badge changed
  Workflow --> Caller: Notice: nothing to commit, pass
else
  Workflow -> Branch: One commit with [skip ci]
  Workflow --> Caller: Badges published
end
deactivate Workflow
@enduml
```

### 🔤 English comments

A reusable workflow that checks that the comments and docstrings a pull request adds are written in English, fails the run when one is not, and writes one comment on the pull request that mentions the author. It changes no file and sends no source text outside the instance; marking the check as required in the branch protection is what blocks the merge ([guide](guides/english-comments.md), ADR-0012). A repository needs no caller to be checked: the job `english-comments` of the scoped `CI` runs the same check on every pull request and reports without blocking; a repository calls this workflow only when a finding must fail the run.

#### 🔀 Workflow

```plantuml
@startuml
title English comments check (reusable workflow)

autonumber

actor "Pull request\nuses: ...english-comments.yml@v2" as Caller
participant "Gitea Actions\nenglish-comments" as Workflow
participant "Gitea REST API" as Gitea

Caller -> Workflow: workflow_call with scope, exclude,\nallowed-words-file, threshold and min-words
activate Workflow

Workflow -> Workflow: Check out the full history and the shared scripts
Workflow -> Workflow: Install the pinned language detector
Workflow -> Workflow: Read the comments on the added lines
Workflow -> Workflow: Remove paths, options, identifiers and allowed words
Workflow -> Workflow: Judge the language of each comment block

alt a block is not English
  Workflow -> Gitea: Create or update one comment that mentions the author
  Workflow --> Caller: run failed (the required check blocks the merge)
else all blocks are English
  Workflow -> Gitea: Mark an earlier comment resolved
  Workflow --> Caller: run passed
end

deactivate Workflow
@enduml
```

### 🧬 CI

A scoped workflow, the checking half of the pipeline of ADR-0019. The first job, `secret-scan`, reads the commits the change adds (a pull request, a push, or the whole history on a manual start) with a pinned, checksum-verified Gitleaks binary and fails when it finds a credential, naming the rule, the file and the line and never the value. When it is red the other jobs are skipped; when it is green `detect`, `validate`, `opengrep`, `release-check` and `english-comments` run side by side, each needing only `secret-scan`. `detect` reads the repository for the languages it uses (C#, Python, C or C++, Rust) and publishes what each language job needs to know, so `secret-scan` only scans and every language job needs `detect` ([ADR-0019](docs/adr/adr-0019-ci-and-cd-scoped-workflows.md), MIL-044). The first three keep the behaviour of the workflows they replace. `english-comments` runs on pull requests only: it checks the comments the pull request adds, tells the author in one comment and reports without blocking, so a finding is a warning and the job stays green; a repository opts out with `.english-comments-off` and sets its paths and words with `.english-comments-exclude` and `.english-comments-words` ([guide](guides/english-comments.md)). The statuses are `CI / secret-scan`, `CI / validate`, `CI / opengrep`, `CI / release-check` and `CI / english-comments`, each with the event in brackets; on a push `english-comments` reports `skipped`. Every job has a timeout and no secret; every job has `permissions: contents: read`, and `english-comments` also `issues: write` and `pull-requests: write` for its comment, written with the token of the run. It replaces the scoped workflows `validate.yml`, `opengrep.yml` and the changelog check of `release.yml` of the versions before 4.0.0 ([ADR-0019](docs/adr/adr-0019-ci-and-cd-scoped-workflows.md)).

#### 🧾 Framework checks

One job runs the framework's static checks on every pull request, without a caller ([ADR-0028](docs/adr/adr-0028-framework-checks-in-ci.md), MIL-041). In a repository with the submodule `framework`, and in the framework itself, it runs `check-workflows.sh` (`actionlint` 1.7.12, checked against its SHA-256, and the static criteria of `QC-WF-001`), `check-baseline.sh` (every control of the security baseline decided, no expired or incomplete opt-out) and `check-reviews.sh` (a review verdict its results allow). All three run, and the job is red when one is. A repository without the framework, and a check its framework version does not have yet, get a notice with the reason and stay green. There is no opt-out file: a finding is fixed, or covered by the risk exception the check accepts.

- The job needs the secret `TOKEN_FOR_GITEA_REPO` to fetch the private framework. Only the fetch step gets it, the framework comes from its fixed address, and the checkout keeps no credential. A pull request from a fork gets no secret and is red.
- The check scripts are those of the framework commit the pull request pins.

The status is `CI / framework-checks (pull_request)`; on a push it is `skipped`.

#### 🧪 C# tests

Two more jobs build and test a C# repository with coverage, with no caller and no package to add ([ADR-0020](docs/adr/adr-0020-csharp-tests-in-ci.md), MIL-028). A step of `detect` finds out whether the repository is a C# project: it tracks a `.sln`, `.slnx` or `.csproj` outside `framework/`, and its root has no `.csharp-tests-off`. A repository whose every project targets only Windows (`net10.0-windows`) is left out with a warning. In any other repository both jobs are `skipped`, which satisfies the required pattern, and nothing is installed.

- `csharp-tests` runs on every pull request and every push to `main`, after `detect`, with `contents: read`. It tests the solution or project named in `.csharp-tests-project` at the root, else the only `.slnx` or `.sln`, else the only `.csproj`; with more than one it is red and names the candidates. It installs the exact .NET SDK of `global.json` (else 10.0.405), the .NET and ASP.NET Core runtimes of any target framework of another major version (an SDK 11 testing `net10.0` projects), and `dotnet-coverage` 18.12.0, runs `dotnet test` under `dotnet-coverage collect` without counting the test assemblies, and prints the line coverage. A failed build or test makes it red; coverage has no minimum.
- `csharp-coverage` runs only on a push to `main` after green tests, with `contents: write`, and runs no code of the repository: it commits `coverage.xml` (Cobertura), `coverage.md` (the total and one row per assembly) and `coverage.svg` (the badge) to the root of the branch `coverage`, and commits nothing when they did not change. The branch is made the first time; it is kept apart from the `badges` branch of [code metrics](guides/code-metrics.md). A README shows the badge with `![coverage](https://git.tirsystem.com/OWNER/REPO/raw/branch/coverage/coverage.svg)`.

The statuses are `CI / csharp-tests` and `CI / csharp-coverage`, each with the event in brackets; `CD` does not wait for them. A repository opts out with `.csharp-tests-off`, whose first line gives the reason.

#### 🧹 C# format check

A third job checks that the C# code is formatted as the repository's own `.editorconfig` asks, with no caller ([ADR-0021](docs/adr/adr-0021-csharp-format-in-ci.md), MIL-029). A second step of `detect` finds out whether it runs: in a C# project as above, unless the root has `.csharp-format-off`, whose first line gives the reason; `.csharp-tests-off` turns off both checks.

- `csharp-format` runs on every pull request and every push to `main`, after `detect` and before `csharp-tests`, which waits for it, with `contents: read`. It checks the same target as `csharp-tests` with the exact .NET SDK of `global.json` (else 10.0.405) and runs `dotnet format <target> --verify-no-changes`. A file that would change makes it red; the log names the file and the line, and the fix is to run `dotnet format <target>` and commit the result. It builds nothing: the build is in `csharp-tests`.

The status is `CI / csharp-format`, with the event in brackets; it is `skipped` where the job does not run, and `CD` does not wait for it. A repository that runs `dotnet format` in a workflow of its own can drop that step.

#### 🔒 C# supply chain

A fourth job checks the packages of a C# repository and keeps its software bill of materials (SBOM), with no caller ([ADR-0023](docs/adr/adr-0023-csharp-supply-chain-in-ci.md), MIL-033). A third step of `detect` finds out whether it runs: in a C# project as above, unless the root has `.csharp-supply-chain-off`, whose first line gives the reason; `.csharp-tests-off` turns it off too.

- `csharp-supply-chain` runs on every pull request and every push to `main`, after `detect`, beside `csharp-format` and before `csharp-tests`, which waits for it and runs also when it is red, with `contents: read` and a timeout of 20 minutes. It checks the same target as `csharp-tests`, unless the root file `.csharp-supply-chain-project` names another one, with the exact .NET SDK of `global.json` (else 10.0.405). It restores the target with `--locked-mode` where the repository tracks a `packages.lock.json`, so a lock file that is out of date makes it red (restore with `--force-evaluate` and commit the lock files), and plainly, with a notice, where it does not. It writes a CycloneDX SBOM of what the target ships (CycloneDX 6.3.2, pinned here): the tool reads a generated `ShippedOnly.slnx`, removed afterwards, that leaves out every test project (a reference to `Microsoft.NET.Test.Sdk`, or `IsTestProject`) and every project under the root folder `tests/`, and a notice names them, so shipped code under `tests/` is not supported. A target that cannot be filtered (a single project, only such projects, a project the script does not read, such as an `.fsproj`, or one outside the repository) keeps the SBOM of the whole target, without the test projects CycloneDX itself knows, and a warning names the reason. The restore and the scan cover every project of the target. The job then runs `dotnet list package --vulnerable --include-transitive`; each vulnerable package is a red line with the project, the framework, the package, its resolved version, the severity and the advisory link.
- A repository whose Windows-only program is kept out of the test target, because the Linux runner cannot build it, names in `.csharp-supply-chain-project` the solution or project that holds it (MIL-038). The file is read as `.csharp-tests-project` is: its first line, a relative path inside the repository that exists; any other line makes the job red. `csharp-tests` and `csharp-format` do not read it. When a project of the target has a Windows target framework (`-windows`, in the project or in a `Directory.Build.props` or `Directory.Build.targets` above it), the restore, CycloneDX and the scan run with `EnableWindowsTargeting=true`, and a notice names those projects. A Windows project that publishes as Native AOT adds the runtime identifier of the machine that restores it, so a lock file written on Windows does not match the runner's `linux-x64`: name `linux-x64` in the project's `RuntimeIdentifiers` and restore with `--force-evaluate` again.
- The run keeps the SBOM as the artifact `sbom` (`bom.json`), also when the scan is red, so a reviewer can download it from any run.

The status is `CI / csharp-supply-chain`, with the event in brackets; it is `skipped` where the job does not run, and `CD` does not wait for it. A new advisory can turn a repository red without a change of its own: update or replace the package, and the job turns green on the next run. A repository that checks its packages in a workflow of its own can drop that step.

#### 🐍 Python supply chain

A job checks the packages of a Python repository and keeps its software bill of materials (SBOM), with no caller ([ADR-0027](docs/adr/adr-0027-python-supply-chain-in-ci.md), MIL-040). A step of `detect` finds out whether it runs: the root has `pyproject.toml`, `setup.py`, `uv.lock`, `poetry.lock` or a `requirements*.txt`, with or without tests, and no `.python-supply-chain-off`, whose first line gives the reason.

- `python-supply-chain` runs on every pull request and every push to `main`, after `detect`, with `contents: read` and a timeout of 30 minutes. It installs nothing: it reads every package of `uv.lock` (which must match `pyproject.toml`) or `poetry.lock`, resolves without a lock what `pyproject.toml` (every extra and group) or `setup.py` declares, and resolves each `requirements*.txt` alone, with `uv`. `pip-audit` 2.10.1 (pinned here) writes a CycloneDX SBOM of the list and fails on a package with a known vulnerability; each one is a red line with the package, its version and the advisory. Poetry dependencies without `poetry.lock` are red.
- A dependency from a path or a git address, or one the advisory service does not know, is named in a warning and is not in the SBOM.
- The run keeps the SBOM as the artifact `sbom-python` (`bom.json`), also when the scan is red.

The status is `CI / python-supply-chain`, with the event in brackets; it is `skipped` where the job does not run, and `CD` does not wait for it. A new advisory can turn a repository red without a change of its own: move the package to a fixed version.

#### 🐍 Python tests

Two more jobs test a Python repository with coverage, with no caller and no package to add ([ADR-0022](docs/adr/adr-0022-python-tests-in-ci.md), MIL-030). A step of `detect` finds out whether the repository is a Python project: the root has `pyproject.toml`, `setup.py`, `setup.cfg` or a `requirements*.txt`, the repository tracks a test file (`test_*.py` or `*_test.py`) outside `framework/`, and the root has no `.python-tests-off`. In any other repository both jobs are `skipped`, which satisfies the required pattern, and nothing is installed.

- `python-tests` runs on every pull request and every push to `main`, after `detect`, with `contents: read`. It installs `uv` at a pinned version after checking its SHA-256, then the Python version of `.python-version`, else the lowest version that `requires-python` allows, else 3.13, and the project with its `test`, `tests` and `dev` extras, its `requirements*.txt` and its `test` and `dev` dependency groups (`uv sync` where there is a `uv.lock`). It runs `coverage run -m pytest` with no display and prints the line coverage. A failed install or test makes it red and the log names the failing tests, and so does a run that finds no test; coverage has no minimum.
- `python-coverage` runs only on a push to `main` after green tests, with `contents: write`, and runs no code of the repository: it commits `coverage.xml` (Cobertura), `coverage.md` (the total and one row per package) and `coverage.svg` (the badge) to the folder `python/` of the branch `coverage`, and commits nothing when they did not change. The files of a C# repository stay in the root of the branch, so a repository with both keeps both. A README shows the badge with `![coverage](https://git.tirsystem.com/OWNER/REPO/raw/branch/coverage/python/coverage.svg)`.

The statuses are `CI / python-tests` and `CI / python-coverage`, each with the event in brackets; `CD` does not wait for them. A repository opts out with `.python-tests-off`, whose first line gives the reason, for example when its tests need a display, a browser, a service or a secret. A repository that runs its tests in a workflow of its own runs them twice until it removes that workflow.

#### Python format check

A third job checks that the Python code is formatted as ruff asks, with no caller ([ADR-0024](docs/adr/adr-0024-python-format-in-ci.md), MIL-030). A second step of `detect` finds out whether it runs: in a Python project with tests as above, unless the root has `.python-format-off`, whose first line gives the reason; `.python-tests-off` turns off both checks.

- `python-format` runs on every pull request and every push to `main`, after `detect`, with `contents: read`, and `python-tests` waits for it, so the chain is `secret-scan`, `detect`, `python-format`, `python-tests`, `python-coverage`. It installs `uv` at a pinned version after checking its SHA-256 and runs `ruff format --check .` with ruff 0.17.0, by the repository's own ruff configuration or the defaults of ruff, leaving out `framework/` and `shared-scripts/`. A file that would change makes it red and the tests are `skipped`; the log names the file, and the fix is to run `ruff format` and commit the result. It installs neither the project nor its test tools.

The status is `CI / python-format`, with the event in brackets; it is `skipped` where the job does not run, and `python-tests` still runs when it is skipped. `CD` does not wait for it. A repository that runs `ruff format --check` in a workflow of its own can drop that step.

#### C and C++ tests

Two more jobs build and test a CMake project with coverage, with no caller and no package to add ([ADR-0025](docs/adr/adr-0025-cpp-tests-in-ci.md), MIL-031). A step of `detect` finds out whether the repository is a CMake project with tests: the root has a tracked `CMakeLists.txt` that calls `enable_testing()` or `include(CTest)`, and no `.cpp-tests-off`. A `Makefile` or `meson.build` project is not supported and is left out with a notice. In any other repository both jobs are `skipped`, which satisfies the required pattern, and nothing is installed.

- `cpp-tests` runs on every pull request and every push to `main`, after `detect`, with `contents: read`. It uses the compilers of the runner image, installs `cmake` 4.5.1 and `gcovr` 8.9 with `pip` into a folder of its own, configures a Debug build outside the repository with `--coverage`, builds, runs `ctest --output-on-failure` and prints the line coverage. A failed configure, build or test makes it red and the log names the failing tests, and so does a project that registers no test; coverage has no minimum.
- `cpp-coverage` runs only on a push to `main` after green tests, with `contents: write`, and runs no code of the repository: it commits `coverage.xml` (Cobertura), `coverage.md` (the total and one row per directory) and `coverage.svg` (the badge) to the folder `cpp/` of the branch `coverage`, and commits nothing when they did not change. The files of the other languages stay where they are, so a repository with several keeps all. A README shows the badge with `![coverage](https://git.tirsystem.com/OWNER/REPO/raw/branch/coverage/cpp/coverage.svg)`.
- `cpp-tests` then checks the memory ([ADR-0029](docs/adr/adr-0029-valgrind-in-cpp-tests.md), MIL-043): it installs `valgrind` with `apt-get` and runs the tests a second time under it, the programs they start included. Memory that is definitely, indirectly or possibly lost, or another error of Memcheck, makes the job red and the log shows the report; a green run has no check of its own, but the log of `cpp-tests` has the two notices `Valgrind: running the tests under Valgrind.` and `Valgrind passed: no memory error in N process(es).`. A tracked `valgrind.supp` at the root is used as suppressions. A file `.cpp-valgrind-off` at the root leaves out this check only, and its first line gives the reason, for example when the project builds with AddressSanitizer or starts an interpreter in a test.

The statuses are `CI / cpp-tests` and `CI / cpp-coverage`, each with the event in brackets; `CD` does not wait for them. A repository opts out with `.cpp-tests-off`, whose first line gives the reason, for example when its tests need a display, a service, a library the runner image lacks or a compiler other than `gcc`. A repository that runs its tests in a workflow of its own runs them twice until it removes that workflow.

#### Rust tests

Three more jobs check, build and test a Rust project with coverage, with no caller and no package to add ([ADR-0026](docs/adr/adr-0026-rust-tests-in-ci.md), MIL-032). Two steps of `detect` find out what applies: the root has a tracked `Cargo.toml` and no `.rust-tests-off` (the tests), and also no `.rust-format-off` (the format check). In any other repository the jobs are `skipped`, which satisfies the required pattern, and nothing is installed.

- `rust-format` runs `cargo fmt --all --check` with `contents: read`, before the tests. A red format check makes the run red and the log names the opt-out file; a skipped one does not hold the tests back.
- `rust-tests` runs on every pull request and every push to `main`, after `detect` and `rust-format`, with `contents: read`. It installs `rustup` 1.29.3 (its SHA-256 is checked) into a folder of its own, then the toolchain of `rust-toolchain.toml` or `rust-toolchain` (1.100.1 when there is none) with the components `llvm-tools` and `rustfmt`, and `cargo-llvm-cov` 0.9.4. It runs `cargo llvm-cov --workspace` (with `--locked` when `Cargo.lock` is tracked) and prints the line coverage; the sources under `tests`, `benches` and `examples` are left out of the report. A failed build or test makes it red and the log names the failing tests; coverage has no minimum.
- `rust-coverage` runs only on a push to `main` after green tests, with `contents: write`, and runs no code of the repository: it commits `coverage.xml` (Cobertura), `coverage.md` (the total and one row per directory) and `coverage.svg` (the badge) to the folder `rust/` of the branch `coverage`, and commits nothing when they did not change. The files of the other languages stay where they are. A README shows the badge with `![coverage](https://git.tirsystem.com/OWNER/REPO/raw/branch/coverage/rust/coverage.svg)`.

The statuses are `CI / rust-format`, `CI / rust-tests` and `CI / rust-coverage`, each with the event in brackets; `CD` does not wait for them. A repository opts out of the tests with `.rust-tests-off` and of the format check alone with `.rust-format-off`; the first line of the file gives the reason, for example when its tests need a display or a service, or its code follows another format. A repository that runs its tests in a workflow of its own runs them twice until it removes that workflow.

#### 🔀 Workflow

```plantuml
@startuml
title CI (scoped workflow)

autonumber

actor "Pull request or push\nto main" as Event
participant "Gitea Actions\nsecret-scan" as Scan
participant "Gitea Actions\nvalidate, opengrep,\nrelease-check,\nenglish-comments,\nframework-checks" as Checks
participant "Gitea Actions\ncsharp-tests,\ncsharp-coverage,\ncsharp-format,\ncsharp-supply-chain" as CSharp
participant "Gitea Actions\npython-tests,\npython-coverage" as Python

Event -> Scan: Start in every repository
activate Scan
Scan -> Scan: Install Gitleaks and read the commits of the change

alt a credential is found
  Scan --> Event: run failed with rule, file and line, no value
  note right of Checks: the other jobs are skipped
else no credential
  Scan -> Checks: Start the jobs side by side\n(english-comments and framework-checks\non a pull request only)
  activate Checks
  Checks --> Event: one status each, red jobs do not hide each other;\nenglish-comments reports and stays green
  deactivate Checks
  alt a C# repository
    Scan -> CSharp: Build and test with coverage (read-only token)
    activate CSharp
    CSharp -> CSharp: on a push to main, csharp-coverage commits\nthe coverage to the branch coverage
    CSharp -> CSharp: csharp-format runs dotnet format --verify-no-changes\n(skipped with .csharp-format-off)
    CSharp -> CSharp: csharp-supply-chain restores, writes the SBOM\nand scans for vulnerable packages (skipped with .csharp-supply-chain-off)
    CSharp --> Event: red on a failed build or test,\non a file dotnet format would change,\nor on a vulnerable package or an out-of-date lock file
    deactivate CSharp
  else any other repository
    note right of CSharp: the C# jobs are skipped
  end
  alt a Python repository with tests
    Scan -> Python: Install and test with coverage (read-only token)
    activate Python
    Python -> Python: on a push to main, python-coverage commits the\ncoverage to the folder python/ of the branch coverage
    Python --> Event: red on a failed install or test
    deactivate Python
  else any other repository
    note right of Python: both jobs are skipped
  end
end

deactivate Scan
@enduml
```

### 🚀 CD

A scoped workflow, the publishing half of the pipeline of ADR-0019. `changes` reads the paths the push changed; `wait-for-ci` polls the commit status until `CI / secret-scan`, `CI / detect`, `CI / validate`, `CI / opengrep` and `CI / release-check` of the same commit are green (the instance gives no event that starts a scoped workflow after another one), up to 600 seconds, which a repository may change with the variable `CD_CI_WAIT_SECONDS`. A red status stops the CD at once; a status still pending after the wait stops it, and so does a missing one on a push, while a manual start goes on without a missing one. Then `release` (when `CHANGELOG.md` changed), `sync-milestones` (`docs/milestones/**` or `docs/sqa/reviews/**`), `publish-wiki` (`docs/wiki/**`) and `sync-metadata` (every push) run for their own paths, or all of them on a manual start. `cd.yml` also declares a daily schedule, which never starts a run: Gitea does not support `schedule` in a scoped workflow. They keep the scripts, the secrets and the opt-ins of the workflows they replace; a manual start is a dry run, which releases, publishes and writes nothing, unless `dry_run` is turned off (MIL-040). The statuses are `CD / <job> (<event>)`; the `CD` is not a required check. It replaces the scoped workflows `release.yml`, `sync-milestones.yml`, `publish-wiki-pages.yml` and `sync-github-metadata.yml` of the versions before 4.0.0 ([ADR-0019](docs/adr/adr-0019-ci-and-cd-scoped-workflows.md)).

`sync-metadata` also warns, without failing the run, when the description is outside the length that search engines accept ([repository settings](guides/repository-settings.md#1-repository-settings)). Editing the description or the topics on Gitea starts no run: the next push to `main` or a manual start of `CD` copies the edit ([onboarding](guides/onboarding.md#when-an-edit-reaches-github)).

#### 🔀 Workflow

```plantuml
@startuml
title CD (scoped workflow)

autonumber

actor "Push to main or\nmanual start" as Event
participant "Gitea Actions\nchanges, wait-for-ci" as Gate
participant "Gitea Actions\nrelease, sync-milestones,\npublish-wiki, sync-metadata" as Jobs
participant "Gitea commit status" as Status

Event -> Gate: Start in every repository
activate Gate
Gate -> Gate: Read the paths of the push
Gate -> Status: Poll CI / secret-scan, detect, validate, opengrep, release-check

alt a CI status is red, or still pending or missing at the limit
  Gate --> Event: run failed, nothing is released or published
else all five are green
  Gate -> Jobs: Start the jobs whose paths changed
  activate Jobs
  Jobs --> Event: one status each
  deactivate Jobs
end

deactivate Gate
@enduml
```

### 🧪 Validate workflows

The repository's own validation: the offline tests that gate every pull request.

#### 🔀 Workflow

```plantuml
@startuml
title Validate workflows (this repository's own checks)

autonumber

actor "Pull request,\npush to main, or manual trigger" as Trigger
participant "Gitea Actions\nvalidate-workflows" as Workflow

Trigger -> Workflow: Start workflow
activate Workflow
Workflow -> Workflow: Check out the repository
Workflow -> Workflow: Create a virtual environment and\ninstall tests/requirements.txt
Workflow -> Workflow: Run pytest on tests/ under coverage (offline, no secrets):\nworkflows parse as YAML, no embedded Python,\nscripts compile, wiki pages and translations are current,\nsync, publish and release flows against a fake API

alt a test fails
  Workflow --> Trigger: Workflow fails (the pull request is not ready)
else
  Workflow --> Trigger: Workflow succeeds
end
deactivate Workflow
@enduml
```

## 📋 Requirements

- A Gitea instance with Actions enabled and a runner providing `ubuntu-latest` with `python3`
- For the scoped `CI`, two kinds of runner: one with the label `ubuntu-light` (1 CPU and 1.5 GB suit it) for the checks, the formats and the publishing of the coverage, and one with the label `ubuntu-heavy` (3 CPUs and 2 GB suit it) for `csharp-tests`, `csharp-format`, `csharp-supply-chain`, `python-tests`, `cpp-tests` and `rust-tests`; a job waits while the runners of its label are busy
- A configured GitHub push mirror on the Gitea repository (at most one; repositories without a mirror are skipped successfully)
- Repository secrets:
  - `TOKEN_FOR_GITEA_REPO`: Gitea API token (the token only, no JSON)
  - `TOKEN_FOR_GITHUB_REPO`: a GitHub personal access token allowed to edit the mirror repository (the token only, no JSON)
  - `TOKEN_FOR_GITEA_WIKI` (only for repositories that publish a wiki, see the [onboarding guide](guides/onboarding.md)): a Gitea token that can write the wiki, stored as a secret of the repository's organization; there is no fallback to `TOKEN_FOR_GITEA_REPO`

## 🛠️ Setup

No dependencies need to be installed; the workflow uses only the Python standard library.

1. Clone the repository:
   ```bash
   git clone ssh://git@git.tirsystem.com:10022/TirSystem/git-workflows.git
   ```
2. Add the secrets listed under [Requirements](#-requirements) to the repository settings in Gitea.
3. Configure the GitHub push mirror in the repository settings.

## ▶️ Run

Workflows run automatically on push to `main`. The daily schedule that `cd.yml` declares does not run, because Gitea does not support `schedule` in a scoped workflow. To run manually, trigger **CD** (the job `sync-metadata` syncs the description and topics) via `workflow_dispatch` from the Actions tab in Gitea, for example after editing the description, which starts no run by itself.

## 🧪 Tests

The workflow files and the scripts in `tools/` are validated by offline tests that need no network access and no secrets:

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r tests/requirements.txt
python -m coverage run -m pytest -q tests
python -m coverage report
```

The same checks run on every pull request and push to `main` through [`validate-workflows.yml`](.gitea/workflows/validate-workflows.yml). They parse every workflow as YAML, check that none embeds Python, compile the scripts in `tools/`, require explicit job permissions, and test credential parsing, push mirror address parsing and the sync and publish flows against a fake API. The run fails when the line and branch coverage of `tools/` falls below 95% (`.coveragerc`).

After a change to the metadata sync, also trigger **CD** manually in Gitea and compare the description and topics on the GitHub mirror.

## 🟢 Capabilities

Rows that say Implemented or Guides written exist today. The rest is planned and tracked in the [Project Plan](docs/project-plan.md), which also describes each use case.

| Capability | Status |
| --- | --- |
| Synchronize repository metadata (Gitea to GitHub mirror) | Implemented in `.gitea/scoped_workflows/`, with offline tests and a validation workflow |
| Configure and validate workflow credentials | Implemented for the `sync-metadata` job of `CD`: preflight checks both tokens before any change ([guide](guides/credentials.md)) |
| Onboard a repository, manage runners, diagnose failures | Guides written ([onboarding](guides/onboarding.md), [troubleshooting](guides/troubleshooting.md)); scoped delivery to the repositories of all four organizations verified (MIL-002) |
| Publish a repository wiki from `docs/wiki/` through a called workflow | Implemented as the job `publish-wiki` of the scoped workflow `.gitea/scoped_workflows/cd.yml`, with offline tests; it runs in every repository that has a `docs/wiki/` folder, and this repository's own wiki is in `docs/wiki/` (MIL-008, MIL-009); a folder without `_Footer.md` gets the default footer (MIL-027, ADR-0013) |
| Shared quality checks (Python and shell) | Implemented as the reusable workflow `.gitea/workflows/quality-checks.yml`, with offline tests and a trial in a second organization; adopted in RepoFoundry ([guide](guides/quality-checks.md)) |
| Shared quality checks (C and C++, C#) | Implemented as the reusable workflows `.gitea/workflows/quality-checks-cpp.yml` and `.gitea/workflows/quality-checks-csharp.yml` with exact tool versions and offline tests; not yet used in another repository (MIL-007) ([C and C++ guide](guides/quality-checks-cpp.md), [C# guide](guides/quality-checks-csharp.md)) |
| Code metrics and coverage badges | Implemented and released in 2.1.0 as the reusable workflow `.gitea/workflows/code-metrics.yml` with a counter, a Cobertura reader, an SVG renderer and offline tests; tried in a throwaway repository, not yet used in a project repository (MIL-010) ([guide](guides/code-metrics.md)) |
| Static security scan | Implemented as the job `opengrep` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with OpenGrep, a script and offline tests; not yet run on the instance (MIL-016) ([guide](guides/opengrep.md)) |
| Validation of every repository | Implemented as the job `validate` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with a script and offline tests; not yet run on the instance (MIL-017) ([guide](guides/validate.md)) |
| Publishing of accepted milestones | Implemented as the job `sync-milestones` of the scoped workflow `.gitea/scoped_workflows/cd.yml` with a script and offline tests; the secrets and the private framework in a scoped run are not yet verified on the instance (MIL-019) ([guide](guides/sync-milestones.md)) |
| C# build and test with coverage | Implemented as the jobs `csharp-tests` and `csharp-coverage` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with the script `tools/csharp_tests_job.py` and offline tests; they run only in a C# repository and keep the coverage on the branch `coverage` (MIL-028, ADR-0020) |
| C# supply-chain check | Implemented as the job `csharp-supply-chain` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with the commands `detect-supply-chain` and `supply-chain` of `tools/csharp_tests_job.py` and offline tests; it runs only in a C# repository without `.csharp-supply-chain-off` (MIL-033, ADR-0023); `.csharp-supply-chain-project` names its own target, and a Windows project in that target is checked with Windows targeting (MIL-038) |
| Python supply-chain check | Implemented as the job `python-supply-chain` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with the commands `detect-supply-chain` and `supply-chain` of `tools/python_tests_job.py` and offline tests; it runs only in a Python repository without `.python-supply-chain-off` (MIL-040, ADR-0027) |
| C# format check | Implemented as the job `csharp-format` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with the commands `detect-format` and `format` of `tools/csharp_tests_job.py` and offline tests; it runs only in a C# repository without `.csharp-format-off` (MIL-029, ADR-0021) |
| Python build and test with coverage | Implemented as the jobs `python-tests` and `python-coverage` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with the script `tools/python_tests_job.py`, the shared module `tools/coverage_branch.py` and offline tests; they run only in a Python repository with tests and keep the coverage in the folder `python/` of the branch `coverage` (MIL-030, ADR-0022) |
| Python format check | Implemented as the job `python-format` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with the commands `detect-format` and `format` of `tools/python_tests_job.py` and offline tests; it runs only in a Python repository with tests and without `.python-format-off`, and `python-tests` waits for it (MIL-030, ADR-0024) |
| C and C++ build and test with coverage | Implemented as the jobs `cpp-tests` and `cpp-coverage` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with the script `tools/cpp_tests_job.py`, the shared module `tools/coverage_branch.py` and offline tests; they run only in a CMake project that enables the tests and keep the coverage in the folder `cpp/` of the branch `coverage` (MIL-031, ADR-0025); `cpp-tests` also runs the tests under Valgrind (MIL-043, ADR-0029) |
| Rust build and test with coverage, and format check | Implemented as the jobs `rust-format`, `rust-tests` and `rust-coverage` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with the script `tools/rust_tests_job.py`, the shared module `tools/coverage_branch.py` and offline tests; they run only in a Rust project with a root `Cargo.toml` and keep the coverage in the folder `rust/` of the branch `coverage` (MIL-032, ADR-0026) |
| Framework checks on pull requests | Implemented as the job `framework-checks` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with the script `tools/framework_checks_job.py` and offline tests (MIL-041, ADR-0028); it checks a repository from the day its framework pin holds the scripts |
| English comments | Implemented as the reusable workflow `.gitea/workflows/english-comments.yml` with a comment extractor, a language detector measured on a corpus (ADR-0012), a pull request comment and offline tests (MIL-013), and as the report-only job `english-comments` of the scoped workflow `.gitea/scoped_workflows/ci.yml`, which runs on every pull request of every repository without a caller and was read back on the instance (MIL-026) ([guide](guides/english-comments.md)) |
| Versioned release and publishing | Release process, changelog and upgrade guide defined; the release workflow exists and `v1.0.0` is released (MIL-004) ([guide](guides/upgrading.md)) |

## 📄 License

Licensed under the GNU Affero General Public License v3.0 (AGPL-3.0). See [LICENSE](LICENSE).

## 🔗 Links

- [Repository](https://git.tirsystem.com/TirSystem/git-workflows)
- [Documentation](https://git.tirsystem.com/TirSystem/git-workflows#readme)
- [Issue tracker](https://git.tirsystem.com/TirSystem/git-workflows/issues)

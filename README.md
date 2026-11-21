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

It contains fourteen workflows: metadata sync to the GitHub mirror, wiki publishing (scoped, for every repository with a `docs/wiki/` folder), shared quality checks for Python and shell, for C and C++ and for C#, code metrics and coverage badges, a check that comments are in English, a static security scan with OpenGrep (scoped), a validation of the workflow files and shell scripts of every repository (scoped), a release workflow (scoped, started by hand), the publishing of accepted milestones (scoped, for every repository with a `docs/milestones/` folder) and the repository's own validation. They are listed with their purpose and a diagram under [Workflows](#-workflows).

## 🔧 Workflows

When a repository should use each workflow in its SQA and QC is set out in the [adoption rules](guides/adoption-rules.md).

Fourteen workflows live in this repository. A **scoped** workflow is delivered by the instance to every repository of the TirSystem organizations and needs nothing in the repository; a **reusable** workflow is called by a repository with `uses:`; the others run only here. The diagrams are PlantUML source.

| Workflow | File | Kind | Starts on | Purpose |
| --- | --- | --- | --- | --- |
| Sync GitHub mirror metadata | [`sync-github-metadata.yml`](.gitea/scoped_workflows/sync-github-metadata.yml) | Scoped | push to `main`, manual, daily 03:17 UTC | Copies the description and topics of a Gitea repository to its GitHub push mirror |
| Publish wiki pages | [`publish-wiki-pages.yml`](.gitea/scoped_workflows/publish-wiki-pages.yml) | Scoped | push to `main` that changes `docs/wiki/**`, manual | Publishes the pages in `docs/wiki/` to the wiki of the repository; skipped where the folder does not exist |
| OpenGrep | [`opengrep.yml`](.gitea/scoped_workflows/opengrep.yml) | Scoped | pull request, push to `main`, manual | Scans the repository with OpenGrep (LGPL-2.1) and a pinned set of its community rules, without a login; a finding of severity `ERROR` fails the run, the others are listed; skipped where no tracked file is scanned |
| CI | [`ci.yml`](.gitea/scoped_workflows/ci.yml) | Scoped | pull request, push to `main`, manual | The checking half of the pipeline: `secret-scan` first (Gitleaks, a finding fails the run and skips the rest), then `validate`, `opengrep` and `release-check` side by side; the statuses are `CI / <job> (<event>)`. Added next to the six old files in the staged switch-over of ADR-0019; they replace them in 4.0.0 |
| CD | [`cd.yml`](.gitea/scoped_workflows/cd.yml) | Scoped | push to `main`, daily 03:17 UTC, manual (the milestone sync is a dry run by default) | The publishing half of the pipeline: `changes` reads the paths of the push, `wait-for-ci` waits for the four `CI` statuses of the commit, then `release`, `sync-milestones`, `publish-wiki` and `sync-metadata` run for their own paths. The statuses are `CD / <job> (<event>)`. Added next to the six old files in the staged switch-over of ADR-0019; they replace them in 4.0.0 |
| Validate | [`validate.yml`](.gitea/scoped_workflows/validate.yml) | Scoped | pull request, push to `main`, manual | Checks the workflow files (`WF-1` to `WF-20` criteria a script can decide) and runs shellcheck and shfmt on the tracked shell scripts; an error fails the run, `WF-5` is a warning; green where there is nothing to validate |
| Quality checks | [`quality-checks.yml`](.gitea/workflows/quality-checks.yml) | Reusable (`workflow_call`) | a call from another repository | Runs ruff, mypy, shellcheck and shfmt on the tracked files and changes nothing |
| Quality checks C++ | [`quality-checks-cpp.yml`](.gitea/workflows/quality-checks-cpp.yml) | Reusable (`workflow_call`) | a call from another repository | Runs clang-format and clang-tidy at exact versions on the tracked C and C++ files and changes nothing |
| Quality checks C# | [`quality-checks-csharp.yml`](.gitea/workflows/quality-checks-csharp.yml) | Reusable (`workflow_call`) | a call from another repository | Runs `dotnet format` and `dotnet build` on an exact .NET SDK 10 or later and changes nothing |
| Code metrics | [`code-metrics.yml`](.gitea/workflows/code-metrics.yml) | Reusable (`workflow_call`) | a call from another repository | Counts the code files and the lines of code (without comment and blank lines), reads a Cobertura coverage report and commits three SVG badges to a `badges` branch |
| English comments | [`english-comments.yml`](.gitea/workflows/english-comments.yml) | Reusable (`workflow_call`) | a call from another repository, on a pull request | Judges the language of the comments and docstrings a pull request adds, fails the run when one is not English and writes one comment on the pull request that mentions the author |
| Release | [`release.yml`](.gitea/scoped_workflows/release.yml) | Scoped | push to the default branch that changes `CHANGELOG.md`, or by hand to retry (no form; the version is the newest numbered entry of `CHANGELOG.md`), and a pull request as a check that writes nothing | Creates the version tag, the release page and, from 1.0.0, the major tag of any repository after the checks; needs the secret `TOKEN_FOR_GITEA_RELEASE`, with no fallback |
| Publish accepted milestones | [`sync-milestones.yml`](.gitea/scoped_workflows/sync-milestones.yml) | Scoped | push to the default branch that changes `docs/milestones/**` or `docs/sqa/reviews/**`, manual (dry run by default) | Creates or updates the Gitea milestone and issues of every milestone that is Accepted with a Go review; skipped where `docs/milestones/` does not exist; needs the secrets `TOKEN_FOR_GITEA_REPO` and `TOKEN_FOR_GITEA_ISSUES`, with no fallback |
| Validate workflows | [`validate-workflows.yml`](.gitea/workflows/validate-workflows.yml) | This repository only | pull request, push to `main`, manual | Parses every workflow and runs the offline tests |

### 🔄 Sync GitHub metadata

Syncs the Gitea repository description and topics to the GitHub push mirror.

#### 🕒 Cron

Daily at 03:17 UTC (`17 3 * * *`), plus every push to `main` and manual `workflow_dispatch`.

#### 🔀 Workflow

```plantuml
@startuml
title Sync Gitea repository description and topics to GitHub

autonumber

actor "Push to main,\nmanual trigger, or schedule" as Trigger
participant "Gitea Actions\nsync-github-metadata" as Workflow
participant "Gitea REST API" as Gitea
participant "GitHub REST API" as GitHub

Trigger -> Workflow: Start workflow
activate Workflow

Workflow -> Workflow: Read and validate secrets
note right
TOKEN_FOR_GITEA_REPO
TOKEN_FOR_GITHUB_REPO
end note

alt secret validation failed
  Workflow --> Trigger: workflow failed
end


Workflow -> Gitea: GET /repos/{owner}/{repo}
Gitea --> Workflow: Description and topics

Workflow -> Gitea: GET /repos/{owner}/{repo}/push_mirrors
Gitea --> Workflow: Push mirror response

alt mirrors is not a list
    Workflow --> Trigger: Log a warning and succeed\n(GitHub metadata not synced)
else mirrors is a list with no GitHub mirror
    Workflow --> Trigger: Log that there is nothing to sync and succeed
else mirrors is a list
    Workflow -> Workflow: Find GitHub owner and repo from remote_address

    Workflow -> GitHub: PATCH /repos/{owner}/{repo}\n{description}
    GitHub --> Workflow: Repository updated

    Workflow -> GitHub: PUT /repos/{owner}/{repo}/topics\n{names}
    GitHub --> Workflow: Topics updated

    Workflow --> Trigger: Sync completed
else Gitea API denies access
    Gitea --> Workflow: HTTP 403 Forbidden
    Workflow --> Trigger: Workflow fails
else GitHub API denies access
    GitHub --> Workflow: HTTP error
    Workflow --> Trigger: Workflow fails
end
deactivate Workflow
@enduml
```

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

A reusable workflow that checks that the comments and docstrings a pull request adds are written in English, fails the run when one is not, and writes one comment on the pull request that mentions the author. It changes no file and sends no source text outside the instance; marking the check as required in the branch protection is what blocks the merge ([guide](guides/english-comments.md), ADR-0012).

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

### 🛡️ OpenGrep

A scoped workflow that scans the repository with OpenGrep v1.33.0 (an LGPL-2.1 fork of Semgrep CE) and the rules of `opengrep/opengrep-rules` pinned to one commit, fetched with git at run time. OpenGrep is one executable downloaded from the GitHub release and checked against a pinned sha256, with no `pip` and no account; only Linux x86_64 runners are supported. A finding of severity `ERROR` fails the run; `WARNING` and `INFO` are listed as annotations and in the job summary. It reads files only, has no secret and sends no source code outside the runner ([guide](guides/opengrep.md), ADR-0015).

#### 🔀 Workflow

```plantuml
@startuml
title OpenGrep scan (scoped workflow)

autonumber

actor "Pull request or push\nto main" as Event
participant "Gitea Actions\nopengrep" as Workflow
participant "github.com" as Registry

Event -> Workflow: Start in every repository
activate Workflow

Workflow -> Workflow: Check out the repository and the shared script
Workflow -> Registry: Download the pinned OpenGrep and check its sha256
Workflow -> Registry: Fetch the pinned rules with git
Workflow -> Workflow: Scan the files and read the JSON report

alt no file is scanned
  Workflow --> Event: run passed, nothing to scan
else a finding of severity ERROR
  Workflow --> Event: run failed (a required check blocks the merge)
else only WARNING and INFO findings
  Workflow --> Event: run passed, findings listed
end

deactivate Workflow
@enduml
```

### ✅ Validate

A scoped workflow that checks the workflow files (`*.yml` and `*.yaml` directly in `.gitea/workflows`, `.gitea/scoped_workflows` and `.github/workflows`) against the criteria of `QC-WF-001` that a script can decide (`WF-1`, `WF-2`, `WF-3`, `WF-5`, `WF-7`, `WF-8`, `WF-9`, `WF-10`, `WF-14`, `WF-20`) and runs `shellcheck` 0.10.0.1 and `shfmt` 3.11.0.2 on the tracked `*.sh` files. Every finding is an error except `WF-5`, a warning. The status is `Validate / validate (<event>)`, which the release workflow requires. It reads files only, has `permissions: contents: read` and no secret ([guide](guides/validate.md), ADR-0016).

#### 🔀 Workflow

```plantuml
@startuml
title Validate (scoped workflow)

autonumber

actor "Pull request or push\nto main" as Event
participant "Gitea Actions\nvalidate" as Workflow
participant "PyPI" as Registry

Event -> Workflow: Start in every repository
activate Workflow

Workflow -> Workflow: Check out the repository and the shared script
Workflow -> Registry: Install the pinned PyYAML, shellcheck and shfmt
Workflow -> Workflow: Check the workflow files and the shell scripts

alt no workflow file and no shell script
  Workflow --> Event: run passed, nothing to validate
else an error or a tool finds problems
  Workflow --> Event: run failed (a required check blocks the merge)
else only WF-5 warnings
  Workflow --> Event: run passed, warnings listed
end

deactivate Workflow
@enduml
```

### 🧬 CI

A scoped workflow, the checking half of the pipeline of ADR-0019. The first job, `secret-scan`, reads the commits the change adds (a pull request, a push, or the whole history on a manual start) with a pinned, checksum-verified Gitleaks binary and fails when it finds a credential, naming the rule, the file and the line and never the value. When it is red the three other jobs are skipped; when it is green `validate`, `opengrep` and `release-check` run side by side, each needing only `secret-scan`, and keep the behaviour of the workflows they replace. The statuses are `CI / secret-scan`, `CI / validate`, `CI / opengrep` and `CI / release-check`, each with the event in brackets. Every job has `permissions: contents: read` and a timeout; no job has a secret. During the switch-over the six old scoped workflows still run next to it ([ADR-0019](docs/adr/adr-0019-ci-and-cd-scoped-workflows.md)).

#### 🔀 Workflow

```plantuml
@startuml
title CI (scoped workflow)

autonumber

actor "Pull request or push\nto main" as Event
participant "Gitea Actions\nsecret-scan" as Scan
participant "Gitea Actions\nvalidate, opengrep,\nrelease-check" as Checks

Event -> Scan: Start in every repository
activate Scan
Scan -> Scan: Install Gitleaks and read the commits of the change

alt a credential is found
  Scan --> Event: run failed with rule, file and line, no value
  note right of Checks: the three other jobs are skipped
else no credential
  Scan -> Checks: Start the three jobs side by side
  activate Checks
  Checks --> Event: one status each, red jobs do not hide each other
  deactivate Checks
end

deactivate Scan
@enduml
```

### 🚀 CD

A scoped workflow, the publishing half of the pipeline of ADR-0019. `changes` reads the paths the push changed; `wait-for-ci` polls the commit status until `CI / secret-scan`, `CI / validate`, `CI / opengrep` and `CI / release-check` of the same commit are green (the instance gives no event that starts a scoped workflow after another one), up to 600 seconds, which a repository may change with the variable `CD_CI_WAIT_SECONDS`. A red status stops the CD at once; a status still pending after the wait stops it, and so does a missing one on a push, while a schedule or a manual start goes on without a missing one. Then `release` (when `CHANGELOG.md` changed), `sync-milestones` (`docs/milestones/**` or `docs/sqa/reviews/**`), `publish-wiki` (`docs/wiki/**`) and `sync-metadata` (every push) run for their own paths, or all of them on the schedule or a manual start. They keep the scripts, the secrets and the opt-ins of the workflows they replace; the milestone sync is a dry run on a manual start unless `dry_run` is turned off. The statuses are `CD / <job> (<event>)`; the `CD` is not a required check. During the switch-over the old scoped workflows still run next to it ([ADR-0019](docs/adr/adr-0019-ci-and-cd-scoped-workflows.md)).

#### 🔀 Workflow

```plantuml
@startuml
title CD (scoped workflow)

autonumber

actor "Push to main,\nschedule or\nmanual start" as Event
participant "Gitea Actions\nchanges, wait-for-ci" as Gate
participant "Gitea Actions\nrelease, sync-milestones,\npublish-wiki, sync-metadata" as Jobs
participant "Gitea commit status" as Status

Event -> Gate: Start in every repository
activate Gate
Gate -> Gate: Read the paths of the push
Gate -> Status: Poll CI / secret-scan, validate, opengrep, release-check

alt a CI status is red, or still pending or missing at the limit
  Gate --> Event: run failed, nothing is released or published
else all four are green
  Gate -> Jobs: Start the jobs whose paths changed
  activate Jobs
  Jobs --> Event: one status each
  deactivate Jobs
end

deactivate Gate
@enduml
```

### 🏷️ Release

A scoped workflow that starts when a change to `CHANGELOG.md` reaches the default branch of the repository, and by hand to retry a release that failed, with no form: the version is the newest numbered entry of `CHANGELOG.md`, and if its tag exists there is nothing to release and the run ends green (see the [release process](guides/release-process.md), ADR-0017 and its amendment from MIL-020). The release waits up to ten minutes for the green `Validate / validate (push)` of the same commit. It writes with the organization secret `TOKEN_FOR_GITEA_RELEASE` (scope `write:repository`, a dedicated user; see the [credentials guide](guides/credentials.md)), which is required, with no fallback to the token of the run. The default branch is read from the API. Both changelog formats are read (`## [1.2.0] - 2026-10-21` and `## 0.18.0 (2026-10-28)`), and the major tag `vN` exists from version 1.0.0 only. It replaces the workflow `.gitea/workflows/release.yml`, which is removed. Whether the token can write in a scoped run is still to be verified on the instance (MIL-018 task 1).

#### 🔀 Workflow

```plantuml
@startuml
title Release a repository

autonumber

actor "Merge of a change to CHANGELOG.md\n(push to the default branch),\nor a start by hand" as Trigger
participant "Gitea Actions\nrelease (scoped)" as Workflow
participant "Gitea REST API" as Gitea

Trigger -> Workflow: Push or start by hand, no form
activate Workflow

Workflow -> Workflow: Check the secret TOKEN_FOR_GITEA_RELEASE,\nread CHANGELOG.md and take its newest numbered entry\nas the version
alt secret missing or no changelog entry
  Workflow --> Trigger: Fail with [configuration] or [validation]
end

Workflow -> Gitea: GET tags
Gitea --> Workflow: Existing tags
alt tag of the newest entry exists
  Workflow --> Trigger: Nothing to release, the run is green
end

Workflow -> Gitea: GET repository (default branch)\nand GET branch
Gitea --> Workflow: Tip of the default branch
alt push and the commit is no longer the tip
  Workflow --> Trigger: Skipped, green\n(the newer commit has its own run)
else start by hand and the commit is not the tip
  Workflow --> Trigger: Fail with [validation]
end

loop until green, red or the limit of 10 minutes
  Workflow -> Gitea: GET status of the commit
  Gitea --> Workflow: Validate / validate (push)
end
alt red, or still pending or missing after the limit
  Workflow --> Trigger: Fail with [validation]\n(no tag is created)
end

Workflow -> Gitea: POST release (creates the version tag,\nbody is the changelog entry)
opt version 1.0.0 or later and the highest version of its major
  Workflow -> Gitea: DELETE and POST the major tag vMAJOR
end
Workflow --> Trigger: Released
deactivate Workflow
@enduml
```

### 📖 Publish wiki pages

A scoped workflow: the instance runs it in every repository of the organization, so no call and no marker file is needed. A repository opts in by having a `docs/wiki` folder; where there is none, the run ends without doing anything. It publishes the Markdown pages of `docs/wiki` to the wiki of the repository and keeps the wiki pages that are not in the folder. It needs the organization secret `TOKEN_FOR_GITEA_WIKI`.

#### 🔀 Workflow

```plantuml
@startuml
title Publish docs/wiki to the wiki of the repository

autonumber

actor "Push to main that changes docs/wiki/**,\nor manual trigger" as Trigger
participant "Gitea Actions\npublish-wiki-pages" as Workflow
participant "shared-scripts\n(tools/publish_wiki.py at v2)" as Script
participant "Gitea wiki API" as Wiki

Trigger -> Workflow: Start workflow
activate Workflow
Workflow -> Workflow: Check out the repository

alt docs/wiki does not exist
  Workflow --> Trigger: Nothing to publish
else
  Workflow -> Script: Fetch the script, run it
  activate Script
  alt docs/wiki has no Markdown pages
    Script --> Workflow: Fail with [configuration]\n(an empty folder never deletes pages)
  else
    Script -> Script: Read TOKEN_FOR_GITEA_WIKI
    Script -> Wiki: GET repository (preflight)
    Wiki --> Script: Wiki is enabled, token accepted
    Script -> Wiki: GET pages
    Wiki --> Script: Existing pages
    Script -> Wiki: Create new pages, update changed pages
    Script --> Workflow: Log created and updated counts
  end
  deactivate Script
  Workflow --> Trigger: Workflow result
end
deactivate Workflow
@enduml
```

### 📋 Publish accepted milestones

A scoped workflow: the instance runs it in every repository of the organization, and a repository opts in by having a `docs/milestones/` folder; where there is none, the run ends without doing anything. On a push to the default branch that changes the milestones or their reviews, every milestone whose latest Version History row is Accepted and whose latest review is a Go is created or updated on Gitea with its tasks as issues. Nothing is closed or deleted. A manual run is a dry run unless `dry_run` is switched off. The framework scripts come from the project's own `framework/` submodule or, where there is none, from a framework release pinned in the workflow's script; the log prints which. It needs the organization secrets `TOKEN_FOR_GITEA_REPO` (read the repositories) and `TOKEN_FOR_GITEA_ISSUES` (issues and milestones), with no fallback ([guide](guides/sync-milestones.md), ADR-0018). The secrets and the private framework in a scoped run are not yet verified on the instance (MIL-019).

#### 🔀 Workflow

```plantuml
@startuml
title Publish accepted milestones (scoped workflow)

autonumber

actor "Push to the default branch that changes\ndocs/milestones/** or docs/sqa/reviews/**,\nor manual trigger" as Trigger
participant "Gitea Actions\nsync-milestones" as Workflow
participant "framework/scripts/\nci-publish-milestones.sh" as Script
participant "Gitea REST API" as Gitea

Trigger -> Workflow: Start workflow
activate Workflow
Workflow -> Workflow: Check out the repository\nwith TOKEN_FOR_GITEA_REPO

alt docs/milestones does not exist
  Workflow --> Trigger: Nothing to publish
else TOKEN_FOR_GITEA_REPO or TOKEN_FOR_GITEA_ISSUES is missing
  Workflow --> Trigger: Fail with [configuration]
else
  alt the project has framework/scripts/ci-publish-milestones.sh
    Workflow -> Workflow: Use the project's framework submodule
  else
    Workflow -> Workflow: Check out the framework\nat the pinned FRAMEWORK_TAG
  end
  Workflow -> Workflow: Log the source and the tag or commit
  Workflow -> Script: --accepted-only (dry run)\nor --accepted-only --apply
  activate Script

  loop for each docs/milestones/mil-*.md
    alt latest Version History row is not Accepted,\nor the latest review record is not a Go
      Script -> Script: Skip with the reason on stderr
    else
      alt dry run
        Script -> Script: Print the plan, no network call
      else
        Script -> Gitea: Create or update the Milestone\nand one Issue per task row
        Gitea --> Script: Milestone and issue numbers
      end
    end
  end

  note right of Script
  Nothing is closed or deleted.
  Each real run edits the issues
  of every accepted milestone.
  end note
  Script --> Workflow: Done
  deactivate Script
  Workflow --> Trigger: Workflow result
end
deactivate Workflow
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

Workflows run automatically on push to `main` and on the daily schedule. To run manually, trigger **Sync GitHub mirror metadata** via `workflow_dispatch` from the Actions tab in Gitea.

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

After a change to the sync workflow, also trigger **Sync GitHub mirror metadata** manually in Gitea and compare the description and topics on the GitHub mirror.

## 🟢 Capabilities

Rows that say Implemented or Guides written exist today. The rest is planned and tracked in the [Project Plan](docs/project-plan.md), which also describes each use case.

| Capability | Status |
| --- | --- |
| Synchronize repository metadata (Gitea to GitHub mirror) | Implemented in `.gitea/scoped_workflows/`, with offline tests and a validation workflow |
| Configure and validate workflow credentials | Implemented for the sync workflow: preflight checks both tokens before any change ([guide](guides/credentials.md)) |
| Onboard a repository, manage runners, diagnose failures | Guides written ([onboarding](guides/onboarding.md), [troubleshooting](guides/troubleshooting.md)); scoped delivery to the repositories of all four organizations verified (MIL-002) |
| Publish a repository wiki from `docs/wiki/` through a called workflow | Implemented as the scoped workflow `.gitea/scoped_workflows/publish-wiki-pages.yml`, with offline tests; it runs in every repository that has a `docs/wiki/` folder, and this repository's own wiki is in `docs/wiki/` (MIL-008, MIL-009) |
| Shared quality checks (Python and shell) | Implemented as the reusable workflow `.gitea/workflows/quality-checks.yml`, with offline tests and a trial in a second organization; adopted in RepoFoundry ([guide](guides/quality-checks.md)) |
| Shared quality checks (C and C++, C#) | Implemented as the reusable workflows `.gitea/workflows/quality-checks-cpp.yml` and `.gitea/workflows/quality-checks-csharp.yml` with exact tool versions and offline tests; not yet used in another repository (MIL-007) ([C and C++ guide](guides/quality-checks-cpp.md), [C# guide](guides/quality-checks-csharp.md)) |
| Code metrics and coverage badges | Implemented and released in 2.1.0 as the reusable workflow `.gitea/workflows/code-metrics.yml` with a counter, a Cobertura reader, an SVG renderer and offline tests; tried in a throwaway repository, not yet used in a project repository (MIL-010) ([guide](guides/code-metrics.md)) |
| Static security scan | Implemented as the scoped workflow `.gitea/scoped_workflows/opengrep.yml` with OpenGrep, a script and offline tests; not yet run on the instance (MIL-016) ([guide](guides/opengrep.md)) |
| Validation of every repository | Implemented as the scoped workflow `.gitea/scoped_workflows/validate.yml` with a script and offline tests; not yet run on the instance (MIL-017) ([guide](guides/validate.md)) |
| Publishing of accepted milestones | Implemented as the scoped workflow `.gitea/scoped_workflows/sync-milestones.yml` with a script and offline tests, replacing the copy in `.gitea/workflows/`; the secrets and the private framework in a scoped run are not yet verified on the instance (MIL-019) ([guide](guides/sync-milestones.md)) |
| English comments | Implemented as the reusable workflow `.gitea/workflows/english-comments.yml` with a comment extractor, a language detector measured on a corpus (ADR-0012), a pull request comment and offline tests; not yet run on the instance or required by any repository (MIL-013) ([guide](guides/english-comments.md)) |
| Versioned release and publishing | Release process, changelog and upgrade guide defined; the release workflow exists and `v1.0.0` is released (MIL-004) ([guide](guides/upgrading.md)) |

## 📄 License

Licensed under the GNU Affero General Public License v3.0 (AGPL-3.0). See [LICENSE](LICENSE).

## 🔗 Links

- [Repository](https://git.tirsystem.com/TirSystem/git-workflows)
- [Documentation](https://git.tirsystem.com/TirSystem/git-workflows#readme)
- [Issue tracker](https://git.tirsystem.com/TirSystem/git-workflows/issues)

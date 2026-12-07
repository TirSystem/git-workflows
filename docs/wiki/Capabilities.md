<!-- Generated from README.md by tools/build_wiki.py. Edit the source, not this page. -->

> This page is generated from [`README.md`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/README.md). Changes made here are overwritten the next time the wiki is published.

**English** · [Dansk](Capabilities-da) · [Bahasa Melayu](Capabilities-ms)

## Capabilities

Rows that say Implemented or Guides written exist today. The rest is planned and tracked in the [Project Plan](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/project-plan.md), which also describes each use case.

| Capability | Status |
| --- | --- |
| Synchronize repository metadata (Gitea to GitHub mirror) | Implemented in `.gitea/scoped_workflows/`, with offline tests and a validation workflow |
| Configure and validate workflow credentials | Implemented for the `sync-metadata` job of `CD`: preflight checks both tokens before any change ([guide](Credentials)) |
| Onboard a repository, manage runners, diagnose failures | Guides written ([onboarding](Onboarding), [troubleshooting](Troubleshooting)); scoped delivery to the repositories of all four organizations verified (MIL-002) |
| Publish a repository wiki from `docs/wiki/` through a called workflow | Implemented as the job `publish-wiki` of the scoped workflow `.gitea/scoped_workflows/cd.yml`, with offline tests; it runs in every repository that has a `docs/wiki/` folder, and this repository's own wiki is in `docs/wiki/` (MIL-008, MIL-009) |
| Shared quality checks (Python and shell) | Implemented as the reusable workflow `.gitea/workflows/quality-checks.yml`, with offline tests and a trial in a second organization; adopted in RepoFoundry ([guide](QualityChecksPythonShell)) |
| Shared quality checks (C and C++, C#) | Implemented as the reusable workflows `.gitea/workflows/quality-checks-cpp.yml` and `.gitea/workflows/quality-checks-csharp.yml` with exact tool versions and offline tests; not yet used in another repository (MIL-007) ([C and C++ guide](QualityChecksCpp), [C# guide](QualityChecksCSharp)) |
| Code metrics and coverage badges | Implemented and released in 2.1.0 as the reusable workflow `.gitea/workflows/code-metrics.yml` with a counter, a Cobertura reader, an SVG renderer and offline tests; tried in a throwaway repository, not yet used in a project repository (MIL-010) ([guide](CodeMetrics)) |
| Static security scan | Implemented as the job `opengrep` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with OpenGrep, a script and offline tests; not yet run on the instance (MIL-016) ([guide](OpenGrep)) |
| Validation of every repository | Implemented as the job `validate` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with a script and offline tests; not yet run on the instance (MIL-017) ([guide](Validate)) |
| Publishing of accepted milestones | Implemented as the job `sync-milestones` of the scoped workflow `.gitea/scoped_workflows/cd.yml` with a script and offline tests; the secrets and the private framework in a scoped run are not yet verified on the instance (MIL-019) ([guide](SyncMilestones)) |
| C# build and test with coverage | Implemented as the jobs `csharp-tests` and `csharp-coverage` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with the script `tools/csharp_tests_job.py` and offline tests; they run only in a C# repository and keep the coverage on the branch `coverage` (MIL-028, ADR-0020) |
| C# supply-chain check | Implemented as the job `csharp-supply-chain` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with the commands `detect-supply-chain` and `supply-chain` of `tools/csharp_tests_job.py` and offline tests; it runs only in a C# repository without `.csharp-supply-chain-off` (MIL-033, ADR-0023) |
| C# format check | Implemented as the job `csharp-format` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with the commands `detect-format` and `format` of `tools/csharp_tests_job.py` and offline tests; it runs only in a C# repository without `.csharp-format-off` (MIL-029, ADR-0021) |
| Python build and test with coverage | Implemented as the jobs `python-tests` and `python-coverage` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with the script `tools/python_tests_job.py`, the shared module `tools/coverage_branch.py` and offline tests; they run only in a Python repository with tests and keep the coverage in the folder `python/` of the branch `coverage` (MIL-030, ADR-0022) |
| Python format check | Implemented as the job `python-format` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with the commands `detect-format` and `format` of `tools/python_tests_job.py` and offline tests; it runs only in a Python repository with tests and without `.python-format-off`, and `python-tests` waits for it (MIL-030, ADR-0024) |
| C and C++ build and test with coverage | Implemented as the jobs `cpp-tests` and `cpp-coverage` of the scoped workflow `.gitea/scoped_workflows/ci.yml` with the script `tools/cpp_tests_job.py`, the shared module `tools/coverage_branch.py` and offline tests; they run only in a CMake project that enables the tests and keep the coverage in the folder `cpp/` of the branch `coverage` (MIL-031, ADR-0025) |
| English comments | Implemented as the reusable workflow `.gitea/workflows/english-comments.yml` with a comment extractor, a language detector measured on a corpus (ADR-0012), a pull request comment and offline tests (MIL-013), and as the report-only job `english-comments` of the scoped workflow `.gitea/scoped_workflows/ci.yml`, which runs on every pull request of every repository without a caller and was read back on the instance (MIL-026) ([guide](EnglishComments)) |
| Versioned release and publishing | Release process, changelog and upgrade guide defined; the release workflow exists and `v1.0.0` is released (MIL-004) ([guide](Upgrading)) |

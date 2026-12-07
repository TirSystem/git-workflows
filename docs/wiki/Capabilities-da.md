<!-- translation of Capabilities.md, source sha256 07600c5c085a -->

> Dette er en oversættelse af [`Capabilities`](Capabilities). Den engelske side er autoritativ, og ændringer her bliver overskrevet, næste gang wikien publiceres.

[English](Capabilities) · **Dansk** · [Bahasa Melayu](Capabilities-ms)

## Funktionalitet

Rækker, der siger Implementeret eller Vejledninger er skrevet, findes i dag. Resten er planlagt og følges i [projektplanen](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/project-plan.md), som også beskriver hver enkelt use case.

| Funktionalitet | Status |
| --- | --- |
| Synkronisering af repositorymetadata (Gitea til GitHub-spejl) | Implementeret i `.gitea/scoped_workflows/`, med offline-tests og et valideringsworkflow |
| Konfiguration og validering af workflow-credentials | Implementeret for jobbet `sync-metadata` i `CD`: en forhåndskontrol tjekker begge tokens før enhver ændring ([vejledning](Credentials-da)) |
| Tilslutning af et repository, administration af runners, fejlfinding | Vejledninger er skrevet ([tilslutning](Onboarding-da), [fejlfinding](Troubleshooting-da)); scoped levering til alle fire organisationers repositories er verificeret (MIL-002) |
| Publicering af et repositorys wiki fra `docs/wiki/` gennem et kaldt workflow | Implementeret som jobbet `publish-wiki` i det scoped workflow `.gitea/scoped_workflows/cd.yml`, med offline-tests; det kører i hvert repository med en `docs/wiki/`-mappe, og dette repositorys egen wiki er i `docs/wiki/` (MIL-008, MIL-009) |
| Fælles kvalitetskontrol (Python og shell) | Implementeret som det genbrugelige workflow `.gitea/workflows/quality-checks.yml`, med offline-tests og et forsøg i en anden organisation; taget i brug i RepoFoundry ([vejledning](QualityChecksPythonShell-da)) |
| Fælles kvalitetskontrol (C og C++, C#) | Implementeret som de genbrugelige workflows `.gitea/workflows/quality-checks-cpp.yml` og `.gitea/workflows/quality-checks-csharp.yml` med præcise værktøjsversioner og offline-tests; endnu ikke brugt i et andet repository (MIL-007) ([vejledning til C og C++](QualityChecksCpp-da), [vejledning til C#](QualityChecksCSharp-da)) |
| Kodemålinger og dækningsbadges | Implementeret og udgivet i 2.1.0 som det genbrugelige workflow `.gitea/workflows/code-metrics.yml` med en tæller, en Cobertura-læser, en SVG-renderer og offline-tests; afprøvet i et kasserepository, endnu ikke brugt i et projektrepository (MIL-010) ([vejledning](CodeMetrics-da)) |
| Statisk sikkerhedsskanning | Implementeret som jobbet `opengrep` i det scopede workflow `.gitea/scoped_workflows/ci.yml` med OpenGrep, et script og offline-tests; endnu ikke kørt på instansen (MIL-016) ([vejledning](OpenGrep-da)) |
| Validering af alle repositories | Implementeret som jobbet `validate` i det scopede workflow `.gitea/scoped_workflows/ci.yml` med et script og offline-tests; endnu ikke kørt på instansen (MIL-017) ([vejledning](Validate-da)) |
| Publicering af accepterede milepæle | Implementeret som jobbet `sync-milestones` i det scopede workflow `.gitea/scoped_workflows/cd.yml` med et script og offline-tests; secrets'ene og det private framework i en scoped kørsel er endnu ikke verificeret på instansen (MIL-019) ([vejledning](SyncMilestones-da)) |
| C#-build og -test med dækning | Implementeret som jobbene `csharp-tests` og `csharp-coverage` i det scopede workflow `.gitea/scoped_workflows/ci.yml` med scriptet `tools/csharp_tests_job.py` og offline-tests; de kører kun i et C#-repository og gemmer dækningen på grenen `coverage` (MIL-028, ADR-0020) |
| C#-forsyningskædekontrol | Implementeret som jobbet `csharp-supply-chain` i det scopede workflow `.gitea/scoped_workflows/ci.yml` med kommandoerne `detect-supply-chain` og `supply-chain` i `tools/csharp_tests_job.py` og offline-tests; det kører kun i et C#-repository uden `.csharp-supply-chain-off` (MIL-033, ADR-0023) |
| C#-formatkontrol | Implementeret som jobbet `csharp-format` i det scopede workflow `.gitea/scoped_workflows/ci.yml` med kommandoerne `detect-format` og `format` i `tools/csharp_tests_job.py` og offline-tests; det kører kun i et C#-repository uden `.csharp-format-off` (MIL-029, ADR-0021) |
| Python-build og -test med dækning | Implementeret som jobbene `python-tests` og `python-coverage` i det scopede workflow `.gitea/scoped_workflows/ci.yml` med scriptet `tools/python_tests_job.py`, det delte modul `tools/coverage_branch.py` og offline-tests; de kører kun i et Python-repository med tests og gemmer dækningen i mappen `python/` i grenen `coverage` (MIL-030, ADR-0022) |
| Python-formatkontrol | Implementeret som jobbet `python-format` i det scopede workflow `.gitea/scoped_workflows/ci.yml` med kommandoerne `detect-format` og `format` i `tools/python_tests_job.py` og offline-tests; det kører kun i et Python-repository med tests og uden `.python-format-off`, og `python-tests` venter på det (MIL-030, ADR-0024) |
| C- og C++-build og test med dækning | Implementeret som jobbene `cpp-tests` og `cpp-coverage` i det scopede workflow `.gitea/scoped_workflows/ci.yml` med scriptet `tools/cpp_tests_job.py`, det delte modul `tools/coverage_branch.py` og offline-tests; de kører kun i et CMake-projekt, der aktiverer testene, og gemmer dækningen i mappen `cpp/` i grenen `coverage` (MIL-031, ADR-0025) |
| Engelske kommentarer | Implementeret som det genbrugelige workflow `.gitea/workflows/english-comments.yml` med en kommentarudtrækker, en sprogdetektor målt på et korpus (ADR-0012), en kommentar på pull requesten og offline-tests (MIL-013), og som det rapporterende job `english-comments` i det scopede workflow `.gitea/scoped_workflows/ci.yml`, der kører på hver pull request i hvert repository uden en kalder og er aflæst på instansen (MIL-026) ([vejledning](EnglishComments-da)) |
| Versioneret udgivelse og publicering | Udgivelsesproces, changelog og opgraderingsvejledning er defineret; udgivelsesworkflowet findes, og `v1.0.0` er udgivet (MIL-004) ([vejledning](Upgrading-da)) |

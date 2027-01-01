<!-- translation of Home.md, source sha256 3d2f223341a1 -->

> Dette er en oversættelse af [`Home`](Home). Den engelske side er autoritativ, og ændringer her bliver overskrevet, næste gang wikien publiceres.

[English](Home) · **Dansk** · [Bahasa Melayu](Home-ms)

# TirSystem GitHub Actions

En samling af genbrugelige Gitea Actions-workflows til DevOps-professionelle og softwareudviklere, der arbejder på TirSystem-projekter.


## Oversigt

Dette repository er den centrale samling af genbrugelig automatisering til TirSystems repositories. Det primære repository ligger på `git.tirsystem.com` (Gitea) og spejles med push til GitHub.

Det indeholder otte workflows: de scopede `CI` (først en scanning for hemmeligheder, derefter validering af workflowfilerne, en OpenGrep-scanning, changelog-kontrollen, en rapport over de kommentarer, der ikke er på engelsk, og i et C#-repository bygningen og testene med dækning og formatkontrollen, og i et Python-repository med tests testene med dækning) og `CD` (udgivelsen, publicering af accepterede milepæle, wiki-siderne og beskrivelsen og emnerne på GitHub-spejlet, hver kun for sine egne stier), de genbrugelige fælles kvalitetskontroller for Python og shell, for C og C++ og for C#, kodemålinger og dækningsbadges, en kontrol af, at kommentarer er på engelsk, og repositoryets egen validering. De er listet med formål og diagram under [Workflows](#workflows).


## Workflows

Der er otte workflows i dette repository. Et **scoped** workflow leveres af instansen til alle repositories i TirSystem-organisationerne og kræver intet i repositoryet; et **genbrugeligt** workflow kaldes fra et repository med `uses:`; de øvrige kører kun her. Diagrammerne er PlantUML-kildekode og er på engelsk.

| Workflow | Fil | Type | Starter ved | Formål |
| --- | --- | --- | --- | --- |
| CI | [`ci.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/scoped_workflows/ci.yml) | Scoped | pull request, push til `main`, manual | Den kontrollerende halvdel af pipelinen: først `secret-scan` (Gitleaks; et fund får kørslen til at fejle og springer resten over), derefter `detect` (hvilke sprog repositoryet bruger) ved siden af `validate`, `opengrep`, `release-check` og, på en pull request, `english-comments` (kun rapporterende) side om side; i et C#-repository bygger og tester `csharp-tests` med dækning, og ved et push til `main` committer `csharp-coverage` resultatet til grenen `coverage` (ADR-0020), `csharp-format` kontrollerer formateringen med `dotnet format` (ADR-0021), og `csharp-supply-chain` kontrollerer pakkerne og gemmer styklisten over software (ADR-0023); i et Python-repository gør `python-supply-chain` det samme med pip-audit (ADR-0027); i et Python-repository med tests kontrollerer `python-format` formateringen med ruff (ADR-0024), derefter installerer `python-tests` det og kører testene med dækning, og ved et push til `main` committer `python-coverage` resultatet til mappen `python/` i grenen `coverage` (ADR-0022); i et CMake-repository, der aktiverer testene, bygger og tester `cpp-tests` med dækning, og ved et push til `main` committer `cpp-coverage` resultatet til mappen `cpp/` i grenen `coverage` (ADR-0025); i et Rust-repository med en `Cargo.toml` i roden kontrollerer `rust-format` formateringen med `cargo fmt`, og `rust-tests` bygger og tester med dækning, og ved et push til `main` committer `rust-coverage` resultatet til mappen `rust/` i grenen `coverage` (ADR-0026); statussene er `CI / <job> (<event>)`. De erstatter de seks scoped workflows i versionerne før 4.0.0 (ADR-0019) På en pull request kører desuden `framework-checks`, frameworkets kontrol af workflows, sikkerhedsbaseline og reviewrapporter (ADR-0028). |
| CD | [`cd.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/scoped_workflows/cd.yml) | Scoped | push til `main`, manual (som standard en prøvekørsel) | Pipelinens udgivende halvdel: `changes` læser pushets stier, `wait-for-ci` venter på de fem `CI`-statusser for committen, derefter kører `release`, `sync-milestones`, `publish-wiki` og `sync-metadata` for deres egne stier. Statussene er `CD / <job> (<event>)`. De erstatter de seks scoped workflows i versionerne før 4.0.0 (ADR-0019) |
| Quality checks | [`quality-checks.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/quality-checks.yml) | Genbrugeligt (`workflow_call`) | et kald fra et andet repository | Kører ruff, mypy, shellcheck og shfmt på de sporede filer og ændrer intet |
| Quality checks C++ | [`quality-checks-cpp.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/quality-checks-cpp.yml) | Genbrugeligt (`workflow_call`) | et kald fra et andet repository | Kører clang-format og clang-tidy i præcise versioner på de sporede C- og C++-filer og ændrer intet |
| Quality checks C# | [`quality-checks-csharp.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/quality-checks-csharp.yml) | Genbrugeligt (`workflow_call`) | et kald fra et andet repository | Kører `dotnet format` og `dotnet build` på et præcist .NET SDK 10 eller nyere og ændrer intet |
| Code metrics | [`code-metrics.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/code-metrics.yml) | Genbrugeligt (`workflow_call`) | et kald fra et andet repository | Tæller kodefilerne og kodelinjerne (uden kommentar- og tomme linjer), læser en Cobertura-dækningsrapport og committer tre SVG-badges til en `badges`-gren |
| English comments | [`english-comments.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/english-comments.yml) | Genbrugeligt (`workflow_call`) | et kald fra et andet repository, på en pull request | Bedømmer sproget i de kommentarer og docstrings, en pull request tilføjer, lader kørslen fejle, når én ikke er engelsk, og skriver én kommentar på pull requesten, der nævner forfatteren. Jobbet `english-comments` i `CI` rapporterer det samme uden en kalder |
| Validate workflows | [`validate-workflows.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/validate-workflows.yml) | Kun dette repository | pull request, push til `main`, manuelt | Læser hvert workflow som YAML og kører offline-testene |

### Kvalitetskontrol

Et genbrugeligt workflow til Python og shell, kaldt med `uses: TirSystem/git-workflows/.gitea/workflows/quality-checks.yml@v1` (se [vejledningen](QualityChecksPythonShell)).

#### Workflow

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

### Kvalitetskontrol C++

Et genbrugeligt workflow til C og C++, kaldt med `uses: TirSystem/git-workflows/.gitea/workflows/quality-checks-cpp.yml@v1` (ADR-0008). Repositoryet skal have en `.clang-format`; en `.clang-tidy` og en compile-database er valgfrie.

#### Workflow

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

### Kvalitetskontrol C#

Et genbrugeligt workflow til C#, kaldt med `uses: TirSystem/git-workflows/.gitea/workflows/quality-checks-csharp.yml@v1` (ADR-0008). Det installerer det præcise .NET SDK, som `dotnet-sdk-version` angiver (10 eller nyere), og skal bruge netværket til pakkegendannelsen.

#### Workflow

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

### Kodemålinger og dækningsbadges

Et genbrugeligt workflow, der tæller kodefilerne og kodelinjerne (uden kommentar- og tomme linjer) i et repository og udgiver dem sammen med testdækningen som tre SVG-badges på en `badges`-gren, kaldt med `uses: TirSystem/git-workflows/.gitea/workflows/code-metrics.yml@v2` (ADR-0010). Det kræver `contents: write` og kører ingen test: et tidligere job hos kalderen frembringer en dækningsrapport i Cobertura XML-format og uploader den som artefakt ([vejledning](CodeMetrics-da)).

#### Workflow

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

### Engelske kommentarer

Et genbrugeligt workflow, der kontrollerer, at de kommentarer og docstrings, en pull request tilføjer, er skrevet på engelsk, lader kørslen fejle, når én ikke er det, og skriver én kommentar på pull requesten, der nævner forfatteren. Det ændrer ingen fil og sender ingen kildetekst ud af instansen; at markere kontrollen som påkrævet i grenbeskyttelsen er det, der blokerer sammenfletningen ([vejledning](EnglishComments-da), ADR-0012). Et repository behøver ingen kalder for at blive kontrolleret: jobbet `english-comments` i det scopede `CI` kører samme kontrol på hver pull request og rapporterer uden at blokere; et repository kalder kun dette workflow, når et fund skal få kørslen til at fejle.

#### Workflow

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

### CI

Et scoped workflow, den kontrollerende halvdel af pipelinen i ADR-0019. Det første job, `secret-scan`, læser de commits, ændringen tilføjer (en pull request, et push eller hele historikken ved en manuel start), med en fastlåst Gitleaks-binær, hvis kontrolsum er tjekket, og fejler, når det finder en adgangskode eller nøgle; det nævner reglen, filen og linjen, aldrig værdien. Er det rødt, springes de andre job over; er det grønt, kører `validate`, `opengrep`, `release-check` og `english-comments` side om side, hver kun med `secret-scan` som forudsætning. `detect` læser repositoryet for de sprog, det bruger (C#, Python, C eller C++, Rust), og udgiver, hvad hvert sprogjob har brug for at vide, så `secret-scan` kun scanner, og hvert sprogjob har `detect` som forudsætning ([ADR-0019](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0019-ci-and-cd-scoped-workflows.md), MIL-044). De tre første bevarer opførslen fra de workflows, de afløser. `english-comments` kører kun på pull requests: det kontrollerer de kommentarer, pull requesten tilføjer, giver forfatteren besked i én kommentar og rapporterer uden at blokere, så et fund er en advarsel, og jobbet forbliver grønt; et repository fravælger det med `.english-comments-off` og angiver sine stier og ord med `.english-comments-exclude` og `.english-comments-words` ([vejledning](EnglishComments-da)). Statussene er `CI / secret-scan`, `CI / detect`, `CI / validate`, `CI / opengrep`, `CI / release-check` og `CI / english-comments`, hver med begivenheden i parentes; ved et push melder `english-comments` `skipped`. Hvert job har en tidsgrænse og ingen hemmelighed; hvert job har `permissions: contents: read`, og `english-comments` desuden `issues: write` og `pull-requests: write` til sin kommentar, som skrives med kørslens eget token. Det erstatter de scopede workflows `validate.yml`, `opengrep.yml` og changelog-kontrollen i `release.yml` fra versionerne før 4.0.0 ([ADR-0019](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0019-ci-and-cd-scoped-workflows.md)).

#### Framework-kontrol

Et job kører frameworkets statiske kontroller på hver pull request, uden en kalder ([ADR-0028](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0028-framework-checks-in-ci.md), MIL-041). I et repository med submodulet `framework`, og i selve frameworket, kører det `check-workflows.sh` (`actionlint` 1.7.12, kontrolleret mod sin SHA-256, og de statiske kriterier i `QC-WF-001`), `check-baseline.sh` (hver kontrol i sikkerhedsbaselinen har en beslutning, intet fravalg er udløbet eller ufuldstændigt) og `check-reviews.sh` (en reviewdom, som resultaterne tillader). Alle tre kører, og jobbet er rødt, når en af dem er det. Et repository uden frameworket, og en kontrol, som dets frameworkversion endnu ikke har, får en besked med begrundelsen og forbliver grønt. Der er ingen fravalgsfil: et fund rettes eller dækkes af den risikoundtagelse, kontrollen accepterer.

- Jobbet kræver hemmeligheden `TOKEN_FOR_GITEA_REPO` for at hente det private framework. Kun hentningstrinnet får den, frameworket kommer fra sin faste adresse, og checkout gemmer ingen legitimationsoplysning. En pull request fra en fork får ingen hemmelighed og er rød.
- Kontrolscripterne er dem fra den frameworkcommit, pull requesten fastlåser.

Statussen er `CI / framework-checks (pull_request)`; på et push er den `skipped`.

#### C#-tests

To job mere bygger og tester et C#-repository med dækning, uden en kalder og uden en pakke at tilføje ([ADR-0020](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0020-csharp-tests-in-ci.md), MIL-028). Et trin i `detect` afgør, om repositoryet er et C#-projekt: det sporer en `.sln`, `.slnx` eller `.csproj` uden for `framework/`, og dets rod har ingen `.csharp-tests-off`. Et repository, hvor hvert projekt kun er rettet mod Windows (`net10.0-windows`), udelades med en advarsel. I ethvert andet repository melder begge job `skipped`, hvilket opfylder det krævede mønster, og intet installeres.

- `csharp-tests` kører på hver pull request og hvert push til `main`, efter `detect`, med `contents: read`. Det tester den solution eller det projekt, der er angivet i `.csharp-tests-project` i roden, ellers den eneste `.slnx` eller `.sln`, ellers den eneste `.csproj`; er der mere end én, bliver det rødt og nævner kandidaterne. Det installerer den præcise .NET SDK fra `global.json` (ellers 10.0.405), .NET- og ASP.NET Core-runtimes for ethvert target framework af en anden hovedversion (en SDK 11, der tester `net10.0`-projekter), og `dotnet-coverage` 18.12.0, kører `dotnet test` under `dotnet-coverage collect` uden at medregne testassemblies og udskriver linjedækningen. Et mislykket build eller en fejlende test gør det rødt; dækningen har intet minimum.
- `csharp-coverage` kører kun ved et push til `main` efter grønne tests, med `contents: write`, og kører ingen kode fra repositoryet: det committer `coverage.xml` (Cobertura), `coverage.md` (totalen og én række pr. assembly) og `coverage.svg` (badget) til roden af grenen `coverage` og committer intet, når de ikke er ændret. Grenen oprettes første gang; den holdes adskilt fra `badges`-grenen fra [kodemålinger](CodeMetrics-da). En README viser badget med `![coverage](https://git.tirsystem.com/OWNER/REPO/raw/branch/coverage/coverage.svg)`.

Statussene er `CI / csharp-tests` og `CI / csharp-coverage`, hver med begivenheden i parentes; `CD` venter ikke på dem. Et repository fravælger dem med `.csharp-tests-off`, hvis første linje giver begrundelsen.

#### C#-formatkontrol

Et tredje job kontrollerer, at C#-koden er formateret, som repositoryets egen `.editorconfig` kræver, uden en kalder ([ADR-0021](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0021-csharp-format-in-ci.md), MIL-029). Et andet trin i `detect` afgør, om det kører: i et C#-projekt som ovenfor, medmindre roden har `.csharp-format-off`, hvis første linje giver begrundelsen; `.csharp-tests-off` slår begge kontroller fra.

- `csharp-format` kører på hver pull request og hvert push til `main`, efter `detect` og før `csharp-tests`, som venter på det, med `contents: read`. Det kontrollerer det samme mål som `csharp-tests` med det præcise .NET SDK fra `global.json` (ellers 10.0.405) og kører `dotnet format <target> --verify-no-changes`. En fil, der ville blive ændret, gør det rødt; loggen nævner filen og linjen, og rettelsen er at køre `dotnet format <target>` og committe resultatet. Det bygger intet: bygningen ligger i `csharp-tests`.

Statussen er `CI / csharp-format`, med begivenheden i parentes; den er `skipped`, hvor jobbet ikke kører, og `CD` venter ikke på den. Et repository, der kører `dotnet format` i sit eget workflow, kan fjerne det trin.

#### C#-forsyningskæde

Et fjerde job kontrollerer pakkerne i et C#-repository og gemmer dets stykliste over software (SBOM), uden en kalder ([ADR-0023](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0023-csharp-supply-chain-in-ci.md), MIL-033). Et tredje trin i `detect` afgør, om det kører: i et C#-projekt som ovenfor, medmindre roden har `.csharp-supply-chain-off`, hvis første linje giver begrundelsen; `.csharp-tests-off` slår det også fra.

- `csharp-supply-chain` kører på hver pull request og hvert push til `main`, efter `detect`, ved siden af `csharp-format` og før `csharp-tests`, som venter på det og også kører, når det er rødt, med `contents: read` og en tidsgrænse på 20 minutter. Det kontrollerer det samme mål som `csharp-tests`, medmindre rodfilen `.csharp-supply-chain-project` angiver et andet, med det præcise .NET SDK fra `global.json` (ellers 10.0.405). Det gendanner målet med `--locked-mode`, hvor repositoryet sporer en `packages.lock.json`, så en forældet låsefil gør det rødt (gendan med `--force-evaluate` og commit låsefilerne), og ellers almindeligt, med en meddelelse. Det skriver en CycloneDX-SBOM af det, målet leverer (CycloneDX 6.3.2, fastlåst her): værktøjet læser en genereret `ShippedOnly.slnx`, som fjernes bagefter, og som udelader alle testprojekter (en reference til `Microsoft.NET.Test.Sdk` eller `IsTestProject`) og alle projekter under rodmappen `tests/`, og en meddelelse nævner dem, så leveret kode under `tests/` understøttes ikke. Et mål, der ikke kan filtreres (et enkelt projekt, kun sådanne projekter, et projekt, scriptet ikke læser, f.eks. en `.fsproj`, eller et projekt uden for repositoryet), beholder SBOM'en af hele målet, uden de testprojekter, CycloneDX selv kender, og en advarsel angiver årsagen. Gendannelsen og scanningen omfatter alle projekter i målet. Derefter kører jobbet `dotnet list package --vulnerable --include-transitive`; hver sårbar pakke er en rød linje med projektet, frameworket, pakken, dens opløste version, alvorligheden og linket til sikkerhedsmeddelelsen.
- Et repository, hvis program kun til Windows holdes uden for testmålet, fordi Linux-runneren ikke kan bygge det, angiver i `.csharp-supply-chain-project` den solution eller det projekt, der indeholder det (MIL-038). Filen læses som `.csharp-tests-project`: dens første linje, en relativ sti inde i repositoryet, som findes; enhver anden linje gør jobbet rødt. `csharp-tests` og `csharp-format` læser den ikke. Når et projekt i målet har et Windows-target framework (`-windows`, i projektet eller i en `Directory.Build.props` eller `Directory.Build.targets` over det), kører gendannelsen, CycloneDX og scanningen med `EnableWindowsTargeting=true`, og en meddelelse nævner de projekter. Et Windows-projekt, der publiceres som Native AOT, tilføjer runtime-identifikatoren for den maskine, der gendanner det, så en låsefil skrevet på Windows ikke passer til runnerens `linux-x64`: angiv `linux-x64` i projektets `RuntimeIdentifiers`, og gendan igen med `--force-evaluate`.
- Kørslen gemmer SBOM'en som artefakten `sbom` (`bom.json`), også når scanningen er rød, så en reviewer kan hente den fra enhver kørsel.

Statussen er `CI / csharp-supply-chain`, med begivenheden i parentes; den er `skipped`, hvor jobbet ikke kører, og `CD` venter ikke på den. En ny sikkerhedsmeddelelse kan gøre et repository rødt uden en ændring i det selv: opdatér eller udskift pakken, så bliver jobbet grønt ved næste kørsel. Et repository, der kontrollerer sine pakker i sit eget workflow, kan fjerne det trin.

#### Python-forsyningskæde

Et job kontrollerer pakkerne i et Python-repository og gemmer dets stykliste over software (SBOM), uden en kalder ([ADR-0027](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0027-python-supply-chain-in-ci.md), MIL-040). Et trin i `detect` finder ud af, om det kører: roden har `pyproject.toml`, `setup.py`, `uv.lock`, `poetry.lock` eller en `requirements*.txt`, med eller uden tests, og ingen `.python-supply-chain-off`, hvis første linje giver begrundelsen.

- `python-supply-chain` kører på hver pull request og hvert push til `main`, efter `detect`, med `contents: read` og en tidsgrænse på 30 minutter. Det installerer intet: det læser alle pakker i `uv.lock` (som skal svare til `pyproject.toml`) eller `poetry.lock`, opløser uden en låsefil det, `pyproject.toml` (alle extras og grupper) eller `setup.py` erklærer, og opløser hver `requirements*.txt` for sig, med `uv`. `pip-audit` 2.10.1 (fastlåst her) skriver en CycloneDX-SBOM over listen og fejler på en pakke med en kendt sårbarhed; hver enkelt er en rød linje med pakken, dens version og sikkerhedsmeddelelsen. Poetry-afhængigheder uden `poetry.lock` er røde.
- En afhængighed fra en sti eller en git-adresse, eller en, sårbarhedstjenesten ikke kender, nævnes i en advarsel og er ikke i SBOM'en.
- Kørslen gemmer SBOM'en som artefaktet `sbom-python` (`bom.json`), også når skanningen er rød.

Statussen er `CI / python-supply-chain`, med begivenheden i parentes; den er `skipped`, hvor jobbet ikke kører, og `CD` venter ikke på den. En ny sikkerhedsmeddelelse kan gøre et repository rødt uden en ændring i det selv: flyt pakken til en rettet version.

#### Python-tests

To job mere tester et Python-repository med dækning, uden en kalder og uden en pakke at tilføje ([ADR-0022](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0022-python-tests-in-ci.md), MIL-030). Et trin i `detect` afgør, om repositoryet er et Python-projekt: roden har `pyproject.toml`, `setup.py`, `setup.cfg` eller en `requirements*.txt`, repositoryet sporer en testfil (`test_*.py` eller `*_test.py`) uden for `framework/`, og roden har ingen `.python-tests-off`. I ethvert andet repository melder begge job `skipped`, hvilket opfylder det krævede mønster, og intet installeres.

- `python-tests` kører på hver pull request og hvert push til `main`, efter `detect`, med `contents: read`. Det installerer `uv` i en fastlåst version efter at have kontrolleret dens SHA-256, derefter den Python-version, der står i `.python-version`, ellers den laveste version, som `requires-python` tillader, ellers 3.13, og projektet med dets extras `test`, `tests` og `dev`, dets `requirements*.txt` og dets afhængighedsgrupper `test` og `dev` (`uv sync`, hvor der er en `uv.lock`). Det kører `coverage run -m pytest` uden skærm og udskriver linjedækningen. En mislykket installation eller en fejlende test gør det rødt, og loggen nævner de fejlende tests; det gør en kørsel, der ikke finder nogen test, også. Dækningen har intet minimum.
- `python-coverage` kører kun ved et push til `main` efter grønne tests, med `contents: write`, og kører ingen kode fra repositoryet: det committer `coverage.xml` (Cobertura), `coverage.md` (totalen og én række pr. pakke) og `coverage.svg` (badget) til mappen `python/` i grenen `coverage` og committer intet, når de ikke er ændret. Filerne fra et C#-repository bliver i roden af grenen, så et repository med begge beholder begge. En README viser badget med `![coverage](https://git.tirsystem.com/OWNER/REPO/raw/branch/coverage/python/coverage.svg)`.

Statussene er `CI / python-tests` og `CI / python-coverage`, hver med begivenheden i parentes; `CD` venter ikke på dem. Et repository fravælger dem med `.python-tests-off`, hvis første linje giver begrundelsen, for eksempel når dets tests kræver en skærm, en browser, en tjeneste eller en hemmelighed. Et repository, der kører sine tests i et eget workflow, kører dem to gange, indtil det fjerner det workflow.

#### Python-formatkontrol

Et tredje job kontrollerer, at Python-koden er formateret, som ruff beder om, uden kalder ([ADR-0024](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0024-python-format-in-ci.md), MIL-030). Et andet trin i `detect` finder ud af, om det kører: i et Python-projekt med tests som ovenfor, medmindre roden har `.python-format-off`, hvis første linje angiver årsagen; `.python-tests-off` slår begge kontroller fra.

- `python-format` kører på hver pull request og hvert push til `main`, efter `detect`, med `contents: read`, og `python-tests` venter på det, så kæden er `secret-scan`, `detect`, `python-format`, `python-tests`, `python-coverage`. Det installerer `uv` i en fastlåst version efter at have kontrolleret dens SHA-256 og kører `ruff format --check .` med ruff 0.17.0, efter repositoryets egen ruff-konfiguration eller ruffs standardværdier, uden `framework/` og `shared-scripts/`. En fil, der ville ændre sig, gør jobbet rødt, og testene er `skipped`; loggen nævner filen, og rettelsen er at køre `ruff format` og committe resultatet. Det installerer hverken projektet eller dets testværktøjer.

Statussen er `CI / python-format`, med hændelsen i parentes; den er `skipped`, hvor jobbet ikke kører, og `python-tests` kører stadig, når den er sprunget over. `CD` venter ikke på det. Et repository, der kører `ruff format --check` i en workflow af sin egen, kan droppe det trin.

#### C- og C++-tests

To job mere bygger og tester et CMake-projekt med dækning, uden en kalder og uden en pakke at tilføje ([ADR-0025](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0025-cpp-tests-in-ci.md), MIL-031). Et trin i `detect` finder ud af, om repositoryet er et CMake-projekt med tests: roden har en sporet `CMakeLists.txt`, der kalder `enable_testing()` eller `include(CTest)`, og ingen `.cpp-tests-off`. Et `Makefile`- eller `meson.build`-projekt understøttes ikke og udelades med en besked. I ethvert andet repository er begge job `skipped`, hvilket opfylder det krævede mønster, og intet installeres.

- `cpp-tests` kører på hver pull request og hvert push til `main`, efter `detect`, med `contents: read`. Det bruger oversætterne fra runnerens image, installerer `cmake` 4.5.1 og `gcovr` 8.9 med `pip` i en mappe for sig, konfigurerer et Debug-build uden for repositoryet med `--coverage`, bygger, kører `ctest --output-on-failure` og udskriver linjedækningen. En mislykket konfiguration, build eller test gør det rødt, og loggen nævner de fejlende tests; det gør et projekt uden registrerede tests også. Dækningen har intet minimum.
- `cpp-coverage` kører kun ved et push til `main` efter grønne tests, med `contents: write`, og kører ingen kode fra repositoryet: det committer `coverage.xml` (Cobertura), `coverage.md` (totalen og én række pr. mappe) og `coverage.svg` (mærket) til mappen `cpp/` i grenen `coverage` og committer intet, når de ikke er ændret. De andre sprogs filer bliver, hvor de er, så et repository med flere beholder dem alle. En README viser mærket med `![coverage](https://git.tirsystem.com/OWNER/REPO/raw/branch/coverage/cpp/coverage.svg)`.
- `cpp-tests` kontrollerer derefter hukommelsen ([ADR-0029](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0029-valgrind-in-cpp-tests.md), MIL-043): det installerer `valgrind` med `apt-get` og kører testene en gang til under det, inklusive de programmer, de starter. Hukommelse, der er definitivt, indirekte eller muligvis tabt, eller en anden fejl fra Memcheck gør jobbet rødt, og loggen viser rapporten; en grøn kørsel har ingen egen kontrol, men loggen for `cpp-tests` har de to meddelelser `Valgrind: running the tests under Valgrind.` og `Valgrind passed: no memory error in N process(es).`. En sporet `valgrind.supp` i roden bruges som undertrykkelser (suppressions). En fil `.cpp-valgrind-off` i roden udelader kun denne kontrol, og dens første linje giver årsagen, for eksempel når projektet bygger med AddressSanitizer eller starter en fortolker i en test.

Statussene er `CI / cpp-tests` og `CI / cpp-coverage`, hver med hændelsen i parentes; `CD` venter ikke på dem. Et repository fravælger med `.cpp-tests-off`, hvis første linje giver årsagen, for eksempel når testene kræver en skærm, en tjeneste, et bibliotek, som runnerens image mangler, eller en anden oversætter end `gcc`. Et repository, der kører sine tests i en egen workflow, kører dem to gange, indtil det fjerner den workflow.

#### Rust-tests

Tre job mere kontrollerer, bygger og tester et Rust-projekt med dækning, uden en kalder og uden en pakke at tilføje ([ADR-0026](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0026-rust-tests-in-ci.md), MIL-032). To trin i `detect` finder ud af, hvad der gælder: roden har en sporet `Cargo.toml` og ingen `.rust-tests-off` (testene), og heller ingen `.rust-format-off` (formatkontrollen). I ethvert andet repository er jobbene `skipped`, hvilket opfylder det krævede mønster, og intet installeres.

- `rust-format` kører `cargo fmt --all --check` med `contents: read` før testene. En rød formatkontrol gør kørslen rød, og loggen nævner fravalgsfilen; en sprunget over holder ikke testene tilbage.
- `rust-tests` kører på hver pull request og hvert push til `main`, efter `detect` og `rust-format`, med `contents: read`. Det installerer `rustup` 1.29.3 (dets SHA-256 kontrolleres) i en mappe for sig, derefter værktøjskæden fra `rust-toolchain.toml` eller `rust-toolchain` (1.100.1, når der ingen er) med komponenterne `llvm-tools` og `rustfmt`, og `cargo-llvm-cov` 0.9.4. Det kører `cargo llvm-cov --workspace` (med `--locked`, når `Cargo.lock` er sporet) og udskriver linjedækningen; kilderne under `tests`, `benches` og `examples` udelades af rapporten. Et mislykket build eller en mislykket test gør det rødt, og loggen nævner de fejlende tests; dækningen har intet minimum.
- `rust-coverage` kører kun ved et push til `main` efter grønne tests, med `contents: write`, og kører ingen kode fra repositoryet: det committer `coverage.xml` (Cobertura), `coverage.md` (totalen og én række pr. mappe) og `coverage.svg` (mærket) til mappen `rust/` i grenen `coverage` og committer intet, når de ikke er ændret. De andre sprogs filer bliver, hvor de er. En README viser mærket med `![coverage](https://git.tirsystem.com/OWNER/REPO/raw/branch/coverage/rust/coverage.svg)`.

Statussene er `CI / rust-format`, `CI / rust-tests` og `CI / rust-coverage`, hver med hændelsen i parentes; `CD` venter ikke på dem. Et repository fravælger testene med `.rust-tests-off` og kun formatkontrollen med `.rust-format-off`; filens første linje giver årsagen, for eksempel når testene kræver en skærm eller en tjeneste, eller koden følger et andet format. Et repository, der kører sine tests i en egen workflow, kører dem to gange, indtil det fjerner den workflow.

#### Workflow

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

### CD

Et scoped workflow, den udgivende halvdel af pipelinen i ADR-0019. `changes` læser de stier, pushet ændrede; `wait-for-ci` aflæser committens status, til `CI / secret-scan`, `CI / detect`, `CI / validate`, `CI / opengrep` og `CI / release-check` for samme commit er grønne (instansen giver ingen hændelse, der starter et scoped workflow efter et andet), i op til 600 sekunder, som et repository kan ændre med variablen `CD_CI_WAIT_SECONDS`. En rød status stopper CD med det samme; en status, der stadig afventer efter ventetiden, stopper den, og det samme gør en manglende status ved et push, mens en manuel start fortsætter uden en manglende status. Derefter kører `release` (når `CHANGELOG.md` er ændret), `sync-milestones` (`docs/milestones/**` eller `docs/sqa/reviews/**`), `publish-wiki` (`docs/wiki/**`) og `sync-metadata` (hvert push) for deres egne stier, eller alle ved en manuel start. `cd.yml` angiver også en daglig tidsplan, som aldrig starter en kørsel: Gitea understøtter ikke `schedule` i et scoped workflow. De bevarer scripts, hemmeligheder og tilvalg fra de workflows, de afløser; en manuel start er en prøvekørsel, der hverken udgiver, publicerer eller skriver noget, medmindre `dry_run` slås fra (MIL-040). Statussene er `CD / <job> (<event>)`; `CD` er ikke et krævet tjek. Det erstatter de scopede workflows `release.yml`, `sync-milestones.yml`, `publish-wiki-pages.yml` og `sync-github-metadata.yml` fra versionerne før 4.0.0 ([ADR-0019](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0019-ci-and-cd-scoped-workflows.md)).

`sync-metadata` advarer også, uden at kørslen fejler, når beskrivelsen er uden for den længde, søgemaskiner accepterer ([repositoryindstillinger](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/guides/repository-settings.md#1-repository-settings)). En redigering af beskrivelsen eller emnerne på Gitea starter ingen kørsel: det næste push til `main` eller en manuel start af `CD` kopierer ændringen ([onboarding](Onboarding-da#hvornår-en-ændring-når-github)).

#### Workflow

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

### Validering af workflows

Repositoryets egen validering: de offline-tests, der er en betingelse for hver pull request.

#### Workflow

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


## Krav

- En Gitea-instans med Actions aktiveret og en runner med labelen `ubuntu-latest` og `python3`
- Til den scopede `CI` to slags runnere: en med labelen `ubuntu-light` (1 CPU og 1,5 GB passer) til kontrollerne, formateringerne og udgivelsen af dækningen, og en med labelen `ubuntu-heavy` (3 CPU'er og 2 GB passer) til `csharp-tests`, `csharp-format`, `csharp-supply-chain`, `python-tests`, `cpp-tests` og `rust-tests`; et job venter, mens runnerne med dets label er optaget
- Et konfigureret GitHub push-spejl på Gitea-repositoryet (højst ét; repositories uden spejl springes over uden fejl)
- Repository-secrets:
  - `TOKEN_FOR_GITEA_REPO`: Gitea API-token (kun tokenet, ingen JSON)
  - `TOKEN_FOR_GITHUB_REPO`: et GitHub personal access token, der må redigere spejl-repositoryet (kun tokenet, ingen JSON)
  - `TOKEN_FOR_GITEA_WIKI` (kun for repositories, der publicerer en wiki, se [tilslutningsvejledningen](Onboarding-da)): et Gitea-token, der kan skrive til wikien, gemt som en secret i repositoryets organisation; der er ingen reserve til `TOKEN_FOR_GITEA_REPO`


## Opsætning

Der skal ikke installeres afhængigheder; workflowet bruger kun Pythons standardbibliotek.

1. Klon repositoryet:
   ```bash
   git clone ssh://git@git.tirsystem.com:10022/TirSystem/git-workflows.git
   ```
2. Tilføj de secrets, der er nævnt under [Krav](#krav), til repositoryets indstillinger i Gitea.
3. Konfigurer GitHub push-spejlet i repositoryets indstillinger.


## Kørsel

Workflows kører automatisk ved push til `main`. Den daglige tidsplan, som `cd.yml` angiver, kører ikke, fordi Gitea ikke understøtter `schedule` i et scoped workflow. For at køre manuelt skal du starte **CD** (jobbet `sync-metadata` synkroniserer beskrivelsen og emnerne) via `workflow_dispatch` fra fanen Actions i Gitea, for eksempel efter en redigering af beskrivelsen, som ikke selv starter en kørsel.


## Tests

Workflow-filerne og scripts i `tools/` valideres af offline-tests, som hverken kræver netværksadgang eller secrets:

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r tests/requirements.txt
python -m coverage run -m pytest -q tests
python -m coverage report
```

De samme kontroller kører ved hver pull request og hvert push til `main` gennem [`validate-workflows.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/validate-workflows.yml). De parser alle workflows som YAML, kontrollerer at ingen indlejrer Python, kompilerer scripts i `tools/`, kræver eksplicitte jobtilladelser og tester parsing af credentials, parsing af push-spejlets adresse og synkroniserings- og publiceringsforløbene mod et falsk API. Kørslen fejler, når linje- og forgreningsdækningen af `tools/` er under 95 % (`.coveragerc`).

Efter en ændring af synkroniseringsworkflowet skal du også starte **Sync GitHub mirror metadata** manuelt i Gitea og sammenligne beskrivelsen og emnerne på GitHub-spejlet.

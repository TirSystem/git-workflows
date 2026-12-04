<!-- translation of Upgrading.md, source sha256 30b770d98a11 -->

> Dette er en oversættelse af [`Upgrading`](Upgrading). Den engelske side er autoritativ, og ændringer her bliver overskrevet, næste gang wikien publiceres.

[English](Upgrading) · **Dansk** · [Bahasa Melayu](Upgrading-ms)

# Opgradering til en ny version af de fælles workflows

Sådan tager en softwareudvikler en ny udgivelse af de fælles workflows i brug uden risiko: læs changelog, prøv opdateringen ét sted, og gå tilbage, hvis den fejler. Versionsreglerne er udgivelsesprocessens: én version for hele repositoryet, tags `vMAJOR.MINOR.PATCH` og et flytbart major-tag `vMAJOR`.

## Hvilken version du følger

| I din `uses:`-linje | Du modtager | Brug den, når |
| --- | --- | --- |
| `@v1.2.0` | aldrig noget nyt | en pipeline ikke må ændre sig |
| `@v1` | kun kompatible udgivelser (minor og patch) | standardvalget for et projekt |
| `@main` | alt, også uudgivet | aldrig; kun til dette repositorys egne tests |

En udgivelse, der bryder kompatibiliteten, får en ny major-version (`v2`), så en pipeline på `@v1` aldrig modtager den, før du selv ændrer linjen.

Den aktuelle major-version er `v4`; `v3` understøttes stadig. `v1` og `v2` understøttes ikke fra 2026-12-04: deres tags bliver, så en pipeline, der er fastlåst til dem, kører stadig, men de får ingen rettelser, heller ikke sikkerhedsrettelser. Flyt sådan en pipeline til `@v4` med trinene nedenfor.

Kvalitetskontrol-workflowene (`quality-checks.yml`, `quality-checks-cpp.yml` og `quality-checks-csharp.yml`) og kodemålings-workflowet (`code-metrics.yml`) henter deres scripts ved deres input `tools-ref`, som som standard er det aktuelle major-tag (`v4`). For at fastlåse et helt skal du kalde det ved et præcist tag og sætte `tools-ref` til samme tag; ellers følger scriptet major-tagget.

De scoped workflows **CI** (`ci.yml`) og **CD** (`cd.yml`) leveres af instansen og står ikke i dine `uses:`-linjer; du kan ikke fastlåse dem, men de henter deres scripts ved major-tagget. `CD` publicerer `docs/wiki/` (jobbet `publish-wiki`) og spejlets metadata (jobbet `sync-metadata`) af sig selv. Et repository, der kaldte `publish-wiki-pages.yml` med `uses:`, behøver ikke længere kaldet: fjern kaldeworkflowet. Wiki-publiceringen sletter ikke sider, der ikke er i mappen.

## Påkrævede checks: fra de seks scoped workflows til `CI` og `CD`

Udgivelse 4.0.0 erstatter de seks scoped workflows med `ci.yml` (`CI`) og `cd.yml` (`CD`) ([ADR-0019](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0019-ci-and-cd-scoped-workflows.md)). En branch-regel, der kræver et check ved dets gamle navn, ville vente på et check, der ikke længere kører, så navnene skifter:

| Gammelt påkrævet check | Nyt påkrævet check | Bemærkninger |
| --- | --- | --- |
| `TirSystem/git-workflows: Validate / *` | `TirSystem/git-workflows: CI / validate (pull_request)` | Samme validering, samme tilvalg. |
| `TirSystem/git-workflows: OpenGrep / *` | `TirSystem/git-workflows: CI / opengrep (pull_request)` | Samme scanning, samme tilvalg. |
| `TirSystem/git-workflows: Release / *` | `TirSystem/git-workflows: CI / release-check (pull_request)` | Pull request-tjekket af changelog; selve udgivelsen er flyttet til `CD / release (push)`, som ikke er påkrævet. |
| (ny) | `TirSystem/git-workflows: CI / secret-scan (pull_request)` | Hemmelighedsscanningen, først i kørslen; den springer de tre jobs over, hvis den finder en hemmelighed. |
| `TirSystem/git-workflows: Publish wiki / *`, `Sync GitHub mirror metadata / *`, `Publish accepted milestones / *` | `CD / publish-wiki`, `CD / sync-metadata`, `CD / sync-milestones` | Aldrig påkrævede; de kører ved et push, så der er intet at ændre. |

En regel, der kræver `TirSystem/git-workflows: *`, behøver ingen ændring: hver status, der matcher, skal være grøn, gammel som ny. En regel med statuskontrol slået fra behøver heller ingen.

`tools/migrate_required_checks.py` ændrer de regler, der nævner de gamle checks. Det kræver `TOKEN_FOR_GITEA_REPO` (tokenet skal have lov til at ændre branch-regler) og gør intet, medmindre du angiver `--apply`. Brug de to faser i denne rækkefølge:

1. **Nu, mens begge sæt workflows kører:** `python tools/migrate_required_checks.py add` viser planen; tilføj `--apply` for at sætte de nye navne ved siden af de gamle. Så kræver intet et check, der ikke kan køre.
2. **Når 4.0.0 har fjernet de seks gamle filer:** `python tools/migrate_required_checks.py remove` viser planen; tilføj `--apply` for at fjerne de gamle navne. Én ændring pr. regel, så en regel aldrig har færre checks, end den skal have.

Begræns en kørsel med `--repo ejer/navn` eller `--owner navn` (begge kan gentages). Arkiverede repositories springes over. Efter hver ændring læses reglen tilbage og sammenlignes; en fejl i ét repository rapporteres, og de andre fortsætter, og afslutningskoden er 1, hvis noget fejlede.

## Aflæsning af en changelog-post

Åbn `CHANGELOG.md` i `TirSystem/git-workflows` eller tagget udgivelsesside. En post har op til fire grupper:

| Gruppe | Hvad den betyder for dig |
| --- | --- |
| Breaking | Du skal handle: et navn, et input, en secret eller en standardværdi er ændret. En udgivelse med denne gruppe har en ny major-version |
| Added | Intet at gøre; et nyt valgfrit input, workflow eller en ny funktion |
| Changed | Intet at gøre; ingen synlig virkning for eksisterende kaldere |
| Fixed | Intet at gøre; en rettelse, du modtager på `@v1` |

En post, der ændrer credentials, tokens eller tilladelser, siger det; kontroller dine secrets, før du opgraderer.

## Afprøvning af en opdatering

1. Ændr versionen i **ét** repository på en gren:
   ```yaml
   jobs:
     quality:
       uses: TirSystem/git-workflows/.gitea/workflows/quality-checks.yml@v2
   ```
2. Åbn en pull request, og læs kørslen. En mislykket kontrol viser værktøj, fil og meddelelse (se vejledningen til aflæsning af kvalitetskontrollens resultater).
3. For en udgivelse, der bryder kompatibiliteten, følges opgraderingsnoterne i changelog-posten, og trinnet gentages.
4. Når pull requesten er grøn, foretages den samme ændring i de øvrige repositories.

## Tilbage igen

1. Ret linjen tilbage til det forrige præcise tag, fx `@v1.2.0`, og flet. Præcise tags slettes eller flyttes aldrig, så det virker altid.
2. Fortæl vedligeholderne, hvilken udgivelse der fejlede, og hvad du så, så major-tagget kan flyttes tilbage og en rettelse udgives.

## Når noget er uklart

| Symptom | Sandsynlig årsag | Rettelse |
| --- | --- | --- |
| Kørslen siger, at workflowet ikke kan findes | Tagget findes ikke, eller stien er forkert | Kontroller tagget på udgivelsessiden og stien `.gitea/workflows/quality-checks.yml` |
| En grøn pipeline blev rød efter en udgivelse på `@v1` | En kompatibel udgivelse burde ikke gøre det | Fastlås det forrige præcise tag, og meld det som en defekt |
| Et input accepteres ikke længere | En udgivelse, der bryder kompatibiliteten, har omdøbt det | Læs gruppen Breaking i posten |

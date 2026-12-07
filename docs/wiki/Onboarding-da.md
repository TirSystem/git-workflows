<!-- translation of Onboarding.md, source sha256 b14b13b6d0f5 -->

> Dette er en oversættelse af [`Onboarding`](Onboarding). Den engelske side er autoritativ, og ændringer her bliver overskrevet, næste gang wikien publiceres.

[English](Onboarding) · **Dansk** · [Bahasa Melayu](Onboarding-ms)

# Tilslutning af et repository

Sådan får en DevOps-professionel et TirSystem-repository til at bruge den fælles metadatasynkronisering, jobbet `sync-metadata` i det scopede workflow `CD`, og hvilke runners det kræver. Denne vejledning dækker det job; de øvrige jobs i `CD` og det scopede workflow `CI` har deres egne vejledninger.

## Hvad er verificeret

| Punkt | Status |
| --- | --- |
| Gitea-version | 1.27.3 |
| Metadatasynkroniseringen kører i dette repository som et scoped workflow | Verificeret med det tidligere workflow `sync-github-metadata.yml`: kørsel 16, `workflow_dispatch`, gennemført. Den fil er erstattet af jobbet `sync-metadata` i `.gitea/scoped_workflows/cd.yml` (ADR-0019); denne tabel registrerer ingen kørsel af det nye job. |
| Samme workflow gælder automatisk for andre repositories | Verificeret med det tidligere workflow 2026-10-10: det kørte, uden en kopi i repositoryet, i repositories i `TirSystem`, `TirSystem-BashScript`, `vl-staal` og `Tirsvad-Udemy-100-days-of-code` (fx `TirSystem/sqa-qc-checklists` og `TirSystem-BashScript/RepoFoundry`). Scriptet, det kørte, ændrede sig, når dette repositorys script ændrede sig. |

Leveringen er automatisk, så et repository behøver ingen kopi af workflowet. Secrets deles ikke mellem organisationer: hver organisation skal have sine egne (trin 3).

## Trin

1. **Kontroller forudsætningerne** i repositoryet: Actions er aktiveret, og en runner med labelen `ubuntu-latest` og `python3` er online (se [Runners](#runners)).
2. **Konfigurer ét GitHub push-spejl** i repositoryets indstillinger (Settings, Repository, Mirror settings, Push mirror). Workflowet fejler, hvis der er flere GitHub-spejle. Hvis der ingen er, lykkes det uden at synkronisere noget.
3. **Tilføj de to secrets** i repositoryets (eller organisationens) indstillinger med de scopes, der står i [credentials.md](Credentials-da). Workflowet kører i alle organisationens repositories, så gem secrets én gang pr. organisation; et repository i en anden organisation kan ikke se dem:
   - `TOKEN_FOR_GITEA_REPO`
   - `TOKEN_FOR_GITHUB_REPO` (kun GitHub-tokenet)
4. **Lever workflowet:** scoped workflows gælder for alle repositories på denne instans, så der er intet at kopiere. Kun hvor scoped levering ikke er sat op, kopieres `.gitea/scoped_workflows/cd.yml` (jobbet `sync-metadata` er en del af den) fra `TirSystem/git-workflows` til `.gitea/workflows/` i mål-repositoryet; fastlås kopien til en gennemgået version, og kopier igen, når den ændres.
5. **Angiv en beskrivelse og emner** på Gitea-repositoryet, så der er noget at synkronisere. Beskrivelsen er mindst 21 tegn og højst den mindste af `157 - len(name)` og `146 - len(owner/name)`, hvor `owner/name` er GitHub-mirrorets: søgemaskiner markerer en side, hvis metabeskrivelse ikke er 25 til 160 tegn, og hver host føjer repositorynavnet til den ([hvorfor](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/guides/repository-settings.md#1-repository-settings)).
6. **Kør det én gang manuelt:** Actions, **CD**, Run workflow. En manuel start kører alle jobs i `CD`; milepælssynkroniseringen er en tørkørsel, medmindre inputtet `dry_run` sættes til false. Loggen fra jobbet `sync-metadata` skal slutte med `Synced description and topics to <owner>/<repo>.`, og GitHub-repositoryet skal vise samme beskrivelse og emner. En linje `::warning::[description]` betyder, at beskrivelsen er uden for længden i trin 5; kørslen forbliver grøn.
7. Hvis det fejler, brug [troubleshooting.md](Troubleshooting-da).

## Hvornår en ændring når GitHub

En redigering af beskrivelsen eller emnerne på Gitea starter ingen kørsel. GitHub-mirroret beholder den gamle tekst, indtil jobbet `sync-metadata` kører igen:

| Hvad der sker | Kopierer ændringen |
| --- | --- |
| Et push til `main` | Ja |
| En manuel start: Actions, **CD**, Run workflow | Ja; brug den lige efter en redigering |
| Den daglige tidsplan (03:17 UTC), som `cd.yml` angiver | Nej: Gitea understøtter ikke `schedule` i et scoped workflow |

Jobbet venter på `CI` for den commit, det kører på. En rød `CI`-status, eller en der stadig afventer, når ventetiden udløber, stopper kørslen, og intet kopieres, så ret `CI` først.

## Publicér en wiki (valgfrit)

Jobbet `publish-wiki` i det scopede workflow `CD` kopierer Markdown-siderne i `docs/wiki/` til repositoryets wiki, når en ændring af `docs/wiki/` flettes til `main`. Instansen leverer det til alle repositories, så der er intet at kalde eller kopiere; et repository uden en `docs/wiki/`-mappe springes over. Sider, der er i wikien men ikke i mappen, beholdes. En mappe uden `_Footer.md` får en standardside `_Footer`, som Gitea viser under hver wikiside, og som linker til SQA and QC Framework. Vil du erstatte den, så tilføj din egen `docs/wiki/_Footer.md`; en sidefod skrevet i hånden i wikien erstattes ved næste publicering, så hold din egen i mappen. Wikien findes som minimum på engelsk og på produktejerens sprog.

1. Aktivér wikien i repositoryets indstillinger.
2. Tilføj Markdown-sider til `docs/wiki/`. Filnavnet er sidens navn: `Home.md` er forsiden. En bindestreg i navnet er et mellemrum i sidens navn: `Home-da.md` er siden "Home da", og et link til den er `[Dansk](Home-da)`.
3. Gem `TOKEN_FOR_GITEA_WIKI` som en secret i repositoryets organisation med det scope, der står i [credentials.md](Credentials-da).
4. Flet ændringen til `main`. Loggen skal slutte med `Published <n> page(s) to the wiki of <owner>/<repo>`.

## Runners

| Punkt | Værdi |
| --- | --- |
| Label, som workflowene bruger | `ubuntu-latest` |
| Labels, som runneren på denne instans tilbyder | `ubuntu-latest`, `ubuntu-24.04`, `ubuntu-22.04` |
| Værktøjer, jobbet `sync-metadata` skal bruge | `python3` (kun standardbiblioteket), udgående HTTPS til Gitea API og `api.github.com` |
| Kræves af `actions/checkout` (bruges af workflowene `CI` og `CD`) | `git` og Node.js, normalt i runner-imaget |

**Kontroller, at en passende runner er online** (kræver tilladelse til at se runners):

```bash
curl -s -H "Authorization: token $TOKEN_FOR_GITEA_REPO" \
  https://git.tirsystem.com/api/v1/repos/<owner>/<repo>/actions/runners
```

For runners, der deles af hele instansen, bruger en administrator `/api/v1/admin/actions/runners`. På skrivetidspunktet er lister for repository og organisation tomme, og én runner på instansniveau (`36cd20104923`) er `online`.

**Offline eller inkompatibel runner**

| Symptom | Sandsynlig årsag | Handling |
| --- | --- | --- |
| Kørslen bliver stående som `waiting` | Ingen online runner har den label, der står i `runs-on` | Start runneren, eller registrer én med labelen |
| Jobbet fejler i starten med en manglende kommando | Runner-imaget mangler `python3`, `git` eller Node.js | Brug et image, der har dem |
| Jobbet kan ikke nå API'et | Runneren har ingen udgående HTTPS | Ret runnerens netværks- eller proxyindstillinger |

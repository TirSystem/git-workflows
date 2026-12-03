<!-- translation of EnglishComments.md, source sha256 6cd876725d1b -->

> Dette er en oversættelse af [`EnglishComments`](EnglishComments). Den engelske side er autoritativ, og ændringer her bliver overskrevet, næste gang wikien publiceres.

[English](EnglishComments) · **Dansk** · [Bahasa Melayu](EnglishComments-ms)

# Kommentarer i kildekoden på engelsk

Sådan kontrolleres det, at kommentarerne og docstrings i en pull request er på
engelsk. Kontrollen skriver én kommentar på pull requesten, der nævner
forfatteren. Den ændrer ingen fil og sender ingen kildetekst ud af instansen.
Beslutningen bag er ADR-0012 i dette repository; jobbet i det scopede `CI` er
tillægget til ADR-0019 af 2026-12-03.

Kontrollen kan køres på to måder:

- **Jobbet `english-comments` i det scopede `CI`.** Det kører på hver pull
  request i hvert repository i organisationen, uden at der skal skrives nogen
  fil. Det rapporterer kun: et fund er en advarsel, og jobbet forbliver grønt.
- **Det genbrugelige workflow `english-comments.yml`.** Et repository kalder det
  fra et af sine egne workflows. Det lader kørslen fejle ved et fund, og dets
  inputs styrer omfanget, tærsklen og de fastlåste versioner.

Et repository behøver ingen kalder for at blive kontrolleret. Kald kun det
genbrugelige workflow, når et fund skal få kørslen til at fejle, eller når en
af jobbets standardværdier ikke passer. Hvornår et repository bruger det ene
eller det andet, står i rækkerne English comments og CI i
[adoptionsreglerne](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/guides/adoption-rules.md).

## Jobbet i det scopede CI

`english-comments` kører efter `secret-scan`, side om side med `validate`,
`opengrep` og `release-check`, og kun på pull requests. Dets status er
`CI / english-comments (pull_request)`; ved et push melder det `skipped`, så `CD`
ikke venter på det. Er `secret-scan` rødt, springes det over. Det kører
`tools/english_comments_job.py` fra dette repository på hovedversionstagget `v4`
og kontrollerer kommentarerne på de linjer, pull requesten tilføjer, med
standardværdierne i tabellen nedenfor.

Det rapporterer kun: et fund skrives som `::warning` og i loggen som
`file:line: looks Danish (0.93): "the comment"`, kommentaren på pull requesten
opregner fundene og nævner forfatteren, og jobbet slutter grønt. En mislykket
installation eller en indstilling, der ikke kan læses, giver også kun en
advarsel. En senere milepæl kan gøre jobbet blokerende; indtil da stopper et
fund ikke en sammenfletning.

Et scoped job har ingen inputs, så dets indstillinger er filer i roden af
repositoryet. Hver fil har én post pr. linje; `#` starter en kommentar:

| Fil | Virkning |
| --- | --- |
| `.english-comments-off` | Repositoryet kontrolleres ikke: jobbet slutter grønt med meddelelsen `not checked` og citerer filens første linje. Skriv begrundelsen der, for eksempel at projektets sprogregel tillader kommentarer på andre sprog |
| `.english-comments-exclude` | Stimønstre, der ikke kontrolleres, som inputtet `exclude` (`*` og `**` er jokertegn) |
| `.english-comments-words` | Ord, der aldrig bedømmes, som filen i inputtet `allowed-words-file` |

Uden nogen af filerne kontrolleres repositoryet uden undtagelser og uden
tilladte ord. Jobbet skriver sin kommentar med kørslens eget token, som ikke
kræver nogen secret; på en pull request fra en fork har det token kun
læseadgang, så der skrives ingen kommentar, og fundene står kun i loggen.

Et repository, der også kalder det genbrugelige workflow, kører kontrollen to
gange. Begge leder efter den samme kommentar på pull requesten, så der stadig er
én kommentar, men pull requesten viser to kontroller. Fjern kalderen, medmindre
kørslen skal fejle ved et fund.

## Kald af det genbrugelige workflow

```yaml
name: English comments

on:
  pull_request:

jobs:
  english-comments:
    uses: TirSystem/git-workflows/.gitea/workflows/english-comments.yml@v2
    with:
      exclude: "docs/generated/**"
      allowed-words-file: .english-comments-allowed-words
```

| Input | Standard | Betydning |
| --- | --- | --- |
| `scope` | `changed` | `changed` kontrollerer kommentarerne på de linjer, pull requesten tilføjer; `all` kontrollerer hver sporet fil |
| `exclude` | | Kommasepareret liste af fil- eller stimønstre, der ikke kontrolleres (`*` og `**` er jokertegn) |
| `allowed-words-file` | | En fil i repositoryet med ord, der aldrig bedømmes, ét pr. linje; `#` starter en kommentar |
| `threshold` | `0.6` | Sandsynligheden, over 0 og højst 1, hvorfra en kommentar regnes for ikke at være engelsk |
| `min-words` | `3` | En kommentar med færre ord bedømmes ikke |
| `langid-version`, `numpy-version` | `1.1.6`, tom: `2.1.3` under Python 3.11, `2.4.6` fra 3.11 | De fastlåste pakker, detektoren bruger |
| `tools-ref` | den nuværende hovedversion | Det tag i dette repository, hvis scripts køres; fastlås det sammen med workflowet |

Den valgfri secret `REPORT_TOKEN` er et Gitea-token, der må kommentere på pull
requests. Uden den bruger workflowet kørslens eget token, så kommentaren
skrives af Actions-botten. En pull request fra en fork har et token med kun
læseadgang: kontrollen får stadig kørslen til at fejle, men der skrives ingen
kommentar.

## Hvad der kontrolleres

Kommentarerne og docstrings i filer på de sprog, kodetælleren kender
([kodemålinger](CodeMetrics)): Python, shell, PowerShell, C, C++, C#, Java,
JavaScript, TypeScript, Go, Rust og SQL. Strenge og kode læses ikke. Kommentarlinjer
efter hinanden danner en blok. Hver linje i en blok bedømmes for sig (mindst fire ord og en
sandsynlighed på mindst 0,7), så en engelsk linje ikke kan skjule en dansk ved siden af; når ingen linje
markeres, bedømmes blokken som helhed (mindst `min-words` ord og `threshold`), så en sætning delt over korte
linjer ikke overses.

Før en blok bedømmes, fjernes alt, der ikke er et ord: stier, URL'er, tilvalg
(`--output`), filnavne, identifikatorer (`snake_case`, `camelCase`), tal,
akronymer og konstanter (`JSON`), en indledende etiket som `Usage:` og ordene
i filen med tilladte ord. En blok med færre end `min-words` ord tilbage
bedømmes ikke, så en kort kommentar slipper igennem. Kommentarer, der
konfigurerer et værktøj (`noqa`, `type:`, `pragma`, `shellcheck`), læses ikke.

## Når kontrollen finder en kommentar

Jobbet i `CI` slutter grønt med advarsler, som beskrevet ovenfor. Det
genbrugelige workflow lader kørslen fejle: hvert fund vises som en annotation
(`::error file=...,line=...`) og i loggen som `file:line: looks Danish (0.93): "the comment"`, og én kommentar
på pull requesten opregner dem og nævner forfatteren. En ny kørsel opdaterer den
kommentar; når pull requesten består, markeres kommentaren som løst og nævner
ikke længere nogen.

Ret det ved at skrive kommentaren om på engelsk. For et citat eller et navn, der
ikke er engelsk, kan du enten skrive `english-comments: ignore` i kommentaren
(det springer hele den kommentarblok over, den står i), eller tilføje ordet til
filen med tilladte ord (`.english-comments-words` for jobbet i `CI`).

## Blokering af sammenfletningen

Jobbet i `CI` rapporterer kun, så et fund blokerer aldrig en sammenfletning,
selv om reglerne i grenbeskyttelsen kræver jobbet med mønsteret
`TirSystem/git-workflows: *` ([repository-indstillinger](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/guides/repository-settings.md)).
Kald det genbrugelige workflow for at blokere sammenfletningen ved et fund.

En fejlende kørsel af det genbrugelige workflow blokerer ikke i sig selv en
sammenfletning. Markér kontrollen
som påkrævet i grenbeskyttelsen af målgrenen: kør workflowet én gang på en pull
request og vælg dets post på listen over statuskontroller (det præcise navn
dannes af det kaldende workflow, dets job og hændelsen). At indstille
grenbeskyttelse er repositoryejerens handling; workflowet ændrer den ikke.

## Hvor præcis den er

Detektoren er `langid`, begrænset til engelsk, dansk, norsk, svensk, tysk,
fransk, malajisk, indonesisk og hollandsk. På repositoryets korpus markerer den
ingen af 300 engelske kommentarer, 44 af 45 danske og 41 af 45 malajiske
kommentarer og alle 48 tyske, svenske, norske og franske (ADR-0012). Dens
grænser:

- en kommentar på ét eller to ord, eller en der mest består af navne, bedømmes ikke;
- en kommentar på dårligt engelsk slipper igennem, og en kommentar, der blander
  engelske fagudtryk med få danske eller malajiske ord, kan slippe igennem;
- korpussets danske og malajiske kommentarer er skrevet til testen og ikke samlet
  fra rigtig kode, så rigtig kode vil vise andre fejl. Meld en misset kommentar
  eller et falsk fund med kommentaren, så kommer den med i korpussen.

## Fejlfinding

| Besked | Årsag |
| --- | --- |
| `[configuration] give --base` | Workflowet blev startet af en hændelse, der ikke er en pull request, med `scope: changed`; kald det på `pull_request` eller brug `scope: all` |
| `[configuration] git diff failed` | Basisgrenen findes ikke i checkout; workflowet henter hele historikken, så tjek at pull requesten har en målgren |
| `[configuration] langid is not installed` | Installationstrinnet fejlede; tjek de fastlåste versioner |
| `[permissions] ... may not comment on pull requests` | Tokenet må ikke kommentere; giv `REPORT_TOKEN` skriveadgang til issues og pull requests |
| `not checked: .english-comments-off says '...'` | Jobbet i `CI` fandt fravalgsfilen; slet den for at få repositoryet kontrolleret |
| `The language detector is not installed, so nothing was checked.` | Installationstrinnet i jobbet i `CI` fejlede: dets advarsel `could not be installed` og outputtet fra pip over den viser årsagen. Jobbet rapporterer kun og slutter grønt |
| `the comment on the pull request could not be written` | Kørslens token må ikke kommentere, for eksempel på en pull request fra en fork; fundene står i jobbets log |
| Et fund, der ikke er et fund | Tilføj ordene til filen med tilladte ord, eller `english-comments: ignore` til kommentaren |

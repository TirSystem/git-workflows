<!-- translation of Home.md, source sha256 851ed93a1b2a -->

> Ini ialah terjemahan [`Home`](Home). Halaman bahasa Inggeris ialah teks yang sah, dan perubahan di sini akan ditimpa pada penerbitan wiki yang seterusnya.

[English](Home) · [Dansk](Home-da) · **Bahasa Melayu**

# TirSystem GitHub Actions

Koleksi aliran kerja (workflow) Gitea Actions yang boleh digunakan semula untuk profesional DevOps dan jurutera perisian yang mengusahakan projek TirSystem.


## Gambaran keseluruhan

Repositori ini ialah koleksi pusat bagi automasi yang boleh digunakan semula untuk repositori TirSystem. Repositori utama berada di `git.tirsystem.com` (Gitea) dan dicerminkan dengan push ke GitHub.

Ia mengandungi empat belas aliran kerja: penyegerakan metadata ke cermin GitHub, penerbitan wiki (scoped, untuk setiap repositori yang mempunyai folder `docs/wiki/`), semakan kualiti bersama untuk Python dan shell, untuk C dan C++ serta untuk C#, metrik kod dan lencana liputan, semakan bahawa komen ditulis dalam bahasa Inggeris, imbasan keselamatan statik dengan OpenGrep (scoped), pengesahan fail aliran kerja dan skrip shell bagi setiap repositori (scoped), aliran kerja keluaran (scoped, dimulakan secara manual), penerbitan pencapaian (milestone) yang diterima (scoped, untuk setiap repositori yang mempunyai folder `docs/milestones/`) dan pengesahan repositori sendiri. Ia disenaraikan dengan tujuan dan rajah di bawah [Aliran kerja](#aliran-kerja).


## Aliran kerja

Terdapat empat belas aliran kerja dalam repositori ini. Aliran kerja **scoped** dihantar oleh instans ke setiap repositori organisasi TirSystem dan tidak memerlukan apa-apa dalam repositori; aliran kerja **boleh guna semula** dipanggil oleh sebuah repositori dengan `uses:`; yang lain hanya berjalan di sini. Rajah ialah kod sumber PlantUML dan dalam bahasa Inggeris.

| Aliran kerja | Fail | Jenis | Bermula apabila | Tujuan |
| --- | --- | --- | --- | --- |
| Sync GitHub mirror metadata | [`sync-github-metadata.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/scoped_workflows/sync-github-metadata.yml) | Scoped | push ke `main`, manual, setiap hari 03:17 UTC | Menyalin penerangan dan topik repositori Gitea ke push mirror GitHub-nya |
| Publish wiki pages | [`publish-wiki-pages.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/scoped_workflows/publish-wiki-pages.yml) | Scoped | push ke `main` yang mengubah `docs/wiki/**`, manual | Menerbitkan halaman dalam `docs/wiki/` ke wiki repositori; dilangkau jika folder itu tiada |
| OpenGrep | [`opengrep.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/scoped_workflows/opengrep.yml) | Scoped | pull request, push ke `main`, manual | Mengimbas repositori dengan OpenGrep (LGPL-2.1) dan set peraturan komunitinya yang dikunci tanpa log masuk; dapatan bertahap `ERROR` menggagalkan larian, yang lain disenaraikan; dilangkau jika tiada fail yang dijejaki diimbas |
| CI | [`ci.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/scoped_workflows/ci.yml) | Scoped | pull request, push ke `main`, manual | Separuh semakan daripada saluran paip: `secret-scan` dahulu (Gitleaks; satu dapatan menggagalkan larian dan melangkau yang lain), kemudian `validate`, `opengrep` dan `release-check` serentak; statusnya ialah `CI / <job> (<event>)`. Ditambah di sebelah enam fail lama dalam peralihan berperingkat ADR-0019; ia menggantikannya dalam 4.0.0 |
| CD | [`cd.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/scoped_workflows/cd.yml) | Scoped | push ke `main`, setiap hari 03:17 UTC, manual (penyegerakan pencapaian ialah larian percubaan secara lalai) | Separuh penerbitan daripada saluran paip: `changes` membaca laluan push, `wait-for-ci` menunggu empat status `CI` bagi commit itu, kemudian `release`, `sync-milestones`, `publish-wiki` dan `sync-metadata` berjalan untuk laluan masing-masing. Statusnya ialah `CD / <job> (<event>)`. Ditambah di sebelah enam fail lama dalam peralihan berperingkat ADR-0019; ia menggantikannya dalam 4.0.0 |
| Validate | [`validate.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/scoped_workflows/validate.yml) | Scoped | pull request, push ke `main`, manual | Menyemak fail aliran kerja (kriteria `WF` yang boleh diputuskan oleh skrip) dan menjalankan shellcheck dan shfmt pada skrip shell yang dijejaki; ralat menggagalkan larian, `WF-5` ialah amaran; hijau jika tiada apa-apa untuk disahkan |
| Quality checks | [`quality-checks.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/quality-checks.yml) | Boleh guna semula (`workflow_call`) | panggilan daripada repositori lain | Menjalankan ruff, mypy, shellcheck dan shfmt pada fail yang dijejaki dan tidak mengubah apa-apa |
| Quality checks C++ | [`quality-checks-cpp.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/quality-checks-cpp.yml) | Boleh guna semula (`workflow_call`) | panggilan daripada repositori lain | Menjalankan clang-format dan clang-tidy pada versi tepat pada fail C dan C++ yang dijejaki dan tidak mengubah apa-apa |
| Quality checks C# | [`quality-checks-csharp.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/quality-checks-csharp.yml) | Boleh guna semula (`workflow_call`) | panggilan daripada repositori lain | Menjalankan `dotnet format` dan `dotnet build` pada .NET SDK 10 atau lebih baharu yang tepat dan tidak mengubah apa-apa |
| Code metrics | [`code-metrics.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/code-metrics.yml) | Boleh guna semula (`workflow_call`) | panggilan daripada repositori lain | Mengira fail kod dan baris kod (tanpa baris komen dan baris kosong), membaca laporan liputan Cobertura dan melakukan commit tiga lencana SVG ke cabang `badges` |
| English comments | [`english-comments.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/english-comments.yml) | Boleh guna semula (`workflow_call`) | panggilan daripada repositori lain, pada pull request | Menilai bahasa komen dan docstring yang ditambah oleh pull request, menggagalkan larian apabila ada yang bukan bahasa Inggeris dan menulis satu komen pada pull request yang menyebut penulisnya |
| Release | [`release.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/scoped_workflows/release.yml) | Scoped | push ke cabang lalai yang mengubah `CHANGELOG.md`, atau secara manual untuk mencuba semula (tanpa borang; versi ialah entri bernombor terbaru dalam `CHANGELOG.md`), dan pull request sebagai semakan yang tidak menulis apa-apa | Mencipta tag versi, halaman keluaran dan, dari 1.0.0, tag major bagi mana-mana repositori selepas semakan; memerlukan secret `TOKEN_FOR_GITEA_RELEASE` tanpa sandaran |
| Menerbitkan milestone yang diterima | [`sync-milestones.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/scoped_workflows/sync-milestones.yml) | Scoped | push ke cabang utama yang mengubah `docs/milestones/**` atau `docs/sqa/reviews/**`, manual (larian percubaan secara lalai) | Mencipta atau mengemas kini milestone Gitea dan isu bagi setiap milestone yang Accepted dengan semakan Go; dilangkau jika `docs/milestones/` tiada; memerlukan secret `TOKEN_FOR_GITEA_REPO` dan `TOKEN_FOR_GITEA_ISSUES` tanpa fallback |
| Validate workflows | [`validate-workflows.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/validate-workflows.yml) | Repositori ini sahaja | pull request, push ke `main`, manual | Menghurai setiap aliran kerja sebagai YAML dan menjalankan ujian luar talian |

### Menyegerakkan metadata GitHub

Menyegerakkan penerangan dan topik repositori Gitea ke push mirror GitHub.

#### Jadual (cron)

Setiap hari pada 03:17 UTC (`17 3 * * *`), serta pada setiap push ke `main` dan `workflow_dispatch` manual.

#### Aliran kerja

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

### Semakan kualiti

Aliran kerja boleh guna semula untuk Python dan shell, dipanggil dengan `uses: TirSystem/git-workflows/.gitea/workflows/quality-checks.yml@v1` (lihat [panduan](QualityChecksPythonShell)).

#### Aliran kerja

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

### Semakan kualiti C++

Aliran kerja boleh guna semula untuk C dan C++, dipanggil dengan `uses: TirSystem/git-workflows/.gitea/workflows/quality-checks-cpp.yml@v1` (ADR-0008). Repositori mesti mempunyai `.clang-format`; `.clang-tidy` dan pangkalan data kompilasi adalah pilihan.

#### Aliran kerja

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

### Semakan kualiti C#

Aliran kerja boleh guna semula untuk C#, dipanggil dengan `uses: TirSystem/git-workflows/.gitea/workflows/quality-checks-csharp.yml@v1` (ADR-0008). Ia memasang .NET SDK tepat yang diberikan oleh `dotnet-sdk-version` (10 atau lebih baharu) dan memerlukan rangkaian untuk pemulihan pakej.

#### Aliran kerja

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

### Metrik kod dan lencana liputan

Aliran kerja boleh guna semula yang mengira fail kod dan baris kod (tanpa baris komen dan baris kosong) sesebuah repositori dan menerbitkannya, bersama liputan ujian, sebagai tiga lencana SVG pada cabang `badges`, dipanggil dengan `uses: TirSystem/git-workflows/.gitea/workflows/code-metrics.yml@v2` (ADR-0010). Ia memerlukan `contents: write` dan tidak menjalankan sebarang ujian: kerja yang lebih awal oleh pemanggil menghasilkan laporan liputan format Cobertura XML dan memuat naiknya sebagai artifak ([panduan](CodeMetrics-ms)).

#### Aliran kerja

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

### Komen dalam bahasa Inggeris

Aliran kerja boleh guna semula yang menyemak bahawa komen dan docstring yang ditambah oleh pull request ditulis dalam bahasa Inggeris, menggagalkan larian apabila ada yang tidak, dan menulis satu komen pada pull request yang menyebut penulisnya. Ia tidak mengubah sebarang fail dan tidak menghantar teks sumber keluar daripada instans; menandakan semakan sebagai wajib dalam perlindungan cabang ialah yang menyekat penggabungan ([panduan](EnglishComments-ms), ADR-0012).

#### Aliran kerja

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

### OpenGrep

Aliran kerja scoped yang mengimbas repositori dengan OpenGrep v1.33.0 (fork LGPL-2.1 bagi Semgrep CE) dan peraturan daripada `opengrep/opengrep-rules` yang dikunci pada satu commit dan diambil dengan git semasa larian. OpenGrep ialah satu fail boleh laku yang dimuat turun daripada keluaran GitHub dan disemak terhadap sha256 yang dikunci, tanpa `pip` dan tanpa akaun; hanya runner Linux x86_64 disokong. Dapatan bertahap `ERROR` menggagalkan larian; `WARNING` dan `INFO` disenaraikan sebagai anotasi dan dalam ringkasan kerja. Ia hanya membaca fail, tidak mempunyai rahsia dan tidak menghantar kod sumber keluar daripada runner ([panduan](OpenGrep-ms), ADR-0015).

#### Aliran kerja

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

### Validate

Aliran kerja scoped yang menyemak fail aliran kerja (`*.yml` dan `*.yaml` terus dalam `.gitea/workflows`, `.gitea/scoped_workflows` dan `.github/workflows`) terhadap kriteria `QC-WF-001` yang boleh diputuskan oleh skrip (`WF-1`, `WF-2`, `WF-3`, `WF-5`, `WF-7`, `WF-8`, `WF-9`, `WF-10`, `WF-14`, `WF-20`), dan menjalankan `shellcheck` 0.10.0.1 dan `shfmt` 3.11.0.2 pada fail `*.sh` yang dijejaki. Setiap dapatan ialah ralat kecuali `WF-5`, iaitu amaran. Statusnya ialah `Validate / validate (<event>)`, yang diperlukan oleh aliran kerja keluaran. Ia hanya membaca fail, mempunyai `permissions: contents: read` dan tiada rahsia ([panduan](Validate-ms), ADR-0016).

#### Aliran kerja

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

### CI

Aliran kerja scoped, separuh semakan daripada saluran paip ADR-0019. Kerja pertama, `secret-scan`, membaca commit yang ditambah oleh perubahan (pull request, push, atau seluruh sejarah pada permulaan manual) dengan binari Gitleaks tetap yang checksum-nya disemak, dan gagal apabila ia menemui kelayakan; ia menyebut peraturan, fail dan baris, tidak pernah nilainya. Apabila merah, tiga kerja lain dilangkau; apabila hijau, `validate`, `opengrep` dan `release-check` berjalan serentak, setiap satu hanya memerlukan `secret-scan`, dan mengekalkan kelakuan aliran kerja yang digantikannya. Statusnya ialah `CI / secret-scan`, `CI / validate`, `CI / opengrep` dan `CI / release-check`, masing-masing dengan peristiwa dalam kurungan. Setiap kerja mempunyai `permissions: contents: read` dan had masa; tiada kerja mempunyai rahsia. Semasa peralihan, enam aliran kerja scoped lama masih berjalan di sebelahnya ([ADR-0019](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0019-ci-and-cd-scoped-workflows.md)).

#### Aliran kerja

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

### CD

Aliran kerja scoped, separuh penerbitan daripada saluran paip ADR-0019. `changes` membaca laluan yang diubah oleh push; `wait-for-ci` membaca status commit sehingga `CI / secret-scan`, `CI / validate`, `CI / opengrep` dan `CI / release-check` bagi commit yang sama hijau (instans tidak memberi peristiwa yang memulakan aliran kerja scoped selepas yang lain), sehingga 600 saat, yang boleh diubah oleh repositori dengan pemboleh ubah `CD_CI_WAIT_SECONDS`. Status merah menghentikan CD serta-merta; status yang masih belum selesai selepas menunggu menghentikannya, begitu juga status yang tiada pada push, manakala jadual atau permulaan manual diteruskan tanpa status yang tiada. Kemudian `release` (apabila `CHANGELOG.md` berubah), `sync-milestones` (`docs/milestones/**` atau `docs/sqa/reviews/**`), `publish-wiki` (`docs/wiki/**`) dan `sync-metadata` (setiap push) berjalan untuk laluan masing-masing, atau semuanya pada jadual atau permulaan manual. Ia mengekalkan skrip, rahsia dan pilihan ikut serta aliran kerja yang digantikannya; penyegerakan pencapaian ialah larian percubaan pada permulaan manual melainkan `dry_run` dimatikan. Statusnya ialah `CD / <job> (<event>)`; `CD` bukan semakan yang diwajibkan. Semasa peralihan, aliran kerja scoped lama masih berjalan di sebelahnya ([ADR-0019](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0019-ci-and-cd-scoped-workflows.md)).

#### Aliran kerja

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

### Keluaran

Aliran kerja scoped yang bermula apabila perubahan pada `CHANGELOG.md` sampai ke cabang lalai repositori, dan secara manual untuk mencuba semula keluaran yang gagal, tanpa borang: versi ialah entri bernombor terbaru dalam `CHANGELOG.md`, dan jika tagnya sudah wujud tiada apa-apa untuk dikeluarkan dan larian tamat hijau (lihat [proses keluaran](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/guides/release-process.md), ADR-0017 dan tambahannya daripada MIL-020). Keluaran menunggu sehingga sepuluh minit untuk `Validate / validate (push)` hijau bagi commit yang sama. Ia menulis dengan secret organisasi `TOKEN_FOR_GITEA_RELEASE` (skop `write:repository`, pengguna khusus; lihat [panduan credentials](Credentials-ms)), yang diperlukan tanpa sandaran kepada token larian. Cabang lalai dibaca daripada API. Kedua-dua format changelog dibaca (`## [1.2.0] - 2026-10-21` dan `## 0.18.0 (2026-10-28)`), dan tag major `vN` wujud dari versi 1.0.0 sahaja. Ia menggantikan aliran kerja `.gitea/workflows/release.yml`, yang dibuang. Sama ada token boleh menulis dalam larian scoped masih perlu disahkan pada instans (MIL-018, tugas 1).

#### Aliran kerja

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

### Menerbitkan halaman wiki

Aliran kerja scoped: instans menjalankannya dalam setiap repositori organisasi, jadi tiada panggilan atau fail penanda diperlukan. Sebuah repositori mengikut serta dengan mempunyai folder `docs/wiki`; jika tiada, larian tamat tanpa berbuat apa-apa. Ia menerbitkan halaman Markdown dalam `docs/wiki` ke wiki repositori dan mengekalkan halaman wiki yang tiada dalam folder itu. Ia memerlukan secret organisasi `TOKEN_FOR_GITEA_WIKI`.

#### Aliran kerja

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

### Menerbitkan milestone yang diterima

Aliran kerja scoped: instans menjalankannya dalam setiap repositori organisasi, dan sesebuah repositori memilihnya dengan mempunyai folder `docs/milestones/`; jika tiada, larian tamat tanpa berbuat apa-apa. Pada push ke cabang utama yang mengubah milestone atau semakannya, setiap milestone yang baris terkini Version History-nya Accepted dan semakan terkininya Go dicipta atau dikemas kini di Gitea dengan tugasnya sebagai isu. Tiada apa-apa ditutup atau dipadam. Larian manual ialah larian percubaan kecuali `dry_run` dimatikan. Skrip framework datang daripada submodul `framework/` projek itu sendiri atau, jika tiada, daripada keluaran framework yang dikunci dalam skrip aliran kerja; log mencetak yang mana. Ia memerlukan secret organisasi `TOKEN_FOR_GITEA_REPO` (membaca repositori) dan `TOKEN_FOR_GITEA_ISSUES` (isu dan milestone) tanpa fallback ([panduan](SyncMilestones-ms), ADR-0018). Secret dan framework persendirian dalam larian scoped belum disahkan pada instans (MIL-019).

#### Aliran kerja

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

### Mengesahkan aliran kerja

Pengesahan repositori sendiri: ujian luar talian yang menjadi syarat bagi setiap pull request.

#### Aliran kerja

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


## Keperluan

- Satu instans Gitea dengan Actions diaktifkan dan satu runner yang menyediakan `ubuntu-latest` dengan `python3`
- Satu push mirror GitHub yang dikonfigurasi pada repositori Gitea (paling banyak satu; repositori tanpa cermin dilangkau dengan jayanya)
- Rahsia (secret) repositori:
  - `TOKEN_FOR_GITEA_REPO`: token API Gitea (token sahaja, tanpa JSON)
  - `TOKEN_FOR_GITHUB_REPO`: personal access token GitHub yang dibenarkan mengubah suai repositori cermin (token sahaja, tanpa JSON)
  - `TOKEN_FOR_GITEA_WIKI` (hanya untuk repositori yang menerbitkan wiki, lihat [panduan menyertakan repositori](Onboarding-ms)): token Gitea yang boleh menulis ke wiki, disimpan sebagai secret organisasi repositori; tiada sandaran kepada `TOKEN_FOR_GITEA_REPO`


## Persediaan

Tiada kebergantungan perlu dipasang; aliran kerja hanya menggunakan pustaka standard Python.

1. Klon repositori:
   ```bash
   git clone ssh://git@git.tirsystem.com:10022/TirSystem/git-workflows.git
   ```
2. Tambah rahsia yang disenaraikan di bawah [Keperluan](#keperluan) ke tetapan repositori dalam Gitea.
3. Konfigurasikan push mirror GitHub dalam tetapan repositori.


## Jalankan

Aliran kerja berjalan secara automatik pada push ke `main` dan mengikut jadual harian. Untuk menjalankannya secara manual, cetuskan **Sync GitHub mirror metadata** melalui `workflow_dispatch` dari tab Actions dalam Gitea.


## Ujian

Fail aliran kerja dan skrip dalam `tools/` disahkan oleh ujian luar talian yang tidak memerlukan akses rangkaian dan tidak memerlukan rahsia:

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r tests/requirements.txt
python -m coverage run -m pytest -q tests
python -m coverage report
```

Semakan yang sama dijalankan pada setiap pull request dan setiap push ke `main` melalui [`validate-workflows.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/validate-workflows.yml). Semakan itu menghurai setiap aliran kerja sebagai YAML, memastikan tiada yang menanam Python, mengkompil skrip dalam `tools/`, memerlukan kebenaran kerja yang jelas, dan menguji penghuraian kelayakan (credentials), penghuraian alamat push mirror serta aliran penyegerakan dan penerbitan terhadap API palsu. Larian gagal apabila liputan baris dan cabang `tools/` di bawah 95% (`.coveragerc`).

Selepas perubahan pada aliran kerja penyegerakan, cetuskan juga **Sync GitHub mirror metadata** secara manual dalam Gitea dan bandingkan penerangan dan topik pada cermin GitHub.

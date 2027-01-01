<!-- translation of Home.md, source sha256 3d2f223341a1 -->

> Ini ialah terjemahan [`Home`](Home). Halaman bahasa Inggeris ialah teks yang sah, dan perubahan di sini akan ditimpa pada penerbitan wiki yang seterusnya.

[English](Home) · [Dansk](Home-da) · **Bahasa Melayu**

# TirSystem GitHub Actions

Koleksi aliran kerja (workflow) Gitea Actions yang boleh digunakan semula untuk profesional DevOps dan jurutera perisian yang mengusahakan projek TirSystem.


## Gambaran keseluruhan

Repositori ini ialah koleksi pusat bagi automasi yang boleh digunakan semula untuk repositori TirSystem. Repositori utama berada di `git.tirsystem.com` (Gitea) dan dicerminkan dengan push ke GitHub.

Ia mengandungi lapan aliran kerja: `CI` scoped (mula-mula imbasan rahsia, kemudian pengesahan fail aliran kerja, imbasan OpenGrep, semakan changelog, laporan komen yang tidak ditulis dalam bahasa Inggeris dan, dalam repositori C#, binaan dan ujian dengan liputan serta semakan format, dan dalam repositori Python yang mempunyai ujian, ujian dengan liputan) dan `CD` scoped (keluaran, penerbitan milestone yang diterima, halaman wiki serta penerangan dan topik cermin GitHub, masing-masing hanya untuk laluannya sendiri), semakan kualiti bersama yang boleh guna semula untuk Python dan shell, untuk C dan C++ serta untuk C#, metrik kod dan lencana liputan, semakan bahawa komen ditulis dalam bahasa Inggeris, dan pengesahan repositori sendiri. Ia disenaraikan dengan tujuan dan rajah di bawah [Aliran kerja](#aliran-kerja).


## Aliran kerja

Terdapat lapan aliran kerja dalam repositori ini. Aliran kerja **scoped** dihantar oleh instans ke setiap repositori organisasi TirSystem dan tidak memerlukan apa-apa dalam repositori; aliran kerja **boleh guna semula** dipanggil oleh sebuah repositori dengan `uses:`; yang lain hanya berjalan di sini. Rajah ialah kod sumber PlantUML dan dalam bahasa Inggeris.

| Aliran kerja | Fail | Jenis | Bermula apabila | Tujuan |
| --- | --- | --- | --- | --- |
| CI | [`ci.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/scoped_workflows/ci.yml) | Scoped | pull request, push ke `main`, manual | Separuh semakan daripada saluran paip: `secret-scan` dahulu (Gitleaks; satu dapatan menggagalkan larian dan melangkau yang lain), kemudian `detect` (bahasa yang digunakan repositori) di sebelah `validate`, `opengrep`, `release-check` dan, pada pull request, `english-comments` (laporan sahaja) serentak; dalam repositori C#, `csharp-tests` membina dan menguji dengan liputan, dan pada push ke `main`, `csharp-coverage` melakukan commit hasilnya ke cabang `coverage` (ADR-0020), `csharp-format` menyemak pemformatan dengan `dotnet format` (ADR-0021), dan `csharp-supply-chain` menyemak pakej dan menyimpan senarai bahan perisian (ADR-0023); dalam repositori Python, `python-supply-chain` melakukan perkara yang sama dengan pip-audit (ADR-0027); dalam repositori Python yang mempunyai ujian, `python-format` menyemak format dengan ruff (ADR-0024), kemudian `python-tests` memasangnya dan menjalankan ujian dengan liputan, dan pada push ke `main`, `python-coverage` melakukan commit hasilnya ke folder `python/` cabang `coverage` (ADR-0022); dalam repositori CMake yang mengaktifkan ujian, `cpp-tests` membina dan menguji dengan liputan, dan pada push ke `main`, `cpp-coverage` melakukan commit hasilnya ke folder `cpp/` cabang `coverage` (ADR-0025); dalam repositori Rust yang mempunyai `Cargo.toml` di akar, `rust-format` menyemak format dengan `cargo fmt` dan `rust-tests` membina dan menguji dengan liputan, dan pada push ke `main`, `rust-coverage` melakukan commit hasilnya ke folder `rust/` cabang `coverage` (ADR-0026); statusnya ialah `CI / <job> (<event>)`. Ia menggantikan enam aliran kerja scoped dalam versi sebelum 4.0.0 (ADR-0019) Pada pull request, `framework-checks`, semakan framework terhadap aliran kerja, garis dasar keselamatan dan rekod semakan, turut berjalan (ADR-0028). |
| CD | [`cd.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/scoped_workflows/cd.yml) | Scoped | push ke `main`, manual (larian percubaan secara lalai) | Separuh penerbitan daripada saluran paip: `changes` membaca laluan push, `wait-for-ci` menunggu lima status `CI` bagi commit itu, kemudian `release`, `sync-milestones`, `publish-wiki` dan `sync-metadata` berjalan untuk laluan masing-masing. Statusnya ialah `CD / <job> (<event>)`. Ia menggantikan enam aliran kerja scoped dalam versi sebelum 4.0.0 (ADR-0019) |
| Quality checks | [`quality-checks.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/quality-checks.yml) | Boleh guna semula (`workflow_call`) | panggilan daripada repositori lain | Menjalankan ruff, mypy, shellcheck dan shfmt pada fail yang dijejaki dan tidak mengubah apa-apa |
| Quality checks C++ | [`quality-checks-cpp.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/quality-checks-cpp.yml) | Boleh guna semula (`workflow_call`) | panggilan daripada repositori lain | Menjalankan clang-format dan clang-tidy pada versi tepat pada fail C dan C++ yang dijejaki dan tidak mengubah apa-apa |
| Quality checks C# | [`quality-checks-csharp.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/quality-checks-csharp.yml) | Boleh guna semula (`workflow_call`) | panggilan daripada repositori lain | Menjalankan `dotnet format` dan `dotnet build` pada .NET SDK 10 atau lebih baharu yang tepat dan tidak mengubah apa-apa |
| Code metrics | [`code-metrics.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/code-metrics.yml) | Boleh guna semula (`workflow_call`) | panggilan daripada repositori lain | Mengira fail kod dan baris kod (tanpa baris komen dan baris kosong), membaca laporan liputan Cobertura dan melakukan commit tiga lencana SVG ke cabang `badges` |
| English comments | [`english-comments.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/english-comments.yml) | Boleh guna semula (`workflow_call`) | panggilan daripada repositori lain, pada pull request | Menilai bahasa komen dan docstring yang ditambah oleh pull request, menggagalkan larian apabila ada yang bukan bahasa Inggeris dan menulis satu komen pada pull request yang menyebut penulisnya. Kerja `english-comments` dalam `CI` melaporkan perkara yang sama tanpa pemanggil |
| Validate workflows | [`validate-workflows.yml`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/.gitea/workflows/validate-workflows.yml) | Repositori ini sahaja | pull request, push ke `main`, manual | Menghurai setiap aliran kerja sebagai YAML dan menjalankan ujian luar talian |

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

Aliran kerja boleh guna semula yang menyemak bahawa komen dan docstring yang ditambah oleh pull request ditulis dalam bahasa Inggeris, menggagalkan larian apabila ada yang tidak, dan menulis satu komen pada pull request yang menyebut penulisnya. Ia tidak mengubah sebarang fail dan tidak menghantar teks sumber keluar daripada instans; menandakan semakan sebagai wajib dalam perlindungan cabang ialah yang menyekat penggabungan ([panduan](EnglishComments-ms), ADR-0012). Repositori tidak memerlukan pemanggil untuk disemak: kerja `english-comments` dalam `CI` scoped menjalankan semakan yang sama pada setiap pull request dan melaporkan tanpa menyekat; repositori memanggil aliran kerja ini hanya apabila sesuatu penemuan mesti menggagalkan larian.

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

### CI

Aliran kerja scoped, separuh semakan daripada saluran paip ADR-0019. Kerja pertama, `secret-scan`, membaca commit yang ditambah oleh perubahan (pull request, push, atau seluruh sejarah pada permulaan manual) dengan binari Gitleaks tetap yang checksum-nya disemak, dan gagal apabila ia menemui kelayakan; ia menyebut peraturan, fail dan baris, tidak pernah nilainya. Apabila merah, kerja-kerja lain dilangkau; apabila hijau, `validate`, `opengrep`, `release-check` dan `english-comments` berjalan serentak, setiap satu hanya memerlukan `secret-scan`. `detect` membaca repositori untuk bahasa yang digunakannya (C#, Python, C atau C++, Rust) dan menerbitkan apa yang diperlukan setiap kerja bahasa, supaya `secret-scan` hanya mengimbas dan setiap kerja bahasa memerlukan `detect` ([ADR-0019](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0019-ci-and-cd-scoped-workflows.md), MIL-044). Tiga yang pertama mengekalkan kelakuan aliran kerja yang digantikannya. `english-comments` berjalan pada pull request sahaja: ia menyemak komen yang ditambah oleh pull request, memaklumkan penulis dalam satu komen dan melaporkan tanpa menyekat, jadi penemuan ialah amaran dan kerja kekal hijau; repositori menarik diri dengan `.english-comments-off` serta menetapkan laluan dan perkataannya dengan `.english-comments-exclude` dan `.english-comments-words` ([panduan](EnglishComments-ms)). Statusnya ialah `CI / secret-scan`, `CI / detect`, `CI / validate`, `CI / opengrep`, `CI / release-check` dan `CI / english-comments`, masing-masing dengan peristiwa dalam kurungan; pada push, `english-comments` melaporkan `skipped`. Setiap kerja mempunyai had masa dan tiada rahsia; setiap kerja mempunyai `permissions: contents: read`, dan `english-comments` juga `issues: write` dan `pull-requests: write` untuk komennya, yang ditulis dengan token larian. Ia menggantikan aliran kerja scoped `validate.yml`, `opengrep.yml` dan semakan changelog dalam `release.yml` daripada versi sebelum 4.0.0 ([ADR-0019](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0019-ci-and-cd-scoped-workflows.md)).

#### Semakan framework

Satu job menjalankan semakan statik framework pada setiap pull request, tanpa pemanggil ([ADR-0028](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0028-framework-checks-in-ci.md), MIL-041). Dalam repositori dengan submodul `framework`, dan dalam framework itu sendiri, ia menjalankan `check-workflows.sh` (`actionlint` 1.7.12, disemak terhadap SHA-256, dan kriteria statik `QC-WF-001`), `check-baseline.sh` (setiap kawalan garis dasar keselamatan telah diputuskan, tiada pengecualian yang tamat tempoh atau tidak lengkap) dan `check-reviews.sh` (keputusan semakan yang dibenarkan oleh hasilnya). Ketiga-tiganya berjalan, dan job itu merah apabila salah satunya merah. Repositori tanpa framework, dan semakan yang belum ada dalam versi frameworknya, menerima notis dengan sebabnya dan kekal hijau. Tiada fail penarikan diri: penemuan dibetulkan, atau diliputi oleh pengecualian risiko yang diterima oleh semakan itu.

- Job itu memerlukan rahsia `TOKEN_FOR_GITEA_REPO` untuk mengambil framework peribadi. Hanya langkah pengambilan menerimanya, framework datang daripada alamat tetapnya, dan checkout tidak menyimpan sebarang kelayakan. Pull request daripada fork tidak menerima rahsia dan menjadi merah.
- Skrip semakan ialah skrip daripada commit framework yang ditetapkan oleh pull request.

Statusnya ialah `CI / framework-checks (pull_request)`; pada push ia `skipped`.

#### Ujian C#

Dua lagi kerja membina dan menguji repositori C# dengan liputan, tanpa pemanggil dan tanpa pakej untuk ditambah ([ADR-0020](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0020-csharp-tests-in-ci.md), MIL-028). Satu langkah dalam `detect` menentukan sama ada repositori ialah projek C#: ia menjejaki `.sln`, `.slnx` atau `.csproj` di luar `framework/`, dan akarnya tiada `.csharp-tests-off`. Repositori yang setiap projeknya hanya menyasarkan Windows (`net10.0-windows`) dikecualikan dengan amaran. Dalam mana-mana repositori lain, kedua-dua kerja melaporkan `skipped`, yang memenuhi corak yang diwajibkan, dan tiada apa-apa yang dipasang.

- `csharp-tests` berjalan pada setiap pull request dan setiap push ke `main`, selepas `detect`, dengan `contents: read`. Ia menguji solution atau projek yang dinamakan dalam `.csharp-tests-project` di akar, jika tiada, satu-satunya `.slnx` atau `.sln`, jika tiada, satu-satunya `.csproj`; jika lebih daripada satu, ia merah dan menamakan calonnya. Ia memasang SDK .NET yang tepat daripada `global.json` (jika tiada, 10.0.405), runtime .NET dan ASP.NET Core bagi setiap target framework versi major yang lain (SDK 11 yang menguji projek `net10.0`), dan `dotnet-coverage` 18.12.0, menjalankan `dotnet test` di bawah `dotnet-coverage collect` tanpa mengira assembly ujian, dan mencetak liputan baris. Binaan atau ujian yang gagal menjadikannya merah; liputan tiada had minimum.
- `csharp-coverage` berjalan hanya pada push ke `main` selepas ujian hijau, dengan `contents: write`, dan tidak menjalankan sebarang kod repositori: ia melakukan commit `coverage.xml` (Cobertura), `coverage.md` (jumlah dan satu baris bagi setiap assembly) dan `coverage.svg` (lencana) ke akar cabang `coverage`, dan tidak melakukan commit apa-apa apabila fail itu tidak berubah. Cabang itu dibuat pada kali pertama; ia diasingkan daripada cabang `badges` bagi [metrik kod](CodeMetrics-ms). README memaparkan lencana dengan `![coverage](https://git.tirsystem.com/OWNER/REPO/raw/branch/coverage/coverage.svg)`.

Statusnya ialah `CI / csharp-tests` dan `CI / csharp-coverage`, masing-masing dengan peristiwa dalam kurungan; `CD` tidak menunggunya. Repositori menarik diri dengan `.csharp-tests-off`, yang baris pertamanya memberi sebabnya.

#### Semakan format C#

Kerja ketiga menyemak bahawa kod C# diformatkan seperti yang diminta oleh `.editorconfig` repositori itu sendiri, tanpa pemanggil ([ADR-0021](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0021-csharp-format-in-ci.md), MIL-029). Langkah kedua `detect` menentukan sama ada ia berjalan: dalam projek C# seperti di atas, kecuali akar mempunyai `.csharp-format-off`, yang baris pertamanya memberi sebabnya; `.csharp-tests-off` mematikan kedua-dua semakan.

- `csharp-format` berjalan pada setiap pull request dan setiap push ke `main`, selepas `detect` dan sebelum `csharp-tests`, yang menunggunya, dengan `contents: read`. Ia menyemak sasaran yang sama seperti `csharp-tests` dengan .NET SDK yang tepat daripada `global.json` (jika tiada, 10.0.405) dan menjalankan `dotnet format <target> --verify-no-changes`. Fail yang akan berubah menjadikannya merah; log menamakan fail dan barisnya, dan pembetulannya ialah menjalankan `dotnet format <target>` dan melakukan commit hasilnya. Ia tidak membina apa-apa: binaan berada dalam `csharp-tests`.

Statusnya ialah `CI / csharp-format`, dengan peristiwa dalam kurungan; ia `skipped` apabila kerja itu tidak berjalan, dan `CD` tidak menunggunya. Repositori yang menjalankan `dotnet format` dalam aliran kerjanya sendiri boleh membuang langkah itu.

#### Rantaian bekalan C#

Kerja keempat menyemak pakej repositori C# dan menyimpan senarai bahan perisiannya (SBOM), tanpa pemanggil ([ADR-0023](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0023-csharp-supply-chain-in-ci.md), MIL-033). Langkah ketiga `detect` menentukan sama ada ia berjalan: dalam projek C# seperti di atas, kecuali akar mempunyai `.csharp-supply-chain-off`, yang baris pertamanya memberi sebabnya; `.csharp-tests-off` mematikannya juga.

- `csharp-supply-chain` berjalan pada setiap pull request dan setiap push ke `main`, selepas `detect`, di sebelah `csharp-format` dan sebelum `csharp-tests`, yang menunggunya dan berjalan juga apabila ia merah, dengan `contents: read` dan had masa 20 minit. Ia menyemak sasaran yang sama seperti `csharp-tests`, kecuali fail akar `.csharp-supply-chain-project` menamakan sasaran lain, dengan .NET SDK yang tepat daripada `global.json` (jika tiada, 10.0.405). Ia memulihkan sasaran dengan `--locked-mode` apabila repositori menjejaki `packages.lock.json`, jadi fail kunci yang sudah lapuk menjadikannya merah (pulihkan dengan `--force-evaluate` dan commit fail kunci itu), dan secara biasa, dengan notis, apabila tidak. Ia menulis SBOM CycloneDX bagi apa yang dihantar oleh sasaran (CycloneDX 6.3.2, dikunci di sini): alat itu membaca `ShippedOnly.slnx` yang dijana, yang dibuang selepas itu, yang meninggalkan setiap projek ujian (rujukan kepada `Microsoft.NET.Test.Sdk`, atau `IsTestProject`) dan setiap projek di bawah folder akar `tests/`, dan satu notis menamakannya, jadi kod yang dihantar di bawah `tests/` tidak disokong. Sasaran yang tidak dapat ditapis (satu projek sahaja, hanya projek sebegitu, projek yang tidak dibaca oleh skrip, seperti `.fsproj`, atau projek di luar repositori) mengekalkan SBOM bagi seluruh sasaran, tanpa projek ujian yang dikenali oleh CycloneDX sendiri, dan satu amaran menamakan sebabnya. Pemulihan dan imbasan meliputi setiap projek dalam sasaran. Kemudian kerja itu menjalankan `dotnet list package --vulnerable --include-transitive`; setiap pakej yang terdedah ialah satu baris merah dengan projek, rangka kerja, pakej, versinya yang diselesaikan, tahap keterukan dan pautan nasihat keselamatan.
- Repositori yang program khusus Windowsnya diletakkan di luar sasaran ujian, kerana runner Linux tidak dapat membinanya, menamakan dalam `.csharp-supply-chain-project` solution atau projek yang memegangnya (MIL-038). Fail itu dibaca seperti `.csharp-tests-project`: baris pertamanya, laluan relatif di dalam repositori yang wujud; sebarang baris lain menjadikan kerja itu merah. `csharp-tests` dan `csharp-format` tidak membacanya. Apabila projek dalam sasaran mempunyai target framework Windows (`-windows`, dalam projek itu atau dalam `Directory.Build.props` atau `Directory.Build.targets` di atasnya), pemulihan, CycloneDX dan imbasan berjalan dengan `EnableWindowsTargeting=true`, dan satu notis menamakan projek tersebut. Projek Windows yang diterbitkan sebagai Native AOT menambah pengecam runtime mesin yang memulihkannya, jadi fail kunci yang ditulis pada Windows tidak sepadan dengan `linux-x64` runner: namakan `linux-x64` dalam `RuntimeIdentifiers` projek itu dan pulihkan semula dengan `--force-evaluate`.
- Larian menyimpan SBOM sebagai artifak `sbom` (`bom.json`), juga apabila imbasan merah, supaya pengulas boleh memuat turunnya daripada mana-mana larian.

Statusnya ialah `CI / csharp-supply-chain`, dengan peristiwa dalam kurungan; ia `skipped` apabila kerja itu tidak berjalan, dan `CD` tidak menunggunya. Nasihat keselamatan baharu boleh menjadikan repositori merah tanpa perubahan olehnya sendiri: kemas kini atau gantikan pakej itu, dan kerja itu menjadi hijau pada larian seterusnya. Repositori yang menyemak pakejnya dalam aliran kerjanya sendiri boleh membuang langkah itu.

#### Rantaian bekalan Python

Satu job menyemak pakej repositori Python dan menyimpan senarai bahan perisiannya (SBOM), tanpa pemanggil ([ADR-0027](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0027-python-supply-chain-in-ci.md), MIL-040). Satu langkah `detect` menentukan sama ada ia berjalan: akar mempunyai `pyproject.toml`, `setup.py`, `uv.lock`, `poetry.lock` atau `requirements*.txt`, dengan atau tanpa ujian, dan tiada `.python-supply-chain-off`, yang baris pertamanya memberi sebabnya.

- `python-supply-chain` berjalan pada setiap pull request dan setiap push ke `main`, selepas `detect`, dengan `contents: read` dan had masa 30 minit. Ia tidak memasang apa-apa: ia membaca setiap pakej dalam `uv.lock` (yang mesti sepadan dengan `pyproject.toml`) atau `poetry.lock`, menyelesaikan tanpa fail kunci apa yang diisytiharkan oleh `pyproject.toml` (setiap extra dan kumpulan) atau `setup.py`, dan menyelesaikan setiap `requirements*.txt` secara berasingan, dengan `uv`. `pip-audit` 2.10.1 (dikunci di sini) menulis SBOM CycloneDX bagi senarai itu dan gagal apabila sesuatu pakej mempunyai kerentanan yang diketahui; setiap satu ialah baris merah dengan pakej, versinya dan nasihat keselamatan. Kebergantungan Poetry tanpa `poetry.lock` menjadikannya merah.
- Kebergantungan daripada laluan atau alamat git, atau yang tidak dikenali oleh perkhidmatan nasihat, dinamakan dalam amaran dan tidak berada dalam SBOM.
- Larian menyimpan SBOM sebagai artifak `sbom-python` (`bom.json`), juga apabila imbasan merah.

Statusnya ialah `CI / python-supply-chain`, dengan peristiwa dalam kurungan; ia `skipped` apabila job itu tidak berjalan, dan `CD` tidak menunggunya. Nasihat keselamatan baharu boleh menjadikan repositori merah tanpa perubahan olehnya sendiri: pindahkan pakej kepada versi yang dibetulkan.

#### Ujian Python

Dua lagi kerja menguji repositori Python dengan liputan, tanpa pemanggil dan tanpa pakej untuk ditambah ([ADR-0022](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0022-python-tests-in-ci.md), MIL-030). Satu langkah dalam `detect` menentukan sama ada repositori ialah projek Python: akarnya mempunyai `pyproject.toml`, `setup.py`, `setup.cfg` atau `requirements*.txt`, repositori menjejaki fail ujian (`test_*.py` atau `*_test.py`) di luar `framework/`, dan akarnya tiada `.python-tests-off`. Dalam mana-mana repositori lain, kedua-dua kerja melaporkan `skipped`, yang memenuhi corak yang diwajibkan, dan tiada apa-apa yang dipasang.

- `python-tests` berjalan pada setiap pull request dan setiap push ke `main`, selepas `detect`, dengan `contents: read`. Ia memasang `uv` dalam versi yang dikunci selepas menyemak SHA-256nya, kemudian versi Python daripada `.python-version`, jika tiada, versi terendah yang dibenarkan oleh `requires-python`, jika tiada, 3.13, dan projek dengan extra `test`, `tests` dan `dev`, `requirements*.txt` dan kumpulan kebergantungan `test` dan `dev` (`uv sync` jika ada `uv.lock`). Ia menjalankan `coverage run -m pytest` tanpa paparan dan mencetak liputan baris. Pemasangan atau ujian yang gagal menjadikannya merah dan log menamakan ujian yang gagal; begitu juga larian yang tidak menemui sebarang ujian. Liputan tiada had minimum.
- `python-coverage` berjalan hanya pada push ke `main` selepas ujian hijau, dengan `contents: write`, dan tidak menjalankan sebarang kod repositori: ia melakukan commit `coverage.xml` (Cobertura), `coverage.md` (jumlah dan satu baris bagi setiap pakej) dan `coverage.svg` (lencana) ke folder `python/` cabang `coverage`, dan tidak melakukan commit apa-apa apabila fail itu tidak berubah. Fail repositori C# kekal di akar cabang, jadi repositori yang mempunyai kedua-duanya menyimpan kedua-duanya. README memaparkan lencana dengan `![coverage](https://git.tirsystem.com/OWNER/REPO/raw/branch/coverage/python/coverage.svg)`.

Statusnya ialah `CI / python-tests` dan `CI / python-coverage`, masing-masing dengan peristiwa dalam kurungan; `CD` tidak menunggunya. Repositori menarik diri dengan `.python-tests-off`, yang baris pertamanya memberi sebabnya, contohnya apabila ujiannya memerlukan paparan, pelayar, perkhidmatan atau rahsia. Repositori yang menjalankan ujiannya dalam aliran kerjanya sendiri menjalankannya dua kali sehingga ia membuang aliran kerja itu.

#### Semakan format Python

Satu job ketiga menyemak bahawa kod Python diformat seperti yang diminta ruff, tanpa pemanggil ([ADR-0024](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0024-python-format-in-ci.md), MIL-030). Satu langkah kedua `detect` mengetahui sama ada ia berjalan: dalam projek Python yang mempunyai ujian seperti di atas, kecuali akar mempunyai `.python-format-off`, yang baris pertamanya memberi sebabnya; `.python-tests-off` mematikan kedua-dua semakan.

- `python-format` berjalan pada setiap pull request dan setiap push ke `main`, selepas `detect`, dengan `contents: read`, dan `python-tests` menunggunya, jadi rantaiannya ialah `secret-scan`, `detect`, `python-format`, `python-tests`, `python-coverage`. Ia memasang `uv` pada versi yang dikunci selepas menyemak SHA-256nya dan menjalankan `ruff format --check .` dengan ruff 0.17.0, mengikut konfigurasi ruff repositori sendiri atau nilai lalai ruff, tanpa `framework/` dan `shared-scripts/`. Fail yang akan berubah menjadikannya merah dan ujian `skipped`; log menamakan fail itu, dan pembetulannya ialah menjalankan `ruff format` dan melakukan commit hasilnya. Ia tidak memasang projek mahupun alat ujiannya.

Statusnya ialah `CI / python-format`, dengan peristiwa dalam kurungan; ia `skipped` di mana job tidak berjalan, dan `python-tests` masih berjalan apabila ia dilangkau. `CD` tidak menunggunya. Repositori yang menjalankan `ruff format --check` dalam aliran kerja sendiri boleh membuang langkah itu.

#### Ujian C dan C++

Dua job lagi membina dan menguji projek CMake dengan liputan, tanpa pemanggil dan tanpa pakej untuk ditambah ([ADR-0025](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0025-cpp-tests-in-ci.md), MIL-031). Satu langkah `detect` mengetahui sama ada repositori ialah projek CMake yang mempunyai ujian: akar mempunyai `CMakeLists.txt` yang dijejaki yang memanggil `enable_testing()` atau `include(CTest)`, dan tiada `.cpp-tests-off`. Projek `Makefile` atau `meson.build` tidak disokong dan ditinggalkan dengan satu notis. Dalam repositori lain, kedua-dua job `skipped`, yang memenuhi corak yang diwajibkan, dan tiada apa dipasang.

- `cpp-tests` berjalan pada setiap pull request dan setiap push ke `main`, selepas `detect`, dengan `contents: read`. Ia menggunakan pengkompil imej runner, memasang `cmake` 4.5.1 dan `gcovr` 8.9 dengan `pip` ke dalam folder sendiri, mengkonfigurasi binaan Debug di luar repositori dengan `--coverage`, membina, menjalankan `ctest --output-on-failure` dan mencetak liputan baris. Konfigurasi, binaan atau ujian yang gagal menjadikannya merah dan log menamakan ujian yang gagal; begitu juga projek yang tidak mendaftarkan sebarang ujian. Liputan tiada minimum.
- `cpp-coverage` berjalan hanya pada push ke `main` selepas ujian hijau, dengan `contents: write`, dan tidak menjalankan kod repositori: ia melakukan commit `coverage.xml` (Cobertura), `coverage.md` (jumlah dan satu baris bagi setiap direktori) dan `coverage.svg` (lencana) ke folder `cpp/` cabang `coverage`, dan tidak melakukan commit apa-apa apabila ia tidak berubah. Fail bahasa lain kekal di tempatnya, jadi repositori dengan beberapa bahasa menyimpan semuanya. README menunjukkan lencana dengan `![coverage](https://git.tirsystem.com/OWNER/REPO/raw/branch/coverage/cpp/coverage.svg)`.
- `cpp-tests` kemudian memeriksa memori ([ADR-0029](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0029-valgrind-in-cpp-tests.md), MIL-043): ia memasang `valgrind` dengan `apt-get` dan menjalankan ujian sekali lagi di bawahnya, termasuk program yang dimulakan oleh ujian. Memori yang hilang secara pasti, tidak langsung atau mungkin, atau ralat lain daripada Memcheck, menjadikan job itu merah dan log menunjukkan laporannya; larian hijau tidak mempunyai semakan sendiri, tetapi log `cpp-tests` mengandungi dua notis `Valgrind: running the tests under Valgrind.` dan `Valgrind passed: no memory error in N process(es).`. Fail `valgrind.supp` yang dijejaki di akar digunakan sebagai penindasan (suppressions). Fail `.cpp-valgrind-off` di akar hanya meninggalkan semakan ini, dan baris pertamanya memberikan sebab, contohnya apabila projek dibina dengan AddressSanitizer atau memulakan penterjemah dalam ujian.

Statusnya ialah `CI / cpp-tests` dan `CI / cpp-coverage`, masing-masing dengan peristiwa dalam kurungan; `CD` tidak menunggunya. Repositori memilih keluar dengan `.cpp-tests-off`, yang baris pertamanya memberikan sebab, contohnya apabila ujiannya memerlukan paparan, perkhidmatan, pustaka yang tiada pada imej runner atau pengkompil selain `gcc`. Repositori yang menjalankan ujiannya dalam aliran kerja sendiri menjalankannya dua kali sehingga ia membuang aliran kerja itu.

#### Ujian Rust

Tiga job lagi menyemak, membina dan menguji projek Rust dengan liputan, tanpa pemanggil dan tanpa pakej untuk ditambah ([ADR-0026](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0026-rust-tests-in-ci.md), MIL-032). Dua langkah `detect` mengetahui apa yang terpakai: akar mempunyai `Cargo.toml` yang dijejaki dan tiada `.rust-tests-off` (ujian), dan juga tiada `.rust-format-off` (semakan format). Dalam repositori lain, job `skipped`, yang memenuhi corak yang diwajibkan, dan tiada apa dipasang.

- `rust-format` menjalankan `cargo fmt --all --check` dengan `contents: read`, sebelum ujian. Semakan format yang merah menjadikan larian merah dan log menamakan fail pilih keluar; yang dilangkau tidak menahan ujian.
- `rust-tests` berjalan pada setiap pull request dan setiap push ke `main`, selepas `detect` dan `rust-format`, dengan `contents: read`. Ia memasang `rustup` 1.29.3 (SHA-256nya disemak) ke dalam folder sendiri, kemudian rantaian alat daripada `rust-toolchain.toml` atau `rust-toolchain` (1.100.1 apabila tiada) dengan komponen `llvm-tools` dan `rustfmt`, dan `cargo-llvm-cov` 0.9.4. Ia menjalankan `cargo llvm-cov --workspace` (dengan `--locked` apabila `Cargo.lock` dijejaki) dan mencetak liputan baris; sumber di bawah `tests`, `benches` dan `examples` ditinggalkan daripada laporan. Binaan atau ujian yang gagal menjadikannya merah dan log menamakan ujian yang gagal; liputan tiada minimum.
- `rust-coverage` berjalan hanya pada push ke `main` selepas ujian hijau, dengan `contents: write`, dan tidak menjalankan kod repositori: ia melakukan commit `coverage.xml` (Cobertura), `coverage.md` (jumlah dan satu baris bagi setiap direktori) dan `coverage.svg` (lencana) ke folder `rust/` cabang `coverage`, dan tidak melakukan commit apa-apa apabila ia tidak berubah. Fail bahasa lain kekal di tempatnya. README menunjukkan lencana dengan `![coverage](https://git.tirsystem.com/OWNER/REPO/raw/branch/coverage/rust/coverage.svg)`.

Statusnya ialah `CI / rust-format`, `CI / rust-tests` dan `CI / rust-coverage`, masing-masing dengan peristiwa dalam kurungan; `CD` tidak menunggunya. Repositori memilih keluar daripada ujian dengan `.rust-tests-off` dan daripada semakan format sahaja dengan `.rust-format-off`; baris pertama fail memberikan sebab, contohnya apabila ujiannya memerlukan paparan atau perkhidmatan, atau kodnya mengikut format lain. Repositori yang menjalankan ujiannya dalam aliran kerja sendiri menjalankannya dua kali sehingga ia membuang aliran kerja itu.

#### Aliran kerja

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

Aliran kerja scoped, separuh penerbitan daripada saluran paip ADR-0019. `changes` membaca laluan yang diubah oleh push; `wait-for-ci` membaca status commit sehingga `CI / secret-scan`, `CI / detect`, `CI / validate`, `CI / opengrep` dan `CI / release-check` bagi commit yang sama hijau (instans tidak memberi peristiwa yang memulakan aliran kerja scoped selepas yang lain), sehingga 600 saat, yang boleh diubah oleh repositori dengan pemboleh ubah `CD_CI_WAIT_SECONDS`. Status merah menghentikan CD serta-merta; status yang masih belum selesai selepas menunggu menghentikannya, begitu juga status yang tiada pada push, manakala permulaan manual diteruskan tanpa status yang tiada. Kemudian `release` (apabila `CHANGELOG.md` berubah), `sync-milestones` (`docs/milestones/**` atau `docs/sqa/reviews/**`), `publish-wiki` (`docs/wiki/**`) dan `sync-metadata` (setiap push) berjalan untuk laluan masing-masing, atau semuanya pada permulaan manual. `cd.yml` juga mengisytiharkan jadual harian, yang tidak pernah memulakan larian: Gitea tidak menyokong `schedule` dalam aliran kerja scoped. Ia mengekalkan skrip, rahsia dan pilihan ikut serta aliran kerja yang digantikannya; permulaan manual ialah larian percubaan, yang tidak mengeluarkan, menerbitkan atau menulis apa-apa, melainkan `dry_run` dimatikan (MIL-040). Statusnya ialah `CD / <job> (<event>)`; `CD` bukan semakan yang diwajibkan. Ia menggantikan aliran kerja scoped `release.yml`, `sync-milestones.yml`, `publish-wiki-pages.yml` dan `sync-github-metadata.yml` daripada versi sebelum 4.0.0 ([ADR-0019](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0019-ci-and-cd-scoped-workflows.md)).

`sync-metadata` juga memberi amaran, tanpa menggagalkan larian, apabila penerangan berada di luar panjang yang diterima enjin carian ([tetapan repositori](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/guides/repository-settings.md#1-repository-settings)). Menyunting penerangan atau topik pada Gitea tidak memulakan sebarang larian: push seterusnya ke `main` atau permulaan manual `CD` menyalin suntingan itu ([onboarding](Onboarding-ms#bila-suntingan-sampai-ke-github)).

#### Aliran kerja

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
- Untuk `CI` berskop, dua jenis runner: satu berlabel `ubuntu-light` (1 CPU dan 1.5 GB sesuai) untuk semakan, pemformatan dan penerbitan liputan, dan satu berlabel `ubuntu-heavy` (3 CPU dan 2 GB sesuai) untuk `csharp-tests`, `csharp-format`, `csharp-supply-chain`, `python-tests`, `cpp-tests` dan `rust-tests`; sesuatu kerja menunggu semasa runner berlabelnya sibuk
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

Aliran kerja berjalan secara automatik pada push ke `main`. Jadual harian yang diisytiharkan oleh `cd.yml` tidak berjalan, kerana Gitea tidak menyokong `schedule` dalam aliran kerja scoped. Untuk menjalankannya secara manual, cetuskan **CD** (job `sync-metadata` menyegerakkan penerangan dan topik) melalui `workflow_dispatch` dari tab Actions dalam Gitea, contohnya selepas menyunting penerangan, yang dengan sendirinya tidak memulakan larian.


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

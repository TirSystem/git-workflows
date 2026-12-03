<!-- translation of EnglishComments.md, source sha256 6cd876725d1b -->

> Ini ialah terjemahan [`EnglishComments`](EnglishComments). Halaman bahasa Inggeris ialah teks yang sah, dan perubahan di sini akan ditimpa pada penerbitan wiki yang seterusnya.

[English](EnglishComments) · [Dansk](EnglishComments-da) · **Bahasa Melayu**

# Memastikan komen kod sumber dalam bahasa Inggeris

Cara komen dan docstring sesuatu pull request disemak sama ada ditulis dalam
bahasa Inggeris. Semakan menulis satu komen pada pull request yang menyebut
penulisnya. Ia tidak mengubah sebarang fail dan tidak menghantar teks sumber keluar
daripada instans. Keputusan di belakangnya ialah ADR-0012 dalam repositori ini;
kerja dalam `CI` scoped ialah pindaan ADR-0019 bertarikh 2026-12-03.

Terdapat dua cara untuk menjalankannya:

- **Kerja `english-comments` dalam `CI` scoped.** Ia berjalan pada setiap pull
  request di setiap repositori organisasi, tanpa perlu menulis sebarang fail. Ia
  hanya melaporkan: penemuan ialah amaran dan kerja kekal hijau.
- **Aliran kerja boleh guna semula `english-comments.yml`.** Sesebuah repositori
  memanggilnya daripada aliran kerjanya sendiri. Ia menggagalkan larian apabila ada
  penemuan, dan inputnya menetapkan skop, ambang dan versi yang ditetapkan.

Repositori tidak memerlukan pemanggil untuk disemak. Panggil aliran kerja boleh guna
semula hanya apabila sesuatu penemuan mesti menggagalkan larian, atau apabila nilai
lalai kerja itu tidak sesuai. Bila sesebuah repositori menggunakan salah satunya
diterangkan dalam baris English comments dan CI pada
[peraturan penggunaan](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/guides/adoption-rules.md).

## Kerja dalam CI scoped

`english-comments` berjalan selepas `secret-scan`, bersebelahan `validate`,
`opengrep` dan `release-check`, pada pull request sahaja. Statusnya ialah
`CI / english-comments (pull_request)`; pada push ia melaporkan `skipped`, jadi
`CD` tidak menunggunya. Apabila `secret-scan` merah, ia dilangkau. Ia menjalankan
`tools/english_comments_job.py` daripada repositori ini pada tag major `v4` dan
menyemak komen pada baris yang ditambah oleh pull request, dengan nilai lalai dalam
jadual di bawah.

Ia hanya melaporkan: setiap penemuan dicetak sebagai `::warning` dan dalam log
sebagai `file:line: looks Danish (0.93): "the comment"`, komen pada pull request
menyenaraikan penemuan dan menyebut penulisnya, dan kerja berakhir hijau. Pemasangan
yang gagal atau tetapan yang tidak dapat dibaca juga menjadi amaran. Milestone
kemudian mungkin menjadikan kerja ini menyekat; sehingga itu, penemuan tidak
menghalang penggabungan.

Kerja scoped tidak mempunyai input, jadi tetapannya ialah fail di akar repositori.
Setiap fail mengandungi satu entri pada setiap baris; `#` memulakan komen:

| Fail | Kesan |
| --- | --- |
| `.english-comments-off` | Repositori tidak disemak: kerja berakhir hijau dengan notis `not checked`, sambil memetik baris pertama fail itu. Tulis sebabnya di situ, contohnya bahawa peraturan bahasa projek membenarkan komen dalam bahasa lain |
| `.english-comments-exclude` | Corak laluan yang tidak disemak, seperti input `exclude` (`*` dan `**` ialah kad liar) |
| `.english-comments-words` | Perkataan yang tidak pernah dinilai, seperti fail bagi input `allowed-words-file` |

Tanpa sebarang fail ini, repositori disemak tanpa pengecualian dan tanpa perkataan
yang dibenarkan. Kerja menulis komennya dengan token larian, yang tidak memerlukan
secret; pada pull request daripada fork token itu baca sahaja, jadi tiada komen
ditulis dan penemuan hanya ada dalam log.

Repositori yang juga memanggil aliran kerja boleh guna semula menjalankan semakan
dua kali. Kedua-duanya mencari komen yang sama pada pull request, jadi masih ada
satu komen sahaja, tetapi pull request menunjukkan dua semakan. Buang pemanggil itu
melainkan larian mesti gagal apabila ada penemuan.

## Memanggil aliran kerja boleh guna semula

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

| Input | Lalai | Maksud |
| --- | --- | --- |
| `scope` | `changed` | `changed` menyemak komen pada baris yang ditambah oleh pull request; `all` menyemak setiap fail yang dijejaki |
| `exclude` | | Senarai corak nama fail atau laluan yang dipisahkan koma dan tidak disemak (`*` dan `**` ialah kad liar) |
| `allowed-words-file` | | Fail dalam repositori dengan perkataan yang tidak pernah dinilai, satu pada setiap baris; `#` memulakan komen |
| `threshold` | `0.6` | Kebarangkalian, melebihi 0 dan paling banyak 1, yang mulai daripadanya sesuatu komen dianggap bukan bahasa Inggeris |
| `min-words` | `3` | Komen dengan perkataan yang lebih sedikit tidak dinilai |
| `langid-version`, `numpy-version` | `1.1.6`, kosong: `2.1.3` di bawah Python 3.11, `2.4.6` mulai 3.11 | Pakej tetap yang diperlukan oleh pengesan |
| `tools-ref` | major semasa | Tag repositori ini yang skripnya dijalankan; tetapkan bersama aliran kerja |

Secret pilihan `REPORT_TOKEN` ialah token Gitea yang boleh memberi komen pada pull
request. Tanpanya, aliran kerja menggunakan token larian itu sendiri, jadi komen
ditulis oleh bot Actions. Pull request daripada fork mempunyai token baca sahaja:
semakan masih menggagalkan larian, tetapi tiada komen ditulis.

## Apa yang disemak

Komen dan docstring dalam fail bahasa yang dikenali oleh pengira kod
([metrik kod](CodeMetrics)): Python, shell, PowerShell, C, C++, C#, Java,
JavaScript, TypeScript, Go, Rust dan SQL. String dan kod tidak dibaca. Baris komen
yang berturutan membentuk satu blok. Setiap baris dalam blok dinilai secara berasingan (sekurang-kurangnya
empat perkataan dan kebarangkalian sekurang-kurangnya 0.7), jadi baris bahasa Inggeris tidak dapat menyembunyikan
baris bahasa Denmark di sebelahnya; apabila tiada baris ditandakan, blok dinilai secara keseluruhan
(sekurang-kurangnya `min-words` perkataan dan `threshold`), supaya ayat yang dipecahkan kepada baris pendek tidak terlepas.

Sebelum sesuatu blok dinilai, segala yang bukan perkataan dibuang: laluan, URL,
pilihan (`--output`), nama fail, pengecam (`snake_case`, `camelCase`), nombor,
akronim dan pemalar (`JSON`), label di permulaan seperti `Usage:`, dan perkataan
dalam fail perkataan yang dibenarkan. Blok yang tinggal kurang daripada
`min-words` perkataan tidak dinilai, jadi komen pendek lulus. Komen yang
mengkonfigurasi alat (`noqa`, `type:`, `pragma`, `shellcheck`) tidak dibaca.

## Apabila semakan menemui komen

Kerja dalam `CI` berakhir hijau dengan amaran, seperti yang diterangkan di atas.
Aliran kerja boleh guna semula menggagalkan larian: setiap penemuan dipaparkan
sebagai anotasi (`::error file=...,line=...`) dan dalam log sebagai `file:line: looks Danish (0.93): "the comment"`, dan satu
komen pada pull request menyenaraikannya serta menyebut penulisnya. Larian baharu
mengemas kini komen itu; apabila pull request lulus, komen ditandakan selesai dan
tidak lagi menyebut sesiapa.

Betulkannya dengan menulis semula komen dalam bahasa Inggeris. Untuk petikan atau
nama yang bukan bahasa Inggeris, sama ada letakkan `english-comments: ignore`
dalam komen (ia melangkau seluruh blok komen tempat ia berada), atau tambahkan
perkataan itu ke dalam fail perkataan yang dibenarkan (`.english-comments-words`
untuk kerja dalam `CI`).

## Menyekat penggabungan

Kerja dalam `CI` hanya melaporkan, jadi penemuan tidak pernah menyekat
penggabungan, walaupun peraturan perlindungan cabang mewajibkan kerja itu dengan
corak `TirSystem/git-workflows: *`
([tetapan repositori](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/guides/repository-settings.md)).
Untuk menyekat penggabungan apabila ada penemuan, panggil aliran kerja boleh guna
semula.

Larian aliran kerja boleh guna semula yang gagal tidak menyekat penggabungan dengan
sendirinya. Dalam
perlindungan cabang bagi cabang sasaran, tandakan semakan sebagai wajib: jalankan
aliran kerja sekali pada sebuah pull request dan pilih entrinya dalam senarai
semakan status (nama tepatnya dibentuk daripada aliran kerja pemanggil, kerjanya
dan peristiwa). Menetapkan perlindungan cabang ialah tindakan pemilik repositori;
aliran kerja tidak mengubahnya.

## Sejauh mana ia tepat

Pengesan ialah `langid`, terhad kepada bahasa Inggeris, Denmark, Norway, Sweden,
Jerman, Perancis, Melayu, Indonesia dan Belanda. Pada korpus repositori, ia
menandakan tiada satu pun daripada 300 komen bahasa Inggeris, 44 daripada 45
komen bahasa Denmark dan 41 daripada 45 komen bahasa Melayu, serta kesemua 48
komen bahasa Jerman, Sweden, Norway dan Perancis (ADR-0012). Batasannya:

- komen satu atau dua perkataan, atau yang kebanyakannya nama, tidak dinilai;
- komen dalam bahasa Inggeris yang lemah lulus, dan komen yang mencampurkan istilah
  teknikal bahasa Inggeris dengan beberapa perkataan Denmark atau Melayu boleh lulus;
- komen bahasa Denmark dan Melayu dalam korpus ditulis untuk ujian, bukan dikumpulkan
  daripada kod sebenar, jadi kod sebenar akan menunjukkan kesilapan lain. Laporkan
  komen yang terlepas atau penemuan palsu bersama komennya, dan ia akan masuk ke
  dalam korpus.

## Diagnosis

| Mesej | Punca |
| --- | --- |
| `[configuration] give --base` | Aliran kerja dimulakan oleh peristiwa yang bukan pull request dengan `scope: changed`; panggil pada `pull_request` atau gunakan `scope: all` |
| `[configuration] git diff failed` | Cabang asas tiada dalam checkout; aliran kerja mengambil seluruh sejarah, jadi semak bahawa pull request mempunyai cabang sasaran |
| `[configuration] langid is not installed` | Langkah pemasangan gagal; semak versi yang ditetapkan |
| `[permissions] ... may not comment on pull requests` | Token tidak boleh memberi komen; berikan `REPORT_TOKEN` akses tulis kepada isu dan pull request |
| `not checked: .english-comments-off says '...'` | Kerja dalam `CI` menemui fail menarik diri; padamkannya supaya repositori disemak |
| `The language detector is not installed, so nothing was checked.` | Langkah pemasangan kerja dalam `CI` gagal: amarannya `could not be installed` dan output pip di atasnya memberikan puncanya. Kerja ini hanya melaporkan dan berakhir hijau |
| `the comment on the pull request could not be written` | Token larian tidak boleh memberi komen, contohnya pada pull request daripada fork; penemuan ada dalam log kerja itu |
| Penemuan yang bukan penemuan | Tambahkan perkataan ke dalam fail perkataan yang dibenarkan, atau `english-comments: ignore` pada komen |

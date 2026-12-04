<!-- translation of Upgrading.md, source sha256 30b770d98a11 -->

> Ini ialah terjemahan [`Upgrading`](Upgrading). Halaman bahasa Inggeris ialah teks yang sah, dan perubahan di sini akan ditimpa pada penerbitan wiki yang seterusnya.

[English](Upgrading) · [Dansk](Upgrading-da) · **Bahasa Melayu**

# Menaik taraf kepada versi baharu aliran kerja bersama

Cara seorang jurutera perisian menerima keluaran baharu aliran kerja bersama dengan selamat: baca changelog, cuba kemas kini di satu tempat, dan berpatah balik jika gagal. Peraturan versi ialah peraturan proses keluaran: satu versi untuk seluruh repositori, tag `vMAJOR.MINOR.PATCH` dan tag major yang boleh digerakkan `vMAJOR`.

## Versi yang anda ikuti

| Dalam baris `uses:` anda | Anda menerima | Gunakan apabila |
| --- | --- | --- |
| `@v1.2.0` | tiada apa-apa yang baharu, selama-lamanya | saluran paip tidak boleh berubah |
| `@v1` | keluaran serasi sahaja (minor dan patch) | pilihan lalai untuk sesebuah projek |
| `@main` | semuanya, termasuk yang belum dikeluarkan | jangan sekali-kali; hanya untuk ujian repositori ini sendiri |

Keluaran yang memecahkan keserasian mendapat versi major baharu (`v2`), jadi saluran paip pada `@v1` tidak menerimanya sehingga anda sendiri menukar baris itu.

Versi major semasa ialah `v4`; `v3` masih disokong. `v1` dan `v2` tidak lagi disokong mulai 2026-12-04: tagnya kekal, jadi saluran paip yang disematkan padanya masih berjalan, tetapi ia tidak menerima sebarang pembetulan, termasuk pembetulan keselamatan. Pindahkan saluran paip sedemikian ke `@v4` dengan langkah di bawah.

Aliran kerja semakan kualiti (`quality-checks.yml`, `quality-checks-cpp.yml` dan `quality-checks-csharp.yml`) dan aliran kerja metrik kod (`code-metrics.yml`) mengambil skripnya pada inputnya `tools-ref`, yang lalai ialah tag major semasa (`v4`). Untuk menyematkan satu sepenuhnya, panggil pada tag tepat dan tetapkan `tools-ref` kepada tag yang sama; jika tidak, skrip mengikuti tag major.

Aliran kerja scoped **CI** (`ci.yml`) dan **CD** (`cd.yml`) dihantar oleh instans dan tidak terdapat dalam baris `uses:` anda; anda tidak boleh menyematkannya, tetapi ia mengambil skripnya pada tag major. `CD` menerbitkan `docs/wiki/` (job `publish-wiki`) dan metadata cermin (job `sync-metadata`) sendiri. Repositori yang memanggil `publish-wiki-pages.yml` dengan `uses:` tidak lagi memerlukan panggilan itu: buang aliran kerja pemanggil. Penerbitan wiki tidak memadam halaman yang tiada dalam folder.

## Semakan wajib: daripada enam scoped workflow kepada `CI` dan `CD`

Keluaran 4.0.0 menggantikan enam scoped workflow dengan `ci.yml` (`CI`) dan `cd.yml` (`CD`) ([ADR-0019](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0019-ci-and-cd-scoped-workflows.md)). Peraturan cabang yang mewajibkan satu semakan dengan nama lamanya akan menunggu semakan yang tidak lagi dijalankan, maka nama-nama itu berubah:

| Semakan wajib lama | Semakan wajib baru | Catatan |
| --- | --- | --- |
| `TirSystem/git-workflows: Validate / *` | `TirSystem/git-workflows: CI / validate (pull_request)` | Pengesahan yang sama, pilihan ikut serta yang sama. |
| `TirSystem/git-workflows: OpenGrep / *` | `TirSystem/git-workflows: CI / opengrep (pull_request)` | Imbasan yang sama, pilihan ikut serta yang sama. |
| `TirSystem/git-workflows: Release / *` | `TirSystem/git-workflows: CI / release-check (pull_request)` | Semakan changelog pada pull request; keluaran itu sendiri telah berpindah ke `CD / release (push)`, yang tidak diwajibkan. |
| (baru) | `TirSystem/git-workflows: CI / secret-scan (pull_request)` | Imbasan kelayakan (credential), yang pertama dalam larian; ia melangkau tiga job di atas jika menemui kelayakan. |
| `TirSystem/git-workflows: Publish wiki / *`, `Sync GitHub mirror metadata / *`, `Publish accepted milestones / *` | `CD / publish-wiki`, `CD / sync-metadata`, `CD / sync-milestones` | Tidak pernah diwajibkan; ia berjalan pada push, jadi tiada apa yang perlu diubah. |

Peraturan yang mewajibkan `TirSystem/git-workflows: *` tidak perlu diubah: setiap status yang sepadan mesti hijau, lama dan baru. Peraturan dengan semakan status dimatikan juga tidak perlu diubah.

`tools/migrate_required_checks.py` mengubah peraturan yang menamakan semakan lama. Ia memerlukan `TOKEN_FOR_GITEA_REPO` (token mesti dibenarkan mengubah peraturan cabang) dan tidak berbuat apa-apa melainkan anda memberi `--apply`. Gunakan dua fasa mengikut susunan ini:

1. **Sekarang, semasa kedua-dua set workflow berjalan:** `python tools/migrate_required_checks.py add` menunjukkan pelan; tambah `--apply` untuk meletakkan nama baharu di sebelah nama lama. Maka tiada apa yang mewajibkan semakan yang tidak boleh dijalankan.
2. **Selepas 4.0.0 membuang enam fail lama:** `python tools/migrate_required_checks.py remove` menunjukkan pelan; tambah `--apply` untuk membuang nama lama. Satu perubahan bagi setiap peraturan, jadi peraturan tidak pernah mempunyai semakan lebih sedikit daripada yang diperlukan.

Hadkan satu larian dengan `--repo pemilik/nama` atau `--owner nama` (kedua-duanya boleh diulang). Repositori yang diarkibkan dilangkau. Selepas setiap perubahan peraturan dibaca semula dan dibandingkan; kegagalan dalam satu repositori dilaporkan dan yang lain diteruskan, dan kod keluar ialah 1 jika ada yang gagal.

## Membaca satu catatan changelog

Buka `CHANGELOG.md` bagi `TirSystem/git-workflows`, atau halaman keluaran tag itu. Satu catatan mempunyai sehingga empat kumpulan:

| Kumpulan | Maksudnya untuk anda |
| --- | --- |
| Breaking | Anda mesti bertindak: nama, input, secret atau nilai lalai telah berubah. Keluaran dengan kumpulan ini mempunyai versi major baharu |
| Added | Tiada apa-apa untuk dibuat; input pilihan, aliran kerja atau keupayaan baharu |
| Changed | Tiada apa-apa untuk dibuat; tiada kesan yang kelihatan bagi pemanggil sedia ada |
| Fixed | Tiada apa-apa untuk dibuat; pembetulan yang anda terima pada `@v1` |

Catatan yang mengubah kelayakan (credentials), token atau kebenaran menyatakannya; semak secret anda sebelum menaik taraf.

## Mencuba satu kemas kini

1. Tukar versi dalam **satu** repositori, pada satu cabang:
   ```yaml
   jobs:
     quality:
       uses: TirSystem/git-workflows/.gitea/workflows/quality-checks.yml@v2
   ```
2. Buka pull request dan baca larian. Semakan yang gagal menunjukkan alat, fail dan mesej (lihat panduan membaca keputusan semakan kualiti).
3. Bagi keluaran yang memecahkan keserasian, ikut nota naik taraf dalam catatan changelog, kemudian ulang.
4. Apabila pull request hijau, buat perubahan yang sama dalam repositori lain.

## Berpatah balik

1. Tukar baris itu kembali kepada tag tepat yang terdahulu, contohnya `@v1.2.0`, dan gabungkan. Tag tepat tidak pernah dipadam atau digerakkan, jadi ini sentiasa berfungsi.
2. Beritahu penyelenggara keluaran mana yang gagal dan apa yang anda lihat, supaya tag major boleh digerakkan balik dan pembetulan dikeluarkan.

## Apabila ada yang tidak jelas

| Gejala | Punca yang mungkin | Pembetulan |
| --- | --- | --- |
| Larian menyatakan aliran kerja tidak ditemui | Tag tidak wujud, atau laluan salah | Semak tag pada halaman keluaran dan laluan `.gitea/workflows/quality-checks.yml` |
| Saluran paip hijau menjadi merah selepas keluaran pada `@v1` | Keluaran serasi tidak sepatutnya berbuat demikian | Sematkan tag tepat yang terdahulu dan laporkan sebagai kecacatan |
| Satu input tidak lagi diterima | Keluaran yang memecahkan keserasian menamakannya semula | Baca kumpulan Breaking dalam catatan itu |

---
name: learn-preset
description: Membuat atau memperbarui preset gaya editing dari project CapCut atau contoh video yang pernah dikerjakan user. Dipakai saat user bilang "buat preset baru", "pelajari video ini", "simpan cara editing ini".
---

# Preset

## Dari project CapCut (paling akurat, utamakan ini)
1. `python3 tools/learn_preset.py` tanpa argumen menampilkan daftar project; user memilih.
2. `python3 tools/learn_preset.py "<project>" <slug>`.
3. Baca `preset.json`. Bila user memberi video hasil export, lihat juga frame-nya:
   `ffmpeg -i <video> -vf "fps=1/3,scale=270:-1,tile=7x3" -frames:v 1 <scratchpad>/sheet.jpg`
4. Tulis `presets/<slug>/CUTTING.md` (struktur, pacing, zoom, transisi, SFX, musik: kapan dan kenapa) dan `BRAND.md` (caption, title card, warna, posisi). Pisahkan yang **terukur** (dari file) dan **tafsiran**; konfirmasi tafsiran ke user.

## Hanya punya video jadi (tanpa project)
Analisa frame, `ffmpeg ... loudnorm`, deteksi scene, dan transkrip. Hasilnya perkiraan: nama font, efek, dan template tidak bisa diketahui. Tulis CUTTING.md/BRAND.md saja; untuk merakit, pinjam aset dari preset lain yang punya `template/` dan beri tahu user. Cara paling bagus: user membuat project CapCut singkat berisi elemen favoritnya, lalu dipelajari.

## Catatan
- Preset baru otomatis dibersihkan (path home, ID perangkat, path footage) supaya folder-nya bisa disalin ke Mac lain. Sebelum user membagikan preset, ingatkan bahwa teks caption/title, nama project sumber, dan isi CUTTING.md/BRAND.md tetap ikut: cek data klien.
- `template/` menyimpan salinan project (dipakai builder untuk style, title, SFX). Elemen yang tidak ada di project itu tidak bisa dipakai preset tersebut.
- Aset menunjuk ke cache CapCut. Bila builder memberi "aset tidak ditemukan", user cukup membuka project sumber di CapCut supaya terunduh lagi.

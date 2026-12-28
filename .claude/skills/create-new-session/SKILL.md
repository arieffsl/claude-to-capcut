---
name: create-new-session
user-invocable: false
description: Edit video baru dari footage mentah dengan preset yang dipilih, menghasilkan project CapCut yang masih bisa diedit. Hanya dari /start-editingai.
---

# Edit video baru

1. **Pilih preset.** Daftar folder di `presets/` yang punya `preset.json`, ditambah opsi "Tanpa preset / sesuai kebutuhan" (tanya format, mood, caption, musik; pakai preset terdekat hanya sebagai sumber aset) dan "Buat preset baru" (`learn-preset`). Bila `presets/` masih kosong, jelaskan bahwa builder butuh minimal satu preset: buat lewat `learn-preset` atau salin preset orang lain (lihat README), jangan lanjut merakit sebelum itu.
2. **Minta path folder footage** dan note/brief. Baca hanya folder itu. Daftar isinya dan konfirmasi file mana yang dipakai. Lalu jalankan `preparing-repo-edit-workspace` (mencakup langkah 3 dan 4).
3. **Buat sesi** `sessions/<YYYY-MM-DD>-<slug>/` berisi `notes.md` (brief user, keputusan, riwayat revisi).
4. **Transkrip:** `.venv/bin/python tools/transcribe.py <video...> --out <sesi>/transcripts --lang id`.
5. **Baca preset** (`CUTTING.md`, `BRAND.md`, `preset.json`), lalu ikuti `capcut-editor` untuk menyusun cut plan.
6. **Tampilkan cut plan** (tabel: urutan, potongan, zoom, title, SFX) dan hal yang belum jelas. Tunggu persetujuan.
7. **Rakit dan pasang**, lalu minta user membuka CapCut dan mengecek. Catat feedback di `notes.md`. Review caption dan export dilakukan user sendiri di CapCut: jangan buatkan daftar review atau tawarkan cek hasil export kecuali diminta.

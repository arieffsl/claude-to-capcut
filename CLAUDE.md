# Editing AgenticAI: skill routing

## Memulai sesi (strict)

Sesi editing dimulai dari **`/start-editingai`** (pilih aplikasi, cek koneksi, pilih menu). Bila user langsung minta edit video sebelum itu, arahkan ke `/start-editingai`. Skill hanya diubah atas perintah eksplisit user.

## Routing

| Permintaan | Skill |
| --- | --- |
| Edit video baru dari footage mentah | `create-new-session` |
| Siapkan folder konten sebelum edit | `preparing-repo-edit-workspace` |
| Revisi video atau sesi yang sudah ada | `loading-session` |
| Buat preset baru, pelajari contoh video atau project | `learn-preset` |
| Menyusun cut plan dan merakit project CapCut | `capcut-editor` |
| Adobe Premiere Pro (soon) | `premiere-editor` |
| Mengubah atau menambah skill | `development-new-skill` |
| Keluar dari mode editing | `exit-editing` |

## Aturan umum

- File mentah user **read-only**: jangan dipindah, di-rename, ditimpa, atau dihapus. Semua hasil kerja masuk `sessions/<tanggal>-<nama>/`.
- Hanya baca folder yang user tunjuk dan izinkan.
- Project CapCut yang sudah ada tidak pernah ditimpa atau dihapus. Revisi = project baru dengan akhiran `v2`, `v3`.
- Sebelum `--install`: CapCut harus tertutup dan cut plan sudah disetujui user.
- Transkrip diproses lokal. Yang dibaca Claude (teks transkrip, cuplikan frame) tetap terkirim ke model Claude. Jangan upload footage atau transkrip ke layanan lain (termasuk API transkrip) tanpa persetujuan eksplisit.
- Komunikasi dengan user pakai bahasa Indonesia santai.

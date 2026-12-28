---
name: start-editingai
description: Pintu masuk sesi editing video. Dipanggil user dengan "/start-editingai" atau "start editing ai". Pilih aplikasi (CapCut / Premiere), cek koneksi, lalu menu edit baru, lanjutkan sesi, preset, atau kelola skill.
---

# /start-editingai

Jangan mengedit apa pun sebelum aplikasi terpilih, koneksi lolos, dan menu dipilih. Pakai `AskUserQuestion` untuk semua pilihan.

## 1. Pilih aplikasi
- **CapCut** (siap dipakai)
- **Adobe Premiere Pro** (soon) -> jalankan `premiere-editor`
- **Exit** -> `exit-editing`

## 2. Cek koneksi
`python3 tools/doctor.py capcut` (atau `premiere`). Bila ada `[--]`, pandu perbaikannya lalu cek ulang (`bash tools/setup.sh` untuk setup awal).

"Koneksi" ke CapCut = Claude menulis file project ke folder project CapCut di Mac ini. Tidak ada login atau API akun dari Claude. Minta user memastikan sendiri CapCut sudah login ke akun yang benar; jangan pernah minta password atau token.

## 3. Menu
| Opsi | Lanjut ke |
| --- | --- |
| Edit video baru | `create-new-session` |
| Lanjutkan / revisi sesi | `loading-session` |
| Preset (buat baru / lihat / perbarui) | `learn-preset` |
| Lainnya: Development New Skill atau Exit (tanyakan lagi) | `development-new-skill` / `exit-editing` |

User bisa ketik "menu" untuk kembali ke sini.

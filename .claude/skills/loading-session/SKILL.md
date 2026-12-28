---
name: loading-session
user-invocable: false
description: Melanjutkan atau merevisi sesi editing sebelumnya. Hanya dari /start-editingai.
---

# Lanjutkan sesi

1. Daftar folder `sessions/`, user memilih.
2. Baca `notes.md`, `plan.json`, dan transkripnya.
3. Tanya apa yang direvisi. Sebelum membuat versi baru, selalu bandingkan project versi terakhir di CapCut dengan `draft/` sesi: baca `draft_info.json` project itu (read-only) supaya perubahan manualnya ikut dipertahankan, atau beri tahu yang tidak bisa dipertahankan.
4. Ubah `plan.json`, naikkan `name` (`... v2`), rakit lewat `capcut-editor`. Jangan menimpa project lama.
5. Bila feedback-nya berlaku umum ("selalu begini"), tanyakan apakah mau disimpan ke preset.

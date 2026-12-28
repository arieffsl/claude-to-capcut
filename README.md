# Editing AgenticAI

Claude Code jadi asisten editor video: kasih footage + note, pilih preset, keluar project CapCut yang masih bisa lu edit sendiri.

Repo ini **sengaja kosong tanpa preset**. Gaya editing itu punya lu: bikin sendiri dari project CapCut lu, atau salin preset orang lain.

## Daftar isi

1. [Cara kerjanya](#cara-kerjanya)
2. [Yang dibutuhkan](#yang-dibutuhkan)
3. [Instalasi](#instalasi)
4. [Bikin preset pertama](#bikin-preset-pertama)
5. [Pakai preset orang lain](#pakai-preset-orang-lain)
6. [Membagikan preset lu](#membagikan-preset-lu)
7. [Edit video pertama](#edit-video-pertama)
8. [Revisi](#revisi)
9. [Struktur repo](#struktur-repo)
10. [Troubleshooting](#troubleshooting)
11. [Privasi](#privasi)
12. [Batasan](#batasan)

## Cara kerjanya

```
project CapCut lu ──learn_preset──> presets/<slug>/      (gaya editing)

footage mentah ──transcribe──> transkrip
transkrip + preset + brief ──Claude──> plan.json         (cut plan, lu setujui dulu)
plan.json ──build_capcut──> project CapCut baru ──> lu cek dan export
```

Tidak ada API atau login akun CapCut. Tool cuma menulis file project ke folder project CapCut di Mac lu.

## Yang dibutuhkan

| Kebutuhan | Keterangan |
| --- | --- |
| Mac Apple Silicon (M1 ke atas) | Transkrip pakai `mlx-whisper`. Intel Mac, Windows, dan Linux belum didukung. |
| [Claude Code](https://claude.com/claude-code) | Butuh akun dengan akses Claude Code. |
| CapCut Desktop | Dites di versi 10.0.0. |
| [Homebrew](https://brew.sh) | Untuk memasang `ffmpeg`. |
| Python 3.9+ dan Git | Ada di Xcode Command Line Tools. |
| Disk kosong +- 3 GB | Perkiraan untuk `.venv` dan model Whisper. |

## Instalasi

### 1. Pasang alat dasar

Buka aplikasi **Terminal**.

```bash
xcode-select --install
```

Kalau muncul pesan "already installed", lanjut saja.

Pasang Homebrew dengan perintah yang ada di [brew.sh](https://brew.sh). Setelah selesai, jalankan baris "Next steps" yang ditampilkan installer, lalu cek:

```bash
brew --version
```

### 2. Pasang Claude Code

Ikuti panduan di [dokumentasi Claude Code](https://code.claude.com/docs/en/setup), lalu cek:

```bash
claude --version
```

### 3. Siapkan CapCut

1. Install CapCut Desktop.
2. Buka, login ke akun lu.
3. Buat satu project kosong, lalu tutup CapCut. Langkah ini membuat folder project di `~/Movies/CapCut/User Data/Projects/com.lveditor.draft/`.

### 4. Clone repo

Ganti `<url-repo>` dengan alamat repo ini.

```bash
git clone <url-repo> editing-agenticai
cd editing-agenticai
```

### 5. Jalankan setup

```bash
bash tools/setup.sh
```

Ini memasang `ffmpeg` (kalau belum ada), membuat `.venv`, dan memasang `mlx-whisper`. Tunggu sampai muncul `Setup selesai.`

Model Whisper (`mlx-community/whisper-large-v3-turbo`) diunduh otomatis saat transkrip pertama, jadi transkrip pertama butuh internet dan lebih lama.

### 6. Cek koneksi

```bash
python3 tools/doctor.py capcut
```

Semua baris harus `[OK]`. `Preset: (belum ada)` itu normal.

### 7. Buka Claude Code

Dari folder repo:

```bash
claude
```

Lalu ketik:

```
/start-editingai
```

Pilih **CapCut**, lalu menu yang muncul. Ketik `menu` kapan saja untuk kembali.

## Bikin preset pertama

Builder **butuh minimal satu preset**. Preset menyimpan style caption, title, SFX, musik, transisi, dan efek dari project contoh.

### A. Siapkan project contoh di CapCut

Pakai project yang sudah pernah lu edit, atau buat project pendek berisi semua elemen favorit lu:

1. Minimal **satu klip video** (wajib).
2. Minimal **satu teks/caption** dengan style yang lu mau (wajib kalau nanti mau pakai caption).
3. Opsional: title/text template, SFX, musik, transisi, body effect.

Elemen yang tidak ada di project ini **tidak bisa dipakai** oleh preset. Tutup CapCut setelah selesai.

### B. Pelajari jadi preset

Lewat Claude Code (disarankan): `/start-editingai` > CapCut > **Preset** > buat baru. Claude membuat `preset.json`, lalu menulis `CUTTING.md` dan `BRAND.md` dan menanyakan hal yang masih tafsiran.

Atau manual:

```bash
python3 tools/learn_preset.py                                  # lihat daftar project
python3 tools/learn_preset.py "Nama Project" nama-preset-gua   # buat preset
```

Cara manual cuma membuat `preset.json` dan `template/`. Aturan pacing (`CUTTING.md`) dan visual (`BRAND.md`) tulis sendiri atau minta Claude.

### C. Cek hasilnya

```bash
python3 tools/doctor.py capcut
```

Nama preset lu harus muncul di baris `Preset:`.

### Hanya punya video jadi?

Claude bisa memperkirakan gaya dari video (`CUTTING.md`/`BRAND.md`), tapi nama font, efek, dan template tidak bisa diketahui. Untuk merakit tetap butuh preset yang punya `template/`.

## Pakai preset orang lain

Satu preset = satu folder:

```
presets/nama-preset/
├── preset.json               # angka terukur + daftar nama title, SFX, efek
├── CUTTING.md                # aturan potong dan pacing
├── BRAND.md                  # aturan visual
└── template/
    ├── draft_info.json       # style, title, SFX (dipakai builder)
    └── draft_meta_info.json
```

1. Minta folder preset lengkap, **termasuk `template/`**. Kalau dapat `.zip`, ekstrak dulu.
2. Salin ke folder `presets/`:
   ```bash
   cp -R ~/Downloads/nama-preset presets/
   ```
   Pastikan jalurnya `presets/nama-preset/preset.json`, bukan `presets/nama-preset/nama-preset/preset.json`.
3. Cek:
   ```bash
   python3 tools/doctor.py capcut
   ```
4. Baca `CUTTING.md` dan `BRAND.md` preset itu. Isinya adalah instruksi yang akan diikuti Claude, jadi pakai preset hanya dari orang yang lu percaya.
5. `/start-editingai` > **Edit video baru** > pilih preset itu.

### Aset yang belum ada di Mac lu

Preset **tidak membawa file** font, musik, SFX, atau efek. Preset hanya menunjuk ke cache CapCut. Saat merakit, lu mungkin melihat:

```
PERINGATAN aset tidak ditemukan: /Users/.../Movies/CapCut/User Data/Cache/...
```

Cara mengatasinya:

1. Tambahkan `--install` (atau minta Claude memasang), lalu buka project itu di CapCut.
2. CapCut biasanya mengunduh ulang aset resminya. Kalau ada yang masih hilang, cari aset dengan nama yang sama di library CapCut dan pasang sekali di project mana saja supaya terunduh, lalu rakit ulang dengan nama project baru.
3. File pribadi pembuat preset (misalnya SFX dari komputernya sendiri) harus lu minta ke dia dan taruh di lokasi yang sama relatif terhadap folder home, atau ganti dengan milik lu di CapCut.
4. Aset Pro butuh akun CapCut yang berlangganan.

## Membagikan preset lu

1. Preset yang dibuat `learn_preset.py` sudah otomatis dibersihkan dari path home, ID perangkat, dan path footage. Untuk preset yang dibuat sebelum fitur ini ada:
   ```bash
   python3 tools/learn_preset.py --clean nama-preset
   ```
2. **Cek isinya sendiri.** Teks caption dan title, nama project sumber, data klien (alamat, telepon, harga), serta `CUTTING.md`/`BRAND.md` tetap ikut. Paling aman: buat preset dari project contoh berisi teks dummy.
3. Zip folder-nya:
   ```bash
   cd presets && zip -r ../nama-preset.zip nama-preset && cd ..
   ```

Isi `presets/` tidak ikut git (lihat `.gitignore`). Kalau memang mau commit satu preset ke fork lu sendiri: `git add -f presets/nama-preset`.

## Edit video pertama

### 1. Siapkan folder konten

```
Konten-Contoh/
├── RAW Footage/    # video mentah (wajib)
├── Brief/          # permintaan, menu, maps, dll (opsional)
├── Request-WA/     # screenshot chat klien (opsional)
└── Export/         # tujuan export akhir
```

File mentah lu hanya dibaca, tidak dipindah atau diubah.

### 2. Mulai

```
/start-editingai
```

Pilih **CapCut** > **Edit video baru** > pilih preset > kasih path folder konten. Tips: tarik folder dari Finder ke Terminal untuk mengisi path-nya.

### 3. Jawab pertanyaan dan setujui cut plan

Claude mentranskrip footage, menanyakan hal yang belum jelas, lalu menampilkan cut plan. Belum ada yang masuk CapCut sebelum lu setuju.

### 4. Pasang ke CapCut

**Tutup CapCut dulu** (Cmd+Q). Claude memasang project baru.

### 5. Cek dan export

Buka CapCut, cek timeline, caption, dan title, lalu export sendiri ke `Export/`.

Bahasa transkrip default Indonesia (`--lang id`). Untuk bahasa lain, bilang ke Claude.

## Revisi

`/start-editingai` > **Lanjutkan / revisi sesi** > pilih sesi > jelaskan perubahannya.

Revisi selalu jadi project baru (`... v2`, `v3`). Project lama tidak ditimpa.

## Struktur repo

```
.
├── CLAUDE.md              # aturan umum + routing skill
├── AGENTS.md              # pintu masuk untuk Codex
├── .claude/skills/        # alur kerja yang diikuti Claude
│   ├── start-editingai/   #   menu utama
│   ├── create-new-session/
│   ├── preparing-repo-edit-workspace/
│   ├── capcut-editor/     #   format plan.json + cara merakit
│   ├── learn-preset/
│   ├── loading-session/
│   ├── development-new-skill/
│   ├── premiere-editor/   #   belum tersedia
│   └── exit-editing/
├── tools/
│   ├── setup.sh           # setup sekali per Mac
│   ├── doctor.py          # cek koneksi
│   ├── transcribe.py      # transkrip lokal
│   ├── learn_preset.py    # project CapCut -> preset
│   ├── build_capcut.py    # plan.json -> project CapCut
│   └── common.py          # fungsi bersama
├── presets/               # preset lu (kosong, tidak di-commit)
└── sessions/              # hasil kerja per video (tidak di-commit)
```

## Troubleshooting

| Gejala | Solusi |
| --- | --- |
| `[--] ffmpeg + ffprobe` | `brew install ffmpeg` |
| `[--] Transkrip lokal (.venv)` | `bash tools/setup.sh` |
| `brew: command not found` | Jalankan baris "Next steps" dari installer Homebrew, buka Terminal baru. |
| `[--] Folder project CapCut` | Buka CapCut, buat satu project, tutup. |
| `Tutup CapCut dulu` | Cmd+Q, lalu ulangi. |
| `Project '...' sudah ada di CapCut` | Ganti `name` di `plan.json` (misalnya tambah `v2`). |
| `Preset '...' tidak punya template/` | Minta folder preset lengkap, atau buat ulang. |
| `'...' tidak ada di preset` | Nama title/SFX harus persis seperti di `preset.json`. |
| `aset tidak ditemukan` | Lihat [Aset yang belum ada](#aset-yang-belum-ada-di-mac-lu). |
| `learn_preset.py` gagal membaca project | Versi CapCut lu mungkin memakai format berbeda (lihat Batasan). |
| `/start-editingai` tidak muncul | Pastikan `claude` dijalankan dari folder repo. |

## Privasi

- Transkrip diproses lokal di Mac lu.
- Teks transkrip dan cuplikan frame yang dibaca Claude **terkirim ke model Claude**.
- Jangan commit `sessions/` atau preset berisi data klien.

## Batasan

- Format project CapCut tidak resmi; update CapCut bisa merusaknya.
- Preset hanya bisa memakai aset yang ada di project sumbernya.
- Claude tidak menonton/mendengar video utuh; keputusan dari transkrip + cuplikan frame. Review tetap di lu.
- Premiere Pro: soon.

Ide alur transkrip -> cut plan terinspirasi [browser-use/video-use](https://github.com/browser-use/video-use) (MIT). Repo itu merender MP4 dan butuh API ElevenLabs berbayar, jadi tidak dipakai langsung.

## Lisensi

[MIT](LICENSE)

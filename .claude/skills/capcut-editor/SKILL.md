---
name: capcut-editor
description: Menyusun cut plan dari transkrip dan preset, lalu merakit project CapCut yang bisa diedit. Dipakai oleh create-new-session dan loading-session.
---

# Cut plan -> project CapCut

## Menyusun potongan
- `CUTTING.md` preset mengalahkan aturan umum di bawah (mis. preset yang melarang memotong VO).
- Selalu proofread caption (typo, nama brand) dan laporkan error di video dengan timestamp.
- Potong berdasarkan batas kata di transkrip, tidak di tengah kata. Padding 0.05-0.2 detik; cek `silences`.
- Buang retake, salah ucap, dan jeda mati. Ambil take terakhir yang bersih kecuali user bilang lain.
- Jangan buang jeda yang punya makna (memperlihatkan produk, gesture, reaksi).
- Transkrip bisa salah (nama brand, istilah khusus, dll). Koreksi caption dan tanyakan ejaan yang ragu.
- Claude tidak menonton video utuh. Sebelum memutuskan potongan visual, ambil frame: `ffmpeg -ss <t> -i <file> -frames:v 1 <scratchpad>/f.jpg`.

## Label, title, dan privasi
- Harga di layar wajib bersatuan mata uang (mis. "Rp", "sar", "USD"). Bila brief tidak mencantumkan satuan atau harganya, tanya.
- Satu menu/produk satu label saat dibahas; jangan diulang kecuali recap.
- Setelah rakit dan sebelum `--install`, cek teks tiap label dan title di `draft_info.json`.
- Screenshot yang memuat muka orang lain (terutama anak), mis. review maps: blur mukanya.

## plan.json (di folder sesi)
```json
{
  "name": "Judul Project v1",
  "preset": "<slug-preset>",
  "clips": [
    {"source": "/abs/IMG_1.MP4", "in": 0.0, "out": 7.3, "zoom": [1.0, 1.2], "transition": "<nama transisi>"}
  ],
  "captions": "auto",
  "titles": [{"at": 4.3, "name": "<nama title>", "texts": ["<teks 1>", "<teks 2>"]}],
  "effects": [{"at": 7.27, "duration": 1.2, "name": "<nama efek>"}],
  "sfx": [{"at": 0.0, "name": "<nama persis dari preset.json>"}],
  "bgm": {"at": 6.97, "name": "<nama musik>", "volume": 0.01}
}
```
- `in`/`out`: detik di file sumber. `at`: detik di timeline hasil.
- `effects` (opsional, di klip): body effect yang menempel di klip, mis. `["<nama efek>"]`; `effects` di level atas = track efek terpisah.
- `zoom`: skala awal dan akhir klip. `transition`: di akhir klip itu.
- `extra_templates` (opsional): folder berisi salinan `draft_info.json` project lain (simpan di `<sesi>/assets/`) untuk meminjam title/SFX. Preset menang bila namanya sama.
- `translations` (opsional): `[{"start","end","text"}]`, lapis subtitle kedua di bawah caption. Atur lewat `translation_style`: `{"y": -0.7, "scale": 0.75}`.
- `overlays` (opsional): gambar melayang di atas video, `[{"at","duration","path","x","y","scale","float"}]`.
- Item `titles`/`sfx` boleh menimpa posisi dengan `x`, `y`, `scale`.
- `captions`: `"auto"` (dari `transcripts/` di folder sesi) atau `[{"start","end","text"}]` di timeline. Untuk mengoreksi ejaan, tulis daftar manual.
- Nama title, effect, SFX, transisi harus persis seperti di `preset.json`. Jumlah `texts` harus sama dengan jumlah slot template.

## Rakit
1. `python3 tools/build_capcut.py <sesi>/plan.json` (membuat `<sesi>/draft/`, belum menyentuh CapCut).
2. Setelah user setuju dan CapCut tertutup: tambahkan `--install`.
3. Minta user buka CapCut, cek timeline, lalu export sendiri.

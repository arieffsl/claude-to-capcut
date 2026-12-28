#!/usr/bin/env python3
"""Cek koneksi ke aplikasi editing. Usage: doctor.py [capcut|premiere]"""
import plistlib, shutil, sys
from pathlib import Path
from common import DRAFTS, PRESETS, REPO, capcut_running


def line(ok, label, hint=""):
    print(f"[{'OK' if ok else '--'}] {label}" + ("" if ok or not hint else f"  -> {hint}"))
    return ok


app = sys.argv[1] if len(sys.argv) > 1 else "capcut"
ok = line(bool(shutil.which("ffmpeg") and shutil.which("ffprobe")), "ffmpeg + ffprobe", "brew install ffmpeg")
line((REPO / ".venv/bin/python").exists(), "Transkrip lokal (.venv)", "bash tools/setup.sh")

if app == "capcut":
    info = Path("/Applications/CapCut.app/Contents/Info.plist")
    if line(info.exists(), "CapCut terpasang", "install CapCut Desktop"):
        with open(info, "rb") as f:
            print("     versi", plistlib.load(f).get("CFBundleShortVersionString"))
    ok &= line(DRAFTS.is_dir(), "Folder project CapCut", "buka CapCut sekali dan buat 1 project")
    print(f"     {DRAFTS}")
    print("     CapCut sedang " + ("TERBUKA -> tutup dulu sebelum install draft" if capcut_running() else "tertutup"))
    print("     Akun: cek manual di pojok kiri atas CapCut (tidak bisa dicek otomatis dari file)")
elif app == "premiere":
    found = sorted(Path("/Applications").glob("Adobe Premiere Pro*"))
    line(bool(found), "Premiere Pro terpasang", "install lewat Creative Cloud (login akun Adobe)")
    print("     Status dukungan: SOON, belum ada builder")

presets = sorted(p.parent.name for p in PRESETS.glob("*/preset.json"))
print("Preset:", ", ".join(presets) or "(belum ada)")
sys.exit(0 if ok else 1)

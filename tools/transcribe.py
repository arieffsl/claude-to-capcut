#!/usr/bin/env python3
"""Transkrip lokal (offline, gratis) dengan timestamp per kata. Jalankan pakai .venv/bin/python.
Usage: transcribe.py <video> [<video> ...] --out <folder> [--lang id]"""
import argparse, subprocess
from pathlib import Path
import mlx_whisper
from common import save

ap = argparse.ArgumentParser()
ap.add_argument("videos", nargs="+")
ap.add_argument("--out", required=True)
ap.add_argument("--lang", default="id")
ap.add_argument("--model", default="mlx-community/whisper-large-v3-turbo")
a = ap.parse_args()
for v in a.videos:
    r = mlx_whisper.transcribe(v, path_or_hf_repo=a.model, language=a.lang, word_timestamps=True,
                               condition_on_previous_text=False)
    words = []
    for w in (w for s in r["segments"] for w in s.get("words", [])):
        if words and not w["word"].startswith(" "):  # "tiba" + "-tiba" is one word
            words[-1]["w"] += w["word"].strip()
            words[-1]["end"] = round(float(w["end"]), 2)
        else:
            words.append({"w": w["word"].strip(), "start": round(float(w["start"]), 2), "end": round(float(w["end"]), 2)})
    sil = subprocess.run(["ffmpeg", "-hide_banner", "-i", v, "-af", "silencedetect=noise=-35dB:d=0.4",
                          "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    silences, start = [], None
    for ln in sil.splitlines():
        if "silence_start:" in ln:
            start = float(ln.split("silence_start:")[1])
        elif "silence_end:" in ln and start is not None:
            silences.append([round(start, 2), round(float(ln.split("silence_end:")[1].split("|")[0]), 2)])
            start = None
    out = Path(a.out) / (Path(v).stem + ".json")
    save(out, {"source": str(Path(v).resolve()), "words": words, "silences": silences,
               "phrases": [{"start": s["start"], "end": s["end"], "text": s["text"].strip()} for s in r["segments"]]})
    print(out)
    for s in r["segments"]:
        print(f"  [{s['start']:6.2f}-{s['end']:6.2f}] {s['text'].strip()}")

#!/usr/bin/env python3
"""Pelajari satu project CapCut jadi preset. Usage: learn_preset.py "<nama project>" <preset-slug>
       learn_preset.py --clean <preset-slug>     (bersihkan preset lama supaya aman dibagikan)"""
import json, shutil, sys
from statistics import median
from common import DRAFTS, PRESETS, US, clean_template, load, save, text_of

if len(sys.argv) == 3 and sys.argv[1] == "--clean":
    clean_template(PRESETS / sys.argv[2] / "template")
    sys.exit(print("Template dibersihkan:", PRESETS / sys.argv[2]))

if len(sys.argv) != 3:
    sys.exit(__doc__ + "\nProject tersedia:\n  " + "\n  ".join(
        sorted(p.name for p in DRAFTS.iterdir() if (p / "draft_info.json").exists())))
src, out = DRAFTS / sys.argv[1], PRESETS / sys.argv[2]
if (out / "preset.json").exists():
    sys.exit(f"Preset {sys.argv[2]} sudah ada; pakai nama lain atau hapus dulu foldernya.")
d = load(src / "draft_info.json")
mats = {m["id"]: (k, m) for k, v in d["materials"].items() if isinstance(v, list)
        for m in v if isinstance(m, dict) and "id" in m}
sec = lambda u: round(u / US, 2)

video, captions, titles, effects, audio, transitions = [], [], [], [], [], []
for track in d["tracks"]:
    for s in track["segments"]:
        kind, m = mats.get(s["material_id"], ("?", {}))
        t = s["target_timerange"]
        item = {"at": sec(t["start"]), "duration": sec(t["duration"])}
        clip = s.get("clip") or {}
        if track["type"] == "video":
            zoom = [clip["scale"]["x"]] * 2
            for kf in s.get("common_keyframes", []):
                if kf["property_type"] == "KFTypeScaleX":
                    zoom = [kf["keyframe_list"][0]["values"][0], kf["keyframe_list"][-1]["values"][0]]
            video.append({**item, "zoom": [round(z, 2) for z in zoom]})
            for r in s["extra_material_refs"]:
                k, x = mats.get(r, ("?", {}))
                if k == "video_effects":
                    video[-1].setdefault("effects", []).append(x["name"])
                if k == "transitions":
                    transitions.append({"name": x["name"], "after_cut_at": sec(t["start"] + t["duration"])})
        elif kind == "texts":
            captions.append({**item, "text": text_of(m), "y": round(clip["transform"]["y"], 2)})
        elif kind == "text_templates":
            texts = [text_of(mats[r["text_material_id"]][1]) for r in m["text_info_resources"]]
            titles.append({**item, "name": m["name"], "texts": texts})
        elif kind == "video_effects":
            effects.append({**item, "name": m["name"]})
        elif kind == "audios":
            audio.append({**item, "name": m["name"], "volume": round(s["volume"], 3)})

if not video:
    sys.exit("Project ini tidak punya klip video.")
bgm = [a for a in audio if a["duration"] > d["duration"] / US * 0.5]
preset = {
    "name": sys.argv[2], "source_project": sys.argv[1], "app": "capcut",
    "canvas": d["canvas_config"], "fps": d["fps"], "duration": sec(d["duration"]),
    "stats": {"cuts": len(video), "median_clip_s": median(v["duration"] for v in video),
              "captions": len(captions),
              "median_caption_words": median(len(c["text"].split()) for c in captions) if captions else 0,
              "zoom_max": max(max(v["zoom"]) for v in video)},
    "video": video, "transitions": transitions, "effects": effects, "titles": titles,
    "sfx": [a for a in audio if a not in bgm], "bgm": bgm, "captions": captions,
}
(out / "template").mkdir(parents=True, exist_ok=True)
for name in ("draft_info.json", "draft_meta_info.json"):
    shutil.copy2(src / name, out / "template" / name)
clean_template(out / "template")
save(out / "preset.json", preset)
print(json.dumps(preset["stats"], indent=2))
print("Tersimpan:", out)

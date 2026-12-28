#!/usr/bin/env python3
"""Rakit project CapCut dari plan.json + preset. Format plan: .claude/skills/capcut-editor/SKILL.md
Usage: build_capcut.py <plan.json> [--install]"""
import argparse, copy, shutil, subprocess, sys, time, uuid
import json
from pathlib import Path
from common import DRAFTS, PRESETS, US, capcut_running, expand, load, probe, save, text_of

new_id = lambda: str(uuid.uuid4()).upper()
us = lambda s: int(round(s * US))


class Template:
    def __init__(self, preset, extra=()):
        root = PRESETS / preset / "template"
        if not (root / "draft_info.json").exists():
            sys.exit(f"Preset '{preset}' tidak punya template/. Buat dengan learn_preset.py atau salin folder preset lengkap.")
        self.draft = expand(load(root / "draft_info.json"))
        self.meta = expand(load(root / "draft_meta_info.json"))
        self.mats = {m["id"]: (k, m) for k, v in self.draft["materials"].items() if isinstance(v, list)
                     for m in v if isinstance(m, dict) and "id" in m}
        self.segs = [(t, s) for t in self.draft["tracks"] for s in t["segments"]]
        for folder in extra:  # borrow titles/SFX from other drafts; the preset wins on name clashes
            d = load(Path(folder) / "draft_info.json")
            for k, v in d["materials"].items():
                for m in v if isinstance(v, list) else []:
                    if isinstance(m, dict) and "id" in m:
                        self.mats.setdefault(m["id"], (k, m))
                        self.draft["materials"].setdefault(k, [])
            self.segs += [(t, s) for t in d["tracks"] for s in t["segments"]]

    def find(self, category, name=None):
        for track, seg in self.segs:
            kind, m = self.mats.get(seg["material_id"], (None, {}))
            if kind == category and (name is None or m.get("name") == name):
                return track, seg
        have = sorted({self.mats[s["material_id"]][1].get("name", "") for _, s in self.segs
                       if self.mats.get(s["material_id"], (None,))[0] == category})
        sys.exit(f"'{name}' tidak ada di preset ({category}). Tersedia: {have}")


class Builder:
    def __init__(self, tpl):
        self.tpl = tpl
        self.d = copy.deepcopy(tpl.draft)
        self.d["materials"] = {k: [] for k in self.d["materials"]}
        self.d["tracks"] = []
        self.lanes = {}

    def clone(self, seg, extra_ids=()):
        """Deep-copy a segment with every material it references, under fresh ids."""
        todo, ids = [seg["material_id"], *seg["extra_material_refs"], *extra_ids], {}

        def refs(o):
            if isinstance(o, dict):
                for v in o.values():
                    yield from refs(v)
            elif isinstance(o, list):
                for v in o:
                    yield from refs(v)
            elif isinstance(o, str) and o in self.tpl.mats:
                yield o

        while todo:
            i = todo.pop()
            if i in ids or i not in self.tpl.mats:
                continue
            ids[i] = new_id()
            todo.extend(refs(self.tpl.mats[i][1]))

        def remap(o):
            if isinstance(o, dict):
                return {k: remap(v) for k, v in o.items()}
            if isinstance(o, list):
                return [remap(v) for v in o]
            return ids.get(o, o) if isinstance(o, str) else o

        made = {}
        for old, fresh in ids.items():
            kind, m = self.tpl.mats[old]
            made[fresh] = remap(m)
            self.d["materials"][kind].append(made[fresh])
            # CapCut syncs template text across segments that share these ids
            for slot in made[fresh].get("text_info_resources", []):
                slot["id"] = new_id()
        s = remap(seg)
        s["id"] = new_id()
        s["common_keyframes"] = []
        s["keyframe_refs"] = []
        s["group_id"] = ""
        return s, made

    def place(self, group, track_like, seg, at, dur):
        """Put a segment on the first lane of its group where it does not overlap."""
        start, length = us(at), us(dur)
        seg["target_timerange"] = {"start": start, "duration": length}
        lanes = self.lanes.setdefault(group, [])
        for lane in lanes:
            if all(start >= e or start + length <= b for b, e in lane["busy"]):
                break
        else:
            track = {k: v for k, v in track_like.items() if k != "segments"}
            track.update(id=new_id(), segments=[])
            lane = {"track": track, "busy": []}
            lanes.append(lane)
        lane["busy"].append((start, start + length))
        lane["track"]["segments"].append(seg)

    def tracks(self):
        for group in ("video", "overlay", "caption", "translation", "effect", "title", "sfx", "bgm"):
            for lane in self.lanes.get(group, []):
                lane["track"]["segments"].sort(key=lambda s: s["target_timerange"]["start"])
                self.d["tracks"].append(lane["track"])


def keyframes(prop, steps):
    point = lambda t, v: {"id": new_id(), "curveType": "Line", "time_offset": us(t),
                          "left_control": {"x": 0.0, "y": 0.0}, "right_control": {"x": 0.0, "y": 0.0},
                          "values": [v], "string_value": "", "graphID": ""}
    return {"id": new_id(), "material_id": "", "property_type": prop,
            "keyframe_list": [point(t, v) for t, v in steps]}


def set_text(mat, text):
    if text == text_of(mat):
        return  # keep multi-colour styling untouched
    for key in ("content", "base_content"):
        raw = mat.get(key)
        if not raw:
            continue
        try:
            c = json.loads(raw)
            style = c["styles"][0]
        except (ValueError, KeyError, TypeError, IndexError):
            mat[key] = text
            continue
        c["text"] = text
        style["range"] = [0, len(text.encode("utf-16-le")) // 2]
        c["styles"] = [style]
        mat[key] = json.dumps(c, ensure_ascii=False)
    mat["recognize_text"] = text if mat.get("recognize_text") else ""
    for key in ("words", "current_words"):
        if key in mat:
            mat[key] = {"start_time": [], "end_time": [], "text": []}


def auto_captions(clips, transcripts, max_words=7, gap=0.35):
    """Map transcript words through the cuts into timeline-time caption lines."""
    out, cursor = [], 0.0
    for c in clips:
        words = transcripts[str(Path(c["source"]).resolve())]["words"]
        line = []

        def flush():
            if line:
                out.append({"start": round(line[0][0], 2), "end": round(line[-1][1], 2),
                            "text": " ".join(w[2].rstrip(".,") for w in line)})
                line.clear()

        for w in words:
            mid = (w["start"] + w["end"]) / 2
            if not c["in"] <= mid < c["out"]:
                continue
            a = cursor + max(w["start"], c["in"]) - c["in"]
            b = cursor + min(w["end"], c["out"]) - c["in"]
            if line and (len(line) >= max_words or a - line[-1][1] > gap):
                flush()
            line.append((a, b, w["w"]))
            if w["w"].endswith((".", ",", "?", "!")) and len(line) >= 3:
                flush()
        flush()
        cursor += c["out"] - c["in"]
    return out


def build(plan, plan_dir):
    tpl = Template(plan["preset"], [plan_dir / p for p in plan.get("extra_templates", [])])
    b = Builder(tpl)
    clips = plan["clips"]
    info = {}
    for c in clips:
        c["source"] = str((plan_dir / c["source"]).resolve())
        p = info.setdefault(c["source"], probe(c["source"]))
        c["out"] = min(c.get("out", p["duration"]), p["duration"])
        if not 0 <= c["in"] < c["out"]:
            sys.exit(f"Rentang klip tidak valid: {c}")

    vtrack, vseg = tpl.find("videos")
    plain = [r for r in vseg["extra_material_refs"] if tpl.mats.get(r, ("",))[0] not in ("transitions", "video_effects")]
    cursor = 0.0
    for c in clips:
        extra = []
        if c.get("transition"):
            extra = [next((i for i, (k, m) in tpl.mats.items()
                           if k == "transitions" and m["name"] == c["transition"]), None)]
            if extra[0] is None:
                sys.exit(f"Transisi '{c['transition']}' tidak ada di preset")
        # body effects attached directly to a clip
        attached = {tpl.mats[r][1]["name"]: r for t, s in tpl.segs if t["type"] == "video"
                    for r in s["extra_material_refs"] if tpl.mats.get(r, ("",))[0] == "video_effects"}
        for name in c.get("effects", []):
            if name not in attached:
                sys.exit(f"Efek klip '{name}' tidak ada di preset. Tersedia: {sorted(attached)}")
        effect_ids = [attached[n] for n in c.get("effects", [])]
        seg, made = b.clone({**vseg, "extra_material_refs": plain}, extra + effect_ids)
        seg["extra_material_refs"] += [i for i, m in made.items() if m.get("type") in ("video_effect", "face_effect", "body_effect")]
        seg["extra_material_refs"] += [i for i, m in made.items() if m.get("type") == "transition"]
        p, path = info[c["source"]], Path(c["source"])
        made[seg["material_id"]].update(path=str(path), material_name=path.name, duration=us(p["duration"]),
                                        width=p["width"], height=p["height"], has_audio=p["has_audio"],
                                        unique_id=uuid.uuid4().hex, local_material_id="")
        dur = c["out"] - c["in"]
        seg["source_timerange"] = {"start": us(c["in"]), "duration": us(dur)}
        z0, z1 = c.get("zoom", [1.0, 1.0])
        seg["clip"]["scale"] = {"x": z0, "y": z0}
        seg["volume"] = c.get("volume", 1.0)
        if z0 != z1:  # keyframe offsets are in source time
            seg["common_keyframes"] = [keyframes("KFTypeScaleX", [(c["in"], z0), (c["out"], z1)])]
        b.place("video", vtrack, seg, cursor, dur)
        cursor += dur
    total = cursor

    def window(item, default):
        at = item["at"]
        dur = min(item.get("duration", default), total - at)
        if at < 0 or dur <= 0:
            sys.exit(f"Elemen di luar durasi video ({total:.2f}s): {item}")
        return at, dur

    for item in plan.get("overlays", []):  # floating picture above the video
        path = (plan_dir / item["path"]).resolve()
        size = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                               "stream=width,height", "-of", "csv=p=0", str(path)],
                              capture_output=True, text=True, check=True).stdout
        p = dict(zip(("width", "height"), map(int, size.strip().split(",")[:2])))
        seg, made = b.clone({**vseg, "extra_material_refs": plain})
        made[seg["material_id"]].update(type="photo", path=str(path), material_name=path.name, duration=us(10800),
                                        width=p["width"], height=p["height"], has_audio=False,
                                        unique_id=uuid.uuid4().hex, local_material_id="")
        at, dur = window(item, 4.0)
        seg["source_timerange"] = {"start": 0, "duration": us(dur)}
        x, y, scale = item.get("x", 0.0), item.get("y", 0.6), item.get("scale", 0.8)
        seg["clip"]["scale"] = {"x": scale, "y": scale}
        seg["clip"]["transform"] = {"x": x, "y": y}
        seg.update(volume=0.0, render_index=1, track_render_index=1)
        if item.get("float", True):  # slide up into place, then bob gently
            steps = [(0.0, y - 0.12), (0.35, y)]
            t, up = 1.2, True
            while t < dur:
                steps.append((t, y + (0.015 if up else 0.0)))
                t, up = t + 0.85, not up
            seg["common_keyframes"] = [keyframes("KFTypePositionY", steps)]
        b.place("overlay", vtrack, seg, at, dur)

    captions = plan.get("captions", [])
    if captions == "auto":
        trs = [load(p) for p in (plan_dir / "transcripts").glob("*.json")]
        captions = auto_captions(clips, {t["source"]: t for t in trs})
    if captions:
        ctrack, cseg = tpl.find("texts")
        for cap in captions:
            seg, made = b.clone(cseg)
            set_text(made[seg["material_id"]], cap["text"])
            at = cap["start"]
            b.place("caption", ctrack, seg, at, max(0.1, min(cap["end"], total) - at))

    subs = plan.get("translations", [])
    if subs:  # second subtitle layer under the captions
        ctrack, cseg = tpl.find("texts")
        look = {"y": -0.70, "scale": 0.75, **plan.get("translation_style", {})}
        for cap in subs:
            seg, made = b.clone(cseg)
            set_text(made[seg["material_id"]], cap["text"])
            seg["clip"]["transform"]["y"] = look["y"]
            seg["clip"]["scale"] = {"x": look["scale"], "y": look["scale"]}
            at = cap["start"]
            b.place("translation", ctrack, seg, at, max(0.1, min(cap["end"], total) - at))

    for key, category, group in (("titles", "text_templates", "title"), ("effects", "video_effects", "effect"),
                                 ("sfx", "audios", "sfx"), ("bgm", "audios", "bgm")):
        items = plan.get(key) or []
        for item in [items] if isinstance(items, dict) else items:
            track, tseg = tpl.find(category, item["name"])
            seg, made = b.clone(tseg)
            default = tseg["target_timerange"]["duration"] / US
            at, dur = window(item, total - item["at"] if group == "bgm" else default)
            if category == "audios":
                src = tseg["source_timerange"]
                dur = min(dur, made[seg["material_id"]]["duration"] / US - src["start"] / US)
                seg["source_timerange"] = {"start": src["start"], "duration": us(dur)}
                seg["volume"] = item.get("volume", tseg["volume"])
            if category == "text_templates" and "texts" in item:
                slots = made[seg["material_id"]]["text_info_resources"]
                if len(item["texts"]) != len(slots):
                    sys.exit(f"Template '{item['name']}' butuh {len(slots)} teks")
                for slot, text in zip(slots, item["texts"]):
                    set_text(made[slot["text_material_id"]], text)
            if seg.get("clip"):
                for axis in ("x", "y"):
                    if axis in item:
                        seg["clip"]["transform"][axis] = item[axis]
                if "scale" in item:
                    seg["clip"]["scale"] = {"x": item["scale"], "y": item["scale"]}
            b.place(group, track, seg, at, dur)

    b.tracks()
    d = b.d
    d.update(id=new_id(), name="", duration=us(total), path="", static_cover_image_path="",
             cover=None, retouch_cover=None, group_container=None, time_marks=None, relationships=[])
    return d, info, total


def meta_for(tpl_meta, name, folder, info, total):
    m = copy.deepcopy(tpl_meta)
    now = int(time.time() * US)
    m.update(draft_id=new_id(), draft_name=name, draft_fold_path=str(folder), draft_root_path=str(DRAFTS),
             tm_duration=us(total), tm_draft_create=now, tm_draft_modified=now, cloud_draft_sync=False,
             draft_cover="draft_cover.jpg", draft_cloud_template_id="")
    for group in m.get("draft_materials", []):
        group["value"] = []
    media = next((g for g in m.get("draft_materials", []) if g["type"] == 0), None)
    if media is not None:
        media["value"] = [{"id": str(uuid.uuid4()), "file_Path": p, "extra_info": Path(p).name, "metetype": "video",
                           "duration": us(i["duration"]), "width": i["width"], "height": i["height"],
                           "import_time": now // US, "item_source": 1, "type": 0,
                           "roughcut_time_range": {"start": 0, "duration": us(i["duration"])},
                           "sub_time_range": {"start": -1, "duration": -1}} for p, i in info.items()]
    return m


def missing_assets(d):
    paths = {m["path"] for v in d["materials"].values() for m in v
             if isinstance(m, dict) and str(m.get("path", "")).startswith("/")}
    return sorted(p for p in paths if not Path(p).exists())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--install", action="store_true", help="taruh di folder project CapCut")
    a = ap.parse_args()
    plan_path = Path(a.plan).resolve()
    plan = load(plan_path)
    name = plan["name"]
    if Path(name).name != name or name in ("", ".", ".."):
        sys.exit("Nama project tidak boleh mengandung '/'")
    d, info, total = build(plan, plan_path.parent)
    tpl = Template(plan["preset"])
    out = plan_path.parent / "draft" / name
    folder = DRAFTS / name
    save(out / "draft_info.json", d)
    save(out / "draft_meta_info.json", meta_for(tpl.meta, name, folder, info, total))
    first = plan["clips"][0]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(first["in"]), "-i", first["source"],
                    "-frames:v", "1", "-vf", "scale=540:-2", str(out / "draft_cover.jpg")], check=True)
    for p in missing_assets(d):
        print("PERINGATAN aset tidak ditemukan:", p)
    print(f"Draft: {out}  ({total:.2f}s, " + ", ".join(f"{t['type']}:{len(t['segments'])}" for t in d["tracks"]) + ")")
    if a.install:
        if capcut_running():
            sys.exit("Tutup CapCut dulu, lalu ulangi --install.")
        if folder.exists():
            sys.exit(f"Project '{name}' sudah ada di CapCut; ganti 'name' (tidak ditimpa).")
        shutil.copytree(out, folder)
        print("Terpasang di CapCut:", folder)


if __name__ == "__main__":
    main()

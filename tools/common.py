import json, os, subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PRESETS = REPO / "presets"
DRAFTS = Path.home() / "Movies/CapCut/User Data/Projects/com.lveditor.draft"
US = 1_000_000
HOME_MARK = "{{HOME}}"  # stands for the home folder inside preset templates
MEDIA_MARK = "{{MEDIA}}"  # stands for source footage, which is never part of a preset


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save(p, data):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=None)


def map_strings(o, fn):
    if isinstance(o, dict):
        return {k: map_strings(v, fn) for k, v in o.items()}
    if isinstance(o, list):
        return [map_strings(v, fn) for v in o]
    return fn(o) if isinstance(o, str) else o


def expand(data):
    """Turn a portable preset template into one that points at this Mac."""
    return map_strings(data, lambda s: s.replace(HOME_MARK, str(Path.home())))


def clean_template(folder):
    """Make a preset template shareable: no home path, device identifiers or footage paths."""
    for name in ("draft_info.json", "draft_meta_info.json"):
        data = load(Path(folder) / name)
        for key in ("platform", "last_modified_platform"):
            for field in ("device_id", "hard_disk_id", "mac_address"):
                if field in data.get(key, {}):
                    data[key][field] = ""
        for m in data.get("materials", {}).get("videos", []):
            path = m.get("path", "")
            if path.startswith(("/", HOME_MARK)) and "/Cache/" not in path:
                m["path"] = f"{MEDIA_MARK}/{Path(path).name}"
        for group in data.get("draft_materials", []):
            group["value"] = []  # the builder refills this
        for key in ("draft_fold_path", "draft_root_path"):
            if key in data:
                data[key] = ""
        save(Path(folder) / name, map_strings(data, lambda s: s.replace(str(Path.home()), HOME_MARK)))


def capcut_running():
    return subprocess.run(["pgrep", "-f", "CapCut.app/Contents/MacOS"], capture_output=True).returncode == 0


def probe(path):
    """Duration, display size (rotation applied) and audio presence of a media file."""
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format",
                          "-show_streams", str(path)], capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), {})
    w, h = v.get("width", 0), v.get("height", 0)
    rot = next((s.get("rotation", 0) for s in v.get("side_data_list", []) if "rotation" in s), 0)
    if abs(int(rot)) % 180 == 90:
        w, h = h, w
    return {"duration": float(d["format"]["duration"]), "width": w, "height": h,
            "has_audio": any(s["codec_type"] == "audio" for s in d["streams"])}


def text_of(material):
    """Text of a CapCut text material: rich JSON, or a plain string in older title templates."""
    raw = material.get("content", "")
    try:
        return json.loads(raw)["text"]
    except (ValueError, KeyError, TypeError):
        return raw.rstrip()

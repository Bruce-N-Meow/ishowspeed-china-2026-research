#!/usr/bin/env python3
"""
Step 3 (repair P0): exact-timestamp stills from YouTube's own storyboard
sheets (hosted on i.ytimg.com, which is reachable here).

Primary source: data/raw/<slug>/info.json formats[].format_id == "sb0"
(320x180 per cell, 3x3 cells per sheet, ~10s per frame, fragments[] list with
per-sheet durations).

Fallback (used when the saved sb0 sheet URLs 404, as measured for hongkong on
2026-12-21): re-fetch the watch page, parse playerStoryboardSpecRenderer.spec
and use its highest-resolution level (hongkong: L2 159x90, 5x5, 10s/frame).

Each frame is cropped from the real storyboard cell and upscaled to 640x360
(LANCZOS + light unsharp). No full video is ever downloaded.
Idempotent: cached sheets are reused.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
import time
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
RAW = ROOT / CFG["paths"]["raw_dir"]
PEAKS = ROOT / CFG["paths"]["processed_dir"] / "peaks.json"
FRAMES = ROOT / CFG["paths"]["frames_dir"]
LOG = ROOT / "data" / "frames_log.json"
PROXY = "http://127.0.0.1:17890"
OUT_W, OUT_H = 640, 360
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
SPEC_RE = re.compile(r'"playerStoryboardSpecRenderer":\{"spec":"(.*?)"')


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def md5(path: Path) -> str:
    h = hashlib.md5()
    h.update(path.read_bytes())
    return h.hexdigest()


def pick_sb0(info: dict) -> dict | None:
    sbs = [f for f in (info.get("formats") or []) if f.get("protocol") == "mhtml"]
    if not sbs:
        return None
    sb0 = [f for f in sbs if f.get("format_id") == "sb0"]
    if sb0:
        return sb0[0]
    return max(sbs, key=lambda f: (f.get("width") or 0) * (f.get("height") or 0))


def curl_get(url: str, dest: Path, timeout: int = 90) -> bool:
    for extra in (["-x", PROXY], []):
        cp = subprocess.run(["curl", "-s", "--max-time", str(timeout), *extra,
                             "-H", "Accept-Language: en-US,en;q=0.9", "-A", UA,
                             "-o", str(dest), url], capture_output=True, timeout=timeout + 30)
        if dest.exists() and dest.stat().st_size > 200:
            return True
    return False


def download_sheet(url: str, dest: Path, binary: bool = True) -> bool:
    if dest.exists() and dest.stat().st_size > 10_000:
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    return curl_get(url, dest)


def fresh_storyboard(video_id: str, d: Path) -> dict | None:
    """Fetch the watch page and parse the live playerStoryboardSpecRenderer spec."""
    watch = d / "_sb" / "watch.html"
    watch.parent.mkdir(parents=True, exist_ok=True)
    ok = curl_get(f"https://www.youtube.com/watch?v={video_id}&hl=en", watch, timeout=60)
    if not ok or not watch.exists():
        return None
    text = watch.read_text(encoding="utf-8", errors="replace")
    m = SPEC_RE.search(text)
    if not m:
        return None
    spec = m.group(1).replace("\\u0026", "&").replace("\\/", "/")
    parts = spec.split("|")
    levels = []
    for i, raw in enumerate(parts[1:]):
        f = raw.split("#")
        if len(f) < 8:
            continue
        try:
            levels.append({"level": i, "width": int(f[0]), "height": int(f[1]),
                           "frame_count": int(f[2]), "cols": int(f[3]), "rows": int(f[4]),
                           "interval_ms": int(f[5]) or 10000, "name": f[6], "sigh": f[7]})
        except ValueError:
            continue
    if not levels:
        return None
    best = max(levels, key=lambda x: x["width"] * x["height"])
    return {"template": parts[0], "best": best}


def locate_info(fragments: list[dict], rows: int, cols: int, sec: float) -> dict:
    cum = 0.0
    cells = rows * cols
    for idx, fr in enumerate(fragments):
        dur = float(fr.get("duration") or 0)
        if dur <= 0:
            continue
        if sec < cum + dur or idx == len(fragments) - 1:
            offset = max(0.0, min(sec - cum, dur - 1e-6))
            cell_dur = dur / cells
            cell = min(int(offset / cell_dur), cells - 1)
            row, col = divmod(cell, cols)
            return {"sheet": idx, "row": row, "col": col,
                    "frame_start_sec": round(cum + cell * cell_dur, 2),
                    "granularity_sec": round(cell_dur, 2),
                    "url": fr.get("url")}
        cum += dur
    return {"error": "sec beyond storyboard range"}


def locate_spec(spec: dict, sec: float) -> dict:
    lv = spec["best"]
    fps = lv["cols"] * lv["rows"]
    idx = min(int(sec * 1000 // lv["interval_ms"]), lv["frame_count"] - 1)
    sheet = idx // fps
    cell = idx % fps
    row, col = divmod(cell, lv["cols"])
    url = (spec["template"].replace("$L", str(lv["level"]))
           .replace("$N", lv["name"].replace("$M", str(sheet))) + "&sigh=" + lv["sigh"])
    return {"sheet": sheet, "row": row, "col": col,
            "frame_start_sec": round(idx * lv["interval_ms"] / 1000.0, 2),
            "granularity_sec": round(lv["interval_ms"] / 1000.0, 2), "url": url,
            "cols": lv["cols"], "rows": lv["rows"], "cell_px": [lv["width"], lv["height"]],
            "level": lv["level"]}


def main() -> None:
    if not PEAKS.exists():
        raise SystemExit("Step 3 needs data/processed/peaks.json")
    peaks = json.loads(PEAKS.read_text(encoding="utf-8"))
    logrec = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else {}
    total = sum(len(v) for v in peaks.values())
    done = 0
    log(f"Step 3: {total} exact-timestamp stills from YouTube storyboards (i.ytimg.com)")
    for slug, items in peaks.items():
        d = FRAMES / slug
        d.mkdir(parents=True, exist_ok=True)
        for old in d.glob("_thumb_*.jpg"):
            try:
                old.unlink()
            except OSError:
                pass
        infof = RAW / slug / "info.json"
        info = json.loads(infof.read_text(encoding="utf-8")) if infof.exists() else {}
        sb = pick_sb0(info)
        video_id = (items[0]["video_id"] if items else info.get("id")) or ""
        rec = {"frames": {}}
        use_fresh = sb is None
        spec = None
        if not use_fresh:
            fragments = sb.get("fragments") or []
            rows, cols = int(sb.get("rows") or 3), int(sb.get("columns") or 3)
            w, h = int(sb.get("width") or 320), int(sb.get("height") or 180)
            rec.update({"source": "youtube_storyboard_sb0_exact_timestamp",
                        "format_id": sb.get("format_id"), "cell_px": [w, h],
                        "cols": cols, "rows": rows, "sheets": len(fragments)})
        missing = 0
        for it in items:
            sec = int(it["sec"])
            out = d / f"{sec}.jpg"
            if not use_fresh:
                loc = locate_info(fragments, rows, cols, float(sec))
                if "error" in loc:
                    missing += 1
                    rec["frames"][str(sec)] = {"status": "error", **loc}
                    continue
                sheet_path = d / "_sb" / f"sb0_{loc['sheet']:04d}.jpg"
                if not download_sheet(loc["url"], sheet_path):
                    # saved sb0 URLs unavailable for this video -> fresh watch-page spec
                    spec = fresh_storyboard(video_id, d)
                    if spec is None:
                        missing += 1
                        rec["frames"][str(sec)] = {"status": "sheet_download_failed",
                                                   "sheet": loc["sheet"]}
                        continue
                    use_fresh = True
                    rec["source"] = "youtube_storyboard_fresh_watch_spec_fallback"
                    rec["fallback_reason"] = "saved sb0 sheet URL returned non-image (404)"
                    lv = spec["best"]
                    rec.update({"format_id": f"fresh_L{lv['level']}",
                                "cell_px": [lv["width"], lv["height"]],
                                "cols": lv["cols"], "rows": lv["rows"],
                                "frames_per_sheet_spec": lv["frame_count"],
                                "interval_ms": lv["interval_ms"]})
            if use_fresh:
                loc = locate_spec(spec, float(sec))
                sheet_path = d / "_sb" / f"L{loc['level']}_{loc['sheet']:04d}.jpg"
                if not download_sheet(loc["url"], sheet_path):
                    missing += 1
                    rec["frames"][str(sec)] = {"status": "sheet_download_failed",
                                               "sheet": loc["sheet"]}
                    log(f"{slug}@{sec}: fresh sheet {loc['sheet']} download failed")
                    continue
                cols, rows = loc["cols"], loc["rows"]
            else:
                cols, rows = int(sb.get("columns") or 3), int(sb.get("rows") or 3)
            im = Image.open(sheet_path).convert("RGB")
            sw, sh = im.size
            cw, ch = sw / cols, sh / rows
            box = (int(round(loc["col"] * cw)), int(round(loc["row"] * ch)),
                   int(round((loc["col"] + 1) * cw)), int(round((loc["row"] + 1) * ch)))
            cell = im.crop(box).resize((OUT_W, OUT_H), Image.LANCZOS)
            cell = cell.filter(ImageFilter.UnsharpMask(radius=1.1, percent=70, threshold=2))
            cell.save(out, "JPEG", quality=86, optimize=True)
            rec["frames"][str(sec)] = {
                "status": "ok", "file": out.name, "sheet": loc["sheet"],
                "row": loc["row"], "col": loc["col"],
                "frame_start_sec": loc["frame_start_sec"],
                "granularity_sec": loc["granularity_sec"],
                "exact_timestamp": True, "md5": md5(out), "bytes": out.stat().st_size,
                "sheet_url": loc["url"],
            }
            done += 1
        frames = [v for v in rec["frames"].values() if v.get("status") == "ok"]
        uniq = len({v["md5"] for v in frames})
        rec["unique_md5"] = uniq
        rec["distinct_ok"] = uniq == len(frames) == len(items)
        logrec[slug] = rec
        LOG.write_text(json.dumps(logrec, ensure_ascii=False, indent=2), encoding="utf-8")
        log(f"{slug}: {len(frames)}/{len(items)} frames, distinct md5 {uniq}/{len(frames)}, "
            f"missing={missing}, src={rec.get('source')}, "
            f"cell={rec.get('cell_px')}, granularity~{frames[0]['granularity_sec'] if frames else '—'}s")
    log(f"Step 3 DONE: {done}/{total} exact-timestamp stills")


if __name__ == "__main__":
    main()

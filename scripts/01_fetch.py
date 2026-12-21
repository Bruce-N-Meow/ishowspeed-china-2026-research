#!/usr/bin/env python3
"""
Step 1: fetch metadata (incl. heatmap), English subtitles and live chat for the
enabled 2026 China streams. NEVER downloads a full video file.

Idempotent: existing non-empty target files are skipped unless --force.
Every network call is bounded by a timeout and failures are recorded, never fatal.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
RAW = ROOT / CFG["paths"]["raw_dir"]
PROCESSED = ROOT / CFG["paths"]["processed_dir"]
PROCESSED.mkdir(parents=True, exist_ok=True)

COMMON = [
    "--no-update", "--no-warnings", "--no-playlist",
    "--socket-timeout", "20", "--retries", "2",
]


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def nonempty(p: Path) -> bool:
    return p.exists() and p.stat().st_size > 100


def run(cmd: list[str], timeout: int) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                          encoding="utf-8", errors="replace")


def fetch_info(stream: dict, d: Path, force: bool) -> dict:
    target = d / "info.json"
    if nonempty(target) and not force:
        log(f"{stream['slug']}: info.json exists, skip")
        return json.loads(target.read_text(encoding="utf-8"))
    log(f"{stream['slug']}: fetching info.json")
    out_tpl = str(d / "%(id)s.%(ext)s")
    cp = run(["yt-dlp", *COMMON, "--skip-download", "--write-info-json",
              "-o", out_tpl, stream["url"]], timeout=300)
    if cp.returncode != 0:
        log(f"{stream['slug']}: info.json FAILED: {(cp.stderr or '')[-400:]}")
        return {}
    candidates = sorted(d.glob("*.info.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not candidates:
        log(f"{stream['slug']}: no .info.json produced")
        return {}
    info = json.loads(candidates[0].read_text(encoding="utf-8"))
    target.write_text(json.dumps(info, ensure_ascii=False), encoding="utf-8")
    need = ["heatmap", "view_count", "like_count", "duration"]
    missing = [k for k in need if info.get(k) in (None, "", 0, [])]
    log(f"{stream['slug']}: info.json OK heatmap={len(info.get('heatmap') or [])} "
        f"views={info.get('view_count')} likes={info.get('like_count')} "
        f"duration={info.get('duration')} missing={missing}")
    return info


def normalize_subs(d: Path, stream: dict) -> dict:
    """Pick the FULLEST English VTT (most cues) -> en.vtt.

    Repair P1: previously the first `.en`-matching file was taken, which picked
    the sparse track (e.g. chongqing en-uYU=3,824 cues) over en-orig (13,595).
    """
    vtts = sorted(p for p in d.glob("*.vtt") if p.name != "en.vtt")
    if not vtts:
        return {"subtitle_file": None, "subtitle_source": None, "subtitle_lines": 0}

    def _cues(p: Path) -> int:
        try:
            return sum(1 for ln in p.read_text(encoding="utf-8", errors="replace").splitlines()
                       if "-->" in ln)
        except Exception:
            return 0

    chosen = max(vtts, key=_cues)
    src = "fullest_track_by_cue_count"
    target = d / "en.vtt"
    if chosen.resolve() != target.resolve():
        shutil.copyfile(chosen, target)
    lines = sum(1 for ln in target.read_text(encoding="utf-8", errors="replace").splitlines()
                if ln.strip() and not ln.strip().isdigit() and "-->" not in ln)
    log(f"{stream['slug']}: subtitle {chosen.name} -> en.vtt ({src}, ~{lines} cue lines)")
    return {"subtitle_file": "en.vtt", "subtitle_source": src, "subtitle_lines": lines}


def fetch_subs(stream: dict, d: Path, force: bool) -> dict:
    target = d / "en.vtt"
    if nonempty(target) and not force:
        log(f"{stream['slug']}: en.vtt exists, skip")
        return {"subtitle_file": "en.vtt", "subtitle_source": "cached", "subtitle_lines": 0}
    # A VTT from a previous partial run may already exist even if yt-dlp exits non-zero.
    if list(d.glob("*.vtt")) and not force:
        log(f"{stream['slug']}: reusing existing VTT from partial run")
        return normalize_subs(d, stream)
    log(f"{stream['slug']}: fetching English subtitles")
    cp = run(["yt-dlp", *COMMON, "--skip-download", "--write-subs", "--write-auto-subs",
              "--sub-langs", "en.*,en", "--sub-format", "vtt",
              "-o", str(d / "%(id)s.%(ext)s"), stream["url"]], timeout=420)
    if cp.returncode != 0:
        log(f"{stream['slug']}: subtitle exit={cp.returncode}: {(cp.stderr or '')[-200:]}")
    if list(d.glob("*.vtt")):
        return normalize_subs(d, stream)
    return {"subtitle_file": None, "subtitle_source": None, "subtitle_lines": 0}


def chat_count(path: Path) -> int:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
        if "replayChatItemAction" in text[:2000]:
            return text.count("liveChatTextMessageRenderer") + \
                text.count("liveChatPaidMessageRenderer")
        data = json.loads(text)
        if isinstance(data, list):
            return len(data)
        if "events" in data:
            return sum(len(ev.get("segs", [])) for ev in data["events"])
        return len(data.get("messages", []))
    except Exception:
        return 0


def fetch_chat_yt_dlp(stream: dict, d: Path) -> tuple[bool, str]:
    before = set(d.glob("*live_chat*"))
    cp = run(["yt-dlp", *COMMON, "--skip-download", "--write-subs",
              "--concurrent-fragments", "4",
              "--sub-langs", "live_chat", "--sub-format", "json3",
              "-o", str(d / "%(id)s.%(ext)s"), stream["url"]], timeout=900)
    after = set(d.glob("*live_chat*"))
    new = [p for p in after - before if p.stat().st_size > 100]
    if new:
        chosen = max(new, key=lambda p: p.stat().st_size)
        shutil.copyfile(chosen, d / "live_chat.json3")
        return True, f"yt-dlp -> {chosen.name}"
    return False, (cp.stderr or cp.stdout or "")[-300:]


def salvage_partial_chat(d: Path) -> tuple[int, str]:
    """Recover complete JSON3 events from an interrupted yt-dlp .part file."""
    parts = sorted(d.glob("*.live_chat.json.part"), key=lambda p: p.stat().st_size,
                   reverse=True)
    if not parts:
        return 0, ""
    text = parts[0].read_text(encoding="utf-8", errors="replace")
    if "replayChatItemAction" in text[:2000]:
        kept = []
        for line in text.splitlines():
            if "replayChatItemAction" not in line:
                continue
            try:
                json.loads(line)
            except Exception:
                continue
            kept.append(line)
        if kept:
            (d / "live_chat.json3").write_text("\n".join(kept), encoding="utf-8")
            return len(kept), f"salvaged {len(kept)} replay events from {parts[0].name}"
    i = text.find('"events"')
    if i < 0:
        return 0, ""
    i = text.find("[", i)
    if i < 0:
        return 0, ""
    i += 1
    objs, depth, start, ins, esc = [], 0, -1, False, False
    while i < len(text):
        ch = text[i]
        if ins:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                ins = False
        else:
            if ch == '"':
                ins = True
            elif ch == "{":
                if depth == 0:
                    start = i
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0 and start >= 0:
                    try:
                        objs.append(json.loads(text[start:i + 1]))
                    except Exception:
                        pass
                    start = -1
            elif ch == "]" and depth == 0:
                break
        i += 1
    if not objs:
        return 0, ""
    (d / "live_chat.json3").write_text(
        json.dumps({"events": objs}, ensure_ascii=False), encoding="utf-8")
    return len(objs), f"salvaged {len(objs)} events from {parts[0].name}"


def fetch_chat_chat_downloader(stream: dict, d: Path) -> tuple[bool, str]:
    if importlib.util.find_spec("chat_downloader") is None:
        log(f"{stream['slug']}: installing chat-downloader")
        cp = run([sys.executable, "-m", "pip", "install", "-q", "chat-downloader"], timeout=180)
        if cp.returncode != 0:
            return False, f"pip failed: {(cp.stderr or '')[-200:]}"
    from chat_downloader import ChatDownloader  # type: ignore
    target = d / "live_chat.json"
    n = 0
    with open(target, "w", encoding="utf-8") as fh:
        chat = ChatDownloader().get_chat(stream["url"], message_groups=["all"])
        for msg in chat:
            fh.write(json.dumps(msg, ensure_ascii=False) + "\n")
            n += 1
    return n > 0, f"chat-downloader -> {n} messages"


def heat_values(heatmap: list) -> list[float]:
    """yt-dlp heatmap is a list of {start_time,end_time,value} dicts."""
    out = []
    for h in heatmap or []:
        if isinstance(h, dict):
            v = h.get("value")
        else:
            v = h
        try:
            out.append(float(v))
        except (TypeError, ValueError):
            out.append(0.0)
    return out


def source_markdown(stream: dict, info: dict, d: Path, rec: dict) -> None:
    hm = heat_values(info.get("heatmap") or [])
    peaks = sorted(enumerate(hm), key=lambda x: x[1], reverse=True)[:10] if hm else []
    lines = [
        f"# Source snapshot — {stream['city_zh']} ({stream['slug']})",
        "",
        f"- video_id: `{stream['video_id']}`",
        f"- url: {stream['url']}",
        f"- title (as fetched): {info.get('title', stream['title'])}",
        f"- upload_date (raw): {info.get('upload_date')}",
        f"- duration_sec (raw): {info.get('duration')}",
        f"- view_count (raw): {info.get('view_count')}",
        f"- like_count (raw): {info.get('like_count')}",
        f"- comments (raw): {info.get('comment_count')}",
        f"- live_status (raw): {info.get('live_status')}",
        f"- heatmap buckets: {len(hm)}",
        f"- heatmap top-10 (bucket_index, value): {peaks}",
        f"- subtitle source: {rec.get('subtitle_source')} ({rec.get('subtitle_lines')} lines)",
        f"- live chat: {rec.get('chat_source')} / {rec.get('chat_count')} messages",
        f"- chat coverage: {rec.get('chat_coverage')}",
        "",
        "## Raw heatmap (60s buckets, comma separated)",
        "",
        ",".join(f"{v:.4f}" if isinstance(v, (int, float)) else str(v) for v in hm),
        "",
    ]
    sub = d / "en.vtt"
    if sub.exists():
        cues = [ln.strip() for ln in sub.read_text(encoding="utf-8", errors="replace").splitlines()
                if ln.strip() and not ln.strip().isdigit() and "-->" not in ln]
        lines += ["## First 20 subtitle cues (verbatim source)", ""] + \
                 [f"{i+1}. {c}" for i, c in enumerate(cues[:20])] + [""]
    chatf = d / "live_chat.json3"
    if not chatf.exists():
        chatf = d / "live_chat.json"
    if chatf.exists() and chatf.stat().st_size < 5_000_000:
        raw = chatf.read_text(encoding="utf-8", errors="replace")
        lines += ["## Raw chat sample (first 1500 chars, verbatim)", "", "```", raw[:1500], "```", ""]
    (d / "source_summary.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", default=None, help="comma separated slugs")
    args = ap.parse_args()
    only = set(args.only.split(",")) if args.only else None
    manifest_path = PROCESSED / os.environ.get("FETCH_MANIFEST_NAME", "fetch_manifest.json")
    manifest: dict = json.loads(manifest_path.read_text(encoding="utf-8")) \
        if manifest_path.exists() and not args.force else {}

    streams = [s for s in CFG["streams"] if s.get("enabled") and
               (only is None or s["slug"] in only)]
    log(f"Step 1: {len(streams)} enabled streams")
    for s in streams:
        slug = s["slug"]
        d = RAW / slug
        d.mkdir(parents=True, exist_ok=True)
        rec = dict(manifest.get(slug, {}))
        rec.update({"slug": slug, "city_zh": s["city_zh"], "video_id": s["video_id"],
                    "url": s["url"], "duration_sec": s["duration_sec"]})
        t0 = time.time()
        info = fetch_info(s, d, args.force)
        if info:
            rec["info_ok"] = True
            rec["heatmap_len"] = len(info.get("heatmap") or [])
            rec["view_count"] = info.get("view_count")
            rec["like_count"] = info.get("like_count")
            rec["duration"] = info.get("duration")
        else:
            rec["info_ok"] = False
        rec.update(fetch_subs(s, d, args.force))

        chat3 = d / "live_chat.json3"
        chat1 = d / "live_chat.json"
        if (nonempty(chat3) or nonempty(chat1)) and not args.force:
            cf = chat3 if nonempty(chat3) else chat1
            rec["chat_source"] = "cached"
            rec["chat_count"] = chat_count(cf)
            rec["chat_coverage"] = "cached from previous run"
            log(f"{slug}: live chat cached ({rec['chat_count']} msgs), skip")
        else:
            ok, detail = False, ""
            try:
                ok, detail = fetch_chat_yt_dlp(s, d)
                log(f"{slug}: yt-dlp chat {'OK' if ok else 'FAIL'}: {detail[:200]}")
            except subprocess.TimeoutExpired:
                detail = "yt-dlp timeout (900s)"
                log(f"{slug}: {detail}")
            except Exception as e:
                detail = f"yt-dlp exception: {e}"
                log(f"{slug}: {detail[:200]}")
            partial_detail = ""
            if not ok:
                try:
                    sn, partial_detail = salvage_partial_chat(d)
                    if sn:
                        ok, detail = True, partial_detail
                        log(f"{slug}: {partial_detail}")
                except Exception as e:
                    partial_detail = f"salvage failed: {e}"
            if not ok:
                try:
                    ok, detail = fetch_chat_chat_downloader(s, d)
                    log(f"{slug}: chat-downloader {'OK' if ok else 'FAIL'}: {detail[:200]}")
                except subprocess.TimeoutExpired:
                    detail = "chat-downloader timeout"
                    log(f"{slug}: {detail}")
                except Exception as e:
                    detail = f"chat-downloader exception: {e}"
                    log(f"{slug}: {detail[:200]}")
            cf = chat3 if nonempty(chat3) else (chat1 if nonempty(chat1) else None)
            n = chat_count(cf) if cf else 0
            rec["chat_source"] = detail if ok else "none"
            rec["chat_count"] = n
            if ok:
                exp = int(s["duration_sec"] / 4)  # rough expected chatter for a 5h stream
                cov = ("PARTIAL (interrupted source)" if partial_detail else "full-attempt")
                rec["chat_coverage"] = f"{cov}; ~{n} parsed msgs (rough ref {exp}); {detail[:120]}"
            else:
                hm = heat_values(info.get("heatmap") or [])
                hot = (sum(1 for v in hm if v >= 0.30) * 60) if hm else 0
                rec["chat_coverage"] = (f"0 messages; fallback available = heatmap>=0.30 "
                                        f"windows (~{hot}s). Reason: {detail[:160]}")
                (d / "chat_failure.txt").write_text(detail, encoding="utf-8")
        rec["elapsed_sec"] = round(time.time() - t0, 1)
        manifest[slug] = rec
        source_markdown(s, info, d, rec)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2),
                                 encoding="utf-8")
        log(f"{slug}: DONE in {rec['elapsed_sec']}s | chat={rec['chat_count']} "
            f"| subs={rec.get('subtitle_lines')}")


if __name__ == "__main__":
    main()

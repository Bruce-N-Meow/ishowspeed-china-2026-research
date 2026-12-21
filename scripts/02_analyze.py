#!/usr/bin/env python3
"""
Step 2: 60s bucketing, slang sentiment ratios, tech-glitch denoise, NMS peak
extraction (6 highlight + 2 shock per stream = 56), word frequencies and
per-peak context packs. Reads only Step-1 outputs. Idempotent.

Repair P0/P1 changes:
  * prefers data/raw/<slug>/live_chat_full.json3 (full replay) when present;
  * measures stream-time chat coverage; chat-derived signals only enter peak
    scoring when coverage >= analysis.chat_coverage_min_for_scoring (0.85),
    otherwise peaks are ranked by heatmap alone (never by truncated chat);
  * city chat intensity is messages per covered minute (NOT total/duration);
  * word clouds use live chat when available, else top video comments, with
    word_source recorded; stopwords come from the expanded config list;
  * tech_glitch needs ratio > 0.08 AND >= 5 hits in the bucket;
  * comments containing a video timestamp (+-120s) become comment_sample.
"""
from __future__ import annotations

import html
import json
import math
import random
import re
import time
from bisect import bisect_left
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
RAW = ROOT / CFG["paths"]["raw_dir"]
PROCESSED = ROOT / CFG["paths"]["processed_dir"]
PROCESSED.mkdir(parents=True, exist_ok=True)
A = CFG["analysis"]
LEX = CFG["lexicon"]
BUCKET = int(A["bucket_sec"])
GAP = int(A["nms_min_gap_sec"])
CHAT_MIN_COV = float(A.get("chat_coverage_min_for_scoring", 0.85))
GLITCH_RATIO = float(A["glitch_ratio_threshold"])
GLITCH_MIN_HITS = int(A.get("glitch_min_hits", 5))
COMMENT_WIN = int(A.get("comment_timestamp_window_sec", 120))

TOKEN_RE = re.compile(r"[a-zA-Z']+")
EMOJI_ONLY_RE = re.compile(r"^[\s\W\d_\U0001F000-\U0001FAFF\u2600-\u27BF]+$", re.UNICODE)
TAG_RE = re.compile(r"<[^>]+>")
COMMENT_TS_RE = re.compile(r"(?<![\d:])(?:(\d{1,2}):)?(\d{1,2}):(\d{2})(?![\d:])")
STOP = {w.lower() for w in LEX["stopwords"]}


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def ts_to_sec(s: str) -> float:
    parts = s.strip().replace(",", ".").split(":")
    if len(parts) == 3:
        h, m, sec = parts
    elif len(parts) == 2:
        h, m, sec = "0", parts[0], parts[1]
    else:
        return 0.0
    try:
        return int(h) * 3600 + int(m) * 60 + float(sec)
    except ValueError:
        return 0.0


def parse_vtt(path: Path) -> list[dict]:
    """Parse a VTT file into clean cues: HTML entities unescaped, inline tags
    and '>>' speaker markers removed, rolling auto-caption duplicates folded
    (only the newly spoken words of each cue are kept)."""
    cues: list[dict] = []
    if not path.exists():
        return cues
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    i = 0
    prev_words: list[str] = []
    while i < len(lines) - 1:
        if "-->" in lines[i]:
            a, b = lines[i].split("-->", 1)
            start = ts_to_sec(a)
            i += 1
            text_lines: list[str] = []
            while i < len(lines) and lines[i].strip():
                t = html.unescape(TAG_RE.sub("", lines[i])).strip()
                t = re.sub(r"^(?:>>\s*)+", "", t).replace(">>", " ")
                t = re.sub(r"\s+", " ", t).strip()
                if t:
                    text_lines.append(t)
                i += 1
            txt = " ".join(dict.fromkeys(x for x in text_lines if x))
            if txt:
                words = txt.split()
                # drop the longest leading overlap with the previous cue
                k = 0
                maxk = min(len(prev_words), len(words))
                for kk in range(maxk, 0, -1):
                    if prev_words[-kk:] == words[:kk]:
                        k = kk
                        break
                new_words = words[k:]
                prev_words = words
                if new_words:
                    cues.append({"t": round(start, 2), "text": " ".join(new_words)})
        else:
            i += 1
    return cues


def _renderer_text(item: dict) -> str:
    msg = item.get("message") or {}
    runs = msg.get("runs")
    if runs:
        return "".join(r.get("text", "") for r in runs if isinstance(r, dict)).strip()
    simple = msg.get("simpleText")
    return (simple or "").strip()


def parse_chat(path: Path) -> list[dict]:
    """Support yt-dlp line-delimited replay events, whole-file JSON3, and
    chat-downloader JSON lines. All timestamps become video-relative seconds."""
    if path is None or not path.exists():
        return []
    text = path.read_text(encoding="utf-8", errors="replace")
    out: list[dict] = []
    if "replayChatItemAction" in text[:3000]:
        for line in text.splitlines():
            if "replayChatItemAction" not in line:
                continue
            try:
                ev = json.loads(line)
            except Exception:
                continue
            rp = ev.get("replayChatItemAction") or {}
            try:
                t = float(rp.get("videoOffsetTimeMsec") or 0) / 1000.0
            except (TypeError, ValueError):
                t = 0.0
            for act in rp.get("actions", []):
                item = ((act.get("addChatItemAction") or {}).get("item") or {})
                renderer = (item.get("liveChatTextMessageRenderer") or
                            item.get("liveChatPaidMessageRenderer") or {})
                msg = _renderer_text(renderer)
                if not msg:
                    continue
                if not t:
                    try:
                        t = int(renderer.get("timestampUsec") or 0) / 1e6
                    except (TypeError, ValueError):
                        t = 0.0
                out.append({"t": round(t, 2), "text": msg})
        return out
    try:
        data = json.loads(text)
        for ev in data.get("events", []):
            t = (ev.get("tStartMs") or 0) / 1000.0
            parts = [seg.get("utf8", "") for seg in ev.get("segs", [])
                     if seg.get("type") == 0 or "utf8" in seg]
            msg = "".join(parts).strip()
            if msg:
                out.append({"t": round(t, 2), "text": msg})
        if out:
            return out
    except Exception:
        pass
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            o = json.loads(line)
        except Exception:
            continue
        t = o.get("time_in_seconds")
        if t is None:
            t = (o.get("time_in_ms") or o.get("timestamp") or 0) / 1000.0
        m = o.get("message", "")
        if isinstance(m, list):
            m = "".join(x.get("text", "") if isinstance(x, dict) else str(x) for x in m)
        m = str(m).strip()
        if m:
            out.append({"t": round(float(t), 2), "text": m})
    return out


def parse_comments(path: Path) -> list[dict]:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return []
    out = []
    for c in data:
        if not isinstance(c, dict) or not c.get("text"):
            continue
        out.append({"text": str(c["text"]), "like_count": int(c.get("like_count") or 0),
                    "id": c.get("id"), "is_pinned": bool(c.get("is_pinned"))})
    return out


def comment_timestamps(text: str, duration: int) -> list[float]:
    """Extract video timestamps (h:mm:ss or mm:ss) mentioned in a comment."""
    ts = []
    for m in COMMENT_TS_RE.finditer(text):
        h, mi, s = m.group(1), m.group(2), m.group(3)
        try:
            if h is not None:
                t = int(h) * 3600 + int(mi) * 60 + int(s)
            else:
                t = int(mi) * 60 + int(s)
        except ValueError:
            continue
        if 0 <= t <= duration + 60:
            ts.append(float(t))
    return ts


def classify(text: str) -> dict[str, bool]:
    low = text.lower()
    toks = set(TOKEN_RE.findall(low))
    res = {}
    for key in ("positive_hype", "laugh_chaos", "shock_negative", "tech_glitch"):
        hit = False
        for term in LEX[key]:
            tl = term.lower()
            if not tl.isalnum():
                if tl in low:
                    hit = True
                    break
            elif tl in toks or (" " in tl and tl in low):
                hit = True
                break
        res[key] = hit
    return res


def tokens(text: str) -> list[str]:
    return [w for w in TOKEN_RE.findall(text.lower())
            if len(w) >= 2 and w not in STOP]


def nms(cands: list[dict], k: int, gap: int) -> list[dict]:
    picked: list[dict] = []
    for c in sorted(cands, key=lambda x: -x["score"]):
        if all(abs(c["sec"] - p["sec"]) >= gap for p in picked):
            picked.append(c)
            if len(picked) >= k:
                break
    return picked


def pick_chat_file(d: Path) -> tuple[Path | None, str]:
    for name in ("live_chat_full.json3", "live_chat.json3", "live_chat.json"):
        p = d / name
        if p.exists() and p.stat().st_size > 200:
            return p, name
    return None, "none"


def main() -> None:
    streams = [s for s in CFG["streams"] if s.get("enabled")]
    all_buckets, all_peaks, city_stats = {}, {}, {}
    log(f"Step 2: {len(streams)} streams, bucket={BUCKET}s, gap={GAP}s, "
        f"chat_min_cov={CHAT_MIN_COV}, glitch>{GLITCH_RATIO}&>={GLITCH_MIN_HITS} hits")
    for s in streams:
        slug = s["slug"]
        d = RAW / slug
        infof = d / "info.json"
        if not infof.exists():
            log(f"{slug}: SKIP no info.json")
            continue
        info = json.loads(infof.read_text(encoding="utf-8"))
        duration = int(info.get("duration") or s["duration_sec"])

        chat_path, chat_file = pick_chat_file(d)
        chat = parse_chat(chat_path) if chat_path else []
        chat = [m for m in chat if 0 <= m["t"] <= duration + 30]
        chat_max_t = max((m["t"] for m in chat), default=0.0)
        chat_min_t = min((m["t"] for m in chat), default=0.0)
        chat_cov = round(min(1.0, chat_max_t / duration), 4) if (chat and duration) else 0.0
        chat_usable = bool(chat) and chat_cov >= CHAT_MIN_COV
        covered_min = max(1.0 / 60.0, (chat_max_t - chat_min_t) / 60.0) if chat else 0.0
        chat_rate_eff = round(len(chat) / covered_min, 3) if chat else None

        # ---- heatmap (YouTube replay heatmap, else PROXY from chat rate) ----
        raw_hm = info.get("heatmap") or []
        if raw_hm:
            heatmap_source = "youtube_heatmap"
        else:
            nb = max(1, math.ceil(duration / BUCKET))
            cnt = [0] * nb
            for m in chat:
                i = int(m["t"] // BUCKET)
                if 0 <= i < nb:
                    cnt[i] += 1
            sm = []
            for i in range(nb):
                lo, hi = max(0, i - 2), min(nb, i + 3)
                sm.append(sum(cnt[lo:hi]) / (hi - lo))
            mx = max(sm) or 1.0
            raw_hm = [{"start_time": i * BUCKET, "end_time": (i + 1) * BUCKET,
                       "value": v / mx} for i, v in enumerate(sm)]
            heatmap_source = ("PROXY_from_full_live_chat_rate" if chat_usable else
                              "PROXY_from_truncated_live_chat_rate_LOW_RELIABILITY")
            log(f"{slug}: NO YouTube heatmap -> {heatmap_source} ({len(chat)} msgs, cov={chat_cov})")

        points = []
        for j, h in enumerate(raw_hm):
            if isinstance(h, dict):
                st = float(h.get("start_time", j * 60))
                en = float(h.get("end_time", st + 60))
                val = float(h.get("value") or 0)
            else:
                st, en, val = j * 60.0, (j + 1) * 60.0, float(h)
            points.append((st, en, val))
        hmax = max((p[2] for p in points), default=0) or 1.0
        points = [(st, en, min(1.0, val / hmax) if hmax > 1.0 else min(1.0, val))
                  for st, en, val in points]
        n = max(1, math.ceil(duration / BUCKET))
        heat_b = []
        for i in range(n):
            lo, hi = i * BUCKET, (i + 1) * BUCKET
            num = den = 0.0
            for st, en, val in points:
                ov = max(0.0, min(hi, en) - max(lo, st))
                if ov > 0:
                    num += ov * val
                    den += ov
            heat_b.append(num / den if den else 0.0)
        if heatmap_source != "youtube_heatmap":
            # A PROXY waveform derived from chat only exists while chat data
            # exists. Outside the covered span the interest level is UNKNOWN,
            # not zero — store null so charts show a gap instead of a fake dip.
            for i in range(n):
                if i * BUCKET > chat_max_t:
                    heat_b[i] = None

        cues = parse_vtt(d / "en.vtt")
        comments = parse_comments(d / "comments.json")
        comment_ts = []
        for c in comments:
            for t in comment_timestamps(c["text"], duration):
                comment_ts.append((t, c))

        trim = 120 if duration <= 70 * 60 else int(A["trim_start_sec"])
        end_trim = trim if duration <= 70 * 60 else int(A["trim_end_sec"])
        buckets = []
        for i in range(n):
            sec = i * BUCKET
            msgs = [m for m in chat if sec <= m["t"] < sec + BUCKET] if chat_usable else []
            counts = Counter()
            for m in msgs:
                c = classify(m["text"])
                for k, v in c.items():
                    if v:
                        counts[k] += 1
            den = max(1, len(msgs))
            glitch_ratio = counts["tech_glitch"] / den if msgs else 0.0
            is_glitch = bool(msgs and glitch_ratio > GLITCH_RATIO and
                             counts["tech_glitch"] >= GLITCH_MIN_HITS)
            valid = (trim <= sec <= duration - end_trim)
            buckets.append({
                "bucket": i, "sec": sec,
                "heatmap": round(heat_b[i], 4) if heat_b[i] is not None else None,
                "chat_count": len(msgs), "chat_rate": round(len(msgs) / 60.0, 4),
                "chat_covered": bool(chat_usable and chat_min_t <= sec <= chat_max_t),
                "positive_hype": round(counts["positive_hype"] / den, 4) if msgs else 0.0,
                "laugh_chaos": round(counts["laugh_chaos"] / den, 4) if msgs else 0.0,
                "shock_negative": round(counts["shock_negative"] / den, 4) if msgs else 0.0,
                "tech_glitch": round(glitch_ratio, 4),
                "glitch_hits": counts["tech_glitch"],
                "is_tech_glitch": is_glitch,
                "valid": valid,
            })
        all_buckets[slug] = buckets
        valid_b = [b for b in buckets if b["valid"]]
        max_rate = max((b["chat_rate"] for b in valid_b), default=0.0) or 1.0
        W = A["highlight_weights"]
        SW = A["shock_weights"]
        cue_times = [c["t"] for c in cues]

        def has_sub_context(sec: int) -> bool:
            """Require >= 1 subtitle cue within the +-90s annotation window so
            no peak is selected with an empty subtitle context."""
            j = bisect_left(cue_times, sec - 90)
            return j < len(cue_times) and cue_times[j] <= sec + 90

        hl_cands, sh_cands = [], []
        for b in valid_b:
            if b["heatmap"] is None:
                continue
            if b["is_tech_glitch"] or not has_sub_context(b["sec"]):
                continue
            if chat_usable:
                nr = b["chat_rate"] / max_rate
                poslaugh = b["positive_hype"] + b["laugh_chaos"]
                score = round(W["heatmap"] * b["heatmap"] + W["norm_chat_rate"] * nr +
                              W["positive_and_laugh_ratio"] * poslaugh, 5)
                shscore = round(SW["heatmap"] * b["heatmap"] + SW["norm_chat_rate"] * nr +
                                SW["shock_negative_ratio"] * b["shock_negative"], 5)
            else:
                # truncated / absent live chat: rank strictly by heatmap so the
                # covered prefix cannot out-score the rest of the stream
                score = round(b["heatmap"], 5)
                shscore = round(b["heatmap"], 5)
            hl_cands.append({"sec": b["sec"], "score": score, "heatmap": b["heatmap"],
                             "chat_rate": b["chat_rate"] if chat_usable else 0.0,
                             "positive_hype": b["positive_hype"] if chat_usable else 0.0,
                             "laugh_chaos": b["laugh_chaos"] if chat_usable else 0.0})
            sh_cands.append({"sec": b["sec"], "score": shscore, "heatmap": b["heatmap"],
                             "chat_rate": b["chat_rate"] if chat_usable else 0.0,
                             "shock_negative": b["shock_negative"] if chat_usable else 0.0})
        highlights = nms(hl_cands, int(A["top_highlight_per_stream"]), GAP)
        shocks = nms(sh_cands, int(A["top_shock_per_stream"]), GAP)
        for sh in shocks:
            if any(abs(sh["sec"] - h["sec"]) < GAP for h in highlights):
                alts = [c for c in sh_cands if all(abs(c["sec"] - p["sec"]) >= GAP
                        for p in highlights + [x for x in shocks if x is not sh])]
                if alts:
                    sh.update(max(alts, key=lambda x: x["score"]))
        rnd = random.Random(20261220)
        peaks = []
        for typ, item in [("highlight", x) for x in highlights] + \
                         [("shock", x) for x in shocks]:
            sec = item["sec"]
            sub_clip = [{"t": c["t"], "text": c["text"]}
                        for c in cues if sec - 90 <= c["t"] <= sec + 90][:60]
            win_chat = [m for m in chat if sec - 90 <= m["t"] <= sec + 90] if chat_usable else []
            seen, uniq = set(), []
            for m in win_chat:
                key = re.sub(r"\W+", "", m["text"].lower())
                if key and key not in seen and not EMOJI_ONLY_RE.match(m["text"]):
                    seen.add(key)
                    uniq.append(m)
            sample = rnd.sample(uniq, min(60, len(uniq)))
            # comment samples: comments that mention a timestamp within +-120s
            c_hits, c_seen = [], set()
            for t, c in comment_ts:
                if abs(t - sec) <= COMMENT_WIN and c["id"] not in c_seen:
                    c_seen.add(c["id"])
                    c_hits.append({"t": int(t), "text": c["text"],
                                   "like_count": c["like_count"]})
            c_hits.sort(key=lambda x: -x["like_count"])
            c_hits = c_hits[:6]
            kw = Counter()
            if win_chat:
                for m in win_chat:
                    kw.update(tokens(m["text"]))
            elif c_hits:
                for c in c_hits:
                    kw.update(tokens(c["text"]))
            if not kw:
                for c in sub_clip:
                    kw.update(tokens(c["text"]))
            peaks.append({
                "slug": slug, "city_zh": s["city_zh"], "city_en": s["city_en"],
                "video_id": s["video_id"], "url": s["url"], "sec": sec,
                "type": typ, "score": item["score"], "heatmap": item["heatmap"],
                "heatmap_source": heatmap_source,
                "chat_rate": item["chat_rate"],
                "chat_usable": chat_usable,
                "chat_source": chat_file if chat_usable else (
                    f"{chat_file} (truncated, not used for scoring)" if chat else "none"),
                "positive_hype": item.get("positive_hype", 0),
                "laugh_chaos": item.get("laugh_chaos", 0),
                "shock_negative": item.get("shock_negative", 0),
                "subtitle_clip": sub_clip,
                "top_keywords": [w for w, _ in kw.most_common(15)],
                "chat_sample": [{"t": m["t"], "text": m["text"]} for m in sample],
                "comment_sample": c_hits,
                "youtube_url": f"{s['url']}&t={int(sec)}s",
            })
        all_peaks[slug] = peaks

        # ---- city word cloud: live chat if usable else top comments ----
        if chat_usable:
            word_source = "live_chat"
            src_texts = [m["text"] for m in chat]
        elif comments:
            word_source = "top_comments"
            src_texts = [c["text"] for c in comments]
        else:
            word_source = "subtitle_fallback"
            src_texts = [c["text"] for c in cues]
        city_kw = Counter()
        for t in src_texts:
            city_kw.update(tokens(t))
        city_stats[slug] = {
            "slug": slug, "city_zh": s["city_zh"], "city_en": s["city_en"],
            "video_id": s["video_id"], "url": s["url"], "date": s["date"],
            "duration_sec": duration,
            "views": info.get("view_count") or s["initial_views_snapshot"],
            "likes": info.get("like_count"),
            "comments": info.get("comment_count"),
            "heatmap_len": len(info.get("heatmap") or []),
            "heatmap_source": heatmap_source,
            "subtitle_lines": len(cues),
            "subtitle_track": (json.loads((d / "subtitle_meta.json").read_text(encoding="utf-8"))
                               .get("track") if (d / "subtitle_meta.json").exists() else "en.vtt"),
            "chat_messages": len(chat),
            "chat_source": chat_file,
            "chat_coverage": chat_cov,
            "chat_max_t": round(chat_max_t, 1),
            "chat_usable_for_scoring": chat_usable,
            "chat_rate_per_min_effective": chat_rate_eff,
            "chat_covered_minutes": round(covered_min, 1) if chat else 0.0,
            "comments_count": len(comments),
            "word_source": word_source,
            "valid_buckets": len(valid_b),
            "glitch_buckets": sum(1 for b in valid_b if b["is_tech_glitch"]),
            "top_words": [w for w, _ in city_kw.most_common(30)],
            "top_words_with_count": city_kw.most_common(30),
            "peak_count": len(peaks),
            "peak_span_sec": (max(p["sec"] for p in peaks) - min(p["sec"] for p in peaks))
                             if peaks else 0,
        }
        log(f"{slug}: buckets={len(buckets)} valid={len(valid_b)} chat_file={chat_file} "
            f"chat={len(chat)} cov={chat_cov} usable={chat_usable} rate/min={chat_rate_eff} "
            f"cues={len(cues)} comments={len(comments)} word_src={word_source} "
            f"peaks={len(peaks)} span={city_stats[slug]['peak_span_sec']}s "
            f"(H{len(highlights)}/S{len(shocks)}) hm={heatmap_source}")
    (PROCESSED / "buckets.json").write_text(json.dumps(all_buckets, ensure_ascii=False),
                                            encoding="utf-8")
    (PROCESSED / "peaks.json").write_text(json.dumps(all_peaks, ensure_ascii=False),
                                          encoding="utf-8")
    (PROCESSED / "city_stats.json").write_text(json.dumps(city_stats, ensure_ascii=False,
                                                          indent=2), encoding="utf-8")
    total = sum(len(v) for v in all_peaks.values())
    log(f"Step 2 DONE: {total} peaks total -> data/processed/{{buckets,peaks,city_stats}}.json")


if __name__ == "__main__":
    main()

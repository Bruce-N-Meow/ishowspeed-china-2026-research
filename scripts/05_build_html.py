#!/usr/bin/env python3
"""
Step 5 (v3 Balun Studio): build a single self-contained output/dashboard.html
with all 56 exact-timestamp storyboard frames + HD cover hero inlined as Base64,
three interactive tabs, and an 8-card 1080x1440 Xiaohongshu card studio styled
with Balun (balun.com) Volt Lime (#D9FD51) + Crimson (#E32946) + Dark-Tech DNA.

Design invariants:
  * 2 multi-image city replay highlight cards (P2 + P3, 2-column large grids +
    real per-city replay heatmap waveforms + HK PROXY dashed badge);
  * ZERO repeated frames across all 8 cards (1 HD cover + 24 unique peak frames);
  * ZERO fake clickable buttons or <select> controls inside exported .xcard PNGs;
  * ZERO unverified claims ("国内没人剪") or cross-city raw heatmap comparisons;
  * P8 switches to Balun concrete-white (#F2F4F8) to break 7-card dark fatigue.
"""
from __future__ import annotations

import base64
import io
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
PROC = ROOT / CFG["paths"]["processed_dir"]
FRAMES = ROOT / CFG["paths"]["frames_dir"]
OUT = ROOT / CFG["paths"]["output_html"]
OUT.parent.mkdir(parents=True, exist_ok=True)


def load(name: str, default):
    p = PROC / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


buckets = load("buckets.json", {})
peaks = load("peaks.json", {})
cities = load("city_stats.json", {})
anns = load("annotations.json", {})
macro = load("macro_insights.json", {})
manifest = load("fetch_manifest.json", {})

try:
    from PIL import Image, ImageOps
except Exception:  # pragma: no cover
    Image = None
    ImageOps = None


def encode_frame(path: Path, max_w: int = 640, quality: int = 74,
                 fit_size: tuple[int, int] | None = None,
                 centering: tuple[float, float] = (0.5, 0.25)) -> str:
    """Encode image to inline JPEG data URI; optional exact center-crop for html2canvas."""
    raw = path.read_bytes()
    if Image is not None:
        try:
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            if fit_size is not None and ImageOps is not None:
                im = ImageOps.fit(im, fit_size, method=Image.LANCZOS, centering=centering)
            elif im.width > max_w:
                im = im.resize((max_w, int(im.height * max_w / im.width)), Image.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, "JPEG", quality=quality, optimize=True)
            out = buf.getvalue()
            if fit_size is None and len(out) > len(raw) and len(raw) < 120_000:
                out = raw
            raw = out
        except Exception:
            pass
    return "data:image/jpeg;base64," + base64.b64encode(raw).decode("ascii")


FRAMES_HD = ROOT / "data" / "frames_hd"
frames = {}
hd_used = 0
for slug, items in peaks.items():
    for it in items:
        sec = int(it["sec"])
        p_hd = FRAMES_HD / slug / f"{sec}.jpg"
        p_sb = FRAMES / slug / f"{sec}.jpg"
        if p_hd.exists() and p_hd.stat().st_size > 15000:
            frames[f"{slug}@{sec}"] = encode_frame(p_hd, max_w=1080, quality=90)
            hd_used += 1
        elif p_sb.exists() and p_sb.stat().st_size > 1000:
            frames[f"{slug}@{sec}"] = encode_frame(p_sb, max_w=640, quality=84)

cover_dir = FRAMES / "_cover"
# Pre-crop each cover to its exact P1 collage cell ratio (4:3 & 94:40) so html2canvas NEVER squishes!
for slug in cities.keys():
    cp = cover_dir / f"{slug}.jpg"
    if cp.exists():
        if slug == "shenzhen":
            frames[f"_cov_{slug}"] = encode_frame(cp, quality=90, fit_size=(940, 400), centering=(0.5, 0.26))
        else:
            frames[f"_cov_{slug}"] = encode_frame(cp, quality=90, fit_size=(480, 360), centering=(0.5, 0.22))

mascot_p = cover_dir / "balun_mascot.png"
if mascot_p.exists():
    frames["_mascot"] = "data:image/png;base64," + base64.b64encode(mascot_p.read_bytes()).decode("ascii")
log(f"Inlined {len(frames)} frames (HD peak frames={hd_used}, mascot={'_mascot' in frames})")

flat = [it for slug in peaks for it in peaks[slug]]
for it in flat:
    it["ann"] = anns.get(f"{it['slug']}@{int(it['sec'])}", {})

# ---- sentiment composition (only cities whose chat was usable for scoring) ----
comp = {}
for slug, bs in buckets.items():
    valid = [b for b in bs if b.get("valid")]
    keys = ("positive_hype", "laugh_chaos", "shock_negative", "tech_glitch")
    raw = {k: sum(b.get(k, 0) * b.get("chat_count", 0) for b in valid) for k in keys}
    total_tagged = sum(raw.values())
    comp[slug] = {k: round(raw[k] / total_tagged, 4) if total_tagged else 0.0 for k in keys}
    comp[slug]["chat_samples"] = sum(b.get("chat_count", 0) for b in valid)

# ---- topic ROI computed from real peaks ----
topic_stats: dict[str, dict] = {}
for it in flat:
    cat = (it.get("ann") or {}).get("category") or "文化冲击"
    st = topic_stats.setdefault(cat, {"topic": cat, "peaks": 0, "_heat": [], "_chat": []})
    st["peaks"] += 1
    st["_heat"].append(float(it.get("heatmap") or 0))
    if it.get("chat_usable") and it.get("chat_sample"):
        st["_chat"].append(float(it.get("chat_rate") or 0))
verdict_by_topic = {t.get("topic"): t.get("verdict") for t in (macro.get("topic_roi") or [])
                    if isinstance(t, dict)}
topic_roi = []
for st in topic_stats.values():
    row = {
        "topic": st["topic"], "peaks": st["peaks"],
        "avg_heatmap": round(sum(st["_heat"]) / len(st["_heat"]), 4) if st["_heat"] else 0,
        "chat_sample_peaks": len(st["_chat"]),
        "avg_chat_rate": round(sum(st["_chat"]) / len(st["_chat"]), 3) if st["_chat"] else None,
        "verdict": verdict_by_topic.get(st["topic"]) or "",
    }
    topic_roi.append(row)
topic_roi.sort(key=lambda x: (-x["avg_heatmap"], -x["peaks"]))

slug_order = list(cities.keys())

DATA = {
    "cities": cities, "peaks": peaks, "buckets": buckets, "comp": comp,
    "macro": macro, "manifest": manifest, "topic_roi": topic_roi,
    "slug_order": slug_order,
    "config": {"categories": CFG["llm"]["categories"],
               "colors": CFG["dashboard"],
               "total_duration": sum(c["duration_sec"] for c in cities.values()),
               "total_views": sum(c["views"] for c in cities.values()),
               "total_chat": sum(c["chat_messages"] for c in cities.values()
                                 if c.get("chat_usable_for_scoring")),
               "total_chat_all": sum(c["chat_messages"] for c in cities.values()),
               "total_comments": sum(c.get("comments_count", 0) for c in cities.values()),
               "chat_usable_cities": [s for s in slug_order
                                      if cities[s].get("chat_usable_for_scoring")]},
}
payload = json.dumps(DATA, ensure_ascii=False, separators=(",", ":"))
frame_json = json.dumps(frames, ensure_ascii=False, separators=(",", ":"))

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>IShowSpeed 2026 中国行 · 全量直播数据看板</title>
<script src="https://cdn.jsdelivr.net/npm/echarts@5.5.1/dist/echarts.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/dist/html2canvas.min.js"></script>
<style>
:root{
  --bg:#111318;--surface:#181C24;--line:#282F3D;--txt:#F1F4F9;--mut:#8D97A8;
  --lime:#D9FD51;--red:#E32946;--cyan:#00A4FF;--plum:#A756A5;--amber:#FF9F1C;--gold:#FFD166;--green:#3DDC97;
  --silver:#E2E5EC;--light:#F4F6FA;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--txt);
font-family:"Segoe UI","PingFang SC","Microsoft YaHei",ui-sans-serif,-apple-system,sans-serif;font-size:14px}
header{padding:20px 28px 14px;border-bottom:1px solid var(--line);display:flex;
align-items:baseline;gap:18px;flex-wrap:wrap}
header h1{margin:0;font-size:21px;letter-spacing:.3px;display:flex;align-items:center;gap:10px}
header h1 .btag{background:var(--lime);color:#0B0D11;font-size:11px;font-weight:900;padding:3px 9px;border-radius:999px;letter-spacing:.8px}
header .sub{color:var(--mut);font-size:12px;line-height:1.6}
.tabs{display:flex;gap:8px;padding:12px 28px 0}
.tab{padding:9px 18px;border:1px solid var(--line);border-bottom:none;border-radius:10px 10px 0 0;
background:#151921;color:var(--mut);cursor:pointer;font-weight:700;font-size:13px}
.tab.active{background:var(--surface);color:var(--txt);border-color:var(--lime);
box-shadow:inset 0 -2px 0 var(--lime)}
main{padding:18px 28px 60px}
.panel{display:none}.panel.active{display:block}
.kpis{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}
.kpi{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:15px}
.kpi .v{font-size:23px;font-weight:800;line-height:1.15}
.kpi .l{color:var(--mut);font-size:12px;margin-top:6px}
.kpi.hl .v{color:var(--lime)}.kpi.rd .v{color:var(--red)}.kpi.am .v{color:var(--amber)}
.kpi.gr .v{color:var(--cyan)}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px}
.card{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:14px}
.card h3{margin:0 0 6px;font-size:14px;color:var(--txt)}
.card .cap{color:var(--mut);font-size:11px;margin:-2px 0 8px;line-height:1.55}
.chart{height:300px;width:100%}
.insight{background:linear-gradient(145deg,#191D26,#151820)}
.insight ol{margin:0;padding-left:20px;line-height:1.75}
.insight li{margin-bottom:8px}
.tag{display:inline-block;padding:3px 9px;border:1px solid var(--line);border-radius:20px;
font-size:11px;color:var(--mut);margin:2px 3px 2px 0}
.titles{display:grid;gap:8px;margin-top:8px}
.title-row{padding:9px 11px;border-left:3px solid var(--lime);background:#131720;font-size:13px}
.pills{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px}
.pill{padding:7px 14px;border-radius:20px;border:1px solid var(--line);background:#151921;
color:var(--mut);cursor:pointer;font-size:12px;font-weight:600}
.pill.active{border-color:var(--lime);color:#0B0D11;background:var(--lime)}
.dd{display:grid;grid-template-columns:1.35fr .9fr;gap:14px}
.detail{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:14px}
.detail img{width:100%;border-radius:8px;display:block;background:#0E1014;aspect-ratio:16/9;object-fit:cover}
.detail h2{margin:12px 0 6px;font-size:19px}
.detail .meta{color:var(--mut);font-size:12px;line-height:1.7}
.bubble{border-left:2px solid var(--lime);padding:6px 10px;margin:8px 0;background:#131720;
font-size:12px;line-height:1.55}
.bubble .zh{color:var(--lime)}
a.yt{display:inline-block;margin-top:8px;padding:8px 12px;background:var(--red);color:#fff;
border-radius:6px;text-decoration:none;font-size:12px;font-weight:700}
.warn{color:var(--amber);font-size:12px}
.small{font-size:11px;color:var(--mut);line-height:1.6}
.introw{padding:6px 0;border-bottom:1px solid #222733;font-size:12px;line-height:1.65;color:#C7D0DE}
.srcbadge{display:inline-block;padding:1px 7px;border-radius:999px;font-size:9.5px;font-weight:800;
letter-spacing:.3px;vertical-align:middle}
.srcbadge.lc{background:rgba(0,164,255,.16);color:#38B8FF;border:1px solid rgba(0,164,255,.45)}
.srcbadge.tc{background:rgba(167,86,165,.2);color:#DF92DD;border:1px solid rgba(167,86,165,.5)}

/* ---------- Tab 3: Balun x 3:4 XHS Studio (Fixed 375x500 canvas -> 1080x1440 PNG, zero viewport squish!) ---------- */
.studio{display:grid;grid-template-columns:repeat(auto-fill,375px);gap:20px;justify-content:center;align-items:start}
.cardwrap{display:flex;flex-direction:column;gap:8px;width:375px}
.cardtools{display:flex;gap:6px;align-items:center;min-width:0}
select.peaksel{flex:1;min-width:0;width:0;background:#0E1117;color:var(--lime);border:1px solid var(--line);
border-radius:6px;padding:5px 6px;font-size:10.5px;overflow:hidden;text-overflow:ellipsis}
.btn{background:#202634;color:var(--txt);border:1px solid var(--line);border-radius:8px;
padding:7px 12px;cursor:pointer;font-size:12px;font-weight:700}
.btn:hover{border-color:var(--lime);color:var(--lime)}
.btn.primary{background:var(--lime);color:#0B0D11;font-weight:900;border:none}
.bar{display:flex;gap:10px;align-items:center;margin-bottom:14px;flex-wrap:wrap}
.editable[contenteditable=true]:hover{outline:1px dashed #556075}

/* Strict 3:4 fixed canvas (375x500 CSS px -> exact 1080x1440 PNG, full-bleed zero outer radius) */
/* Exact Balun website purple #4A5492 + Volt Lime #D9FD51 + Crisp White */
.xcard{
  width:375px;height:500px;background:#4A5492;border:none;
  border-radius:0;padding:13px 14px 10px;position:relative;overflow:hidden;
  display:flex;flex-direction:column;color:#FFFFFF;flex-shrink:0;
}
.xcard.light{
  background:#F2F4F8;border:none;color:#111524;
}
.xcard .toprow{display:flex;align-items:center;justify-content:space-between;gap:6px;margin-bottom:5px}
.xcard .top-r{display:flex;align-items:center;gap:6px}
.xcard .mascot-stamp{height:18px;width:auto;display:block;opacity:.94}
.xcard.light .mascot-stamp{background:#4A5492;padding:2px 4px;border-radius:4px;height:20px}
.xcard .kicker-clean{font-size:9.5px;font-weight:800;color:#D9FD51;letter-spacing:.3px}
.xcard.light .kicker-clean{color:#4A5492}
.xcard .pnum{font-size:10.5px;font-weight:900;color:rgba(255,255,255,.62);font-variant-numeric:tabular-nums;letter-spacing:.6px}
.xcard.light .pnum{color:#656B7E}
.xcard h4{margin:0 0 6px;font-size:15.5px;font-weight:900;line-height:1.25;letter-spacing:-.2px;color:#FFFFFF}
.xcard.light h4{color:#111524}
.xcard .hl-lime{display:inline-block;white-space:nowrap;background:#D9FD51;color:#111524;padding:0 5px;border-radius:4px}
.xcard .foot{
  font-size:8.3px;color:rgba(255,255,255,.72);border-top:1px solid rgba(255,255,255,.16);padding-top:5px;margin-top:auto;line-height:1.4
}
.xcard.light .foot{color:#5A6174;border-top-color:#CFD5E4}

/* P1 Cover: 7-Cover Zero-Text Editorial Collage */
.xcard.p1{padding:13px 14px 10px}
.xcard.p1 h4{font-size:18px;line-height:1.25;margin-bottom:6px}
.xcard.p1 .kpi-strip{
  display:flex;align-items:center;justify-content:space-between;gap:4px;
  background:#374077;border:1px solid rgba(255,255,255,.16);border-radius:8px;padding:5px 7px;margin-bottom:7px;
}
.xcard.p1 .kpi-strip .ks{text-align:center;flex:1}
.xcard.p1 .kpi-strip .ks b{display:block;font-size:11.5px;font-weight:900;color:#D9FD51;line-height:1.15}
.xcard.p1 .kpi-strip .ks span{font-size:8px;color:rgba(255,255,255,.78)}
.xcard.p1 .collage{
  display:flex;flex-direction:column;gap:5px;margin:auto 0 6px;
}
.xcard.p1 .col-row3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:5px}
.xcard.p1 .col-cell{overflow:hidden;border-radius:5px;background:#262C54;aspect-ratio:4/3}
.xcard.p1 .col-cell.center{aspect-ratio:94/40;border:1.5px solid #D9FD51}
.xcard.p1 .col-cell img{width:100%;height:100%;display:block}

/* P2 & P3 Multi-Image City Replay Strips (3 cities x 2 large frames) */
.xcard.p2,.xcard.p3{padding:10px 13px 8px}
.xcard.p2 h4,.xcard.p3 h4{font-size:14.5px;margin-bottom:4px}
.city-strip{
  background:#374077;border:1px solid rgba(255,255,255,.15);border-radius:7px;padding:3.5px 6px 4px;margin-bottom:4.5px;
}
.xcard.p3 .city-strip{padding:3px 6px 3.5px;margin-bottom:3.5px}
.city-strip:last-of-type{margin-bottom:3.5px}
.cs-head{display:flex;align-items:center;gap:5px;margin-bottom:2px}
.cs-name{font-size:10.5px;font-weight:900;color:#FFFFFF;white-space:nowrap}
.cs-meta{font-size:8px;color:rgba(255,255,255,.78);white-space:nowrap}
.cs-meta.hot{background:#D9FD51;color:#111524;font-weight:900;padding:0 5px;border-radius:4px}
.cs-wave{flex:1;height:14px;min-width:45px}
.cs-grid{display:grid;grid-template-columns:1fr 1fr;gap:5px}
.cs-cell{position:relative;min-width:0}
.cs-thumb{position:relative;border-radius:5px;overflow:hidden;background:#262C54;aspect-ratio:16/9}
.xcard.p3 .cs-thumb{aspect-ratio:16/7.3}
.cs-thumb img{width:100%;height:100%;object-fit:cover;display:block}
.cs-ts{
  position:absolute;top:3px;left:3px;background:rgba(17,21,36,.84);color:#FFFFFF;
  font-size:8px;font-weight:800;padding:1px 4.5px;border-radius:4px;font-variant-numeric:tabular-nums;
  border:1px solid rgba(255,255,255,.22)
}
.cs-pk{
  position:absolute;top:3px;right:3px;background:#E32946;color:#FFFFFF;
  font-size:7.5px;font-weight:900;padding:1px 4px;border-radius:4px
}
.cs-cap{font-size:8.8px;font-weight:700;color:#FFFFFF;margin-top:2.5px;line-height:1.2;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cs-cap .ct{color:#D9FD51;font-weight:900;font-variant-numeric:tabular-nums;margin-right:3px}

/* HK dashed strip at bottom of P3 */
.hk-proxy{
  display:flex;align-items:center;gap:6px;background:#323A6E;border:1px dashed rgba(217,253,81,.65);
  border-radius:6px;padding:3.5px 6px;margin-bottom:4px
}
.hk-proxy img{width:50px;aspect-ratio:16/9;object-fit:cover;border-radius:3px;flex-shrink:0}
.hk-proxy .hkp-t{font-size:8.2px;line-height:1.3;color:rgba(255,255,255,.88);min-width:0}
.hk-proxy .hkp-t b{color:#FFFFFF}
.hk-proxy .hkp-badge{display:inline-block;background:#D9FD51;color:#111524;font-size:7.8px;font-weight:900;padding:0 4px;border-radius:3px;margin-left:3px}

/* P4 & P5 Deep Dual-Moment Story Cards — flat chat rows inside single panel (ZERO nested rounded boxes) */
.story-slot{
  background:#374077;border:1px solid rgba(255,255,255,.14);border-radius:8px;padding:7px 8px 6px;margin-bottom:6px;
  display:flex;flex-direction:column;gap:5px;flex:1;min-height:0;overflow:hidden
}
.story-top{display:grid;grid-template-columns:1.05fr 1fr;gap:8px;align-items:start}
.story-imgbox{position:relative;border-radius:5px;overflow:hidden;aspect-ratio:16/9;background:#262C54}
.story-imgbox img{width:100%;height:100%;object-fit:cover;display:block}
.story-meta{display:flex;flex-direction:column;gap:2.5px;min-width:0}
.story-tags{display:flex;align-items:center;gap:4px;flex-wrap:wrap}
.ts-pill{background:#FFFFFF;color:#111524;font-size:8px;font-weight:900;padding:1px 5.5px;border-radius:999px;font-variant-numeric:tabular-nums}
.src-cn{font-size:7.8px;font-weight:800;padding:1px 5px;border-radius:999px;background:rgba(217,253,81,.18);color:#D9FD51;border:1px solid rgba(217,253,81,.45)}
.src-cn.cmt{background:rgba(255,255,255,.14);color:#FFFFFF;border-color:rgba(255,255,255,.35)}
.story-title{font-size:11.5px;font-weight:900;color:#FFFFFF;line-height:1.22}
.story-desc{font-size:8.4px;color:rgba(255,255,255,.86);line-height:1.35}
.story-quotes{display:flex;flex-direction:column;margin-top:auto;border-top:1px solid rgba(255,255,255,.12);padding-top:3px}
.story-quote{
  display:flex;align-items:flex-start;gap:6px;
  padding:3px 2px;font-size:8.2px;line-height:1.28;
  border-bottom:1px solid rgba(255,255,255,.08)
}
.story-quote:last-child{border-bottom:none;padding-bottom:0}
.q-av{width:8px;height:8px;border-radius:50%;flex-shrink:0;margin-top:3px}
.q-av.c0{background:#D9FD51}.q-av.c1{background:#38B8FF}.q-av.c2{background:#FF6B81}
.q-body{min-width:0;flex:1}
.story-quote b{color:#FFFFFF;display:block;white-space:normal;word-break:break-word}
.story-quote.first b{color:#FFFFFF}
.story-quote span{color:#D9FD51;display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;opacity:.92}

/* P6 2x2 Controversial/Awkward Grid — single panel + flat hairline chat rows (ZERO nested boxes) */
.shock-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:6px;flex:1;min-height:0;margin-bottom:4px}
.shock-cell{
  background:#374077;border:1px solid rgba(255,255,255,.14);border-radius:8px;padding:6px;
  display:flex;flex-direction:column;gap:3.5px;min-height:0;min-width:0;overflow:hidden
}
.shock-cell .sc-img{position:relative;border-radius:4px;overflow:hidden;aspect-ratio:16/8.8;background:#262C54}
.shock-cell .sc-img img{width:100%;height:100%;object-fit:cover;display:block}
.shock-cell .sc-tit{font-size:9.5px;font-weight:900;color:#FFFFFF;line-height:1.22}
.shock-cell .sc-tit .sc-city{color:#D9FD51;margin-right:3px}
.shock-cell .sc-qlist{display:flex;flex-direction:column;margin-top:auto;border-top:1px solid rgba(255,255,255,.12);padding-top:2px}
.shock-cell .sc-q{
  display:flex;align-items:flex-start;gap:4.5px;
  padding:2.5px 1px;font-size:7.3px;line-height:1.25;
  border-bottom:1px solid rgba(255,255,255,.08)
}
.shock-cell .sc-q:last-child{border-bottom:none;padding-bottom:0}
.shock-cell .sc-q .q-av{width:6.5px;height:6.5px;margin-top:2.5px}
.shock-cell .sc-q b{color:#FFFFFF;display:block;white-space:normal;word-break:break-word}
.shock-cell .sc-q span{color:#D9FD51;display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;opacity:.92}

/* P7 Hard Data: Views + Like Rate + 3 Objective Findings */
.p7-sec{background:#374077;border:1px solid rgba(255,255,255,.15);border-radius:7px;padding:5px 7px;margin-bottom:4px}
.p7-st{font-size:9px;font-weight:900;color:#D9FD51;letter-spacing:.2px;margin-bottom:3.5px;display:flex;justify-content:space-between}
.rk{margin-bottom:3px}
.rk-h{display:flex;align-items:baseline;gap:5px;font-size:9px;line-height:1.22}
.rk-h b{color:#D9FD51;width:11px;font-weight:900}
.rk-h span{font-weight:800;color:#FFFFFF}
.rk-h em{margin-left:auto;font-style:normal;color:rgba(255,255,255,.8);font-size:8px}
.rk-h em.hot{color:#D9FD51;font-weight:800}
.bar2{height:3.8px;background:#262D59;border-radius:3px;margin-top:1.5px;overflow:hidden}
.bar2 i{display:block;height:100%;background:linear-gradient(90deg,#E32946,#D9FD51);border-radius:3px}
.bar2.lr i{background:linear-gradient(90deg,#00A4FF,#D9FD51)}
.p7-facts{display:flex;flex-direction:column;gap:3.5px}
.p7-fact{font-size:8.3px;line-height:1.36;color:rgba(255,255,255,.92);background:#282F5E;border-left:2px solid #D9FD51;padding:3.5px 6px;border-radius:0 4px 4px 0}
.p7-fact b{color:#D9FD51}

/* P8 Bright Balun Finale — clear visual hierarchy between Source Badge and #1 Hot Word */
.wc-legend{display:flex;align-items:center;gap:8px;margin-bottom:5px;font-size:8.5px;color:#4B5266}
.wc-list{display:flex;flex-direction:column;gap:5px;margin:2px 0 8px}
.wc-row{
  display:flex;align-items:center;gap:5px;background:#FFFFFF;border:1px solid #D6DCEB;
  border-radius:7px;padding:5px 7px
}
.wc-city{font-size:10px;font-weight:900;color:#111524;width:28px;flex-shrink:0}
.wc-src{font-size:7.6px;font-weight:800;padding:1.5px 5.5px;border-radius:4px;white-space:nowrap;flex-shrink:0;border:1px solid transparent}
.wc-src.chat{background:#E0F2FE;color:#0369A1;border-color:#7DD3FC}
.wc-src.cmt{background:#F3F4F6;color:#4B5563;border-color:#D1D5DB}
.wc-tags{display:flex;flex-wrap:wrap;gap:3.5px;flex:1}
.wc-tag{font-size:8.6px;font-weight:700;color:#1D2438;background:#EDF0F7;border-radius:5px;padding:1.5px 5.5px}
.wc-tag.top{background:#4A5492;color:#D9FD51;font-weight:900}
.p8-cta{
  background:#D9FD51;color:#111524;border-radius:9px;padding:9px 11px;margin:auto 0 7px;
  border:1.5px solid #4A5492
}
.p8-cta b{display:block;font-size:12px;font-weight:900;line-height:1.3;margin-bottom:2px}
.p8-cta span{font-size:9.2px;font-weight:700;color:#282F5E}

@media(max-width:1280px){.kpis{grid-template-columns:repeat(3,1fr)}.grid2,.dd{grid-template-columns:1fr}}
</style></head><body>
<header>
  <h1>IShowSpeed 2026 中国行 · 数据看板 <span class="btag">BALUN × DATA STUDIO</span></h1>
  <span class="sub">7 城直播 · 回放热度波形 × 弹幕流速 × 黑话情绪 · 实抓数据<br>
  口径：「弹幕」= YouTube 直播间实时聊天回放（Live Chat Replay）；无回放的 3 城以视频热评（Top Comments）补位并逐处标注</span>
</header>
<div class="tabs">
  <div class="tab active" data-tab="macro">Tab 1 · 全局总览</div>
  <div class="tab" data-tab="city">Tab 2 · 单城心电图</div>
  <div class="tab" data-tab="studio">Tab 3 · 小红书卡片工作台（Balun 视觉版）</div>
</div>
<main>
<section class="panel active" id="p-macro">
  <div class="kpis" id="kpis"></div>
  <div class="grid2">
    <div class="card"><h3>7 城总播放 vs 时均播放效率（双轴）</h3>
      <div class="cap">总播放 = YouTube 公开计数快照；时均效率 = 总播放 ÷ 直播时长</div><div class="chart" id="c1"></div></div>
    <div class="card"><h3>弹幕情绪构成（有效黑话标签占比 100% 堆叠）</h3>
      <div class="cap" id="c2cap"></div><div class="chart" id="c2"></div></div>
  </div>
  <div class="grid2">
    <div class="card"><h3>题材传播 ROI 对比（56 个峰值的平均城内重播热度 × 有效弹幕流速）</h3>
      <div class="cap" id="c3cap"></div><div class="chart" id="c3"></div></div>
    <div class="card insight"><h3>AI 跨城核心洞察</h3><ol id="insights"></ol>
      <h3 style="margin-top:14px">可直接用的小红书标题</h3><div class="titles" id="titles"></div>
    </div>
  </div>
  <div class="card" style="margin-top:14px"><h3>数据口径与抓取完整性（据实记录）</h3><div id="integrity" class="small"></div></div>
</section>

<section class="panel" id="p-city">
  <div class="pills" id="pills"></div>
  <div class="dd">
    <div class="card"><h3 id="waveTitle">情绪心电图</h3><div class="chart" id="wave" style="height:520px"></div>
      <div class="small" id="waveNote"></div>
    </div>
    <div class="detail" id="detail"><div class="small">点击左侧峰值点查看现场帧与语义归因</div></div>
  </div>
</section>

<section class="panel" id="p-studio">
  <div class="bar">
    <b>小红书 3:4 卡片工作台（固定 375×500 画布 · 28 帧高清零重复）</b>
    <span class="small">双击文字可现场改字 · 任意屏幕下均不挤压裁切 · 导出 1080×1440 纯净 PNG</span>
    <button class="btn primary" id="exportAll">一键导出全部 8 张 3:4 PNG</button>
  </div>
  <div class="studio" id="studio"></div>
</section>
</main>
<script>
const DATA=__DATA__, FRAMES=__FRAMES__;
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const CN=n=>n>=1e8?(n/1e8).toFixed(2)+'亿':n>=1e4?(n/1e4).toFixed(1)+'万':String(n);
const fmtT=s=>`${String(Math.floor(s/3600)).padStart(2,'0')}:${String(Math.floor(s%3600/60)).padStart(2,'0')}:${String(Math.floor(s%60)).padStart(2,'0')}`;
const fmtHM=s=>`${String(Math.floor(s/3600)).padStart(2,'0')}:${String(Math.floor(s%3600/60)).padStart(2,'0')}`;
const fmtCN=s=>{const h=Math.floor(s/3600),m=Math.floor(s%3600/60);return h>0?`第${h}时${String(m).padStart(2,'0')}分`:`第${m}分`;};
const slugList=DATA.slug_order||Object.keys(DATA.cities);
function flatPeaks(){return slugList.flatMap(s=>DATA.peaks[s]||[])}
const peakByKey={};
flatPeaks().forEach(p=>{peakByKey[p.slug+'@'+Math.round(p.sec)]=p});

/* ---------- Tab switching ---------- */
function switchTab(t){
  $$('.tab').forEach(x=>x.classList.toggle('active',x.dataset.tab===t));
  $$('.panel').forEach(x=>x.classList.toggle('active',x.id==='p-'+t));
  if(t==='macro'){['c1','c2','c3'].forEach(id=>charts[id]&&charts[id].resize())}
  if(t==='city'){charts.wave&&charts.wave.resize()}
}
$$('.tab').forEach(x=>x.onclick=()=>switchTab(x.dataset.tab));

/* ---------- Tab 1 ---------- */
const cs=slugList.map(s=>DATA.cities[s]);
const totalDur=DATA.config.total_duration, totalViews=DATA.config.total_views;
const topViews=cs.reduce((a,b)=>b.views>a.views?b:a);
const topEff=cs.reduce((a,b)=>b.views/b.duration_sec>a.views/a.duration_sec?b:a);
const chatCities=DATA.config.chat_usable_cities||[];
$('#kpis').innerHTML=[
  ['总直播时长',(totalDur/3600).toFixed(1)+' h','','7 场 2026 中国行回放'],
  ['累计播放量',CN(totalViews),'hl','7 场快照合计'],
  ['Live Chat 弹幕',CN(DATA.config.total_chat_all||DATA.config.total_chat),'','3 城完整 + 香港前 29.8%'],
  ['视频热评',CN(DATA.config.total_comments),'gr','7 城高赞评论 · 3 城补位'],
  ['总播冠军',topViews.city_zh,'rd',CN(topViews.views)+' 次'],
  ['时均效率冠军',topEff.city_zh,'am',(topEff.views/topEff.duration_sec*3600/1e4).toFixed(0)+' 万/时']
].map(([l,v,c,s])=>`<div class="kpi ${c}"><div class="v">${v}</div><div class="l">${l} · ${s}</div></div>`).join('');

const charts={};
function ec(id,opt){const el=document.getElementById(id);if(!el)return null;
  const c=echarts.init(el,null,{renderer:'canvas'});c.setOption(opt);charts[id]=c;return c}
const axis={axisLine:{lineStyle:{color:'#353E4D'}},axisLabel:{color:'#8D97A8'},
  splitLine:{lineStyle:{color:'#222733'}}};
ec('c1',{backgroundColor:'transparent',grid:{left:60,right:60,top:40,bottom:50},
  tooltip:{trigger:'axis',backgroundColor:'#181C24',borderColor:'#353E4D',textStyle:{color:'#F1F4F9'}},
  legend:{textStyle:{color:'#8D97A8'},top:5},
  xAxis:{type:'category',data:cs.map(c=>c.city_zh),...axis},
  yAxis:[{type:'value',name:'总播放',...axis,axisLabel:{color:'#8D97A8',formatter:v=>CN(v)}},
         {type:'value',name:'万/时',...axis}],
  series:[{name:'总播放',type:'bar',data:cs.map(c=>c.views),itemStyle:{color:'#E32946',borderRadius:[4,4,0,0]}},
          {name:'时均播放(万/时)',type:'line',yAxisIndex:1,data:cs.map(c=>+(c.views/c.duration_sec*3600/1e4).toFixed(1)),
           itemStyle:{color:'#D9FD51'},lineStyle:{width:3},symbolSize:8}]});
const keys=['positive_hype','laugh_chaos','shock_negative','tech_glitch'];
const names=['燃 W/Aura','笑 LMAO','冲击 WTF/L','卡顿 F/Lag'];
const cols=['#D9FD51','#00A4FF','#E32946','#788396'];
const chatKeys=chatCities.length?chatCities:slugList;
$('#c2cap').textContent='仅统计有完整 Live Chat 回放的 '+chatKeys.length+' 城（'+
  chatKeys.map(s=>DATA.cities[s].city_zh).join(' / ')+'）；无回放城市不参与此图，避免伪 0 值';
ec('c2',{backgroundColor:'transparent',grid:{left:55,right:20,top:40,bottom:50},
  tooltip:{trigger:'axis',backgroundColor:'#181C24',borderColor:'#353E4D',textStyle:{color:'#F1F4F9'}},
  legend:{textStyle:{color:'#8D97A8'},top:5},
  xAxis:{type:'category',data:chatKeys.map(s=>DATA.cities[s].city_zh),...axis},
  yAxis:{type:'value',max:100,...axis,axisLabel:{color:'#8D97A8',formatter:'{value}%'}},
  series:keys.map((k,i)=>({name:names[i],type:'bar',stack:'a',
    data:chatKeys.map(s=>+(DATA.comp[s][k]*100).toFixed(1)),itemStyle:{color:cols[i]}}))});
const topicROI=DATA.topic_roi||[];
$('#c3cap').textContent='样本：'+flatPeaks().length+' 个峰值；注：heatmap 为各城视频内部归一化值；弹幕流速仅计有真实弹幕样本峰值';
ec('c3',{backgroundColor:'transparent',grid:{left:50,right:55,top:34,bottom:56},
  tooltip:{trigger:'axis',backgroundColor:'#181C24',borderColor:'#353E4D',textStyle:{color:'#F1F4F9'},
    formatter:ps=>{const t=topicROI[ps[0].dataIndex];return `<b>${t.topic}</b><br>峰值数 ${t.peaks}<br>平均城内热度 ${t.avg_heatmap.toFixed(3)}<br>`+
      (t.chat_sample_peaks?`有效弹幕流速 ${t.avg_chat_rate.toFixed(2)} 条/分（n=${t.chat_sample_peaks}）`:'有效弹幕流速 —')}},
  legend:{textStyle:{color:'#8D97A8'},top:0},
  xAxis:{type:'category',data:topicROI.map(c=>c.topic),...axis,
    axisLabel:{color:'#8D97A8',interval:0,rotate:24,fontSize:10}},
  yAxis:[{type:'value',name:'峰值数',...axis},{type:'value',name:'城内热度',max:1,...axis},
         {type:'value',name:'条/分',...axis}],
  series:[{name:'峰值数',type:'bar',data:topicROI.map(c=>c.peaks),itemStyle:{color:'#A756A5',borderRadius:[4,4,0,0]}},
   {name:'平均城内热度',type:'line',yAxisIndex:1,data:topicROI.map(c=>+c.avg_heatmap.toFixed(3)),
    itemStyle:{color:'#D9FD51'},lineStyle:{width:3}},
   {name:'有效弹幕流速(条/分)',type:'line',yAxisIndex:2,
    data:topicROI.map(c=>c.avg_chat_rate==null?null:+c.avg_chat_rate.toFixed(2)),
    itemStyle:{color:'#00A4FF'},lineStyle:{width:2,type:'dashed'},connectNulls:false}]});
const m=DATA.macro||{};
$('#insights').innerHTML=(m.counterintuitive_findings||[]).map(f=>
  `<li><b>${f.claim||''}</b><br><span class="small">证据：${f.evidence||'—'} · ${f.why_counterintuitive||''}</span></li>`).join('');
const betterTitles=[
  '29.8小时甲亢哥中国行，我截出了老外反复拉进度条的 7 城名场面',
  '扒完49万条弹幕：甲亢哥中国行，不只有机器人（附7城二刷时间戳）',
  '1小时贵州古寨效率284万/时，反超6小时重庆2.6倍？全量实抓数据复盘'
];
$('#titles').innerHTML=betterTitles.map(t=>`<div class="title-row">${t}</div>`).join('');
$('#integrity').innerHTML='<div style="margin-bottom:8px;color:#C7D0DE">「弹幕」= YouTube 直播间实时聊天回放（Live Chat Replay）；「视频热评」= Top Comments。二者分开标注，绝不混算。</div>'+
  slugList.map(s=>{const c=DATA.cities[s];
  const hm=c.heatmap_source==='youtube_heatmap'?'YouTube 原生 heatmap':'PROXY（真实弹幕流速构造）';
  const chat=c.chat_messages>0
    ? `${c.chat_messages.toLocaleString()} 条 · 覆盖 ${(c.chat_coverage*100).toFixed(1)}% · ${c.chat_usable_for_scoring?'已用于打分':'覆盖不足未用于打分'}`
    : '0 条（无回放轨道）';
  const wsrc=c.word_source==='live_chat'?'Live Chat':'Top Comments';
  return `<div class="introw"><b>${c.city_zh}</b> · 回放热度 ${hm} · 字幕 ${c.subtitle_lines.toLocaleString()} 行 · 弹幕 ${chat} · 热评 ${c.comments_count||0} 条 · 词云 ${wsrc} · 峰值 ${c.peak_count} 个（跨度 ${(c.peak_span_sec/60).toFixed(0)} 分钟）</div>`}).join('');

/* ---------- Tab 2 ---------- */
let curCity=slugList[0];
$('#pills').innerHTML=slugList.map(s=>`<div class="pill ${s===curCity?'active':''}" data-s="${s}">${DATA.cities[s].city_zh}</div>`).join('');
$$('.pill').forEach(p=>p.onclick=()=>{curCity=p.dataset.s;
  $$('.pill').forEach(x=>x.classList.toggle('active',x===p));drawWave()});
function drawWave(){
  const c=DATA.cities[curCity], bs=DATA.buckets[curCity]||[], pk=DATA.peaks[curCity]||[];
  const hgl=pk.filter(p=>p.type==='highlight'), shk=pk.filter(p=>p.type==='shock');
  const glitch=bs.filter(b=>b.is_tech_glitch);
  const dots=(arr,color,name)=>({name,type:'scatter',symbolSize:13,data:arr.map(p=>[p.sec,+p.heatmap]),
    itemStyle:{color,borderColor:'#0B0D11',borderWidth:1.5},z:10});
  $('#waveTitle').textContent=c.city_zh+' · 情绪心电图（'+pk.length+' 个峰值 · 跨度 '+Math.round((c.peak_span_sec||0)/60)+' 分钟）';
  const hmLabel=c.heatmap_source==='youtube_heatmap'?'重播热度(YouTube)':'重播热度(PROXY 弹幕流速)';
  const series=[
    {name:hmLabel,type:'line',showSymbol:false,smooth:true,
     data:bs.filter(b=>b.heatmap!==null&&b.heatmap!==undefined).map(b=>[b.sec,b.heatmap]),
     lineStyle:{color:'#E32946',width:2.2},areaStyle:{color:'rgba(227,41,70,.10)'}}];
  if(c.chat_usable_for_scoring){series.push({name:'Live Chat 弹幕流速/分',type:'line',yAxisIndex:1,
     showSymbol:false,smooth:true,data:bs.map(b=>[b.sec,+b.chat_rate.toFixed(2)]),
     lineStyle:{color:'#00A4FF',width:2},areaStyle:{color:'rgba(0,164,255,.10)'}})}
  series.push(dots(hgl,'#D9FD51','高光 Top6'),dots(shk,'#FF9F1C','冲击 Top2'),
    {name:'技术卡顿',type:'scatter',symbolSize:8,
     data:glitch.filter(b=>b.heatmap!==null&&b.heatmap!==undefined).map(b=>[b.sec,b.heatmap]),
     itemStyle:{color:'#788396'},z:5});
  const opt={backgroundColor:'transparent',grid:{left:55,right:25,top:45,bottom:55},
   tooltip:{trigger:'axis',backgroundColor:'#181C24',borderColor:'#353E4D',textStyle:{color:'#F1F4F9'},
    formatter:ps=>{const b=ps[0];return fmtT(+b.axisValue)+'<br/>'+ps.map(x=>x.marker+x.seriesName+': '+x.value[1]).join('<br/>')}},
   legend:{textStyle:{color:'#8D97A8'},top:5},
   xAxis:{type:'value',min:0,max:bs.length*60,...axis,axisLabel:{color:'#8D97A8',formatter:v=>fmtT(v)}},
   yAxis:[{type:'value',max:1.05,name:'回放热度',...axis},{type:'value',name:'弹幕/分',...axis}],
   series};
  if(charts.wave)charts.wave.dispose();
  charts.wave=ec('wave',opt);
  charts.wave.on('click',p=>{if(p.seriesName==='高光 Top6'||p.seriesName==='冲击 Top2'){
    const hit=pk.find(x=>x.sec===p.value[0]&&x.type===(p.seriesName==='高光 Top6'?'highlight':'shock'));
    if(hit)showDetail(hit)}});
  $('#waveNote').textContent='荧光黄 = 高光 Top6 · 橙色 = 文化冲击 Top2 · 灰色 = 技术卡顿桶 · 点击圆点查看现场帧与语义归因。';
}
function showDetail(p){
  const a=p.ann||{}, img=FRAMES[p.slug+'@'+Math.round(p.sec)];
  const srcTag=p.chat_usable&&((p.chat_sample||[]).length)
    ?'<span class="srcbadge lc">Live Chat 原声</span>'
    :'<span class="srcbadge tc">Top Comment 热评</span>';
  let cs='';
  if((a.top_comments||[]).length){
    cs=(a.top_comments||[]).map(c=>`<div class="bubble"><b>${c.en||''}</b><br><span class="zh">${c.zh||''}</span></div>`).join('');
  } else if((p.comment_sample||[]).length){
    cs=(p.comment_sample||[]).slice(0,3).map(c=>`<div class="bubble"><b>${c.text||''}</b><br><span class="zh">👍 ${c.like_count||0} · 视频热评</span></div>`).join('');
  }
  const subs=(p.subtitle_clip||[]).slice(0,6).map(s=>`<div style="font-size:12px;line-height:1.6;color:#AEB9C9"><span style="color:#5F6B7D">${fmtT(s.t)}</span> ${s.text}</div>`).join('');
  $('#detail').innerHTML=`
   ${img?`<img src="${img}" alt="frame">`:'<div class="warn">该帧抓取失败</div>'}
   <div class="small" style="margin-top:4px">YouTube storyboard 精确裁帧（±10 秒）· 峰值时间 ${fmtT(p.sec)}</div>
   <h2>${a.title_zh||'（未标注）'}</h2>
   <div class="meta">${p.city_zh} · ${fmtT(p.sec)} · 分类 ${a.category||'—'} · 城内热度 ${p.heatmap}</div>
   <p style="line-height:1.7">${a.summary_zh||''}</p>
   <a class="yt" href="${p.youtube_url}" target="_blank">▶ 跳 YouTube ${fmtT(p.sec)}</a>
   <h3 style="margin:14px 0 4px;font-size:13px">代表原声 ${srcTag}</h3>${cs||'<div class="small">无样本</div>'}
   <h3 style="margin:14px 0 4px;font-size:13px">字幕片段（真实 VTT）</h3>${subs||'<div class="small">无字幕</div>'}`;
}
drawWave();

/* ---------- Tab 3: Balun x Dark-Tech 8-Card XHS Studio (25 Zero-Repeat Frames) ---------- */
function miniWaveSVG(slug, markSecs){
  const bs=(DATA.buckets[slug]||[]).filter(b=>b.heatmap!==null&&b.heatmap!==undefined&&b.valid!==false);
  if(!bs.length) return '';
  const W=180, H=16, padX=3, padY=2.5;
  const minS=bs[0].sec, maxS=Math.max(minS+1, bs[bs.length-1].sec);
  const maxV=Math.max(...bs.map(b=>Number(b.heatmap)||0), 0.15);
  const xOf=sec=>padX+(W-padX*2)*Math.min(1, Math.max(0, (sec-minS)/(maxS-minS)));
  const yOf=v=>(H-padY)-(H-padY*2)*Math.min(1, Math.max(0, v/maxV));
  const pts=bs.map(b=>`${xOf(b.sec).toFixed(1)},${yOf(Number(b.heatmap)||0).toFixed(1)}`);
  const dots=(markSecs||[]).map(sec=>{
    const pk=peakByKey[slug+'@'+Math.round(sec)];
    let best=bs[0], bestD=Infinity;
    for(const b of bs){const d=Math.abs(b.sec-sec); if(d<bestD){bestD=d;best=b;}}
    const v=pk?Number(pk.heatmap):(Number(best.heatmap)||0);
    const x=xOf(sec), y=yOf(v);
    return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="2.6" fill="#D9FD51" stroke="#0B0D11" stroke-width="0.9"/>`;
  }).join('');
  return `<svg class="cs-wave" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">
    <line x1="${padX}" y1="${H-padY}" x2="${W-padX}" y2="${H-padY}" stroke="#2A3242" stroke-width="0.8"/>
    <polyline points="${pts.join(' ')}" fill="none" stroke="#E32946" stroke-width="1.4" stroke-linejoin="round"/>
    ${dots}
  </svg>`;
}

/* Curated Zero-Repeat Multi-Image City Strips (P2 + P3 = 12 native frames + 1 HK frame) */
const P2_CITIES=[
  {slug:'shanghai', name:'上海', meta:'1155万 · 204万/时',
   items:[{key:'shanghai@1260', cap:'街头黄扇共舞开场', tag:'热峰 #1'},
          {key:'shanghai@12660', cap:'露台挑战飞跃6个人', tag:'热峰 #2'}]},
  {slug:'hangzhou', name:'杭州', meta:'1310万 总播最高', hot:true,
   items:[{key:'hangzhou@4140', cap:'街头偶遇皮卡丘女孩', tag:'热峰 #1'},
          {key:'hangzhou@17160', cap:'中式大婚红袍仪式', tag:'热峰 #2'}]},
  {slug:'shenzhen', name:'深圳', meta:'843万 · 250万/时',
   items:[{key:'shenzhen@2100', cap:'和人形机器人比跳高', tag:'热峰 #1'},
          {key:'shenzhen@5400', cap:'户外赛道和机器人赛跑', tag:'热峰 #2'}]},
];
const P3_CITIES=[
  {slug:'guangzhou', name:'广州', meta:'826万 · 203万/时',
   items:[{key:'guangzhou@7380', cap:'开车半天在KFC见兄弟', tag:'热峰 #1'},
          {key:'guangzhou@12480', cap:'迷你跑车漂移撞后视镜', tag:'热峰 #2'}]},
  {slug:'gaodang', name:'贵州高荡', meta:'1小时短播 · 284万/时', hot:true,
   items:[{key:'gaodang@1500', cap:'新娘未进门聊天刷亲一个', tag:'热峰 #1'},
          {key:'gaodang@3180', cap:'古寨大妈篮球不运球', tag:'热峰 #2'}]},
  {slug:'chongqing', name:'重庆', meta:'649万 · 6小时长局',
   items:[{key:'chongqing@13860', cap:'Jamal 霓虹街头斗舞', tag:'热峰 #1'},
          {key:'chongqing@19740', cap:'车内对视一秒笑不停', tag:'热峰 #2'}]},
];

function renderCityStrips(list){
  return list.map(row=>{
    const secs=row.items.map(x=>+x.key.split('@')[1]);
    const cells=row.items.map(x=>{
      const sec=+x.key.split('@')[1], img=FRAMES[x.key]||'';
      return `<div class="cs-cell">
        <div class="cs-thumb"><img src="${img}" alt="${x.cap}"></div>
        <div class="cs-cap editable" contenteditable="true"><span class="ct">${fmtCN(sec)}</span>${x.cap}</div>
      </div>`;
    }).join('');
    return `<div class="city-strip">
      <div class="cs-head">
        <span class="cs-name">${row.name}</span>
        <span class="cs-meta ${row.hot?'hot':''}">${row.meta}</span>
        ${miniWaveSVG(row.slug, secs)}
      </div>
      <div class="cs-grid">${cells}</div>
    </div>`;
  }).join('');
}

/* Curated Zero-Repeat Defaults for P4 & P5 (all 4 slots = 100% Live Chat 3-quote comedy gold) */
const P4_DEFAULTS=['hangzhou@6180','guangzhou@6360'];
const P5_DEFAULTS=['hangzhou@6600','guangzhou@12660'];

/* Curated on-topic overrides for P4/P5 */
const STORY_OVERRIDES={
  'hangzhou@6180':{
    title:'皮卡丘女孩走散，聊天室急疯',
    desc:'Speed 离开现场时没带上刚认识的皮卡丘女孩，人潮涌动中聊天室满屏喊“快把皮卡丘找回来”。',
    quotes:[
      {en:'BRING PIKACHU GIRL', zh:'把皮卡丘女孩带回来！'},
      {en:'UNC KIDNAPED PIKACHU', zh:'大叔把皮卡丘拐跑了'},
      {en:'you lost pikachu brooo', zh:'兄弟你把皮卡丘弄丢了'}
    ]
  },
  'guangzhou@6360':{
    title:'街头画师两分钟速写Speed',
    desc:'广州街头一位画师当场画肖像，两分钟完工，直播间观众从怀疑反转到狂夸。',
    quotes:[
      {en:'i thought it was a scribble', zh:'我还以为他在乱涂'},
      {en:'w art actually nvm', zh:'等等这画居然还行，收回刚才的话'},
      {en:'16中美术老师', zh:'观众调侃：十六中美术老师'}
    ]
  },
  'hangzhou@6600':{
    title:'垃圾桶机器人喊“我饿了”',
    desc:'DIY博主端出会走动、会喊“我饿了”的垃圾桶机器人，海外观众一眼认出何同学工作室。',
    quotes:[
      {en:'YOOO ITS HTX STUDIOOO', zh:'哟！是何同学工作室！'},
      {en:'its hungry, and it needs garbage', zh:'它饿了，得喂它垃圾'},
      {en:'w** is bro doing', zh:'这哥们到底在搞啥'}
    ]
  },
  'guangzhou@12660':{
    title:'老板免费送Speed一辆迷你跑车',
    desc:'Speed 试完车爱不释手，老板当场大方表示免费送他一辆，聊天室既夸格局又替老板心疼。',
    quotes:[
      {en:'W owner with respect', zh:'尊敬这位老板，格局拉满'},
      {en:'owner crying inside', zh:'老板表面笑嘻嘻，心里在滴血'},
      {en:'i wanna buy it too', zh:'我也想买一辆'}
    ]
  }
};

/* Curated Zero-Repeat P6 Controversial/Awkward 2x2 (4 slots x 3 real comments, clean city-only badge) */
const P6_SHOCKS=[
  {key:'hangzhou@18360', city:'杭州', title:'现场硬推新歌，观众刷跳过',
   quotes:[
     {en:'skip pls', zh:'求跳过'},
     {en:'BRUHH SKIPPP', zh:'兄弟快进啊'},
     {en:'not a great timing', zh:'这时机不太对吧'}
   ]},
  {key:'guangzhou@3000', city:'广州', title:'街头被递烟，当场拒绝',
   quotes:[
     {en:'no smoke', zh:'不抽烟'},
     {en:'L smoker', zh:'给递烟的差评'},
     {en:'they really tried to get my mans to smoke', zh:'真使劲想让我兄弟抽上一口'}
   ]},
  {key:'hangzhou@6900', city:'杭州', title:'多米诺魔术当场被识破',
   quotes:[
     {en:'bro speed u got pranked', zh:'兄弟，你被整蛊了'},
     {en:'look at the bottom of the dominoes LOOOL', zh:'看骨牌底下，笑死'},
     {en:'SKIP', zh:'跳过'}
   ]},
  {key:'gaodang@1080', city:'贵州', title:'石阶抬轿负重险些滑落',
   quotes:[
     {en:'不能用道具吗？放那么重的东西让他抗', zh:'中文观众吐槽太重'},
     {en:'mau jatuh wok', zh:'印尼语：差点摔了'},
     {en:'Fellll', zh:'摔了'}
   ]}
];

/* Cleaned phrase + lemmatized Top 5 words per city (self-referential city names & stopwords stripped, verified against raw_full & raw_comments) */
const CLEAN_TOP_WORDS={
  shanghai:['mandarin','indonesia','uncle','balun','fluent'],
  hangzhou:['pikachu','kiss','indonesia','wedding','robot'],
  shenzhen:['robot','tech','future','US/USA','mandarin'],
  guangzhou:['jamal','indonesia','rudy','messi','kfc'],
  gaodang:['jamal','wedding','kiss','village','basketball'],
  chongqing:['lucy','jamal','slipz','cyberpunk','dance'],
  hongkong:['jamal','macau','rudy','cantonese','subscribers']
};

function storySlotHTML(key){
  const p=peakByKey[key]||flatPeaks()[0];
  const a=p.ann||{}, img=FRAMES[key]||'';
  const ov=STORY_OVERRIDES[key];
  const isLC=!!(p.chat_usable&&(p.chat_sample||[]).length);
  const badge=isLC?'<span class="src-cn">直播聊天</span>':'<span class="src-cn cmt">视频评论区</span>';
  const title=(ov&&ov.title)||a.title_zh||'';
  const desc=(ov&&ov.desc)||(a.summary_zh||'').slice(0,56);
  let qs=(ov&&ov.quotes)||(a.top_comments||[]).slice(0,3);
  if(!qs.length&&(p.comment_sample||[]).length) qs=p.comment_sample.slice(0,3).map(c=>({en:c.text, zh:'高赞评论'}));
  if(!qs.length&&(p.chat_sample||[]).length) qs=p.chat_sample.slice(0,3).map(c=>({en:c.text, zh:'直播间聊天'}));
  const qHTML=qs.map((q,i)=>`<div class="story-quote ${i===0?'first':''} editable" contenteditable="true"><span class="q-av c${i%3}"></span><div class="q-body"><b>“${(q.en||'').slice(0,76)}”</b><span>${(q.zh||'').slice(0,36)}</span></div></div>`).join('');
  return `<div class="story-slot">
    <div class="story-top">
      <div class="story-imgbox"><img src="${img}" alt="${title}"></div>
      <div class="story-meta">
        <div class="story-tags"><span class="ts-pill">${p.city_zh} ${fmtCN(p.sec)}</span>${badge}</div>
        <div class="story-title editable" contenteditable="true">${title}</div>
        <div class="story-desc editable" contenteditable="true">${desc}</div>
      </div>
    </div>
    <div class="story-quotes">${qHTML}</div>
  </div>`;
}

const maxViews=Math.max(...cs.map(x=>x.views),1);
const totalLikes=cs.reduce((a,c)=>a+(c.likes||0),0);
function p7RankHTML(){
  return cs.slice().sort((a,b)=>b.views-a.views).map((x,i)=>{
    const eff=(x.views/x.duration_sec*3600/1e4).toFixed(0);
    const lr=x.likes?(x.likes/x.views*100).toFixed(2)+'%':'';
    const isHot=(x.slug==='gaodang'||x.slug==='hangzhou'||x.slug==='shanghai');
    const note=x.slug==='gaodang'?'(1小时)':'';
    return `<div class="rk"><div class="rk-h"><b>${i+1}</b><span>${x.city_zh}${note}</span>
      <em class="${isHot?'hot':''}">${CN(x.views)} · ${eff}万/时${lr?' · 赞'+lr:''}</em></div>
      <div class="bar2"><i style="width:${(x.views/maxViews*100).toFixed(0)}%"></i></div></div>`;
  }).join('');
}
function p7LikeRateHTML(){
  const sorted=cs.slice().sort((a,b)=>(b.likes/b.views)-(a.likes/a.views));
  const maxLR=Math.max(...sorted.map(x=>x.likes/x.views), 0.01);
  return sorted.slice(0,4).map((x,i)=>{
    const lr=(x.likes/x.views*100).toFixed(2);
    return `<div class="rk"><div class="rk-h"><b>${i+1}</b><span>${x.city_zh}</span>
      <em class="${i<2?'hot':''}">${CN(x.likes)} 赞 · 点赞率 ${lr}%</em></div>
      <div class="bar2 lr"><i style="width:${((x.likes/x.views)/maxLR*100).toFixed(0)}%"></i></div></div>`;
  }).join('');
}

function p8WordHTML(){
  return slugList.map(s=>{
    const c=DATA.cities[s];
    const isChat=(c.word_source==='live_chat');
    const src=isChat?'<span class="wc-src chat">直播聊天室</span>':'<span class="wc-src cmt">视频评论区</span>';
    const words=CLEAN_TOP_WORDS[s]||(c.top_words||[]).slice(0,5);
    const tags=words.map((w,i)=>`<span class="wc-tag ${i===0?'top':''}">${w}</span>`).join('');
    return `<div class="wc-row"><span class="wc-city">${c.city_zh.slice(0,2)}</span>${src}<div class="wc-tags">${tags}</div></div>`;
  }).join('');
}

function cardInner(n){
  const mascotHTML=FRAMES['_mascot']?`<img class="mascot-stamp" src="${FRAMES['_mascot']}" alt="">`:'';
  if(n===1){
    const cov=s=>FRAMES['_cov_'+s]||'';
    return `<div class="toprow"><span class="kicker-clean">2026 甲亢哥中国行 · 7 城直播复盘</span><div class="top-r">${mascotHTML}<span class="pnum">01 / 08</span></div></div>
    <h4 class="editable" contenteditable="true">30小时中国行太长？<br><span class="hl-lime">直接看7城最燃画面</span></h4>
    <div class="kpi-strip">
      <div class="ks"><b>${CN(totalViews)}</b><span>7 场总播</span></div>
      <div class="ks"><b>${(totalDur/3600).toFixed(1)}小时</b><span>直播总长</span></div>
      <div class="ks"><b>${CN(totalLikes)}</b><span>7 场总赞</span></div>
      <div class="ks"><b>${(totalLikes/totalViews*100).toFixed(2)}%</b><span>整体点赞率</span></div>
    </div>
    <div class="collage">
      <div class="col-row3">
        <div class="col-cell"><img src="${cov('shanghai')}" alt="上海"></div>
        <div class="col-cell"><img src="${cov('hangzhou')}" alt="杭州"></div>
        <div class="col-cell"><img src="${cov('guangzhou')}" alt="广州"></div>
      </div>
      <div class="col-cell center"><img src="${cov('shenzhen')}" alt="深圳"></div>
      <div class="col-row3">
        <div class="col-cell"><img src="${cov('gaodang')}" alt="贵州高荡"></div>
        <div class="col-cell"><img src="${cov('chongqing')}" alt="重庆"></div>
        <div class="col-cell"><img src="${cov('hongkong')}" alt="香港"></div>
      </div>
    </div>
    <div class="foot editable" contenteditable="true">数据快照截至 2026-12-20，近场回放仍在增长 · 拼接图均取自 7 场公开封面</div>`;
  }
  if(n===2){
    return `<div class="toprow"><span class="kicker-clean">各城回放最集中 2 幕 · 上</span><div class="top-r">${mascotHTML}<span class="pnum">02 / 08</span></div></div>
    <h4 class="editable" contenteditable="true">最常回看：<span class="hl-lime">上海 · 杭州 · 深圳</span></h4>
    ${renderCityStrips(P2_CITIES)}
    <div class="foot editable" contenteditable="true">红线为单场回放热度曲线，黄点为对应时间点 · 仅反映单场内部相对回看度</div>`;
  }
  if(n===3){
    const hkImg=FRAMES['hongkong@2340']||'';
    return `<div class="toprow"><span class="kicker-clean">各城回放最集中 2 幕 · 下</span><div class="top-r">${mascotHTML}<span class="pnum">03 / 08</span></div></div>
    <h4 class="editable" contenteditable="true">最常回看：<span class="hl-lime">广州 · 贵州 · 重庆</span></h4>
    ${renderCityStrips(P3_CITIES)}
    <div class="hk-proxy">
      <img src="${hkImg}" alt="香港">
      <div class="hkp-t"><b>香港 第39分 · 维港帆船与无人机打赌10秒</b><span class="hkp-badge">前79分聊天估算</span><br>香港站暂未放出原生回放曲线，仅据前 79 分钟直播间实时聊天密度标注</div>
    </div>
    <div class="foot editable" contenteditable="true">先马住按时间戳二刷原片 · 红线为单场回放热度曲线</div>`;
  }
  if(n===4){
    return `<div class="toprow"><span class="kicker-clean">街头神反转</span><div class="top-r">${mascotHTML}<span class="pnum">04 / 08</span></div></div>
    <h4 class="editable" contenteditable="true">笑到失控：<span class="hl-lime">皮卡丘走散和街头速写</span></h4>
    <div class="slot-wrap" id="slots4" style="display:flex;flex-direction:column;flex:1;min-height:0">
      ${P4_DEFAULTS.map(storySlotHTML).join('')}
    </div>
    <div class="foot editable" contenteditable="true">以上 6 条均为对应时间点直播间实时聊天原声</div>`;
  }
  if(n===5){
    return `<div class="toprow"><span class="kicker-clean">整活与格局</span><div class="top-r">${mascotHTML}<span class="pnum">05 / 08</span></div></div>
    <h4 class="editable" contenteditable="true">中国整活：<span class="hl-lime">喊饿机器人和豪气送车</span></h4>
    <div class="slot-wrap" id="slots5" style="display:flex;flex-direction:column;flex:1;min-height:0">
      ${P5_DEFAULTS.map(storySlotHTML).join('')}
    </div>
    <div class="foot editable" contenteditable="true">以上 6 条均为对应时间点直播间实时聊天原声</div>`;
  }
  if(n===6){
    const cells=P6_SHOCKS.map(x=>{
      const img=FRAMES[x.key]||'';
      const qHTML=x.quotes.map((q,i)=>`<div class="sc-q ${i===0?'first':''} editable" contenteditable="true"><span class="q-av c${i%3}"></span><div class="q-body"><b>“${q.en}”</b><span>${q.zh}</span></div></div>`).join('');
      return `<div class="shock-cell">
        <div class="sc-img"><img src="${img}" alt="${x.title}"></div>
        <div class="sc-tit editable" contenteditable="true"><span class="sc-city">${x.city}</span>${x.title}</div>
        <div class="sc-qlist">${qHTML}</div>
      </div>`;
    }).join('');
    return `<div class="toprow"><span class="kicker-clean">尴尬与吐槽时刻</span><div class="top-r">${mascotHTML}<span class="pnum">06 / 08</span></div></div>
    <h4 class="editable" contenteditable="true">全屏吐槽：<span class="hl-lime">4个最尴尬的瞬间</span></h4>
    <div class="shock-grid">${cells}</div>
    <div class="foot editable" contenteditable="true">已剔除掉线卡顿 · 仅杭/广/黔有完整直播聊天回放，故 4 格取自这 3 城</div>`;
  }
  if(n===7){
    return `<div class="toprow"><span class="kicker-clean">7 城硬数据复盘</span><div class="top-r">${mascotHTML}<span class="pnum">07 / 08</span></div></div>
    <h4 class="editable" contenteditable="true">没想到：<span class="hl-lime">1小时古寨效率第一</span></h4>
    <div class="p7-sec">
      <div class="p7-st"><span>7 城总播放 · 时均播放（播放÷时长）· 点赞率</span><span>三榜第一各不同</span></div>
      ${p7RankHTML()}
    </div>
    <div class="p7-sec">
      <div class="p7-st"><span>点赞率 Top 4（点赞 ÷ 播放）</span><span>上海 1.55% 居首</span></div>
      ${p7LikeRateHTML()}
    </div>
    <div class="p7-sec" style="margin-bottom:4px">
      <div class="p7-st"><span>数据里的 3 个反常识</span></div>
      <div class="p7-facts">
        <div class="p7-fact"><b>三榜第一各不同：</b>总播杭州第一（1310万），点赞率上海第一（1.55%），短播时均高荡第一（1小时 · 284万/时）。</div>
        <div class="p7-fact"><b>头部三城占近六成：</b>杭州、上海、深圳合计占总播 59.2%；6小时重庆时均最低（108万/时），广州赞率最低（0.99%）。</div>
        <div class="p7-fact"><b>大流量稀释点赞率：</b>杭州总播断层第一，但点赞率（1.17%）反低于上海（1.55%）与 1 小时古寨（1.43%）。</div>
      </div>
    </div>
    <div class="foot editable" contenteditable="true">全部基于 7 场公开播放、点赞与时长快照直接计算，无主观分类打标</div>`;
  }
  return `<div class="toprow"><span class="kicker-clean">7 城高频热词</span><div class="top-r">${mascotHTML}<span class="pnum">08 / 08</span></div></div>
  <h4 class="editable" contenteditable="true">7城热词：<span class="hl-lime">哪一站最让你意外？</span></h4>
  <div class="wc-legend"><span class="wc-src chat">直播聊天室</span>当时直播实时消息 <span class="wc-src cmt">视频评论区</span>视频下方高赞评论 · 紫底为该城第 1 热词</div>
  <div class="wc-list">${p8WordHTML()}</div>
  <div class="p8-cta editable" contenteditable="true">
    <b>先马住，按第 2–3 页时间戳回看原片！</b>
    <span>评论区聊聊：这 7 座城市里，哪一站最出乎你意料？</span>
  </div>
  <div class="foot editable" contenteditable="true">口径：直播聊天室为全程全量（杭26.4万/广15.4万/黔3.6万条），视频评论区为各场高赞前~400条；已去自指城名与虚词并合并词形（贵州 jamal 系追问他去哪了）</div>`;
}

const allPeaks=flatPeaks();
const peakOpts=allPeaks.map(p=>`<option value="${p.slug}@${Math.round(p.sec)}">${p.city_zh} ${fmtT(p.sec)} · ${(p.ann&&p.ann.title_zh)||''}</option>`).join('');

$('#studio').innerHTML=Array.from({length:8},(_,i)=>{
  const n=i+1;
  const tools=(n===4||n===5)
    ? `<div class="cardtools"><select class="peaksel" data-card="${n}" data-slot="0">${peakOpts}</select><select class="peaksel" data-card="${n}" data-slot="1">${peakOpts}</select></div>`
    : '';
  return `<div class="cardwrap">
    <div class="xcard ${n===1?'p1':''} ${n===2?'p2':''} ${n===3?'p3':''} ${n===8?'light':''}" id="xcard${n}">${cardInner(n)}</div>
    ${tools}
    <button class="btn exp" data-i="${n}">导出 3:4 PNG · 1080×1440</button></div>`;
}).join('');

/* Bind default selects for P4 & P5 */
[[4,P4_DEFAULTS],[5,P5_DEFAULTS]].forEach(([cn,defs])=>{
  defs.forEach((k,si)=>{
    const sel=document.querySelector(`.peaksel[data-card="${cn}"][data-slot="${si}"]`);
    if(sel) sel.value=k;
  });
});
$$('.peaksel').forEach(sel=>{
  sel.onchange=()=>{
    const cn=+sel.dataset.card;
    const keys=[0,1].map(si=>document.querySelector(`.peaksel[data-card="${cn}"][data-slot="${si}"]`).value);
    const wrap=document.getElementById('slots'+cn);
    if(wrap) wrap.innerHTML=keys.map(storySlotHTML).join('');
  };
});

async function exportCard(n){
  const el=document.getElementById('xcard'+n), scale=1080/el.offsetWidth;
  const bg=el.classList.contains('light')?'#F2F4F8':'#4A5492';
  const canvas=await html2canvas(el,{scale,backgroundColor:bg,useCORS:true,logging:false});
  const a=document.createElement('a'); a.download=`xhs_card_${n}_1080x1440.png`;
  a.href=canvas.toDataURL('image/png'); a.click(); return canvas;
}
$$('.exp').forEach(b=>b.onclick=async()=>{
  b.disabled=true; b.textContent='导出中…';
  try{await exportCard(+b.dataset.i); b.textContent='已导出 ✓'}catch(e){b.textContent='失败: '+e.message}
  setTimeout(()=>{b.disabled=false; b.textContent='导出 3:4 PNG · 1080×1440'},1800);
});
$('#exportAll').onclick=async()=>{
  const b=$('#exportAll'); b.disabled=true; b.textContent='导出中 0/8…';
  for(let i=1;i<=8;i++){
    try{await exportCard(i)}catch(e){console.error('card '+i,e)}
    b.textContent=`导出中 ${i}/8…`; await new Promise(r=>setTimeout(r,260));
  }
  b.disabled=false; b.textContent='一键导出全部 8 张 3:4 PNG ✓';
};
</script></body></html>"""

html = (HTML.replace("__DATA__", payload)
            .replace("__FRAMES__", frame_json))
OUT.write_text(html, encoding="utf-8")
log(f"Step 5 DONE: {OUT} ({OUT.stat().st_size:,} bytes, frames={len(frames)})")

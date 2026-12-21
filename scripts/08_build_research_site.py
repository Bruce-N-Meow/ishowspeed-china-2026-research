#!/usr/bin/env python3
"""
Step 8: Build the SEO-ready editorial research study page
(ishowspeed-china-2026-research.html) following the `contact-sheet` direction
from design-taste-frontend + humanizer/stop-slop prose rules, and sync assets
into both output/site/ and Yap-driven website/yap-driven-dist/.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(r"C:\Users\33247\Downloads\AI Projects\Projects\ishowspeed-china-2026")
YAP_DIST = Path(r"C:\Users\33247\Downloads\AI Projects\Projects\Personal Website and CV\Yap-driven website\yap-driven-dist")
LOCAL_SITE = ROOT / "output" / "site"

ASSETS_SUB = "ishowspeed-china-2026/assets"
LOCAL_ASSETS = LOCAL_SITE / ASSETS_SUB
YAP_ASSETS = YAP_DIST / ASSETS_SUB
LOCAL_ASSETS.mkdir(parents=True, exist_ok=True)
YAP_ASSETS.mkdir(parents=True, exist_ok=True)

PROC = ROOT / "data" / "processed"
cities = json.loads((PROC / "city_stats.json").read_text(encoding="utf-8"))
buckets = json.loads((PROC / "buckets.json").read_text(encoding="utf-8"))
peaks = json.loads((PROC / "peaks.json").read_text(encoding="utf-8"))
anns = json.loads((PROC / "annotations.json").read_text(encoding="utf-8"))

pk_map = {f"{s}@{int(it['sec'])}": it for s, items in peaks.items() for it in items}

# 1. Copy/optimize 7 HD covers + og-cover.jpg + 21 HD peak frames + Balun mascot
COVER_SRC = ROOT / "data" / "frames" / "_cover"
FRAMES_HD = ROOT / "data" / "frames_hd"
FRAMES_SB = ROOT / "data" / "frames"

def save_web_jpg(src: Path, dst_name: str, max_w: int = 960, q: int = 84, fit: tuple[int, int] | None = None):
    if not src.exists():
        return
    im = Image.open(src).convert("RGB")
    if fit is not None:
        im = ImageOps.fit(im, fit, method=Image.LANCZOS, centering=(0.5, 0.25))
    elif im.width > max_w:
        im = im.resize((max_w, int(im.height * max_w / im.width)), Image.LANCZOS)
    for base in (LOCAL_ASSETS, YAP_ASSETS):
        im.save(base / dst_name, "JPEG", quality=q, optimize=True)

# 7 official covers + OG image (1200x630)
for slug in cities:
    cp = COVER_SRC / f"{slug}.jpg"
    if cp.exists():
        save_web_jpg(cp, f"cov_{slug}.jpg", max_w=720, q=84)
if (COVER_SRC / "shenzhen.jpg").exists():
    save_web_jpg(COVER_SRC / "shenzhen.jpg", "og-cover.jpg", q=86, fit=(1200, 630))

# Curated 21 displayed HD frames with verified captions & verbatim quotes
SHOWCASE_FRAMES = [
    ("shanghai", 1260, "街头黄扇共舞开场", "直播开场不久，Speed 与街头扇子舞表演者互动共舞，成为上海站回放最高点。", "视频评论区", []),
    ("shanghai", 12660, "露台挑战飞跃6个人", "露台现场 6 名小伙弯腰排成一列，周围观众起哄加油，他准备挑战一次跃过 6 人。", "视频评论区", []),
    ("hangzhou", 4140, "街头偶遇皮卡丘女孩", "杭州街头偶遇戴皮卡丘帽子的女生，两人互动并被夸中文进步明显，皮卡丘随后成为杭州聊天室第一热词。", "直播聊天室", []),
    ("hangzhou", 6180, "皮卡丘女孩走散，聊天室急疯", "Speed 离开现场时没带上刚认识的皮卡丘女孩，人潮涌动中聊天室刷屏喊他把人找回来。", "直播聊天室", [
        ("BRING PIKACHU GIRL", "把皮卡丘女孩带回来"),
        ("UNC KIDNAPED PIKACHU", "大叔把皮卡丘拐跑了"),
        ("you lost pikachu brooo", "兄弟你把皮卡丘弄丢了"),
    ]),
    ("hangzhou", 6600, "垃圾桶机器人喊“我饿了”", "DIY 博主端出会走动、会喊“我饿了”的垃圾桶机器人，海外观众一眼认出何同学工作室。", "直播聊天室", [
        ("YOOO ITS HTX STUDIOOO", "哟，是何同学工作室"),
        ("its hungry, and it needs garbage", "它饿了，得喂它垃圾"),
        ("w** is bro doing", "这哥们到底在搞啥"),
    ]),
    ("hangzhou", 6900, "多米诺魔术当场被识破", "多米诺骨牌魔术环节出现穿帮，骨牌站着不动，观众很快发现底座机关并刷屏吐槽。", "直播聊天室", [
        ("bro speed u got pranked", "兄弟，你被整蛊了"),
        ("look at the bottom of the dominoes LOOOL", "看骨牌底下，笑死"),
        ("SKIP", "跳过"),
    ]),
    ("hangzhou", 17160, "中式大婚红袍仪式", "Speed 换上大红中式喜服体验传统婚俗仪式，现场起哄不断，聊天室密集刷屏围观。", "直播聊天室", []),
    ("hangzhou", 18360, "现场硬推新歌，观众刷跳过", "夜游环节一位歌手现场推介新歌，打断原本节奏，直播聊天室集中刷屏要求跳过。", "直播聊天室", [
        ("skip pls", "求跳过"),
        ("BRUHH SKIPPP", "兄弟快进啊"),
        ("not a great timing", "这时机不太对吧"),
    ]),
    ("shenzhen", 2100, "和人形机器人比跳高", "深圳科技馆内，Speed 在弹跳测试墙前与人形机器人互动起跳并模仿标志性庆祝动作。", "视频评论区", []),
    ("shenzhen", 5400, "户外赛道和机器人赛跑", "户外短跑赛道上与人形机器人同场竞速，成为深圳站除跳高外回放最集中的科技片段。", "视频评论区", []),
    ("guangzhou", 3000, "街头被递烟，当场拒绝", "广州街头互动时有人向 Speed 递烟，他当场摆手拒绝，聊天室一致给递烟者差评。", "直播聊天室", [
        ("no smoke", "不抽烟"),
        ("L smoker", "给递烟的差评"),
        ("they really tried to get my mans to smoke", "真使劲想让我兄弟抽上一口"),
    ]),
    ("guangzhou", 6360, "街头画师两分钟速写Speed", "广州街头画师两分钟完成肖像速写，直播间观众的态度从怀疑乱涂直接反转到狂夸。", "直播聊天室", [
        ("i thought it was a scribble", "我还以为他在乱涂"),
        ("w art actually nvm", "等等这画居然还行，收回刚才的话"),
        ("16中美术老师", "观众调侃：十六中美术老师"),
    ]),
    ("guangzhou", 7380, "开车半天在KFC见兄弟", "长途赶路后在广州肯德基与穿着红围裙的好友碰面，拿下广州站单场最高回放峰。", "直播聊天室", []),
    ("guangzhou", 12480, "迷你跑车漂移撞后视镜", "赛道上开着粉红迷你跑车连续漂移转圈，不慎撞坏后视镜，实时聊天瞬间炸锅。", "直播聊天室", [
        ("he brokle the mirror", "他把后视镜撞坏了"),
    ]),
    ("guangzhou", 12660, "老板免费送Speed一辆迷你跑车", "试驾完爱不释手，车行老板当场表示免费送他一辆，观众一边夸格局一边替老板心疼。", "直播聊天室", [
        ("W owner with respect", "尊敬这位老板，格局拉满"),
        ("owner crying inside", "老板表面笑嘻嘻，心里在滴血"),
        ("i wanna buy it too", "我也想买一辆"),
    ]),
    ("gaodang", 1080, "石阶抬轿负重险些滑落", "布依古寨石阶抬轿环节负重偏重，竹竿出现打滑惊险一刻，中外观众齐刷小心摔倒。", "直播聊天室", [
        ("不能用道具吗？放那么重的东西让他抗", "中文观众吐槽太重"),
        ("mau jatuh wok", "印尼语：差点摔了"),
        ("Fellll", "摔了"),
    ]),
    ("gaodang", 1500, "新娘未进门聊天刷亲一个", "古寨传统迎亲门前，Speed 体验当地婚俗环节，聊天室密集刷屏起哄。", "直播聊天室", []),
    ("gaodang", 3180, "古寨大妈篮球不运球", "夜场村级球赛打到 24 平，布依族阿姨抱着球直接跑不运球，直播间笑声刷屏。", "直播聊天室", [
        ("no rule", "根本没规则"),
        ("这么玩太简单了", "中文观众调侃玩法"),
    ]),
    ("chongqing", 13860, "Jamal 霓虹街头斗舞", "重庆夜色街头，Jamal 现场斗舞引爆围观人群，拿下重庆站 6 小时直播最高回放峰。", "视频评论区", []),
    ("chongqing", 19740, "车内对视一秒笑不停", "车内转场途中 Speed 与同行 Coser 对视一秒双双笑到捂脸，成为重庆站第二高回放峰。", "视频评论区", []),
    ("hongkong", 2340, "维港帆船与无人机打赌10秒", "维港帆船上 Speed 对无人机放话 10 秒内飞不到船头就回舱；注：香港站无原生热力图，仅据前 79 分钟实时聊天标注。", "前79分聊天估算", []),
]

for slug, sec, *_ in SHOWCASE_FRAMES:
    p_hd = FRAMES_HD / slug / f"{sec}.jpg"
    p_sb = FRAMES_SB / slug / f"{sec}.jpg"
    src = p_hd if p_hd.exists() else p_sb
    save_web_jpg(src, f"{slug}_{sec}.jpg", max_w=960, q=85)

# Clean keywords (verified from full raw_full & raw_comments)
CLEAN_WORDS = {
    "shanghai": ["mandarin", "indonesia", "uncle", "balun", "fluent"],
    "hangzhou": ["pikachu", "kiss", "indonesia", "wedding", "robot"],
    "shenzhen": ["robot", "tech", "future", "US/USA", "mandarin"],
    "guangzhou": ["jamal", "indonesia", "rudy", "messi", "kfc"],
    "gaodang": ["jamal", "wedding", "kiss", "village", "basketball"],
    "chongqing": ["lucy", "jamal", "slipz", "cyberpunk", "dance"],
    "hongkong": ["jamal", "macau", "rudy", "cantonese", "subscribers"],
}

# Build compact client-side JSON for the interactive Contact Sheet + Waveform Inspector
wave_data = {}
for slug, bs in buckets.items():
    valid = [b for b in bs if b.get("heatmap") is not None and b.get("valid") is not False]
    if not valid:
        continue
    max_v = max(float(b["heatmap"]) for b in valid) or 1.0
    min_s, max_s = valid[0]["sec"], max(valid[-1]["sec"], valid[0]["sec"] + 1)
    # Downsample cleanly to ~90 exact points preserving local peaks
    step = max(1, len(valid) / 90)
    pts = []
    i = 0.0
    while int(i) < len(valid):
        a = int(i)
        b_idx = min(len(valid), max(a + 1, int(i + step)))
        best = max(valid[a:b_idx], key=lambda x: float(x["heatmap"]))
        pts.append([round((best["sec"] - min_s) / (max_s - min_s), 4), round(float(best["heatmap"]) / max_v, 3)])
        i += step
    wave_data[slug] = {"min_s": min_s, "max_s": max_s, "max_v": round(max_v, 3), "pts": pts}

frames_payload = []
for slug, sec, title, desc, src_lbl, quotes in SHOWCASE_FRAMES:
    it = pk_map.get(f"{slug}@{sec}", {})
    frames_payload.append({
        "id": f"{slug}_{sec}",
        "slug": slug,
        "city": cities[slug]["city_zh"],
        "sec": sec,
        "title": title,
        "desc": desc,
        "src": src_lbl,
        "img": f"{ASSETS_SUB}/{slug}_{sec}.jpg",
        "yt": it.get("youtube_url", ""),
        "hm": round(float(it.get("heatmap", 0)), 3),
        "quotes": [{"en": e, "zh": z} for e, z in quotes],
    })

city_rows_data = []
for slug in ["hangzhou", "shanghai", "shenzhen", "guangzhou", "chongqing", "hongkong", "gaodang"]:
    c = cities[slug]
    views = c["views"]
    likes = c["likes"]
    dur_h = c["duration_sec"] / 3600.0
    city_rows_data.append({
        "slug": slug,
        "city": c["city_zh"],
        "date": c.get("date", ""),
        "views": views,
        "dur_h": round(dur_h, 2),
        "vph": round(views / dur_h / 1e4),
        "likes": likes,
        "lr": round(likes / views * 100, 2),
        "chat_note": f"{c['chat_messages']:,} 条（全程）" if c.get("chat_usable_for_scoring") else (
            "39,532 条（前79分）" if slug == "hongkong" else "无回放（取高赞前~400评）"
        ),
        "words": CLEAN_WORDS[slug],
    })

total_views = sum(c["views"] for c in cities.values())
total_likes = sum(c["likes"] for c in cities.values())
total_dur_h = sum(c["duration_sec"] for c in cities.values()) / 3600.0
avg_lr = total_likes / total_views * 100.0

table_rows_html = "\n".join(
    f"""<tr>
      <td><strong>{r['city']}</strong></td>
      <td class="num">{r['views']/1e4:.1f} 万</td>
      <td class="num">{r['dur_h']:.2f} 小时</td>
      <td class="num">{r['vph']} 万/时</td>
      <td class="num">{r['likes']/1e4:.1f} 万</td>
      <td class="num">{r['lr']:.2f}%</td>
      <td>{r['chat_note']}</td>
      <td class="kw-cell">{' / '.join(r['words'])}</td>
    </tr>"""
    for r in city_rows_data
)

cover_strip_html = "\n".join(
    f"""<figure class="cover-tile"><img src="{ASSETS_SUB}/cov_{s}.jpg" alt="IShowSpeed 2026 {cities[s]['city_zh']}站直播封面" loading="eager"><figcaption>{cities[s]['city_zh']}</figcaption></figure>"""
    for s in ["shanghai", "hangzhou", "shenzhen", "guangzhou", "gaodang", "chongqing", "hongkong"]
)

HTML = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-69JSVGV3S7"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-69JSVGV3S7');
</script>
<!-- Microsoft Clarity -->
<script type="text/javascript">
  (function(c,l,a,r,i,t,y){{
    c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};
    t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
    y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
  }})(window, document, "clarity", "script", "zch9k1myou");
</script>

<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>甲亢哥（IShowSpeed）2026 中国行 7 城直播数据实证研究 | Yap-driven</title>
<meta name="description" content="基于 IShowSpeed 2026 年 12 月中国行 7 城 29.8 小时、5589.1 万播放、70.9 万点赞与 45.4 万条全程实时聊天数据，拆解各城回放热峰、高频热词、翻车槽点与数据局限性。">
<meta name="keywords" content="IShowSpeed中国行,甲亢哥中国行2026,IShowSpeed数据复盘,甲亢哥杭州,甲亢哥上海,甲亢哥深圳,甲亢哥贵州高荡,YouTube直播数据分析,海外网红中国行">
<meta name="robots" content="index,follow">
<link rel="canonical" href="https://yap-driven.com/ishowspeed-china-2026-research.html">
<link rel="icon" type="image/svg+xml" href="/favicon.svg?v=20260924yd">
<link rel="icon" type="image/png" href="/favicon.png?v=20260924yd">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=20260924yd">

<meta property="og:type" content="article">
<meta property="og:site_name" content="Yap-driven">
<meta property="og:title" content="甲亢哥（IShowSpeed）2026 中国行 7 城直播数据实证研究">
<meta property="og:description" content="7 城 29.8 小时直播、5589.1 万播放、21 帧原生高清回放热峰与 45.4 万条实时聊天实测拆解，附完整方法论与数据局限性说明。">
<meta property="og:url" content="https://yap-driven.com/ishowspeed-china-2026-research.html">
<meta property="og:image" content="https://yap-driven.com/{ASSETS_SUB}/og-cover.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="甲亢哥 2026 中国行 7 城直播数据实证研究">
<meta name="twitter:description" content="5589.1 万播放、29.8 小时、21 帧原生高清热峰交互联系表与 7 城对比实证。">
<meta name="twitter:image" content="https://yap-driven.com/{ASSETS_SUB}/og-cover.jpg">

<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;700&family=Noto+Sans+SC:wght@400;500;700;900&display=swap" rel="stylesheet">

<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@graph": [
    {{
      "@type": "Article",
      "headline": "甲亢哥（IShowSpeed）2026 中国行 7 城直播数据实证研究",
      "description": "基于 2026 年 12 月 7 日至 18 日 7 场公开 YouTube 直播回放数据，对总播放、点赞率、单场回放热度曲线、实时聊天与高赞评论进行实证拆解。",
      "datePublished": "2026-12-21",
      "dateModified": "2026-12-21",
      "inLanguage": "zh-CN",
      "author": {{ "@type": "Organization", "name": "Yap-driven", "url": "https://yap-driven.com/" }},
      "publisher": {{ "@type": "Organization", "name": "Yap-driven", "url": "https://yap-driven.com/" }},
      "image": "https://yap-driven.com/{ASSETS_SUB}/og-cover.jpg",
      "mainEntityOfPage": "https://yap-driven.com/ishowspeed-china-2026-research.html"
    }},
    {{
      "@type": "Dataset",
      "name": "IShowSpeed 2026 China Tour 7-City Livestream Public Metrics",
      "description": "Public YouTube replay metrics (views, likes, duration, native replay heatmaps for 6 cities, full live chat for Hangzhou/Guangzhou/Gaodang, and top ~400 comments per city) snapshotted on 2026-12-20.",
      "temporalCoverage": "2026-12-07/2026-12-20",
      "url": "https://github.com/Bruce-N-Meow/ishowspeed-china-2026-research",
      "license": "https://opensource.org/licenses/MIT"
    }},
    {{
      "@type": "FAQPage",
      "mainEntity": [
        {{
          "@type": "Question",
          "name": "这组 IShowSpeed 中国行数据的统计截止时间是什么时候？",
          "acceptedAnswer": {{
            "@type": "Answer",
            "text": "全部 7 场直播的公开播放与点赞数据快照截至 2026 年 12 月 20 日。上海（12/07）与杭州（12/08）已发酵近两周，而重庆（12/16）与香港（12/18）仅播完 2 至 5 天，总播放量仍在自然增长中。"
          }}
        }},
        {{
          "@type": "Question",
          "name": "为什么香港站没有原生回放热度曲线？评论区热词 deleted/cut 是什么意思？",
          "acceptedAnswer": {{
            "@type": "Answer",
            "text": "核查香港站高赞评论发现，该场回放上线初期一度缺失约 60% 至 70% 的前半段内容，大批观众在评论区追问是否被删，随后完整 4.4 小时回放已恢复。截至 2026 年 12 月 21 日，YouTube 尚未为该场放出原生 Most Replayed 曲线，实时聊天回放也不可用。"
          }}
        }},
        {{
          "@type": "Question",
          "name": "贵州高荡 1 小时时均播放 284 万/时，说明短直播比长直播更好吗？",
          "acceptedAnswer": {{
            "@type": "Answer",
            "text": "不能直接这么推论。高荡仅播 1.02 小时，总播放 290.9 万为 7 城最低，时均指标存在小分母放大效应。杭州（5.2 小时、1310.2 万播）与上海（5.67 小时、1155 万播）同样在长直播中维持高观看量，商业化仍需结合总观看时长与并发曲线评估。"
          }}
        }}
      ]
    }}
  ]
}}
</script>

<style>
:root {{
  --ground: #F5F6FA;
  --surface: #FFFFFF;
  --band: #4A5492;
  --band-deep: #374077;
  --ink: #111524;
  --ink-soft: #4F566B;
  --accent: #D9FD51;
  --curve: #E32946;
  --line: rgba(17, 21, 36, 0.12);
  --step-small: clamp(0.8125rem, 0.79rem + 0.1vw, 0.875rem);
  --step-body: clamp(1rem, 0.96rem + 0.2vw, 1.0625rem);
  --step-lead: clamp(1.2rem, 1.08rem + 0.5vw, 1.45rem);
  --step-head: clamp(1.85rem, 1.35rem + 2.2vw, 3.2rem);
  --step-hero: clamp(2.4rem, 1.6rem + 4.2vw, 4.75rem);
  --pad-x: clamp(18px, 3vw, 44px);
}}
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
html {{ scroll-behavior: smooth; }}
body {{
  font-family: 'Hanken Grotesk', 'Noto Sans SC', -apple-system, BlinkMacSystemFont, sans-serif;
  background: var(--ground);
  color: var(--ink);
  font-size: var(--step-body);
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
}}
img {{ display: block; max-width: 100%; height: auto; }}
a {{ color: inherit; text-decoration: none; }}

.wrap {{ max-width: 1360px; margin: 0 auto; padding: 0 var(--pad-x); }}

/* Top minimal nav */
.topbar {{
  display: flex; align-items: center; justify-content: space-between; gap: 16px;
  padding: 18px var(--pad-x); max-width: 1360px; margin: 0 auto;
  font-size: var(--step-small); color: var(--ink-soft);
}}
.topbar .brand {{ font-weight: 700; color: var(--ink); white-space: nowrap; flex-shrink: 0; }}
.topbar nav {{ display: flex; gap: 20px; flex-wrap: wrap; }}
.topbar nav a:hover {{ color: var(--band); }}

/* Hero: Contact sheet opens on the first screen */
.hero {{ padding: 28px 0 44px; }}
.hero-meta {{
  display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px;
  font-size: var(--step-small); color: var(--ink-soft); margin-bottom: 24px;
}}
.hero-meta strong {{ display: block; color: var(--ink); font-weight: 500; }}
.hero h1 {{
  font-size: var(--step-hero); font-weight: 500; line-height: 1.02;
  letter-spacing: -0.04em; max-width: 18ch; margin-bottom: 20px;
}}
.hero-sub-row {{
  display: flex; align-items: flex-end; justify-content: space-between; gap: 24px;
  flex-wrap: wrap; margin-bottom: 28px;
}}
.hero-lead {{ font-size: var(--step-lead); color: var(--ink-soft); max-width: 58ch; line-height: 1.45; }}
.cta-btn {{
  display: inline-flex; align-items: center; gap: 8px;
  background: var(--band); color: var(--accent); font-weight: 700;
  font-size: var(--step-small); padding: 12px 22px; border-radius: 6px;
  transition: transform .18s ease, background .18s ease;
}}
.cta-btn:hover {{ background: var(--band-deep); transform: translateY(-1px); }}

/* 7-cover immediate contact strip in hero with shutter reveal */
.cover-strip {{
  display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 8px;
}}
.cover-tile {{ overflow: hidden; }}
.cover-tile img {{
  width: 100%; aspect-ratio: 16/10; object-fit: cover; border-radius: 4px;
  clip-path: inset(0 0 0 0);
  animation: shutter 1s cubic-bezier(.22,1,.36,1) both;
}}
@keyframes shutter {{
  from {{ clip-path: inset(0 0 100% 0); transform: scale(1.08); }}
  to {{ clip-path: inset(0 0 0 0); transform: scale(1); }}
}}
.cover-tile figcaption {{
  font-size: 13px; color: var(--ink-soft); margin-top: 6px;
}}

/* Section 1: Quiet figure lines */
.stats-band {{ background: var(--band); color: #FFFFFF; padding: 56px 0; }}
.stats-band h2 {{ font-size: var(--step-head); font-weight: 500; letter-spacing: -0.03em; margin-bottom: 32px; max-width: 24ch; line-height: 1.12; }}
.stat-grid {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 24px; }}
.stat-item .val {{ font-size: clamp(2rem, 1.4rem + 2.4vw, 3.3rem); font-weight: 500; color: var(--accent); line-height: 1.05; letter-spacing: -0.03em; }}
.stat-item .lbl {{ font-size: var(--step-small); color: rgba(255,255,255,.82); margin-top: 8px; }}

/* Section 2: Interactive Contact Sheet & Waveform Inspector */
.sheet-sec {{ padding: 72px 0; }}
.sec-head {{ display: flex; align-items: baseline; justify-content: space-between; gap: 20px; flex-wrap: wrap; margin-bottom: 24px; }}
.sec-head h2 {{ font-size: var(--step-head); font-weight: 500; letter-spacing: -0.03em; line-height: 1.1; }}
.sec-head p {{ font-size: var(--step-small); color: var(--ink-soft); max-width: 50ch; }}

.city-tabs {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 20px; }}
.city-tab {{
  background: var(--surface); color: var(--ink); border: 1px solid var(--line);
  border-radius: 6px; padding: 8px 15px; font-size: var(--step-small); font-weight: 500;
  cursor: pointer; transition: background .15s ease, color .15s ease;
}}
.city-tab.active {{ background: var(--band); color: var(--accent); border-color: var(--band); }}

/* Lifted Inspector Stage */
.inspector {{
  display: grid; grid-template-columns: 1.2fr 1fr; gap: 28px;
  background: var(--surface); border: 1px solid var(--line); border-radius: 6px;
  padding: 20px; margin-bottom: 20px; align-items: start;
}}
.insp-img {{ width: 100%; aspect-ratio: 16/9; object-fit: cover; border-radius: 4px; background: #141824; }}
.insp-wave {{ margin-top: 12px; }}
.insp-wave-lbl {{ font-size: 13px; color: var(--ink-soft); margin-bottom: 6px; display: flex; justify-content: space-between; }}
.insp-info h3 {{ font-size: clamp(1.35rem, 1.1rem + 0.8vw, 1.8rem); font-weight: 500; line-height: 1.25; margin-bottom: 10px; }}
.insp-meta {{ font-size: var(--step-small); color: var(--band); font-weight: 700; margin-bottom: 8px; }}
.insp-desc {{ color: var(--ink-soft); margin-bottom: 14px; }}
.insp-quotes {{ display: flex; flex-direction: column; gap: 8px; margin-bottom: 16px; }}
.iq {{ background: var(--ground); padding: 9px 12px; border-radius: 4px; font-size: var(--step-small); }}
.iq b {{ display: block; color: var(--ink); font-weight: 500; }}
.iq span {{ color: var(--ink-soft); }}
.yt-jump {{
  display: inline-flex; align-items: center; gap: 6px;
  background: var(--ink); color: #FFFFFF; font-size: var(--step-small); font-weight: 500;
  padding: 9px 16px; border-radius: 6px;
}}
.yt-jump:hover {{ background: var(--band); color: var(--accent); }}

/* Dense Contact Sheet Grid */
.cs-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(195px, 1fr)); gap: 10px; }}
.cs-tile {{
  background: var(--surface); border: 1px solid var(--line); border-radius: 4px;
  overflow: hidden; cursor: pointer; transition: border-color .15s ease, transform .15s ease;
  text-align: left; padding: 0;
}}
.cs-tile:hover {{ transform: translateY(-2px); border-color: var(--band); }}
.cs-tile.active {{ border: 2px solid var(--band); }}
.cs-tile img {{ width: 100%; aspect-ratio: 16/9; object-fit: cover; }}
.cs-tile .ct-meta {{ padding: 8px 10px; font-size: 13px; line-height: 1.35; }}
.cs-tile .ct-city {{ color: var(--band); font-weight: 700; margin-right: 4px; }}
.cs-tile .ct-tit {{ color: var(--ink); display: block; margin-top: 2px; }}

/* Section 3: Data Table & 3 Findings */
.table-sec {{ padding: 72px 0; background: var(--surface); }}
.table-wrap {{ overflow-x: auto; margin-top: 24px; }}
table {{ width: 100%; border-collapse: collapse; font-size: var(--step-small); min-width: 780px; }}
th, td {{ text-align: left; padding: 13px 12px; border-bottom: 1px solid var(--line); }}
th {{ font-weight: 500; color: var(--ink-soft); }}
td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
td.kw-cell {{ color: var(--ink-soft); max-width: 260px; }}

.findings {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px; margin-top: 40px; }}
.finding h3 {{ font-size: 1.15rem; font-weight: 700; margin-bottom: 8px; line-height: 1.35; }}
.finding p {{ font-size: var(--step-small); color: var(--ink-soft); line-height: 1.65; }}

/* Section 4: Recommendations (Two-ended rows, narrow column) */
.advice-sec {{ padding: 72px 0; }}
.advice-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 40px; margin-top: 28px; }}
.advice-col h3 {{ font-size: 1.25rem; font-weight: 700; margin-bottom: 18px; color: var(--band); }}
.adv-row {{ padding: 16px 0; border-top: 1px solid var(--line); }}
.adv-row strong {{ display: block; font-size: var(--step-body); margin-bottom: 6px; }}
.adv-row p {{ font-size: var(--step-small); color: var(--ink-soft); line-height: 1.65; }}

/* Section 5: Limitations & FAQ */
.faq-sec {{ padding: 72px 0; background: var(--surface); }}
.faq-list {{ max-width: 760px; margin-top: 28px; display: flex; flex-direction: column; gap: 28px; }}
.faq-item h3 {{ font-size: 1.15rem; font-weight: 700; margin-bottom: 8px; }}
.faq-item p {{ color: var(--ink-soft); line-height: 1.7; }}

/* Footer: A single quiet line */
footer {{ padding: 56px 0 32px; font-size: var(--step-small); color: var(--ink-soft); }}
.foot-inner {{ display: flex; justify-content: space-between; gap: 16px; flex-wrap: wrap; }}
.foot-links {{ display: flex; gap: 20px; flex-wrap: wrap; color: var(--ink); }}
.foot-links a:hover {{ color: var(--band); }}

@media (max-width: 960px) {{
  .hero-meta, .stat-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .cover-strip {{ grid-template-columns: repeat(4, minmax(0, 1fr)); }}
  .inspector, .findings, .advice-grid {{ grid-template-columns: 1fr; }}
}}
@media (max-width: 560px) {{
  .cover-strip {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .cs-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
}}
</style>
</head>
<body>

<header class="topbar">
  <a href="/" class="brand">Yap-driven</a>
  <nav aria-label="Primary">
    <a href="#contact-sheet">交互联系表</a>
    <a href="#city-table">7 城数据</a>
    <a href="#recommendations">复盘建议</a>
    <a href="#limitations">数据局限</a>
    <a href="https://github.com/Bruce-N-Meow/ishowspeed-china-2026-research" target="_blank" rel="noopener">GitHub 数据仓库</a>
  </nav>
</header>

<main>
  <section class="hero">
    <div class="wrap">
      <div class="hero-meta">
        <div><strong>研究对象</strong>IShowSpeed 2026 中国行 7 城直播</div>
        <div><strong>统计区间</strong>2026-12-07 至 2026-12-20 快照</div>
        <div><strong>原始样本</strong>29.8 小时 · 45.4 万条全程聊天</div>
        <div><strong>开源归档</strong><a href="https://github.com/Bruce-N-Meow/ishowspeed-china-2026-research" target="_blank" rel="noopener" style="text-decoration:underline">GitHub 可复现脚本与底表</a></div>
      </div>
      <h1>甲亢哥中国行 7 城直播数据实证</h1>
      <div class="hero-sub-row">
        <p class="hero-lead">从 5589.1 万次公开回放、6 城原生重播热度曲线与 45.4 万条实时聊天里，定位观众真正反复回看的 21 个高光与争议瞬间。</p>
        <a href="#contact-sheet" class="cta-btn">打开 21 帧交互联系表</a>
      </div>
      <div class="cover-strip">
        {cover_strip_html}
      </div>
    </div>
  </section>

  <section class="stats-band" aria-label="核心公开指标">
    <div class="wrap">
      <h2>七场公开回放的总盘面，截至 2026 年 12 月 20 日</h2>
      <div class="stat-grid">
        <div class="stat-item"><div class="val">{total_views/1e4:.1f}万</div><div class="lbl">7 场累计公开播放</div></div>
        <div class="stat-item"><div class="val">{total_dur_h:.1f}小时</div><div class="lbl">7 城直播总时长</div></div>
        <div class="stat-item"><div class="val">{total_likes/1e4:.1f}万</div><div class="lbl">7 场累计公开点赞</div></div>
        <div class="stat-item"><div class="val">{avg_lr:.2f}%</div><div class="lbl">7 场整体点赞率</div></div>
      </div>
    </div>
  </section>

  <section class="sheet-sec" id="contact-sheet">
    <div class="wrap">
      <div class="sec-head">
        <h2>21 帧回放联系表与波形检视器</h2>
        <p>按城市筛选或点击任意高清原片帧，查看它落在单场回放曲线上的具体位置、对应实时聊天原声与 YouTube 精确空降链接。</p>
      </div>

      <div class="city-tabs" id="cityTabs" role="tablist"></div>

      <div class="inspector" id="inspector" aria-live="polite">
        <div>
          <img class="insp-img" id="inspImg" src="{ASSETS_SUB}/guangzhou_12480.jpg" alt="选中的直播高光画面">
          <div class="insp-wave" id="inspWave"></div>
        </div>
        <div class="insp-info">
          <div class="insp-meta" id="inspMeta"></div>
          <h3 id="inspTitle"></h3>
          <p class="insp-desc" id="inspDesc"></p>
          <div class="insp-quotes" id="inspQuotes"></div>
          <a class="yt-jump" id="inspYt" href="#" target="_blank" rel="noopener">跳转 YouTube 对应时间点</a>
        </div>
      </div>

      <div class="cs-grid" id="csGrid"></div>
    </div>
  </section>

  <section class="table-sec" id="city-table">
    <div class="wrap">
      <div class="sec-head">
        <h2>7 城公开数据总表与清洗后高频热词</h2>
        <p>热词已剔除各城自指地名与英文虚词，并合并了复数及固定词组。聊天室与评论区来源分开标注，不混算。</p>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>城市</th>
              <th class="num">总播放</th>
              <th class="num">直播时长</th>
              <th class="num">时均播放</th>
              <th class="num">总点赞</th>
              <th class="num">点赞率</th>
              <th>互动数据口径</th>
              <th>清洗后 Top 5 热词</th>
            </tr>
          </thead>
          <tbody>
            {table_rows_html}
          </tbody>
        </table>
      </div>

      <div class="findings">
        <article class="finding">
          <h3>三个榜单的第一名各不相同</h3>
          <p>杭州拿到总播放第一（1310.2 万），上海拿到点赞率第一（1.55%），仅播 1.02 小时的贵州高荡拿到时均播放第一（284 万/时）。单一指标无法概括一场直播的成败。</p>
        </article>
        <article class="finding">
          <h3>头部三城占去近六成总播放</h3>
          <p>杭州、上海、深圳三场合计贡献 7 城总播放的 59.2%。不过重庆（12/16）与香港（12/18）距抓取快照仅 2 至 5 天，总播放仍在自然涨播期，早期与晚期场次存在明显时间差。</p>
        </article>
        <article class="finding">
          <h3>高流量场次普遍稀释点赞率</h3>
          <p>总播最高的杭州点赞率为 1.17%，低于上海的 1.55% 与贵州高荡的 1.43%；广州则以 0.99% 垫底。围观人数越多，路人占比越高，单位播放的点赞意愿随之被摊薄。</p>
        </article>
      </div>
    </div>
  </section>

  <section class="advice-sec" id="recommendations">
    <div class="wrap">
      <div class="sec-head">
        <h2>写给制作团队与本地合作方的复盘建议</h2>
        <p>基于 21 帧高光与吐槽实证，区分流量效率与商业现实，给出可直接落地的操作边界。</p>
      </div>
      <div class="advice-grid">
        <div class="advice-col">
          <h3>给甲亢哥（IShowSpeed）及制作团队</h3>
          <div class="adv-row">
            <strong>保留长直播体量，改做章节化密度管理</strong>
            <p>高荡 1 小时的高时均不能直接推出“短播更优”，因为杭州（5.2 小时）和上海（5.7 小时）同样撑住了高观看量，且长直播决定总观看时长与切片素材池。更稳的做法是把长播拆成 3 至 4 个 90 到 120 分钟的强任务章节，在低谷段用备用互动顶上。</p>
          </div>
          <div class="adv-row">
            <strong>把商业合作产品化，守住临场否决权</strong>
            <p>杭州两处集中被刷 SKIP 与 pranked 的片段（夜游硬推新歌、多米诺魔术穿帮），共同点是强行打断节奏的预设环节。合同应只设安全与品牌红线，合作环节只收有明确规则、允许失败和吐槽的真实挑战。</p>
          </div>
          <div class="adv-row">
            <strong>把版权与隐私合规前置到开机前</strong>
            <p>香港站回放上线初期一度缺失 60% 至 70% 内容，虽然后续恢复了完整视频，但原生回放曲线与实时聊天回放仍未同步恢复。提前清音乐版权、配合短延迟与本地双录备份，能减少事后被动处理带来的长尾损失。</p>
          </div>
        </div>
        <div class="advice-col">
          <h3>给中国城市文旅、品牌与本地接待方</h3>
          <div class="adv-row">
            <strong>交付“可输赢的场景包”，别交领导接待流程</strong>
            <p>海外观众在深圳刷屏 robot、tech、future，在杭州认出 HTX Studio，因为机器人赛跑和喊饿垃圾桶都是可玩、可验证的真实互动。把合作验收从“口播了几分钟”改成“切片播放、完播率与搜索增量”，双方才不会互相折磨。</p>
          </div>
          <div class="adv-row">
            <strong>把看点留在“可控的狼狈”，兜死人身安全底线</strong>
            <p>大妈不运球篮球、写字翻车、街头漂移卡壳属于丢面子不丢安全的喜剧失控；石阶抬轿负重打滑则存在滚落受伤风险。真要做高张力民俗体验，应通过轻量化道具、平地短距离与专人托底留住节目效果，不拿安全赌运气。</p>
          </div>
          <div class="adv-row">
            <strong>把东南亚热词当作二创测试信号，先验再投</strong>
            <p>上海、杭州、广州三城高频出现 indonesia，说明东南亚粉丝讨论活跃，但聊天词频不等于后台真实地理观看占比。建议先用英文加印尼语字幕做小批量切片测试，验证点击与留存后再决定是否追加投放。</p>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="faq-sec" id="limitations">
    <div class="wrap">
      <div class="sec-head">
        <h2>方法论与数据局限性（必读）</h2>
        <p>所有数字来自 2026-12-20 公开快照与本地落盘原始文件，以下边界直接影响结论解读范围。</p>
      </div>
      <div class="faq-list">
        <div class="faq-item">
          <h3>为什么不能直接拿总播放量给 7 座城市排座次？</h3>
          <p>本次抓取快照截至 2026 年 12 月 20 日。最早播出的上海（12/07）和杭州（12/08）已有约两周长尾发酵，而重庆（12/16）和香港（12/18）仅播完 2 至 5 天，存在明显的右删失时间差，后两场的总播放后续仍会继续上涨。</p>
        </div>
        <div class="faq-item">
          <h3>公开播放量能代表真实观看时长或商业收入吗？</h3>
          <p>不能。外部抓取拿不到 YouTube 后台的并发峰值（CCV）、平均观看时长、独立观众数与地区 RPM。用总播放除以时长得到的“时均播放”只是粗略代理指标，1.02 小时短播的高荡天然更容易得到高比值。</p>
        </div>
        <div class="faq-item">
          <h3>为什么只有 3 城是直播聊天室，另外 4 城是视频评论区？</h3>
          <p>YouTube 仅对杭州（264,201 条）、广州（153,861 条）与贵州高荡（36,286 条）提供了 100% 完整的 Live Chat 回放轨道。上海、深圳、重庆无此轨道，香港仅保留了早期抓到的前 79 分钟（39,532 条），因此这 4 城的热词取自视频下方按点赞排序的前 394 至 400 条高赞评论（约占各场总评论的 11% 至 33%），代表头部舆论而非全量评论词频。</p>
        </div>
        <div class="faq-item">
          <h3>为什么香港站没有原生回放热度曲线？</h3>
          <p>核查香港站高赞评论区发现，该场直播结束后回放一度缺失约 60% 至 70% 的前半段内容，大批观众在评论区追问是否被删（最高赞 430 赞评论随后补充 Edit: now it is fixed，证实完整 4.4 小时视频已恢复）。截至 12 月 21 日实测，YouTube 仍未放出该场的原生 Most Replayed 曲线。</p>
        </div>
        <div class="faq-item">
          <h3>为什么本页不拿回放热度数值直接跨城排名题材？</h3>
          <p>YouTube 原生回放热度在每条视频内部独立按 0 至 1 归一化，只说明“同一场直播里哪几分钟相对最常被回看”。不同城市视频长度与基线不同，跨城直接取均值会失真，因此本页只做单场内峰值定位，不做跨城热度均值排行。</p>
        </div>
      </div>
    </div>
  </section>
</main>

<footer>
  <div class="wrap foot-inner">
    <div>Yap-driven 公开研究归档 · 数据快照 2026-12-20 · 基于实抓公开回放，无虚构样本</div>
    <div class="foot-links">
      <a href="/">返回 Yap-driven 首页</a>
      <a href="/sitemap.html">站点地图</a>
      <a href="https://github.com/Bruce-N-Meow/ishowspeed-china-2026-research" target="_blank" rel="noopener">GitHub 开源数据与脚本</a>
    </div>
  </div>
</footer>

<script>
const FRAMES_DATA = {json.dumps(frames_payload, ensure_ascii=False, separators=(",", ":"))};
const WAVE_DATA = {json.dumps(wave_data, ensure_ascii=False, separators=(",", ":"))};

const fmtCN = s => {{
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60);
  return h > 0 ? `第${{h}}时${{String(m).padStart(2, '0')}}分` : `第${{m}}分`;
}};

const cityOptions = [
  ['all', '全部 7 城 (21)'],
  ['shanghai', '上海'],
  ['hangzhou', '杭州'],
  ['shenzhen', '深圳'],
  ['guangzhou', '广州'],
  ['gaodang', '贵州高荡'],
  ['chongqing', '重庆'],
  ['hongkong', '香港']
];

let activeCity = 'all';
let activeId = 'guangzhou_12480';

function renderTabs() {{
  document.getElementById('cityTabs').innerHTML = cityOptions.map(([k, lbl]) =>
    `<button type="button" class="city-tab ${{k === activeCity ? 'active' : ''}}" data-c="${{k}}">${{lbl}}</button>`
  ).join('');
  document.querySelectorAll('.city-tab').forEach(btn => {{
    btn.onclick = () => {{
      activeCity = btn.dataset.c;
      renderTabs();
      const vis = visibleFrames();
      if (vis.length && !vis.some(f => f.id === activeId)) activeId = vis[0].id;
      renderGrid();
      renderInspector();
    }};
  }});
}}

function visibleFrames() {{
  return activeCity === 'all' ? FRAMES_DATA : FRAMES_DATA.filter(f => f.slug === activeCity);
}}

function waveSVG(slug, sec) {{
  const w = WAVE_DATA[slug];
  if (!w || !w.pts || !w.pts.length) {{
    return `<div class="insp-wave-lbl"><span>香港站暂未放出 YouTube 原生回放曲线，仅据前 79 分钟实时聊天标注</span></div>`;
  }}
  const W = 520, H = 46, px = 4, py = 5;
  const pts = w.pts.map(([fx, fy]) => `${{(px + (W - px * 2) * fx).toFixed(1)}},${{((H - py) - (H - py * 2) * fy).toFixed(1)}}`);
  const fx = Math.min(1, Math.max(0, (sec - w.min_s) / Math.max(1, w.max_s - w.min_s)));
  let best = w.pts[0], bd = 9;
  for (const p of w.pts) {{ const d = Math.abs(p[0] - fx); if (d < bd) {{ bd = d; best = p; }} }}
  const dx = (px + (W - px * 2) * fx).toFixed(1);
  const dy = ((H - py) - (H - py * 2) * best[1]).toFixed(1);
  return `<div class="insp-wave-lbl"><span>单场原生回放热度曲线（黄点为当前画面位置）</span><span>${{fmtCN(sec)}}</span></div>
    <svg viewBox="0 0 ${{W}} ${{H}}" width="100%" height="46" preserveAspectRatio="none" style="display:block;background:#111524;border-radius:4px">
      <polyline points="${{pts.join(' ')}}" fill="none" stroke="#E32946" stroke-width="2" stroke-linejoin="round"/>
      <circle cx="${{dx}}" cy="${{dy}}" r="4.5" fill="#D9FD51" stroke="#111524" stroke-width="1.5"/>
    </svg>`;
}}

function renderInspector() {{
  const f = FRAMES_DATA.find(x => x.id === activeId) || FRAMES_DATA[0];
  if (!f) return;
  document.getElementById('inspImg').src = f.img;
  document.getElementById('inspImg').alt = `${{f.city}} ${{f.title}}`;
  document.getElementById('inspMeta').textContent = `${{f.city}} · ${{fmtCN(f.sec)}} · ${{f.src}}`;
  document.getElementById('inspTitle').textContent = f.title;
  document.getElementById('inspDesc').textContent = f.desc;
  document.getElementById('inspWave').innerHTML = waveSVG(f.slug, f.sec);
  document.getElementById('inspQuotes').innerHTML = f.quotes.length
    ? f.quotes.map(q => `<div class="iq"><b>“${{q.en}}”</b><span>${{q.zh}}</span></div>`).join('')
    : `<div class="iq"><span>该瞬间主要以原生回放热度峰定位，点击下方按钮可直接跳转原片查看完整现场。</span></div>`;
  const yt = document.getElementById('inspYt');
  yt.href = f.yt || '#';
}}

function renderGrid() {{
  const vis = visibleFrames();
  document.getElementById('csGrid').innerHTML = vis.map(f => `
    <button type="button" class="cs-tile ${{f.id === activeId ? 'active' : ''}}" data-id="${{f.id}}">
      <img src="${{f.img}}" alt="${{f.city}} ${{f.title}}" loading="lazy">
      <div class="ct-meta">
        <span class="ct-city">${{f.city}}</span><span>${{fmtCN(f.sec)}}</span>
        <span class="ct-tit">${{f.title}}</span>
      </div>
    </button>`).join('');
  document.querySelectorAll('.cs-tile').forEach(btn => {{
    btn.onclick = () => {{
      activeId = btn.dataset.id;
      renderGrid();
      renderInspector();
      document.getElementById('inspector').scrollIntoView({{ behavior: 'smooth', block: 'nearest' }});
    }};
  }});
}}

renderTabs();
renderGrid();
renderInspector();
</script>
</body>
</html>
"""

for dst in (LOCAL_SITE / "ishowspeed-china-2026-research.html", YAP_DIST / "ishowspeed-china-2026-research.html"):
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(HTML, encoding="utf-8")
    print("WROTE:", dst, f"({dst.stat().st_size:,} bytes)")

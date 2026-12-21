#!/usr/bin/env python3
"""
Step 8: Build bilingual (ZH-CN + EN) SEO-ready editorial research study pages
(ishowspeed-china-2026-research.html & ishowspeed-china-2026-research-en.html)
following the `contact-sheet` direction + /humanizer (humanizer-zh + stop-slop),
and sync assets into both output/site/ and Yap-driven website/yap-driven-dist/.
"""
from __future__ import annotations

import json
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

pk_map = {f"{s}@{int(it['sec'])}": it for s, items in peaks.items() for it in items}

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
        out = base / dst_name
        if not out.exists():
            im.save(out, "JPEG", quality=q, optimize=True)

for slug in cities:
    cp = COVER_SRC / f"{slug}.jpg"
    if cp.exists():
        save_web_jpg(cp, f"cov_{slug}.jpg", max_w=720, q=84)
if (COVER_SRC / "shenzhen.jpg").exists():
    save_web_jpg(COVER_SRC / "shenzhen.jpg", "og-cover.jpg", q=86, fit=(1200, 630))

CITY_EN = {
    "shanghai": "Shanghai",
    "hangzhou": "Hangzhou",
    "shenzhen": "Shenzhen",
    "guangzhou": "Guangzhou",
    "gaodang": "Gaodang Village",
    "chongqing": "Chongqing",
    "hongkong": "Hong Kong",
}

# 21 verified HD frames with bilingual humanized captions & verbatim quotes
# (slug, sec, title_zh, desc_zh, src_zh, title_en, desc_en, src_en, quotes)
SHOWCASE_FRAMES = [
    ("shanghai", 1260,
     "街头黄扇共舞开场", "开播没多久，Speed 凑进街头扇子舞队伍跟着甩扇，这段成了上海站回放最高点。", "视频评论区",
     "Yellow-fan street dance opener", "Twenty minutes in, Speed joins local performers waving yellow fans. That clip hits Shanghai's highest replay peak.", "Top comments", []),
    ("shanghai", 12660,
     "露台挑战飞跃6个人", "露台上 6 个小伙弯腰排成一排，旁边人起哄加油，他助跑准备一次跨过 6 个人。", "视频评论区",
     "Rooftop hurdle over six people", "Six guys bend in a line on a rooftop terrace while the crowd chants. Speed lines up to clear all six in one jump.", "Top comments", []),
    ("hangzhou", 4140,
     "街头偶遇皮卡丘女孩", "在杭州街头撞见戴皮卡丘帽子的女生，聊了几句还被夸中文有进步，皮卡丘随后冲成杭州聊天室第一热词。", "直播聊天室",
     "Street encounter with Pikachu Girl", "Speed runs into a fan wearing a Pikachu hat in Hangzhou. She compliments his Mandarin, and 'pikachu' takes the top spot in Hangzhou's chat.", "Live chat", []),
    ("hangzhou", 6180,
     "皮卡丘女孩走散，聊天室急疯", "Speed 转场走太快，没带上刚认识的皮卡丘女孩，人群一挤，聊天室全屏都在喊他回头找人。", "直播聊天室",
     "Losing Pikachu Girl in the crowd", "Speed moves on without her as the street packs in. Chat floods with messages telling him to turn back.", "Live chat", [
        ("BRING PIKACHU GIRL", "把皮卡丘女孩带回来"),
        ("UNC KIDNAPED PIKACHU", "大叔把皮卡丘拐跑了"),
        ("you lost pikachu brooo", "兄弟你把皮卡丘弄丢了"),
    ]),
    ("hangzhou", 6600,
     "垃圾桶机器人喊“我饿了”", "DIY 博主搬出会自己走、会喊“我饿了”的垃圾桶机器人，海外观众一眼认出何同学工作室。", "直播聊天室",
     "Talking trash-can robot at HTX Studio", "A local DIY creator rolls out a walking trash can that begs for garbage. Viewers spot HTX Studio within seconds.", "Live chat", [
        ("YOOO ITS HTX STUDIOOO", "哟，是何同学工作室"),
        ("its hungry, and it needs garbage", "它饿了，得喂它垃圾"),
        ("w** is bro doing", "这哥们到底在搞啥"),
    ]),
    ("hangzhou", 6900,
     "多米诺魔术当场被识破", "多米诺骨牌表演穿帮，推倒一排却纹丝不动，观众很快盯上底座机关，满屏刷起了吐槽。", "直播聊天室",
     "Domino trick exposed on camera", "The domino line refuses to fall. Viewers catch the trick base almost right away and start calling it out.", "Live chat", [
        ("bro speed u got pranked", "兄弟，你被整蛊了"),
        ("look at the bottom of the dominoes LOOOL", "看骨牌底下，笑死"),
        ("SKIP", "跳过"),
    ]),
    ("hangzhou", 17160,
     "中式大婚红袍仪式", "Speed 套上大红中式喜服走传统婚俗流程，现场起哄声没停过，聊天室一屏接一屏围观。", "直播聊天室",
     "Traditional red-robe wedding ceremony", "Speed puts on red Chinese wedding robes and walks through a mock ceremony while bystanders cheer.", "Live chat", []),
    ("hangzhou", 18360,
     "现场硬推新歌，观众刷跳过", "夜游半路有歌手上来推新歌，打断原本节奏，聊天室迅速刷起一排排跳过。", "直播聊天室",
     "Unplanned song promo draws SKIP spam", "A singer interrupts the night walk to plug a new track. Live chat reacts with walls of 'SKIP'.", "Live chat", [
        ("skip pls", "求跳过"),
        ("BRUHH SKIPPP", "兄弟快进啊"),
        ("not a great timing", "这时机不太对吧"),
    ]),
    ("shenzhen", 2100,
     "和人形机器人比跳高", "深圳科技馆里，Speed 站在弹跳测试墙前跟人形机器人比起跳，顺手摆出招牌庆祝动作。", "视频评论区",
     "High-jump match with a humanoid robot", "Inside a Shenzhen tech hall, Speed tests his vertical next to a humanoid robot and hits his signature celebration.", "Top comments", []),
    ("shenzhen", 5400,
     "户外赛道和机器人赛跑", "户外短跑赛道上跟人形机器人并排起跑，成了深圳站除跳高外回放最密的片段。", "视频评论区",
     "Outdoor sprint against a robot", "Speed races a humanoid robot on an outdoor track, pulling Shenzhen's second biggest replay spike.", "Top comments", []),
    ("guangzhou", 3000,
     "街头被递烟，当场拒绝", "广州街头互动时有人递来一根烟，Speed 摆手拒掉，聊天室一边倒给递烟的人差评。", "直播聊天室",
     "Turning down a cigarette on the street", "A bystander hands Speed a cigarette in Guangzhou. He waves it off, and chat piles on the smoker.", "Live chat", [
        ("no smoke", "不抽烟"),
        ("L smoker", "给递烟的差评"),
        ("they really tried to get my mans to smoke", "真使劲想让我兄弟抽上一口"),
    ]),
    ("guangzhou", 6360,
     "街头画师两分钟速写Speed", "广州街头画师两分钟画出肖像速写，聊天室先吐槽像乱涂，看清成画后立刻改口狂夸。", "直播聊天室",
     "Two-minute street portrait turnaround", "A Guangzhou street artist sketches Speed in two minutes. Chat calls it a scribble at first, then flips to praise.", "Live chat", [
        ("i thought it was a scribble", "我还以为他在乱涂"),
        ("w art actually nvm", "等等这画居然还行，收回刚才的话"),
        ("16中美术老师", "观众调侃：十六中美术老师"),
    ]),
    ("guangzhou", 7380,
     "开车半天在KFC见兄弟", "赶了半天车，在广州一家肯德基见到穿红围裙的熟人，这一段拿下广州站最高回放峰。", "直播聊天室",
     "KFC reunion after a long drive", "After hours on the road, Speed meets his friend in a red KFC apron. The reunion takes Guangzhou's top replay peak.", "Live chat", []),
    ("guangzhou", 12480,
     "迷你跑车漂移撞后视镜", "在赛道开粉红迷你跑车连着漂移转圈，一不小心把后视镜撞掉了，实时聊天瞬间炸开。", "直播聊天室",
     "Mini supercar drift clips the mirror", "Spinning donuts in a pink mini supercar, Speed knocks off the side mirror and sets off the chat.", "Live chat", [
        ("he brokle the mirror", "他把后视镜撞坏了"),
    ]),
    ("guangzhou", 12660,
     "老板免费送Speed一辆迷你跑车", "试驾完实在喜欢，车行老板当场拍板免费送一辆，观众一边夸老板大方一边替他肉疼。", "直播聊天室",
     "Shop owner gifts him the mini supercar", "Speed falls for the car after the test drive, and the owner hands it over for free. Viewers salute him while joking about the bill.", "Live chat", [
        ("W owner with respect", "尊敬这位老板，格局拉满"),
        ("owner crying inside", "老板表面笑嘻嘻，心里在滴血"),
        ("i wanna buy it too", "我也想买一辆"),
    ]),
    ("gaodang", 1080,
     "石阶抬轿负重险些滑落", "布依古寨石阶抬轿偏沉，竹竿在台阶上打了一下滑，中外观众齐刷小心摔倒。", "直播聊天室",
     "Heavy sedan chair slips on stone steps", "Carrying a sedan chair up stone steps in Gaodang Village, the pole slips under the weight. Chinese and Indonesian viewers shout warnings at once.", "Live chat", [
        ("不能用道具吗？放那么重的东西让他抗", "中文观众吐槽太重"),
        ("mau jatuh wok", "印尼语：差点摔了"),
        ("Fellll", "摔了"),
    ]),
    ("gaodang", 1500,
     "新娘未进门聊天刷亲一个", "古寨迎亲门前，Speed 体验当地婚俗环节，聊天室密集刷屏起哄。", "直播聊天室",
     "Village doorway wedding banter", "Outside a decorated doorway in Gaodang, Speed joins a local wedding custom while chat spams 'kiss'.", "Live chat", []),
    ("gaodang", 3180,
     "古寨大妈篮球不运球", "夜场村级篮球赛打到 24 平，布依族阿姨抱起球直接往前冲，完全不运球，直播间笑翻。", "直播聊天室",
     "No-dribble village basketball game", "Tied 24-24 on an outdoor village court at night, local aunties tuck the ball under their arms and sprint without dribbling.", "Live chat", [
        ("no rule", "根本没规则"),
        ("这么玩太简单了", "中文观众调侃玩法"),
    ]),
    ("chongqing", 13860,
     "Jamal 霓虹街头斗舞", "重庆夜色街头，Jamal 当场跟路人斗舞，围观的人越聚越多，拿下重庆 6 小时直播最高回放峰。", "视频评论区",
     "Jamal's neon street dance battle", "Under Chongqing's night lights, Jamal breaks into a street dance battle that draws the top replay peak of the 6-hour stream.", "Top comments", []),
    ("chongqing", 19740,
     "车内对视一秒笑不停", "转场坐车途中，Speed 跟同行 Coser 对视一秒双双笑到捂脸，成为重庆站第二高回放峰。", "视频评论区",
     "One-second eye contact in the van", "Between stops, Speed and a cosplayer lock eyes for a second and break down laughing. Chongqing's second replay peak.", "Top comments", []),
    ("hongkong", 2340,
     "维港帆船与无人机打赌10秒", "维港帆船上 Speed 对着无人机放话 10 秒内飞不到船头就回舱。注：香港站无原生热力图，按前 79 分钟实时聊天密度标注。", "前79分聊天估算",
     "10-second drone bet on Victoria Harbour", "On a harbour junk boat, Speed bets a drone it has ten seconds to reach the bow. Note: Hong Kong lacks a native heatmap; this peak comes from the first 79 minutes of live chat.", "First 79m chat", []),
]

for slug, sec, *_ in SHOWCASE_FRAMES:
    p_hd = FRAMES_HD / slug / f"{sec}.jpg"
    p_sb = FRAMES_SB / slug / f"{sec}.jpg"
    src = p_hd if p_hd.exists() else p_sb
    save_web_jpg(src, f"{slug}_{sec}.jpg", max_w=960, q=85)

CLEAN_WORDS = {
    "shanghai": ["mandarin", "indonesia", "uncle", "balun", "fluent"],
    "hangzhou": ["pikachu", "kiss", "indonesia", "wedding", "robot"],
    "shenzhen": ["robot", "tech", "future", "US/USA", "mandarin"],
    "guangzhou": ["jamal", "indonesia", "rudy", "messi", "kfc"],
    "gaodang": ["jamal", "wedding", "kiss", "village", "basketball"],
    "chongqing": ["lucy", "jamal", "slipz", "cyberpunk", "dance"],
    "hongkong": ["jamal", "macau", "rudy", "cantonese", "subscribers"],
}

wave_data = {}
for slug, bs in buckets.items():
    valid = [b for b in bs if b.get("heatmap") is not None and b.get("valid") is not False]
    if not valid:
        continue
    max_v = max(float(b["heatmap"]) for b in valid) or 1.0
    min_s, max_s = valid[0]["sec"], max(valid[-1]["sec"], valid[0]["sec"] + 1)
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

total_views = sum(c["views"] for c in cities.values())
total_likes = sum(c["likes"] for c in cities.values())
total_dur_h = sum(c["duration_sec"] for c in cities.values()) / 3600.0
avg_lr = total_likes / total_views * 100.0

SHARED_CSS = """
:root {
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
}
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html { scroll-behavior: smooth; }
body {
  font-family: 'Hanken Grotesk', 'Noto Sans SC', -apple-system, BlinkMacSystemFont, sans-serif;
  background: var(--ground);
  color: var(--ink);
  font-size: var(--step-body);
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
}
img { display: block; max-width: 100%; height: auto; }
a { color: inherit; text-decoration: none; }
.wrap { max-width: 1360px; margin: 0 auto; padding: 0 var(--pad-x); }

.topbar {
  display: flex; align-items: center; justify-content: space-between; gap: 16px;
  padding: 18px var(--pad-x); max-width: 1360px; margin: 0 auto;
  font-size: var(--step-small); color: var(--ink-soft);
}
.topbar .brand { font-weight: 700; color: var(--ink); white-space: nowrap; flex-shrink: 0; }
.topbar nav { display: flex; align-items: center; gap: 18px; flex-wrap: wrap; }
.topbar nav a:hover { color: var(--band); }
.lang-pill {
  display: inline-flex; align-items: center; padding: 4px 10px;
  border: 1px solid var(--line); border-radius: 6px; font-weight: 700;
  color: var(--ink); background: var(--surface); white-space: nowrap;
}
.lang-pill:hover { border-color: var(--band); color: var(--band); }

.hero { padding: 28px 0 44px; }
.hero-meta {
  display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px;
  font-size: var(--step-small); color: var(--ink-soft); margin-bottom: 24px;
}
.hero-meta strong { display: block; color: var(--ink); font-weight: 500; }
.hero h1 {
  font-size: var(--step-hero); font-weight: 500; line-height: 1.04;
  letter-spacing: -0.04em; max-width: 18ch; margin-bottom: 20px;
}
.hero-sub-row {
  display: flex; align-items: flex-end; justify-content: space-between; gap: 24px;
  flex-wrap: wrap; margin-bottom: 28px;
}
.hero-lead { font-size: var(--step-lead); color: var(--ink-soft); max-width: 58ch; line-height: 1.45; }
.cta-btn {
  display: inline-flex; align-items: center; gap: 8px;
  background: var(--band); color: var(--accent); font-weight: 700;
  font-size: var(--step-small); padding: 12px 22px; border-radius: 6px;
  transition: transform .18s ease, background .18s ease;
}
.cta-btn:hover { background: var(--band-deep); transform: translateY(-1px); }

.cover-strip { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 8px; }
.cover-tile { overflow: hidden; }
.cover-tile img {
  width: 100%; aspect-ratio: 16/10; object-fit: cover; border-radius: 4px;
  clip-path: inset(0 0 0 0);
  animation: shutter 1s cubic-bezier(.22,1,.36,1) both;
}
@keyframes shutter {
  from { clip-path: inset(0 0 100% 0); transform: scale(1.08); }
  to { clip-path: inset(0 0 0 0); transform: scale(1); }
}
.cover-tile figcaption { font-size: 13px; color: var(--ink-soft); margin-top: 6px; }

.stats-band { background: var(--band); color: #FFFFFF; padding: 56px 0; }
.stats-band h2 { font-size: var(--step-head); font-weight: 500; letter-spacing: -0.03em; margin-bottom: 32px; max-width: 24ch; line-height: 1.12; }
.stat-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 24px; }
.stat-item .val { font-size: clamp(2rem, 1.4rem + 2.4vw, 3.3rem); font-weight: 500; color: var(--accent); line-height: 1.05; letter-spacing: -0.03em; }
.stat-item .lbl { font-size: var(--step-small); color: rgba(255,255,255,.82); margin-top: 8px; }

.sheet-sec { padding: 72px 0; }
.sec-head { display: flex; align-items: baseline; justify-content: space-between; gap: 20px; flex-wrap: wrap; margin-bottom: 24px; }
.sec-head h2 { font-size: var(--step-head); font-weight: 500; letter-spacing: -0.03em; line-height: 1.1; }
.sec-head p { font-size: var(--step-small); color: var(--ink-soft); max-width: 52ch; }

.city-tabs { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 20px; }
.city-tab {
  background: var(--surface); color: var(--ink); border: 1px solid var(--line);
  border-radius: 6px; padding: 8px 15px; font-size: var(--step-small); font-weight: 500;
  cursor: pointer; transition: background .15s ease, color .15s ease;
}
.city-tab.active { background: var(--band); color: var(--accent); border-color: var(--band); }

.inspector {
  display: grid; grid-template-columns: 1.2fr 1fr; gap: 28px;
  background: var(--surface); border: 1px solid var(--line); border-radius: 6px;
  padding: 20px; margin-bottom: 20px; align-items: start;
}
.insp-img { width: 100%; aspect-ratio: 16/9; object-fit: cover; border-radius: 4px; background: #141824; }
.insp-wave { margin-top: 12px; }
.insp-wave-lbl { font-size: 13px; color: var(--ink-soft); margin-bottom: 6px; display: flex; justify-content: space-between; gap: 8px; }
.insp-info h3 { font-size: clamp(1.35rem, 1.1rem + 0.8vw, 1.8rem); font-weight: 500; line-height: 1.25; margin-bottom: 10px; }
.insp-meta { font-size: var(--step-small); color: var(--band); font-weight: 700; margin-bottom: 8px; }
.insp-desc { color: var(--ink-soft); margin-bottom: 14px; }
.insp-quotes { display: flex; flex-direction: column; gap: 8px; margin-bottom: 16px; }
.iq { background: var(--ground); padding: 9px 12px; border-radius: 4px; font-size: var(--step-small); }
.iq b { display: block; color: var(--ink); font-weight: 500; }
.iq span { color: var(--ink-soft); }
.yt-jump {
  display: inline-flex; align-items: center; gap: 6px;
  background: var(--ink); color: #FFFFFF; font-size: var(--step-small); font-weight: 500;
  padding: 9px 16px; border-radius: 6px;
}
.yt-jump:hover { background: var(--band); color: var(--accent); }

.cs-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(195px, 1fr)); gap: 10px; }
.cs-tile {
  background: var(--surface); border: 1px solid var(--line); border-radius: 4px;
  overflow: hidden; cursor: pointer; transition: border-color .15s ease, transform .15s ease;
  text-align: left; padding: 0;
}
.cs-tile:hover { transform: translateY(-2px); border-color: var(--band); }
.cs-tile.active { border: 2px solid var(--band); }
.cs-tile img { width: 100%; aspect-ratio: 16/9; object-fit: cover; }
.cs-tile .ct-meta { padding: 8px 10px; font-size: 13px; line-height: 1.35; }
.cs-tile .ct-city { color: var(--band); font-weight: 700; margin-right: 4px; }
.cs-tile .ct-tit { color: var(--ink); display: block; margin-top: 2px; }

.table-sec { padding: 72px 0; background: var(--surface); }
.table-wrap { overflow-x: auto; margin-top: 24px; }
table { width: 100%; border-collapse: collapse; font-size: var(--step-small); min-width: 780px; }
th, td { text-align: left; padding: 13px 12px; border-bottom: 1px solid var(--line); }
th { font-weight: 500; color: var(--ink-soft); }
td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
td.kw-cell { color: var(--ink-soft); max-width: 260px; }

.findings { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px; margin-top: 40px; }
.finding h3 { font-size: 1.15rem; font-weight: 700; margin-bottom: 8px; line-height: 1.35; }
.finding p { font-size: var(--step-small); color: var(--ink-soft); line-height: 1.65; }

.advice-sec { padding: 72px 0; }
.advice-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 40px; margin-top: 28px; }
.advice-col h3 { font-size: 1.25rem; font-weight: 700; margin-bottom: 18px; color: var(--band); }
.adv-row { padding: 16px 0; border-top: 1px solid var(--line); }
.adv-row strong { display: block; font-size: var(--step-body); margin-bottom: 6px; }
.adv-row p { font-size: var(--step-small); color: var(--ink-soft); line-height: 1.65; }

.faq-sec { padding: 72px 0; background: var(--surface); }
.faq-list { max-width: 760px; margin-top: 28px; display: flex; flex-direction: column; gap: 28px; }
.faq-item h3 { font-size: 1.15rem; font-weight: 700; margin-bottom: 8px; }
.faq-item p { color: var(--ink-soft); line-height: 1.7; }

footer { padding: 56px 0 32px; font-size: var(--step-small); color: var(--ink-soft); }
.foot-inner { display: flex; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
.foot-links { display: flex; gap: 20px; flex-wrap: wrap; color: var(--ink); }
.foot-links a:hover { color: var(--band); }

@media (max-width: 960px) {
  .hero-meta, .stat-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .cover-strip { grid-template-columns: repeat(4, minmax(0, 1fr)); }
  .inspector, .findings, .advice-grid { grid-template-columns: 1fr; }
}
@media (max-width: 560px) {
  .cover-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .cs-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
"""

def build_page(lang: str) -> str:
    is_en = (lang == "en")
    zh_url = "https://yap-driven.com/ishowspeed-china-2026-research.html"
    en_url = "https://yap-driven.com/ishowspeed-china-2026-research-en.html"
    self_url = en_url if is_en else zh_url

    frames_payload = []
    for slug, sec, t_zh, d_zh, s_zh, t_en, d_en, s_en, quotes in SHOWCASE_FRAMES:
        it = pk_map.get(f"{slug}@{sec}", {})
        frames_payload.append({
            "id": f"{slug}_{sec}",
            "slug": slug,
            "city": CITY_EN[slug] if is_en else cities[slug]["city_zh"],
            "sec": sec,
            "title": t_en if is_en else t_zh,
            "desc": d_en if is_en else d_zh,
            "src": s_en if is_en else s_zh,
            "img": f"{ASSETS_SUB}/{slug}_{sec}.jpg",
            "yt": it.get("youtube_url", ""),
            "hm": round(float(it.get("heatmap", 0)), 3),
            "quotes": [{"en": e, "zh": z} for e, z in quotes],
        })

    order = ["hangzhou", "shanghai", "shenzhen", "guangzhou", "chongqing", "hongkong", "gaodang"]
    table_rows = []
    for slug in order:
        c = cities[slug]
        views = c["views"]
        likes = c["likes"]
        dur_h = c["duration_sec"] / 3600.0
        vph_m = views / dur_h / 1e6
        lr = likes / views * 100.0
        if is_en:
            chat_note = f"{c['chat_messages']:,} (full chat)" if c.get("chat_usable_for_scoring") else (
                "39,532 (first 79m)" if slug == "hongkong" else "No chat replay (top ~400 comments)"
            )
            table_rows.append(
                f"<tr><td><strong>{CITY_EN[slug]}</strong></td>"
                f"<td class='num'>{views/1e6:.2f}M</td>"
                f"<td class='num'>{dur_h:.2f}h</td>"
                f"<td class='num'>{vph_m:.2f}M/h</td>"
                f"<td class='num'>{likes/1e3:.1f}K</td>"
                f"<td class='num'>{lr:.2f}%</td>"
                f"<td>{chat_note}</td>"
                f"<td class='kw-cell'>{' / '.join(CLEAN_WORDS[slug])}</td></tr>"
            )
        else:
            chat_note = f"{c['chat_messages']:,} 条（全程）" if c.get("chat_usable_for_scoring") else (
                "39,532 条（前79分）" if slug == "hongkong" else "无回放（取高赞前~400评）"
            )
            table_rows.append(
                f"<tr><td><strong>{c['city_zh']}</strong></td>"
                f"<td class='num'>{views/1e4:.1f} 万</td>"
                f"<td class='num'>{dur_h:.2f} 小时</td>"
                f"<td class='num'>{round(views/dur_h/1e4)} 万/时</td>"
                f"<td class='num'>{likes/1e4:.1f} 万</td>"
                f"<td class='num'>{lr:.2f}%</td>"
                f"<td>{chat_note}</td>"
                f"<td class='kw-cell'>{' / '.join(CLEAN_WORDS[slug])}</td></tr>"
            )
    table_rows_html = "\n".join(table_rows)

    cover_strip_html = "\n".join(
        f"<figure class='cover-tile'><img src='{ASSETS_SUB}/cov_{s}.jpg' alt='IShowSpeed 2026 {CITY_EN[s] if is_en else cities[s]['city_zh']} livestream cover' loading='eager'><figcaption>{CITY_EN[s] if is_en else cities[s]['city_zh']}</figcaption></figure>"
        for s in ["shanghai", "hangzhou", "shenzhen", "guangzhou", "gaodang", "chongqing", "hongkong"]
    )

    if is_en:
        html_lang = "en"
        title = "IShowSpeed 2026 China Tour: 7-City Livestream Data Study | Yap-driven"
        desc = "Empirical analysis of IShowSpeed's 7-city China livestreams (55.89M views, 29.8 hours, 709K likes, 454K live chat messages). Includes 21 HD replay peaks, cleaned keywords, and data limits."
        kw = "IShowSpeed China tour 2026,IShowSpeed livestream data,IShowSpeed Hangzhou Shanghai Shenzhen,YouTube replay heatmap analysis,China livestream research"
        og_title = "IShowSpeed 2026 China Tour: 7-City Livestream Data Study"
        og_desc = "55.89M views, 29.8 hours, 21 HD replay peaks, and 454K live chat messages across 7 Chinese cities."
        nav_links = """
    <a href="#contact-sheet">Contact Sheet</a>
    <a href="#city-table">7-City Data</a>
    <a href="#recommendations">Takeaways</a>
    <a href="#limitations">Data Limits</a>
    <a href="https://github.com/Bruce-N-Meow/ishowspeed-china-2026-research" target="_blank" rel="noopener">GitHub Repo</a>
    <a href="/ishowspeed-china-2026-research.html" class="lang-pill" lang="zh-CN">中文</a>"""
        hero_meta = """
        <div><strong>Subject</strong>IShowSpeed 2026 China Tour (7 cities)</div>
        <div><strong>Snapshot</strong>Dec 7 to Dec 20, 2026</div>
        <div><strong>Sample</strong>29.8 hours · 454K full live chat messages</div>
        <div><strong>Open Archive</strong><a href="https://github.com/Bruce-N-Meow/ishowspeed-china-2026-research" target="_blank" rel="noopener" style="text-decoration:underline">GitHub scripts &amp; datasets</a></div>"""
        h1 = "IShowSpeed's 2026 China Tour in 7 Streams"
        lead = "We pulled 55.89M public replay views, 6 native replay heatmaps, and 454K live chat messages to locate the 21 moments viewers rewatched and argued over most."
        cta = "Open 21-Frame Contact Sheet"
        stats_h2 = "Seven public replays, snapshotted on December 20, 2026"
        stats_items = f"""
        <div class="stat-item"><div class="val">{total_views/1e6:.2f}M</div><div class="lbl">Public replay views</div></div>
        <div class="stat-item"><div class="val">{total_dur_h:.1f}h</div><div class="lbl">Total broadcast time</div></div>
        <div class="stat-item"><div class="val">{total_likes/1e3:.1f}K</div><div class="lbl">Public likes</div></div>
        <div class="stat-item"><div class="val">{avg_lr:.2f}%</div><div class="lbl">Overall like rate</div></div>"""
        sheet_h2 = "21-Frame Contact Sheet &amp; Replay Waveform"
        sheet_p = "Filter by city or click any frame to check its exact spot on the replay curve, read verbatim viewer reactions, and jump straight to the YouTube timestamp."
        yt_btn = "Open YouTube at this timestamp"
        table_h2 = "7-City Public Metrics &amp; Cleaned Keywords"
        table_p = "We stripped city names and common stopwords, merged plurals and phrases, and kept live chat separate from top comments."
        th_html = "<th>City</th><th class='num'>Views</th><th class='num'>Duration</th><th class='num'>Views / Hour</th><th class='num'>Likes</th><th class='num'>Like Rate</th><th>Text Source</th><th>Top 5 Cleaned Keywords</th>"
        findings_html = """
        <article class="finding">
          <h3>Three leaderboards, three different winners</h3>
          <p>Hangzhou leads in total views (13.10M). Shanghai leads in like rate (1.55%). Gaodang Village ran for just 1.02 hours and leads in views per hour (2.84M/h). One metric hides half the story.</p>
        </article>
        <article class="finding">
          <h3>Three cities account for 59.2% of views</h3>
          <p>Hangzhou, Shanghai, and Shenzhen make up nearly six in ten views so far. Chongqing (Dec 16) and Hong Kong (Dec 18) aired 2 to 5 days before the snapshot, so their view counts are still climbing.</p>
        </article>
        <article class="finding">
          <h3>Bigger crowds pull down the like rate</h3>
          <p>Hangzhou hit the highest total views at a 1.17% like rate, trailing Shanghai (1.55%) and Gaodang (1.43%). Guangzhou finished last at 0.99%. Casual passersby watch, but fewer hit like.</p>
        </article>"""
        adv_h2 = "Notes for Production Teams &amp; Local Hosts"
        adv_p = "Practical boundaries drawn from the 21 peaks and chat blowback, keeping traffic numbers separate from on-ground execution."
        adv_html = """
        <div class="advice-col">
          <h3>For IShowSpeed &amp; the production team</h3>
          <div class="adv-row">
            <strong>Keep long streams, manage them in chapters</strong>
            <p>Gaodang's 2.84M views per hour does not prove short streams win. Hangzhou (5.20h) and Shanghai (5.67h) held massive audiences and fed far more watch time and clip material. Split long streams into three or four 90-to-120-minute chapters with backup bits ready for slow stretches.</p>
          </div>
          <div class="adv-row">
            <strong>Keep veto power over scripted sponsor bits</strong>
            <p>Both Hangzhou moments that triggered 'SKIP' and 'pranked' spam (the night-walk song plug and the rigged dominoes) broke the stream's rhythm. Contracts should lock in safety and brand lines, then stick to open challenges where failure and jokes stay on camera.</p>
          </div>
          <div class="adv-row">
            <strong>Clear music rights and record local backups</strong>
            <p>Hong Kong's replay initially missed 60% to 70% of its first half before returning in full. Even after recovery, YouTube has yet to restore its native replay curve or live chat replay. Clearing music upfront and running a local dual recording cuts long-tail loss.</p>
          </div>
        </div>
        <div class="advice-col">
          <h3>For Chinese cities, brands &amp; local hosts</h3>
          <div class="adv-row">
            <strong>Hand over playable setups, skip formal tours</strong>
            <p>Viewers flooded Shenzhen comments with 'robot', 'tech', and 'future', and recognized HTX Studio in Hangzhou within seconds. Footraces with robots and talking trash cans need zero translation. Judge results by clip views and search lift instead of minutes of scripted shout-outs.</p>
          </div>
          <div class="adv-row">
            <strong>Keep the comedy chaotic, keep the body safe</strong>
            <p>No-dribble auntie basketball and a botched drift make funny television without risking injury. Carrying a heavy sedan chair up wet stone steps does. Use lighter props, flat ground, and spotters when staging physical folk customs.</p>
          </div>
          <div class="adv-row">
            <strong>Test Southeast Asian clips before spending</strong>
            <p>'Indonesia' ranks in the top five words across Shanghai, Hangzhou, and Guangzhou. Chat volume hints at an active fanbase, though it does not prove backend watch-time share. Run a small batch of English-plus-Indonesian subtitled clips to verify retention before buying distribution.</p>
          </div>
        </div>"""
        faq_h2 = "Methodology &amp; Data Limitations"
        faq_p = "Every figure comes from our Dec 20, 2026 public snapshot and local raw archives. Read these five limits before citing any ranking."
        faq_html = """
        <div class="faq-item">
          <h3>Why can't you rank all 7 cities by total views right now?</h3>
          <p>We took this snapshot on December 20, 2026. Shanghai (Dec 7) and Hangzhou (Dec 8) had nearly two weeks to accumulate views, while Chongqing (Dec 16) and Hong Kong (Dec 18) had only 2 to 5 days. Later streams are still growing.</p>
        </div>
        <div class="faq-item">
          <h3>Do public views measure watch time or ad revenue?</h3>
          <p>No. External scraping cannot see peak concurrent viewers (CCV), average watch duration, unique viewers, or regional RPM. Views per hour is a rough proxy that favors shorter broadcasts like Gaodang's 1.02-hour stream.</p>
        </div>
        <div class="faq-item">
          <h3>Why do 3 cities use live chat while 4 use comments?</h3>
          <p>YouTube kept full live chat replays for Hangzhou (264,201 messages), Guangzhou (153,861), and Gaodang (36,286). Shanghai, Shenzhen, and Chongqing have no chat replay, and Hong Kong only yielded its first 79 minutes (39,532 messages). For those four cities, we counted the top 394 to 400 comments sorted by likes (11% to 33% of all comments).</p>
        </div>
        <div class="faq-item">
          <h3>Why does Hong Kong have no replay heatmap?</h3>
          <p>Top comments confirm that 60% to 70% of the Hong Kong VOD went missing shortly after broadcast before returning in full (the top 430-like comment added "Edit: now it is fixed"). As of December 21, YouTube still shows no Most Replayed curve for that stream.</p>
        </div>
        <div class="faq-item">
          <h3>Why don't we compare heatmap scores across cities?</h3>
          <p>YouTube normalizes each video's Most Replayed curve independently from 0 to 1. A peak shows which minutes stood out inside one stream, not how two cities compare in absolute engagement.</p>
        </div>"""
        foot_left = "Yap-driven Open Research · Snapshot Dec 20, 2026 · Public YouTube replays, zero synthetic data"
        foot_links = """
      <a href="/">Yap-driven Home</a>
      <a href="/ishowspeed-china-2026-research.html" lang="zh-CN">中文版研究</a>
      <a href="/sitemap.html">Sitemap</a>
      <a href="https://github.com/Bruce-N-Meow/ishowspeed-china-2026-research" target="_blank" rel="noopener">GitHub Repo</a>"""
        js_i18n = {
            "all": "All 7 Cities (21)",
            "cities": [["shanghai","Shanghai"],["hangzhou","Hangzhou"],["shenzhen","Shenzhen"],["guangzhou","Guangzhou"],["gaodang","Gaodang"],["chongqing","Chongqing"],["hongkong","Hong Kong"]],
            "noWave": "Hong Kong has no native YouTube replay curve yet; positioned using the first 79 minutes of live chat.",
            "waveLbl": "Single-stream native replay curve (yellow dot marks this frame)",
            "noQuote": "Positioned via the native replay peak. Use the button below to jump straight to the original moment on YouTube.",
            "isEn": True,
        }
        ld_json = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "Article",
                    "headline": og_title,
                    "description": desc,
                    "datePublished": "2026-12-21",
                    "dateModified": "2026-12-21",
                    "inLanguage": "en",
                    "author": {"@type": "Organization", "name": "Yap-driven", "url": "https://yap-driven.com/"},
                    "publisher": {"@type": "Organization", "name": "Yap-driven", "url": "https://yap-driven.com/"},
                    "image": f"https://yap-driven.com/{ASSETS_SUB}/og-cover.jpg",
                    "mainEntityOfPage": en_url,
                },
                {
                    "@type": "Dataset",
                    "name": "IShowSpeed 2026 China Tour 7-City Livestream Public Metrics",
                    "description": "Public YouTube replay metrics, 6 native heatmaps, 454K full live chat messages, and top ~400 comments per city snapshotted on 2026-12-20.",
                    "temporalCoverage": "2026-12-07/2026-12-20",
                    "url": "https://github.com/Bruce-N-Meow/ishowspeed-china-2026-research",
                    "license": "https://opensource.org/licenses/MIT",
                },
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Yap-driven", "item": "https://yap-driven.com/"},
                        {"@type": "ListItem", "position": 2, "name": "IShowSpeed 2026 China Tour Research (EN)", "item": en_url},
                    ],
                },
                {
                    "@type": "FAQPage",
                    "mainEntity": [
                        {
                            "@type": "Question",
                            "name": "Why can't you rank all 7 cities by total views right now?",
                            "acceptedAnswer": {"@type": "Answer", "text": "We took this snapshot on December 20, 2026. Shanghai (Dec 7) and Hangzhou (Dec 8) had nearly two weeks to accumulate views, while Chongqing (Dec 16) and Hong Kong (Dec 18) had only 2 to 5 days. Later streams are still growing."},
                        },
                        {
                            "@type": "Question",
                            "name": "Why do 3 cities use live chat while 4 use comments?",
                            "acceptedAnswer": {"@type": "Answer", "text": "YouTube kept full live chat replays for Hangzhou (264,201 messages), Guangzhou (153,861), and Gaodang (36,286). Shanghai, Shenzhen, and Chongqing have no chat replay, and Hong Kong only yielded its first 79 minutes (39,532 messages). For those four cities, we counted the top 394 to 400 comments sorted by likes."},
                        },
                        {
                            "@type": "Question",
                            "name": "Why does Hong Kong have no replay heatmap?",
                            "acceptedAnswer": {"@type": "Answer", "text": "Top comments confirm that 60% to 70% of the Hong Kong VOD went missing shortly after broadcast before returning in full. As of December 21, YouTube still shows no Most Replayed curve for that stream."},
                        },
                    ],
                },
            ],
        }
        og_locale = "en_US"
        og_locale_alt = "zh_CN"
        og_img_alt = "IShowSpeed 2026 China Tour 7-City Livestream Research Cover"
    else:
        html_lang = "zh-CN"
        title = "甲亢哥（IShowSpeed）2026 中国行 7 城直播数据实证研究 | Yap-driven"
        desc = "基于 IShowSpeed 2026 年 12 月中国行 7 城 29.8 小时、5589.1 万播放、70.9 万点赞与 45.4 万条全程实时聊天数据，拆解各城回放热峰、高频热词、翻车槽点与数据局限性。"
        kw = "IShowSpeed中国行,甲亢哥中国行2026,IShowSpeed数据复盘,甲亢哥杭州,甲亢哥上海,甲亢哥深圳,甲亢哥贵州高荡,YouTube直播数据分析,海外网红中国行"
        og_title = "甲亢哥（IShowSpeed）2026 中国行 7 城直播数据实证研究"
        og_desc = "7 城 29.8 小时直播、5589.1 万播放、21 帧原生高清回放热峰与 45.4 万条实时聊天实测拆解，附完整方法论与数据局限性说明。"
        nav_links = """
    <a href="#contact-sheet">交互联系表</a>
    <a href="#city-table">7 城数据</a>
    <a href="#recommendations">复盘建议</a>
    <a href="#limitations">数据局限</a>
    <a href="https://github.com/Bruce-N-Meow/ishowspeed-china-2026-research" target="_blank" rel="noopener">GitHub 数据仓库</a>
    <a href="/ishowspeed-china-2026-research-en.html" class="lang-pill" lang="en">EN</a>"""
        hero_meta = """
        <div><strong>研究对象</strong>IShowSpeed 2026 中国行 7 城直播</div>
        <div><strong>统计区间</strong>2026-12-07 至 2026-12-20 快照</div>
        <div><strong>原始样本</strong>29.8 小时 · 45.4 万条全程聊天</div>
        <div><strong>开源归档</strong><a href="https://github.com/Bruce-N-Meow/ishowspeed-china-2026-research" target="_blank" rel="noopener" style="text-decoration:underline">GitHub 可复现脚本与底表</a></div>"""
        h1 = "甲亢哥中国行 7 城直播数据实证"
        lead = "从 5589.1 万次公开回放、6 城原生重播热度曲线与 45.4 万条实时聊天里，定位观众真正反复回看的 21 个高光与争议瞬间。"
        cta = "打开 21 帧交互联系表"
        stats_h2 = "七场公开回放的总盘面，截至 2026 年 12 月 20 日"
        stats_items = f"""
        <div class="stat-item"><div class="val">{total_views/1e4:.1f}万</div><div class="lbl">7 场累计公开播放</div></div>
        <div class="stat-item"><div class="val">{total_dur_h:.1f}小时</div><div class="lbl">7 城直播总时长</div></div>
        <div class="stat-item"><div class="val">{total_likes/1e4:.1f}万</div><div class="lbl">7 场累计公开点赞</div></div>
        <div class="stat-item"><div class="val">{avg_lr:.2f}%</div><div class="lbl">7 场整体点赞率</div></div>"""
        sheet_h2 = "21 帧回放联系表与波形检视器"
        sheet_p = "按城市筛选或点击任意高清原片帧，查看它落在单场回放曲线上的具体位置、对应实时聊天原声与 YouTube 精确空降链接。"
        yt_btn = "跳转 YouTube 对应时间点"
        table_h2 = "7 城公开数据总表与清洗后高频热词"
        table_p = "热词已剔除各城自指地名与英文虚词，并合并了复数及固定词组。聊天室与评论区来源分开标注，不混算。"
        th_html = "<th>城市</th><th class='num'>总播放</th><th class='num'>直播时长</th><th class='num'>时均播放</th><th class='num'>总点赞</th><th class='num'>点赞率</th><th>互动数据口径</th><th>清洗后 Top 5 热词</th>"
        findings_html = """
        <article class="finding">
          <h3>三个榜单的第一名各不相同</h3>
          <p>杭州拿到总播放第一（1310.2 万），上海拿到点赞率第一（1.55%），只播 1.02 小时的贵州高荡拿到时均播放第一（284 万/时）。单看任何一个数字，都会漏掉另一半事实。</p>
        </article>
        <article class="finding">
          <h3>头部三城占去近六成总播放</h3>
          <p>杭州、上海、深圳三场加起来占了 7 城总播放的 59.2%。但重庆（12/16）和香港（12/18）离抓取快照只有 2 到 5 天，播放还在自然涨，早播场次和晚播场次不在同一条起跑线上。</p>
        </article>
        <article class="finding">
          <h3>围观越多，点赞率越容易被摊薄</h3>
          <p>总播最高的杭州点赞率是 1.17%，低于上海的 1.55% 和贵州高荡的 1.43%；广州以 0.99% 排在最后。点进来凑热闹的路人越多，顺手点赞的比例往往越低。</p>
        </article>"""
        adv_h2 = "写给制作团队与本地合作方的复盘建议"
        adv_p = "按 21 个高光与吐槽样本拆出来的实操边界，把流量数字和现场现实分开看。"
        adv_html = """
        <div class="advice-col">
          <h3>给甲亢哥（IShowSpeed）及制作团队</h3>
          <div class="adv-row">
            <strong>保留长直播体量，按章节管密度</strong>
            <p>高荡 1 小时的高时均说明不了短播更好。杭州（5.2 小时）和上海（5.7 小时）一样撑住了高观看量，长播还决定了总观看时长和切片素材池。更稳的做法是把一场长播拆成 3 到 4 个 90 到 120 分钟的任务章节，冷场段用备用互动顶上。</p>
          </div>
          <div class="adv-row">
            <strong>把商业合作做成真实挑战，守住临场否决权</strong>
            <p>杭州两段被刷屏 SKIP 和 pranked 的桥段（夜游硬推新歌、多米诺魔术穿帮），毛病都出在硬塞流程打断节奏。合同里只锁安全和品牌红线，现场只接有规则、允许失败和吐槽的真实挑战。</p>
          </div>
          <div class="adv-row">
            <strong>版权和本地双录提前到开机前</strong>
            <p>香港站回放刚上线时缺了 60% 到 70% 的前半段，后面虽然找回了完整视频，原生回放曲线和聊天回放至今没恢复。提前清音乐版权、配合短延迟和本地双录，能少吃事后处理的亏。</p>
          </div>
        </div>
        <div class="advice-col">
          <h3>给中国城市文旅、品牌与本地接待方</h3>
          <div class="adv-row">
            <strong>交出“能玩能比的场景”，别走领导接待流程</strong>
            <p>深圳评论区前排是 robot、tech、future，杭州聊天室一眼认出 HTX Studio，因为跟机器人赛跑和喊饿垃圾桶不用翻译就能看懂。把验收标准从“口播了几分钟”换成“切片播放和搜索增量”，双方才省心。</p>
          </div>
          <div class="adv-row">
            <strong>看点留在“丢面子”，安全线一点别松</strong>
            <p>大妈不运球篮球、漂移撞坏后视镜是丢面子不伤身的笑点；湿滑石阶上扛重轿打滑就有滚落受伤风险。真要做高张力民俗体验，用轻量化道具、平地短距离加专人托底留住节目效果，别拿安全赌运气。</p>
          </div>
          <div class="adv-row">
            <strong>东南亚热词先小批量测试，再决定投不投</strong>
            <p>上海、杭州、广州三城高频出现 indonesia，说明东南亚粉丝在聊天室很活跃，但词频不等于后台真实观看占比。先做一小批英文字幕加印尼语字幕的切片试水，看清点击和留存再决定是否加码。</p>
          </div>
        </div>"""
        faq_h2 = "方法论与数据局限性（必读）"
        faq_p = "所有数字来自 2026-12-20 公开快照与本地落盘原始文件，引用前请先看清这 5 条边界。"
        faq_html = """
        <div class="faq-item">
          <h3>为什么不能直接拿总播放量给 7 座城市排座次？</h3>
          <p>本次抓取快照截至 2026 年 12 月 20 日。最早播出的上海（12/07）和杭州（12/08）已有约两周长尾发酵，而重庆（12/16）和香港（12/18）才播完 2 到 5 天，后两场的总播放还在继续往上涨。</p>
        </div>
        <div class="faq-item">
          <h3>公开播放量能代表真实观看时长或商业收入吗？</h3>
          <p>不能。外部抓取拿不到 YouTube 后台的并发峰值（CCV）、平均观看时长、独立观众数和地区 RPM。总播放除以时长算出来的“时均播放”只是粗略代理，只播 1.02 小时的高荡天然更容易得到高比值。</p>
        </div>
        <div class="faq-item">
          <h3>为什么只有 3 城是直播聊天室，另外 4 城是视频评论区？</h3>
          <p>YouTube 仅对杭州（264,201 条）、广州（153,861 条）和贵州高荡（36,286 条）保留了 100% 完整的 Live Chat 回放轨道。上海、深圳、重庆没有这条轨道，香港只抓到早期的前 79 分钟（39,532 条），所以这 4 城热词取自视频下方按点赞排序的前 394 到 400 条高赞评论（约占各场总评论 11% 到 33%），反映头部舆论而非全量词频。</p>
        </div>
        <div class="faq-item">
          <h3>为什么香港站没有原生回放热度曲线？</h3>
          <p>核查香港站高赞评论区发现，该场播完后回放一度缺了 60% 到 70% 的前半段，大批观众在评论区问是不是被删了（430 赞高赞评论随后补充 Edit: now it is fixed，证实完整 4.4 小时视频已恢复）。截至 12 月 21 日实测，YouTube 仍未放出原生 Most Replayed 曲线。</p>
        </div>
        <div class="faq-item">
          <h3>为什么本页不拿回放热度数值直接跨城排名题材？</h3>
          <p>YouTube 原生回放热度在每条视频内部独立按 0 到 1 归一化，只说明同一场直播里哪几分钟相对最常被回看。不同城市视频长度和基线不同，跨城直接算均值会失真，因此本页只做单场内峰值定位。</p>
        </div>"""
        foot_left = "Yap-driven 公开研究归档 · 数据快照 2026-12-20 · 基于实抓公开回放，无虚构样本"
        foot_links = """
      <a href="/">返回 Yap-driven 首页</a>
      <a href="/ishowspeed-china-2026-research-en.html" lang="en">English Version</a>
      <a href="/sitemap.html">站点地图</a>
      <a href="https://github.com/Bruce-N-Meow/ishowspeed-china-2026-research" target="_blank" rel="noopener">GitHub 开源数据与脚本</a>"""
        js_i18n = {
            "all": "全部 7 城 (21)",
            "cities": [["shanghai","上海"],["hangzhou","杭州"],["shenzhen","深圳"],["guangzhou","广州"],["gaodang","贵州高荡"],["chongqing","重庆"],["hongkong","香港"]],
            "noWave": "香港站暂未放出 YouTube 原生回放曲线，仅据前 79 分钟实时聊天标注",
            "waveLbl": "单场原生回放热度曲线（黄点为当前画面位置）",
            "noQuote": "该瞬间主要以原生回放热度峰定位，点击下方按钮可直接跳转原片查看完整现场。",
            "isEn": False,
        }
        ld_json = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "Article",
                    "headline": og_title,
                    "description": desc,
                    "datePublished": "2026-12-21",
                    "dateModified": "2026-12-21",
                    "inLanguage": "zh-CN",
                    "author": {"@type": "Organization", "name": "Yap-driven", "url": "https://yap-driven.com/"},
                    "publisher": {"@type": "Organization", "name": "Yap-driven", "url": "https://yap-driven.com/"},
                    "image": f"https://yap-driven.com/{ASSETS_SUB}/og-cover.jpg",
                    "mainEntityOfPage": zh_url,
                },
                {
                    "@type": "Dataset",
                    "name": "IShowSpeed 2026 China Tour 7-City Livestream Public Metrics",
                    "description": "Public YouTube replay metrics, 6 native heatmaps, 454K full live chat messages, and top ~400 comments per city snapshotted on 2026-12-20.",
                    "temporalCoverage": "2026-12-07/2026-12-20",
                    "url": "https://github.com/Bruce-N-Meow/ishowspeed-china-2026-research",
                    "license": "https://opensource.org/licenses/MIT",
                },
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Yap-driven", "item": "https://yap-driven.com/"},
                        {"@type": "ListItem", "position": 2, "name": "甲亢哥 2026 中国行 7 城直播数据实证", "item": zh_url},
                    ],
                },
                {
                    "@type": "FAQPage",
                    "mainEntity": [
                        {
                            "@type": "Question",
                            "name": "为什么不能直接拿总播放量给 7 座城市排座次？",
                            "acceptedAnswer": {"@type": "Answer", "text": "本次抓取快照截至 2026 年 12 月 20 日。最早播出的上海（12/07）和杭州（12/08）已有约两周长尾发酵，而重庆（12/16）和香港（12/18）才播完 2 到 5 天，后两场的总播放还在继续往上涨。"},
                        },
                        {
                            "@type": "Question",
                            "name": "为什么只有 3 城是直播聊天室，另外 4 城是视频评论区？",
                            "acceptedAnswer": {"@type": "Answer", "text": "YouTube 仅对杭州（264,201 条）、广州（153,861 条）和贵州高荡（36,286 条）保留了 100% 完整的 Live Chat 回放轨道。上海、深圳、重庆无此轨道，香港只抓到前 79 分钟，因此这 4 城热词取自视频下方按点赞排序的前 394 到 400 条高赞评论。"},
                        },
                        {
                            "@type": "Question",
                            "name": "为什么香港站没有原生回放热度曲线？",
                            "acceptedAnswer": {"@type": "Answer", "text": "核查香港站高赞评论区发现，该场播完后回放一度缺了 60% 到 70% 的前半段，随后完整 4.4 小时视频已恢复。截至 12 月 21 日实测，YouTube 仍未放出原生 Most Replayed 曲线。"},
                        },
                    ],
                },
            ],
        }
        og_locale = "zh_CN"
        og_locale_alt = "en_US"
        og_img_alt = "甲亢哥 2026 中国行 7 城直播数据实证研究封面"

    return f"""<!DOCTYPE html>
<html lang="{html_lang}">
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
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="keywords" content="{kw}">
<meta name="robots" content="index,follow">
<link rel="canonical" href="{self_url}">
<link rel="alternate" hreflang="zh-CN" href="{zh_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="x-default" href="{zh_url}">
<link rel="icon" type="image/svg+xml" href="/favicon.svg?v=20260924yd">
<link rel="icon" type="image/png" href="/favicon.png?v=20260924yd">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=20260924yd">

<meta property="og:type" content="article">
<meta property="og:site_name" content="Yap-driven">
<meta property="og:locale" content="{og_locale}">
<meta property="og:locale:alternate" content="{og_locale_alt}">
<meta property="article:published_time" content="2026-12-21T08:00:00+08:00">
<meta property="article:modified_time" content="2026-12-21T16:55:00+08:00">
<meta property="og:title" content="{og_title}">
<meta property="og:description" content="{og_desc}">
<meta property="og:url" content="{self_url}">
<meta property="og:image" content="https://yap-driven.com/{ASSETS_SUB}/og-cover.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{og_img_alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{og_title}">
<meta name="twitter:description" content="{og_desc}">
<meta name="twitter:image" content="https://yap-driven.com/{ASSETS_SUB}/og-cover.jpg">

<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;700&family=Noto+Sans+SC:wght@400;500;700;900&display=swap" rel="stylesheet">

<script type="application/ld+json">{json.dumps(ld_json, ensure_ascii=False)}</script>
<style>{SHARED_CSS}</style>
</head>
<body>

<header class="topbar">
  <a href="/" class="brand">Yap-driven</a>
  <nav aria-label="Primary">{nav_links}
  </nav>
</header>

<main>
  <section class="hero">
    <div class="wrap">
      <div class="hero-meta">{hero_meta}
      </div>
      <h1>{h1}</h1>
      <div class="hero-sub-row">
        <p class="hero-lead">{lead}</p>
        <a href="#contact-sheet" class="cta-btn">{cta}</a>
      </div>
      <div class="cover-strip">
        {cover_strip_html}
      </div>
    </div>
  </section>

  <section class="stats-band">
    <div class="wrap">
      <h2>{stats_h2}</h2>
      <div class="stat-grid">{stats_items}
      </div>
    </div>
  </section>

  <section class="sheet-sec" id="contact-sheet">
    <div class="wrap">
      <div class="sec-head">
        <h2>{sheet_h2}</h2>
        <p>{sheet_p}</p>
      </div>
      <div class="city-tabs" id="cityTabs" role="tablist"></div>
      <div class="inspector" id="inspector" aria-live="polite">
        <div>
          <img class="insp-img" id="inspImg" src="{ASSETS_SUB}/guangzhou_12480.jpg" alt="Selected livestream peak frame">
          <div class="insp-wave" id="inspWave"></div>
        </div>
        <div class="insp-info">
          <div class="insp-meta" id="inspMeta"></div>
          <h3 id="inspTitle"></h3>
          <p class="insp-desc" id="inspDesc"></p>
          <div class="insp-quotes" id="inspQuotes"></div>
          <a class="yt-jump" id="inspYt" href="#" target="_blank" rel="noopener">{yt_btn}</a>
        </div>
      </div>
      <div class="cs-grid" id="csGrid"></div>
    </div>
  </section>

  <section class="table-sec" id="city-table">
    <div class="wrap">
      <div class="sec-head">
        <h2>{table_h2}</h2>
        <p>{table_p}</p>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr>{th_html}</tr></thead>
          <tbody>{table_rows_html}</tbody>
        </table>
      </div>
      <div class="findings">{findings_html}
      </div>
    </div>
  </section>

  <section class="advice-sec" id="recommendations">
    <div class="wrap">
      <div class="sec-head">
        <h2>{adv_h2}</h2>
        <p>{adv_p}</p>
      </div>
      <div class="advice-grid">{adv_html}
      </div>
    </div>
  </section>

  <section class="faq-sec" id="limitations">
    <div class="wrap">
      <div class="sec-head">
        <h2>{faq_h2}</h2>
        <p>{faq_p}</p>
      </div>
      <div class="faq-list">{faq_html}
      </div>
    </div>
  </section>
</main>

<footer>
  <div class="wrap foot-inner">
    <div>{foot_left}</div>
    <div class="foot-links">{foot_links}
    </div>
  </div>
</footer>

<script>
const FRAMES_DATA = {json.dumps(frames_payload, ensure_ascii=False, separators=(",", ":"))};
const WAVE_DATA = {json.dumps(wave_data, ensure_ascii=False, separators=(",", ":"))};
const I18N = {json.dumps(js_i18n, ensure_ascii=False, separators=(",", ":"))};

const fmtTime = s => {{
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60);
  if (I18N.isEn) return h > 0 ? `${{h}}h ${{String(m).padStart(2, '0')}}m` : `${{m}}m`;
  return h > 0 ? `第${{h}}时${{String(m).padStart(2, '0')}}分` : `第${{m}}分`;
}};

const cityOptions = [['all', I18N.all], ...I18N.cities];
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
    return `<div class="insp-wave-lbl"><span>${{I18N.noWave}}</span></div>`;
  }}
  const W = 520, H = 46, px = 4, py = 5;
  const pts = w.pts.map(([fx, fy]) => `${{(px + (W - px * 2) * fx).toFixed(1)}},${{((H - py) - (H - py * 2) * fy).toFixed(1)}}`);
  const fx = Math.min(1, Math.max(0, (sec - w.min_s) / Math.max(1, w.max_s - w.min_s)));
  let best = w.pts[0], bd = 9;
  for (const p of w.pts) {{ const d = Math.abs(p[0] - fx); if (d < bd) {{ bd = d; best = p; }} }}
  const dx = (px + (W - px * 2) * fx).toFixed(1);
  const dy = ((H - py) - (H - py * 2) * best[1]).toFixed(1);
  return `<div class="insp-wave-lbl"><span>${{I18N.waveLbl}}</span><span>${{fmtTime(sec)}}</span></div>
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
  document.getElementById('inspMeta').textContent = `${{f.city}} · ${{fmtTime(f.sec)}} · ${{f.src}}`;
  document.getElementById('inspTitle').textContent = f.title;
  document.getElementById('inspDesc').textContent = f.desc;
  document.getElementById('inspWave').innerHTML = waveSVG(f.slug, f.sec);
  document.getElementById('inspQuotes').innerHTML = f.quotes.length
    ? f.quotes.map(q => I18N.isEn ? `<div class="iq"><b>"${{q.en}}"</b></div>` : `<div class="iq"><b>“${{q.en}}”</b><span>${{q.zh}}</span></div>`).join('')
    : `<div class="iq"><span>${{I18N.noQuote}}</span></div>`;
  document.getElementById('inspYt').href = f.yt || '#';
}}

function renderGrid() {{
  const vis = visibleFrames();
  document.getElementById('csGrid').innerHTML = vis.map(f => `
    <button type="button" class="cs-tile ${{f.id === activeId ? 'active' : ''}}" data-id="${{f.id}}">
      <img src="${{f.img}}" alt="${{f.city}} ${{f.title}}" loading="lazy">
      <div class="ct-meta">
        <span class="ct-city">${{f.city}}</span><span>${{fmtTime(f.sec)}}</span>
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

for lang, fname in [("zh", "ishowspeed-china-2026-research.html"), ("en", "ishowspeed-china-2026-research-en.html")]:
    html = build_page(lang)
    for dst in (LOCAL_SITE / fname, YAP_DIST / fname):
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(html, encoding="utf-8")
        print("WROTE:", dst, f"({dst.stat().st_size:,} bytes)")

# 甲亢哥（IShowSpeed）2026 中国行 7 城直播数据实证研究

**IShowSpeed 2026 China Tour: 7-City Livestream Empirical Data Research**

- **中文交互研究页 (Chinese Live Page)**: [https://yap-driven.com/ishowspeed-china-2026-research.html](https://yap-driven.com/ishowspeed-china-2026-research.html)
- **English Live Page**: [https://yap-driven.com/ishowspeed-china-2026-research-en.html](https://yap-driven.com/ishowspeed-china-2026-research-en.html)
- **数据快照截止时间 (Data Snapshot)**: `2026-12-20`
- **覆盖范围 (Scope)**: 2026 年 12 月 7 日至 18 日 7 场公开 YouTube 直播回放（上海、杭州、深圳、广州、贵州高荡古寨、重庆、香港）

---

## 核心指标总览 (Overview)

| 指标 | 数值 | 说明 |
| --- | ---: | --- |
| 7 场累计公开播放 | **55,890,948**（5589.1 万） | 截至 2026-12-20 公开回放计数 |
| 7 场直播总时长 | **29.8 小时** | 最短贵州高荡 1.02 小时，最长重庆 6.02 小时 |
| 7 场累计公开点赞 | **709,027**（70.9 万） | 7 场整体点赞率 **1.27%** |
| 全程实时聊天样本 | **454,348 条** | 杭州 264,201 + 广州 153,861 + 高荡 36,286（香港另含前 79 分钟 39,532 条） |
| 精选高清热峰画面 | **21 帧** | 原生 1280×720 视频帧 + 6 城原生 Most Replayed 曲线定位 |

---

## 7 城公开数据对比与清洗后热词 (7-City Breakdown)

热词已剔除城市地名、英文通用停用词与无意义感叹词，并区分**直播间实时聊天（Live Chat）**与**视频评论区高赞前 ~400 评（Top Comments）**两个口径，不混算。

| 城市 | 总播放 | 直播时长 | 时均播放 | 总点赞 | 点赞率 | 互动数据口径 | 清洗后 Top 5 热词 |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 杭州 | 1310.2 万 | 5.20 小时 | 252 万/时 | 15.3 万 | 1.17% | 直播聊天室 264,201 条（全程） | `pikachu` / `kiss` / `indonesia` / `wedding` / `robot` |
| 上海 | 1155.0 万 | 5.67 小时 | 204 万/时 | 17.9 万 | 1.55% | 评论区高赞前 395 条 | `mandarin` / `indonesia` / `uncle` / `balun` / `fluent` |
| 深圳 | 842.7 万 | 3.38 小时 | 250 万/时 | 10.6 万 | 1.25% | 评论区高赞前 400 条 | `robot` / `tech` / `future` / `US/USA` / `mandarin` |
| 广州 | 826.0 万 | 4.07 小时 | 203 万/时 | 8.2 万 | 0.99% | 直播聊天室 153,861 条（全程） | `jamal` / `indonesia` / `rudy` / `messi` / `kfc` |
| 重庆 | 648.9 万 | 6.02 小时 | 108 万/时 | 8.4 万 | 1.29% | 评论区高赞前 397 条 | `lucy` / `jamal` / `slipz` / `cyberpunk` / `dance` |
| 香港 | 515.4 万 | 4.43 小时 | 116 万/时 | 6.4 万 | 1.23% | 评论区高赞前 394 条（另含前 79 分聊天 39,532 条） | `jamal` / `macau` / `rudy` / `cantonese` / `subscribers` |
| 贵州高荡 | 290.9 万 | 1.02 小时 | 284 万/时 | 4.2 万 | 1.43% | 直播聊天室 36,286 条（全程） | `jamal` / `wedding` / `kiss` / `village` / `basketball` |

> **注**：贵州高荡热词第 1 名的 `jamal`（542 次命中中 428 次为询问），是因为 Jamal 该场未同行，观众在聊天室持续追问 "Where is Jamal"。

---

## 数据局限性与方法论声明 (Limitations & Methodology)

1. **时间窗口不对等**：数据快照截至 `2026-12-20`。较早播出的上海（12/07）与杭州（12/08）已发酵近两周；重庆（12/16）与香港（12/18）仅播完 2 至 5 天，总播放量仍在持续增长，不能仅凭当下快照给城市排最终座次。
2. **时均播放的小分母效应**：贵州高荡仅播 1.02 小时，总播放 290.9 万为 7 城最低，284 万/时的时均指标存在短时长放大的效应，不能直接推论为“短播优于长播”。
3. **无后台私密指标**：外部抓取拿不到 YouTube 后台的并发峰值（CCV）、平均观看时长、独立观众数与地区 RPM，播放量仅反映公开回放规模。
4. **互动口径差异**：仅杭州、广州、贵州高荡 3 城具备 YouTube 完整 Live Chat 回放；上海、深圳、重庆无聊天回放，香港仅抓到前 79 分钟聊天，故这 4 城热词取自高赞前约 400 条评论（约占各场总评论 11% 至 32%）。
5. **香港站缺失原生回放曲线**：香港站回放上线初期一度缺失约 60% 至 70% 前半段，随后已恢复完整 4.4 小时（见高赞评论 `"Edit: now it is fixed"`）；截至 2026-12-21，YouTube 仍未放出原生 Most Replayed 曲线。
6. **单场热力图不可跨城比均值**：YouTube 原生回放热度在每场视频内部独立归一至 0~1，因此仅用于单场内部定位峰点，不做跨城均值排名。

---

## 仓库结构 (Repository Structure)

```text
.
├── README.md
├── LICENSE
├── data/
│   ├── city_stats.json        # 7 城公开核心指标（截至 2026-12-20）
│   ├── buckets.json           # 1 分钟粒度回放热度与互动密度桶
│   ├── peaks.json             # 单场局部极值峰点与时间戳链接
│   ├── annotations.json       # 人工核对的画面事件与原声注释
│   └── macro_insights.json    # 宏观对比摘要
├── scripts/
│   ├── 01_fetch.py            # 公开回放元数据与热力图抓取
│   ├── 02_analyze.py          # 清洗、分桶与峰值提取
│   ├── 03_extract_frames.py   # 峰点视频帧提取
│   ├── 05_build_html.py       # 小红书 3:4 卡片工作台构建
│   └── 08_build_research_site.py # Yap-driven 研究专题页构建
└── web/
    └── ishowspeed-china-2026-research.html
```

---

## License

MIT License. Public YouTube metrics and research scripts are shared for open verification and reproducibility.

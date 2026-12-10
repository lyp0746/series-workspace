# BGM：选曲标准与登记

## 一 硬规矩

1. **不用程序合成的"音乐"**（正弦和弦＋kick 那种）。`deepseek-promo/gen_bgm.py` 里那套是为 18 秒样片凑的，听感薄、节奏假——**不搬**。
2. **不用 TTS 配音当主音轨**。`make_voiceover.py`（edge-tts）能出时间戳，但机器腔重；要人声就自己录，否则**默认无配音，靠字幕与画面**。
3. **只收可商用的免费曲**：CC0 优先；CC BY 必须记作者与链接；禁 NC／ND。
4. **一次一片一首**：不混剪多首；要换段落，用同一首的不同段落（或同作者同一套）。

## 二 去哪找

| 站 | 许可 | 备注 |
|---|---|---|
| Pixabay Music | Pixabay License（近似 CC0，可商用） | 检索 `ambient / minimal / piano / documentary`，避开 EDM 与"企业宣传"标签 |
| Free Music Archive | 逐曲看（CC0 / CC BY） | 选 `Ambient`、`Minimal`、`Piano` |
| Incompetech（Kevin MacLeod） | CC BY 4.0 | 要写 "Kevin MacLeod (incompetech.com), CC BY 4.0" |
| YouTube Audio Library | 站内条款 | 只用于 YouTube 时最省事 |
| ccMixter | 逐曲看 | 以 CC BY-NC 居多，慎用 |

## 三 选曲判据（对着我们的片子）

- **速度**：60–90 BPM；不要 120 以上（我们的镜头慢）。
- **动态**：全程平，不要"副歌推起来"。**片子的高潮该由内容给，不该由音乐给。**
- **频段**：中低频留白（要给字幕留清晰度）；避免重低音与密集打击。
- **时长**：≥ 片长 ×1.5，方便剪。
- **气质**：钢琴／弦乐／环境声（room tone）优先；不要"科技感 pad"。

## 四 混音参数（Remotion／ffmpeg 同用）

| 项 | 值 |
|---|---|
| BGM 响度 | **-18 LUFS** integrated（整片） |
| 人声（若有） | -14 LUFS；BGM 在人声段 duck 到 -24 LUFS |
| 淡入／淡出 | 各 0.8 s |
| 段落切换 | 用 `shots.json` 的 `beat` 字段对齐小节线，不做硬切 |
| 总峰 | ≤ -1 dBTP |

## 五 登记表（每片填一行）

| 片 | 曲名 | 作者 | 来源 URL | 许可 | BPM | 时长 | 用在哪几镜 |
|---|---|---|---|---|---|---|---|
| 门阀之争（v1，90 s） | 默片（无 BGM） | — | — | — | — | — | — |
| **三种世家（v2，300 s）** | **Echoes of Time v2** | **Kevin MacLeod** | https://incompetech.com/music/royalty-free/mp3-royaltyfree/Echoes%20of%20Time%20v2.mp3 | **CC BY 4.0**（记作者＋incompetech.com） | **62**（自相关实测 60–62） | 285.2 s → 循环床 300.2 s | 全片 |

**v2 的实测与做法**（可复现，见 `scripts/build_bgm.sh`）：

| 项 | 值 |
|---|---|
| 源曲 | 285.2 s；纯钢琴＋弦乐；无副歌推起 |
| 造床 | 头 285 s ＋ 回头 26 s，6 s 等功率交叉淡入，裁到 300.2 s |
| 响度 | 源曲 −16.2 LUFS → **−18.0 LUFS**（ebur128 实测）；真峰 **−2.2 dBTP** |
| LRA | 16.1 LU（曲子自身动态；没有人为压缩，片子里也不压） |
| 首尾 | 淡入 0.8 s、淡出 2.1 s |
| 音效 | **0 处**（片纲允许 ≤2；本片不加，避免与字幕抢注意力） |
| 解说 | 未录（默认作者自录）；本版为**字幕版**，字幕即解说词 |

片尾来源行记：`BGM：Kevin MacLeod — Echoes of Time v2 (incompetech.com), CC BY 4.0`。

## 六 为什么是这首（v2 补记）

v1 是默片，被否；v2 的第一条硬指标就是"BGM 必须在"。选曲只用了三条判据：**60–80 BPM、动态平、无副歌推起**。
`Echoes of Time v2` 三条都过（实测 60–62 BPM、LRA 16.1 LU、全程无推起），且是 CC BY 4.0——代价只是片尾一行作者。

**没做的三件事，写明在这里。** ①不写程序合成曲（正弦＋kick 那套，v1 的失败经验）；
②不做 TTS（机器腔压平句子）；③不加音效（片纲允许 ≤2 处，本片 0 处，避免与字幕抢注意力）。

要换曲时：改 `scripts/build_bgm.sh` 的 `SRC_URL`，跑一遍，把实测 LUFS/BPM 填回上表，重渲两条。

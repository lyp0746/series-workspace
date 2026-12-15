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

## 四 混音参数（2026-12-11 修正：上一版 BGM 偏小）

**上一版的错**：整片 BGM 做成 **-18 LUFS**、真峰 -2.1 dBTP。抖音/小红书会把成片归一到约 **-14 LUFS**，-18 的床被平台一压就"退到背景里"，听感就是"声音小"。**没有解说时，BGM 就是主音轨，必须按主音轨的标准做。**

| 情形 | BGM | 人声 | 真峰 | 说明 |
|---|---|---|---|---|
| **无解说（默片）** | **-14 LUFS** | — | ≤ **-1.0 dBTP** | 抖音目标响度；整片一致，不忽大忽小 |
| 有解说 | **-18 LUFS** | **-16 LUFS**（抖音 -14） | ≤ -1.2 dBTP | 人声段 BGM duck **9 dB**；句间回 0 dB；片尾标「配音：<模型>」 |
| 混音后检测 | — | — | — | 用 `ffmpeg -af ebur128` 或 `loudnorm` 打点，**成片必须复测**，不能只信源曲 |

其它不变：淡入/淡出各 0.8 s；段落切换对齐小节线（不硬切）；循环床用 6 s 等功率交叉淡入；片尾 5 s 内给 BGM 署名（CC BY 必须）。

**床不用等于片长**：`pipeline/mix.py` 会按片长自动续接（同曲接同曲，6 s 等功率交叉淡化，续接前剥掉床自身首 0.5 s／尾 1.0 s 的淡入淡出），所以一个 300 s 单元可以铺满 15 分钟长片。

**一键重建**：`bash pipeline/build_bgm.sh`（默认出共享 `assets/bgm/bed-v3.mp3`；`SEC=900` 可要更长单元；给片目名则写进该片目）。

## 五 登记表（每片填一行）

| 片 | 曲名 | 作者 | 来源 URL | 许可 | BPM | 时长 | 用在哪几镜 |
|---|---|---|---|---|---|---|---|
| 门阀之争（v1，90 s） | 默片（无 BGM） | — | — | — | — | — | — |
| 三种世家 v2（300 s） | Echoes of Time v2 | Kevin MacLeod | https://incompetech.com/music/royalty-free/mp3-royaltyfree/Echoes%20of%20Time%20v2.mp3 | CC BY 4.0 | 62 | 285.2 s → 床 300.2 s | 全片（−18.0 LUFS） |
| **三种世家 v3（300 s）** | **同上（重做母带）** | Kevin MacLeod | 同上 | **CC BY 4.0** | 62 | 300.2 s 床 | 全片（**−13.7 LUFS**／真峰 −1.2 dBTP） |
| 三种世家 E1（880.9 s） | Rest Now | Eugenio Mininni | https://assets.mixkit.co/music/584/584.mp3 | Mixkit Stock Music Free License | — | 300.2 s 床 → 续接 3 段 | 全片（−14.0 LUFS／−1.2 dBTP） |
| 三种世家 E2（931.9 s） | Rest Now | Eugenio Mininni | 同上 | Mixkit Stock Music Free License | — | 300.2 s 床 → 续接 4 段 | 全片（−14.0 LUFS／−1.2 dBTP） |
| 三种世家 E3（924.7 s） | Rest Now | Eugenio Mininni | https://assets.mixkit.co/music/584/584.mp3 | Mixkit Stock Music Free License（免费商用，无需署名） | — | 300.2 s 床 → 续接 4 段 | 全片（−14.0 LUFS／−1.2 dBTP） |

**两个同名易混文件，分工不同**：

- `assets/bgm/bed-v3.mp3`（9.2 MB，300.2 s）＝**唯一源床**，三集共用一份，`mix.py` 的最后回落项；片目目录里不放副本。
- `assets/bgm/bed.mp3`＝**当前片目的成片母带**，由 `pipeline/use.py` 每次切片时从 `films/<片目>/bgm/master.mp3` **硬链接**过来（同盘零拷贝，不同盘退回复制），因为 `src/Root.tsx` 只 import 这一条（渲染器不读片目目录）。切到哪一集，它就是哪一集的音轨；所以它看着 28 MB，磁盘上并不额外占一份。

`mix.py` 取床顺序：`片目 bgm/bed-v3.mp3` ＞ `片目 bgm/bed.mp3` ＞ 共享 `assets/bgm/bed-v3.mp3`；要单集换曲，把新床放进该片目目录即可。

**2026-12-14 换曲**：共享床由 `Echoes of Time v2` 换成 `Rest Now`（源曲 LRA 5.3，骑乘后床 LRA 2.2）。三集母带全部重混、重渲：片尾署名那一刀同步换成新曲信息（E1 5.0 → 11.3 s，E2 10.66 → 11.26 s，只动这一刀，其余台词与刀长一字未改，所以三集时长分别 +6.3 s／+0.6 s／+3.4 s）。

**v3 的母带链**（可复现：`pipeline/build_bgm.sh` ＋ `pipeline/ride_bed.py`）：

| 步 | 做什么 | 为什么 |
|---|---|---|
| 1 | 40 s 起循环：245 s ＋ 245 s，6 s 等功率交叉淡入 → 300.2 s | 源曲首尾带淡入淡出，直接用作片头会被读成"没声音" |
| 2 | **慢速电平骑乘**：100 ms RMS 拉到 −19 dB（上限 +14／下限 −8、3 s 平滑、1 dB/100 ms 限速） | 源曲 LRA 5.3，仍有段落起伏；骑乘后 LRA 2.2 |
| 3 | loudnorm 两遍 → I −13.8／TP −1.2／LRA 8 | 平台键位 −14；真峰卡在 −1.2（不过 −1.0 也不过 −1.5） |
| 4 | 227–243 s 局部 +2 dB ＋ alimiter(−1.2 dBFS) | 源曲该段整体低 3 dB；抬起后由限幅器封顶 |
| 5 | 淡入 0.5 s／淡出 0.9 s → MP3 256 k | 片头不留长静音，片尾不硬切 |

**成片实测**（`audio-report.txt`）：整片 **−13.7 LUFS**／真峰 **−1.2 dBTP**／LRA 2.2（2026-12-14 换曲后）；
30 个 10 s 窗：最大 −13.4、最小 −15.3、**首窗 −13.8／末窗 −14.1（差 0.3 LU）**；
100 ms 帧 CDF：P50 −14.0，84% 的帧 ≥ −16 LUFS。

**自动化**：16 处呼吸 −6 dB（0.25 s 斜坡、各压 1.2 s，不再整刀静音）；**声断只 1 处**（450 国史案折断，0.25 s 全静音）；音效 0 处。

## 六 为什么是这首（v2 补记）

v1 是默片，被否；v2 的第一条硬指标就是"BGM 必须在"。选曲只用了三条判据：**60–80 BPM、动态平、无副歌推起**。
`Echoes of Time v2` 三条都过（实测 60–62 BPM、LRA 16.1 LU、全程无推起），且是 CC BY 4.0——代价只是片尾一行作者。

**没做的三件事，写明在这里。** ①不写程序合成曲（正弦＋kick 那套，v1 的失败经验）；
②不做 TTS（机器腔压平句子）；③不加音效（片纲允许 ≤2 处，本片 0 处，避免与字幕抢注意力）。

要换曲时：改 `pipeline/build_bgm.sh` 的 `SRC_URL`（也可用环境变量 `SRC_URL=...` 临时指定），跑一遍，把实测 LUFS/BPM 填回上表，重渲两条。

**2026-12-14 换曲**：`Echoes of Time v2` 听感被否，换成 Mixkit 的 `Rest Now`（Eugenio Mininni）。判据不变：器乐、无人声、无副歌推起、动态平（源 LRA 5.3 → 床 2.2）。Mixkit License 免费商用、不要求署名，片尾仍署名；母带链一字未动，只换 `SRC_URL`。
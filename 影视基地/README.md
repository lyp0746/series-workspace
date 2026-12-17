# 影视基地（Film Base）

把系列的文字产物做成**可核的短片**。一源多片：文字 → 数据 → 镜头 → 片目；每片一个目录，共用一套渲染器与脚本。

> **标准**：`docs/standard.md`（v4，3–6 分钟概览片）——骨架、屏幕完整性、混音数、交付清单与两道门。
> **长片**（8–16 分钟，双人问答）见 `docs/longform.md`（v6）。两种片长不能共用一套镜头密度：
> 概览片是“一个问题＋一个框架＋一个钩子”；长片是“一个问题讲透：机制、证据、反例、后果”。

## 一 技术栈（冻结 2026-12-10）

| 层 | 用什么 | 为什么 |
|---|---|---|
| 画面 | **SVG + CSS 写在 React 里**（不用 iframe、不截屏） | 沿用书里的版式；矢量，任意分辨率不糊 |
| 时间轴 | **Remotion 4.0.549** | 帧级确定性、可重渲、可 diff；一套代码出 9:16 与 16:9 |
| 字幕 | `@remotion/captions` / 片目内 `shots.json` 的 caps | 与镜头同源，不手对 |
| 音频 | **免费可商用纯音乐**（母带链 `pipeline/build_bgm.sh`）＋ **AI 配音**（`pipeline/make_voice.py`，标模型名） | 不用程序合成曲；配音必须署名，不冒充真人 |
| 备用管道 | Playwright 逐帧 → ffmpeg | 仅当镜头是复杂 DOM/CSS 动画时 |

## 二 目录契约（共享 / 片目分离）

```
影视基地/
├── src/                    共享渲染器：theme.ts / Scene.tsx / Root.tsx / current.ts（生成）
├── pipeline/               共享脚本：use.py / layout.py（五集唯一版式入口）/ check_shots.py / build_bgm.sh / ride_bed.py /
│                           make_voice.py（TTS）/ mix.py（人声＋BGM）/ make_narration.py /
│                           audio_report.py / render.sh
├── assets/                 共享静态：fonts/、bgm/bed-v3.mp3（跨集复用的唯一一份床）＋ bed.mp3（use.py 拷入的稳定路径）
├── docs/rhythm.md          共享节奏规范（段/刀/呼吸/曲线/拍子/生态做法）
├── docs/longform.md        v6 长片规范（8–16 min、双人问答、脚本先行）
└── films/<片目目录>/        一个视频一个目录，**目录名＝标题**（不带 v1/v2）
    ├── film.json           标题、副题、口径、画幅、音频参数、来源清单、交付清单
    ├── shots.json          唯一画面来源（meta + acts[].beats[]）
    ├── narration.md        解说稿/字幕全文（带时间码）
    ├── audio-report.txt    ebur128 打点
    ├── bgm/                换曲时才放 bed-v3.mp3（不换曲则用共享床）＋ master.mp3/mix.json
    ├── voice/              TTS 逐句 mp3（_tmp，gitignored）
    ├── materials/          本片资料：引用片段、数据快照、截图
    ├── docs/               本片片纲、启动提示词与分镜生成脚本（brief-*.md / _build_shots.py）
    ├── notes/              过程记录
    └── out/                渲染产物（gitignored；文件名带标题）
```

**铁律：片目的东西不进 `src/` 与 `pipeline/`。** 片名、刀号、呼吸点、BGM、样片刀序、来源，全部写在 `films/<片目>/film.json` 与 `shots.json` 里；渲染器只认 `src/current.ts`（由 `pipeline/use.py` 生成）与稳定路径 `assets/bgm/bed.mp3`。

## 三 命名

| 对象 | 规则 | 例 |
|---|---|---|
| 片目目录 | `系列-集号-副题`，不带版本 | `三种世家-E5-秦到宋的一千五百年/` |
| 渲染产物 | `<标题>-<画幅>.mp4` | `三种世家-E5-wide.mp4`、`三种世家-E5-sample30.mp4`（只出横版 1920×1080） |
| 素材 | `<来源>-<内容>.<ext>` | `ExternalVerification-table_nodes.csv` |
| 版本 | 只写 `versions/CHANGELOG.md`，不建目录、不进文件名 | — |

## 四 一条流水线

```bash
cd 影视基地
npm i                                   # 首次
python pipeline/use.py <片目>            # 切换当前片目（生成 src/current.ts + 拷 bed.mp3）
python pipeline/check_shots.py <片目>    # 六项自检，exit 0 才渲染（阈值读 shots.json 的 meta.check）
python pipeline/screen_check.py <片目>   # 贴边抽检：每幕 60 帧，exit 0 才算过（interrupt 刀豁免并逐帧列出）
npm run studio                          # 预览
bash pipeline/render.sh <片目> all       # wide + sample30（只做横版，不做竖版）
bash pipeline/build_bgm.sh [片目]        # 重建床（无参数 → 共享 assets/bgm/bed-v3.mp3；SEC=900 可加长）
python pipeline/make_narration.py <片目> # 从 shots.json 生成 narration.md
python pipeline/make_voice.py <片目>     # TTS 逐刀 → voice.wav ＋ voice.json（一句一刀）
python pipeline/mix.py <片目>            # 人声 −16 ＋ BGM −18（duck 9）→ −14 LUFS master（默认清中间件）
python pipeline/audio_report.py <片目>   # 人声与成片各一份响度打点
```

## 五 内容纪律（与书同一条）

1. **一镜（刀）只让一个量动。**
2. **灰条＝说不出**；史料缺处不画想象。
3. **不写判决句**：只写"哪一半测得出、哪一半测不出"。
4. **数字带快照日与出处**；片尾给来源与 BGM 署名。
5. **可重渲**：任何一帧都能由 `film.json`＋`shots.json`＋代码重新生成，不手搓素材。
6. **与文本接轨**：`film.json.sources` 必须写到章／节／数据文件级；镜头里的每个数字要能回到那里。

## 六 音频

见 `assets/bgm/README.md`。

- **解说已改口径**：允许 **AI 配音**（与片目风格一致；片尾须标注「配音：<模型>」，不冒充真人）；不再限定"无解说"。
- 有解说时：人声 **-16 LUFS**（平台归一化 -14）、BGM **-18 LUFS**、人声段 duck **9 dB**；整片 **-14.0 LUFS** 由 loudnorm 收口；真峰 ≤ **-1.2 dBTP**。
- 无解说时：BGM 即主音轨，**-14.0 ±0.5 LUFS**。
- 呼吸 -6 dB/1.2 s（只压 `breathe` 标记的刀，不整刀静音）；声断全片一次；音效 0–2 处。**成片必须 ebur128 复测**（`python pipeline/audio_report.py <片目>`）。
- **BGM 床不用等于片长**：`mix.py` 按片长用 6 s 等功率交叉淡化自动续接（同曲接同曲），片尾不再掉 BGM。

## 七 片目

| 片目 | 状态 | 备注 |
|---|---|---|
| `三种世家-E0-先导-一千五百年` | 已出（596.7 s / 92 刀） | 8–10 min 先导片；定位与边界见 `docs/SERIES-v5.md §4` |
| `三种世家-E1-什么才算世家` | 已出（880.9 s / 108 刀） | 系列总纲集，给判据。密度 76.9% / 1.94 |
| `三种世家-E2-经学的门第` | 已出（935.6 s / 165 刀） | 追甲类：解释权。密度 86.7% / 1.60 |
| `三种世家-E3-兵权的门第` | 已出（924.7 s / 160 刀） | 追乙类：暴力。密度 85.0% / 1.59 |
| `三种世家-E4-簿书的门第` | 已出（955.4 s / 182 刀） | 追丙类：簿书。密度 84.6% / 1.70 |
| `三种世家-E5-秦到宋的一千五百年` | 已出（977.4 s / 181 刀） | E5 终章《门第的退出》；密度 85.1% / 1.62，含两个稳定态与不可逆 |
| `心灵的分岔-六个提问读一百五十年` | v1 已出片（300.1 s / 61 刀 / 1450 字） | 另一系列（心理学）；与本系列无内容依赖 |

六集（E0–E5）已成片，均过 `check_shots.py` 与 `screen_check.py`，纯字卡占比全部落在 76–87% 带内（基线表见 `docs/SERIES-v5.md §8`）。

> 系列总纲见 [`docs/SERIES-v5.md`](docs/SERIES-v5.md)。此前 README 指向的 `PLAN-v5-series.md` 从未入库，已由该文件取代。
# 影视基地（Film Base）

把系列的文字产物做成**可核的短片**。一源多片：文字 → 数据 → 镜头 → 片目；每片一个目录，共用一套渲染器与脚本。

> **标准**：`docs/standard.md`（v4 定稿）——骨架、屏幕完整性、混音数、交付清单与两道门（`check_shots.py` exit 0、`screen_check.py` 24 帧过）。新片照它做，不再逐片议。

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
├── pipeline/               共享脚本：use.py / check_shots.py / build_bgm.sh / ride_bed.py /
│                           make_voice.py（TTS）/ mix.py（人声＋BGM）/ make_narration.py /
│                           audio_report.py / render.sh / cut_clips.sh
├── assets/                 共享静态：fonts/、bgm/bed.mp3（由 use.py 从片目拷入，稳定路径）
├── docs/rhythm.md          共享节奏规范（段/刀/呼吸/曲线/拍子/生态做法）
└── films/<片目目录>/        一个视频一个目录，**目录名＝标题**（不带 v1/v2）
    ├── film.json           标题、副题、口径、画幅、音频参数、来源清单、交付清单
    ├── shots.json          唯一画面来源（meta + acts[].beats[]）
    ├── narration.md        解说稿/字幕全文（带时间码）
    ├── audio-report.txt    ebur128 打点
    ├── bgm/                本片源曲与登记（build_bgm.sh 产物写这里）
    ├── materials/          本片资料：引用片段、数据快照、截图
    ├── docs/               本片片纲与启动提示词（brief-*.md / START-*.md）
    ├── notes/              过程记录
    └── out/                渲染产物（gitignored；文件名带标题）
```

**铁律：片目的东西不进 `src/` 与 `pipeline/`。** 片名、刀号、呼吸点、BGM、样片刀序、来源，全部写在 `films/<片目>/film.json` 与 `shots.json` 里；渲染器只认 `src/current.ts`（由 `pipeline/use.py` 生成）与稳定路径 `assets/bgm/bed.mp3`。

## 三 命名

| 对象 | 规则 | 例 |
|---|---|---|
| 片目目录 | **标题**（可带副题要点，不带版本） | `三种世家-秦到宋的一千五百年/` |
| 渲染产物 | `<标题>-<画幅>.mp4` | `三种世家-wide.mp4`、`三种世家-douyin.mp4`、`三种世家-douyin-1.mp4` |
| 素材 | `<来源>-<内容>.<ext>` | `ExternalVerification-table_nodes.csv` |
| 版本 | 只写 `versions/CHANGELOG.md`，不建目录、不进文件名 | — |

## 四 一条流水线

```bash
cd 影视基地
npm i                                   # 首次
python pipeline/use.py <片目>            # 切换当前片目（生成 src/current.ts + 拷 bed.mp3）
python pipeline/check_shots.py <片目>    # 六项自检，exit 0 才渲染
npm run studio                          # 预览
bash pipeline/render.sh <片目> all       # wide + douyin + sample30 + 三段切片
bash pipeline/build_bgm.sh <片目>        # 重建母带（响度打点自动打印）
python pipeline/make_narration.py <片目> # 从 shots.json 生成 narration.md
python pipeline/make_voice.py <片目>     # TTS 逐刀 → voice.wav ＋ voice.json（一句一刀）
python pipeline/mix.py <片目>            # 人声 −16 ＋ BGM −20（duck 6）→ −14 LUFS master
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
- 有解说时：人声 **-16 LUFS**（抖音 -14）、BGM **-20 LUFS**、人声段 duck 6 dB；整片 -.14 LUFS 由 loudnorm 收口；真峰 ≤ **-1.0 dBTP**。
- 无解说时：BGM 即主音轨，**-14.0 ±0.5 LUFS**。
- 呼吸 -6 dB/0.25 s；声断全片一次；音效 0–2 处。**成片必须 ebur128 复测。**

## 七 片目

| 片目 | 状态 | 备注 |
|---|---|---|
| `三种世家-秦到宋的一千五百年` | v3 已出片（300.1 s / 64 刀 / 993 字） | 六个历史片；前两版（90 s 默片、v2 音频偏小）见 `versions/CHANGELOG.md` |

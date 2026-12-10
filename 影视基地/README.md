# 影视基地（Film Base）

本目录把系列的文字产物变成**可核的短片**。当前服务对象：抖音（9:16）与 B 站／引用页（16:9）。

## 一 技术栈（A+B，定于 2026-12-10）

| 层 | 用什么 | 为什么 |
|---|---|---|
| **画面** | **SVG + CSS，直接写在 React 里**（不引 iframe、不截屏） | 沿用书里的版式（米色纸面／金线／宋体＋Times／Okabe–Ito）；SVG 是矢量，任意分辨率不糊 |
| **时间轴** | **Remotion 4.x**（`useCurrentFrame`／`interpolate`／`spring`／`Series`） | 帧级确定性、可重渲、可 diff；同一份代码出 9:16 与 16:9 |
| **字幕** | `@remotion/captions` + `subtitles.srt` | 与音轨同源，不手对 |
| **音频** | **免费可商用纯音乐 BGM**（Pixabay／FMA／Incompetech），人声只自己录 | 程序合成曲听感薄、TTS 机器腔重——这两样是 `deepseek-promo` 效果差的主因，**不搬** |
| **合成** | Remotion 直接出 MP4（H.264，30fps） | 一步到位 |
| **备用管道** | Playwright 逐帧截屏 → ffmpeg | 只在"镜头是复杂 DOM/CSS 动画、搬不进 SVG"时用 |

**不用的**：AI 视频模型（Sora/可灵等）。理由：文字必错、史实不可控、不可重渲——与"每帧都能被引用"的要求冲突。

### 为什么是 A+B 而不是纯 A

- 纯 Remotion：画面要在 JSX 里重写一遍版式，token 贵、风格易漂。
- 纯 HTML+截屏：改一个字要重截全片，且不能做帧级插值。
- **A+B**：**镜头是数据，渲染器只有一个**——`shots.json` 描述"哪一镜、什么元素、何时进、何时出、什么颜色"，`src/Scene.tsx` 负责把它画成 SVG 并按帧插值。**新增一镜 = 加一段 JSON，不写组件。**

## 二 目录

```
影视基地/
├── shots/            # 分镜数据：shots.json（唯一来源）＋每镜的补充 SVG 片段
├── src/              # Scene.tsx（渲染器）、Root.tsx（合成）、theme.ts（字体/配色/token）
├── assets/           # fonts/ bgm/ stills/（静帧、封面、字幕底图）
├── scripts/          # gen_bgm.py、render.sh、frames.py（备用管道）、check_shots.py
└── out/              # 渲染产物（不入版本）
```

## 三 命令

```bash
cd 影视基地
npm i                 # 首次
npx remotion studio                    # 预览
npm run render:wide                    # 1920×1080
npm run render:douyin                  # 1080×1920
npm run render:clips                   # 竖屏切三条各 100 s（ffmpeg）
npm run sample                         # 30 秒样片（宽＋竖）
python scripts/check_shots.py          # 分镜自检（时长、字数、颜色、灰条）
```

## 四 纪律（与书同一条）

1. **一镜只让一个量动**；同一镜里不进两个新概念。
2. **灰条 = 说不出**：史料缺的地方画灰，不画成"不知道"以外的任何东西。
3. **每个数字带快照日**；片尾给数据与代码的位置。
4. **不写判决句**：片子里不出现"谁对谁错"，只出现"哪一半测得出、哪一半测不出"。
5. **字体与配色只从 `src/theme.ts` 取**，不许在镜头里写死颜色。
6. **可重渲**：任何一帧都能由 `shots.json` + 代码重新生成；不手搓素材。

## 四之二 节奏（先读这个，再写镜头）

`docs/rhythm.md`：段落钩—承—转—合、镜长 3.5–5 s（最短 1.2／最长 8）、每 20–25 s 一次呼吸、动效只用两种曲线、剪辑点对 72 BPM 小节、每镜 ≤1 概念／3 元素／1 数字。**写 `shots.json` 之前先按那张 27 小节拍子表排一遍。**

## 五 从 deepseek-promo 借什么，不借什么

**借**：Remotion 工程骨架（`package.json`／`remotion.config.ts`／`Root.tsx` 结构）、`@remotion/captions` 的字幕用法、目录惯例（`public/` 静态资产、`out/` 产物）、`subtitles.srt` 的组织方式。

**不借**（三条，都是"效果不满意"的来源）：

1. **程序合成的 BGM**：正弦和弦＋kick，听感薄、节奏假。
2. **edge-tts 配音**：机器腔重，压平了句子的轻重。
3. **深色 + 粒子 + 渐变爆炸**的视觉：那是"技术宣传片"的语言，不是你的书。我们换成**米色纸面 + 金线 + 宋体**，动效只做位移与透明度，时长宁慢不快。

**改进四条**：① 一镜只让一个量动，每镜 ≥2.5 秒；② 字幕由 `shots.json` 的秒数驱动，不信 TTS 时间戳；③ 段落切换对齐 BGM 小节线（`beat` 字段）；④ 灰条＝说不出，敢留白。

## 五之二 现状（2026-12-11，v3）

**v3《三种世家：从秦到宋的一千五百年》已出片**：6 幕 64 刀 300.1 s，宽银幕＋竖屏＋三条 100 s 竖屏剪辑。
v2 的骨架一刀未动，v3 只改音频（−18 → −14 LUFS）与三处画面判断；片名改口径（秦到宋不是三百年，是 −221→1279 的一千五百年）。

| 文件 | 状态 |
|---|---|
| `package.json`／`tsconfig.json`／`remotion.config.ts` | remotion **4.0.549**；`typescript 5.5.4` |
| `src/theme.ts` | 纸面／金线／思源宋体＋黑体／Okabe–Ito；`enter 350`／`exit 250`／`stagger 60` |
| `src/Scene.tsx` | v3 渲染器：12 列栅格、常驻时间轴、幕标／出处、条带生长与折断、剖面图（七点＋“史料薄”竖灰条）、两张网格、打断式三档；**字幕按 4.5 字/秒排、句间 0.35 s、关键句 2.4 s 单屏并压暗其余元素** |
| `src/Root.tsx` | `Wide`／`Douyin`／`Sample30`＋**BGM 自动化**（16 处 −6 dB 呼吸、1 处 0.25 s 声断） |
| `shots/shots.json` | 唯一来源：64 刀，每刀 sec／src／caps／els；三处 `key` 关键句；1.7 的 `grid`；5.2 的灰条小字；剖面 `note` |
| `scripts/check_shots.py` | v3 自检：幕／刀／字（行长＋4.5 字秒）／呼吸／打断／剖面点数＋三处画面判断、标题口径、署名、禁词、`#hex` |
| `assets/bgm/` | `bed-v3.mp3`（CC BY 4.0，−13.7 LUFS，骑行后 LRA 2.0）＋ `scripts/build_bgm.sh`＋`ride_bed.py` 可重建 |
| `audio-report.txt` | 成片 ebur128：整片 −13.9 LUFS／真峰 −1.2 dBTP／30 个 10 s 窗 ＋ 100 ms 帧 CDF |
| `narration.md` | 121 句／993 字，带时间码与时长，供作者照读 |
| `out/` | `wide.mp4`／`douyin.mp4`（各 300.1 s，带音轨）／`douyin-1..3.mp4`（各 100 s）／`sample30.mp4` |

**常用命令**：

```bash
python scripts/check_shots.py          # 分镜自检（exit 0）
npm run render:wide / render:douyin    # 两条主片
npm run render:clips                   # 竖屏切三条 100 s
npm run sample                         # 30 秒样片
python scripts/audio_report.py out/wide.mp4 audio-report.txt
python scripts/make_narration.py       # 重出 narration.md
FF=/path/to/ffmpeg bash scripts/build_bgm.sh   # 重建 BGM 床
```

## 六 现成件（复用，不重写）

- `D:\0_Code\deepseek-md-exporter\deepseek-promo\`：已跑通的 Remotion 工程（`package.json`、`remotion.config.ts`、`src/`、`subtitles.srt`、`gen_bgm.py`、`make_voiceover.py`）。**以它为底板复制到本目录**，不另起新工程。
- `C:\Users\16103\.pi\agent\skills\remotion-*`（官方 v4.0.530）：create／markup／captions／render。
- 官方技能与本目录的版本差：官方 4.0.530，npm 最新 **4.0.549**；统一锁 **4.0.549**。

## 六 项目

1. 《门阀之争：用中古动力学拆双方》——90 秒 8 镜，v1，**已否**（无 BGM、无解说、密度低）。
2. 《三种世家：从秦到宋的一千五百年》——300 秒 6 幕 64 刀。v2 定骨架，v3 修音频与三处画面判断；
   片纲见 `docs/brief-v2.md`／`docs/brief-v3.md`，验收见 `shots/README.md`。

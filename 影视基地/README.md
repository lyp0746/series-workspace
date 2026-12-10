# 影视基地（Film Base）

本目录把系列的文字产物变成**可核的短片**。当前服务对象：抖音（9:16）与 B 站／引用页（16:9）。

## 一 技术栈（A+B，定于 2026-12-10）

| 层 | 用什么 | 为什么 |
|---|---|---|
| **画面** | **SVG + CSS，直接写在 React 里**（不引 iframe、不截屏） | 沿用书里的版式（米色纸面／金线／宋体＋Times／Okabe–Ito）；SVG 是矢量，任意分辨率不糊 |
| **时间轴** | **Remotion 4.x**（`useCurrentFrame`／`interpolate`／`spring`／`Series`） | 帧级确定性、可重渲、可 diff；同一份代码出 9:16 与 16:9 |
| **字幕** | `@remotion/captions` + `subtitles.srt` | 与音轨同源，不手对 |
| **配音／BGM** | Python 生成（`scripts/gen_bgm.py`）＋人工配音或 TTS | 版权干净 |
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
npm run render:douyin                  # 1080×1920
npm run render:wide                    # 1920×1080
python scripts/check_shots.py          # 分镜自检（时长、字数、颜色、灰条）
```

## 四 纪律（与书同一条）

1. **一镜只让一个量动**；同一镜里不进两个新概念。
2. **灰条 = 说不出**：史料缺的地方画灰，不画成"不知道"以外的任何东西。
3. **每个数字带快照日**；片尾给数据与代码的位置。
4. **不写判决句**：片子里不出现"谁对谁错"，只出现"哪一半测得出、哪一半测不出"。
5. **字体与配色只从 `src/theme.ts` 取**，不许在镜头里写死颜色。
6. **可重渲**：任何一帧都能由 `shots.json` + 代码重新生成；不手搓素材。

## 五 现成件（复用，不重写）

- `D:\0_Code\deepseek-md-exporter\deepseek-promo\`：已跑通的 Remotion 工程（`package.json`、`remotion.config.ts`、`src/`、`subtitles.srt`、`gen_bgm.py`、`make_voiceover.py`）。**以它为底板复制到本目录**，不另起新工程。
- `C:\Users\16103\.pi\agent\skills\remotion-*`（官方 v4.0.530）：create／markup／captions／render。
- 官方技能与本目录的版本差：官方 4.0.530，npm 最新 **4.0.549**；统一锁 **4.0.549**。

## 六 首个项目

《门阀之争：用中古动力学拆双方》——90 秒，8 镜，见 `shots/README.md`。

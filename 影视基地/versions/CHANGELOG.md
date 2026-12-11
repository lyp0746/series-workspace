# 影视基地 版本流水

> 一行一期：日期 ＋ 改了什么。不建目录副本，不写 v1/v2 目录。

## 2026-12-11 · v4《三种世家：从秦到宋的一千五百年》——上 AI 配音、修屏幕完整性

- **解说**：字幕版（993 字）→ 录像版 **1462 字**（4.87 字/秒，按 5.0 字/秒写）；六幕各三件事齐，
  每句一刀：从刀首 +0.08 s 起播，不跨刀（voice.json 逐句可核）。字幕由解说稿按标点切行，与配音同源。
- **配音**：edge-tts 7.4.2 · **zh-CN-YunjianNeural**（中低音），rate +45%，pitch −2Hz；
  片尾标「配音：edge-tts · zh-CN-YunjianNeural（AI 语音）」，不冒充真人。`pipeline/make_voice.py`。
- **混音**：人声 −16 LUFS、BGM −20 LUFS、人声段 duck −6 dB（0.15 s 斜坡）、整片 **−14.0 LUFS**／真峰 **−1.1 dBTP**；
  `pipeline/mix.py` 出一轨 master，渲染器只放这一条（v3 的呼吸/声断自动化停用）。`audio-report.txt` 人声与成片各一份。
- **屏幕完整性**：渲染器加自动收字（估宽超列宽按比例降字号，下限 0.62，绝不裁）；竖版字号 1.16 → 1.00（按栏宽比例）；
  字幕改「整刀一屏、多行堆叠」；剖面图整体下移，避免副题与轴注相撞。
  `pipeline/check_shots.py` 新增五条：安全区、估宽不超（两套版式都算）、单行 ≤18 字、每刀 ≤刀长×6 字/秒、长句必须切行。
- 骨架未动：6 幕 64 刀 300.1 s、七学者剖面、打断三档只一次（450）、三色只用 theme、禁 #hex／渐变／粒子。
- 产物：`三种世家-wide/douyin/douyin-1..3/sample30.mp4`、`audio-report.txt`、`narration.md`（句级时间码）、`voice.json`。

## 2026-12-11 · 流水线改造（多片共用一套引擎）

- **目录改为多片**：`films/<片目标题>/` 一片一目录（film.json／shots.json／narration.md／bgm／materials／docs／notes／out）；共享件上移为 `src/`（渲染器）、`pipeline/`（脚本）、`assets/fonts`、`assets/bgm/bed.mp3`、`docs/rhythm.md`。
- **新增 `pipeline/use.py`**：切换片目 → 生成 `src/current.ts`（内联 film+shots）＋把片目 BGM 拷到稳定路径 `assets/bgm/bed.mp3`。**渲染器不再读任何片目文件**，片名/刀号/呼吸点/BGM/样片刀序/breakbeat 全部来自 `film.json`。
- **脚本参数化**：`check_shots.py`／`build_bgm.sh`／`make_narration.py` 接受片目；新增 `render.sh`（use→check→render→切片，一条命令）与 `cut_clips.sh`（三段 100 s，重编码切）。
- **命名**：产物 `<标题>-wide.mp4`／`-douyin.mp4`／`-douyin-1..3.mp4`；素材 `<来源>-<内容>.<ext>`；版本只写本文件。
- `src/Root.tsx` 去掉三处片目硬编码（BGM 路径、`MUTE` 的刀号、`SAMPLE` 刀序），改由 `film.json` 的 `audio.breakbeat`／`audio.mute_sec`／`audio.breath_db`／`sample` 驱动。
- deleted 影视基地/out/*.mp4（6 件，v2/v3 旧产物）— 派生自 films/<片目>/out，产物按片目存放 — rebuild: bash pipeline/render.sh
- Smoke test：`npx remotion still` 第 90 帧渲染通过（109 KB）。

## 2026-12-11 · v3《三种世家：从秦到宋的一千五百年》

- **片名改口径**：秦到宋是 −221→1279 的一千五百年，不是三百年（v1/v2 的副题写错）。标题、0.1 副题、README、档案同步。
- **音频重做**（v2 的硬伤是"声音小"）：BGM 母带 −18.0 → **−13.9 LUFS**、真峰 −1.2 dBTP、LRA 2.3；
  重建链 `scripts/build_bgm.sh` ＋ `scripts/ride_bed.py`（40 s 起循环 → 慢速电平骑乘 → loudnorm → 局部抬升＋限幅 → MP3）。
  呼吸 16 处改 −6 dB（0.25 s 斜坡，1.2 s 窗），**声断只留 1 处**（450 国史案 0.25 s）。新增 `audio-report.txt`。
- **解说**：作者未录，出**朗读级字幕版**——每屏 1 句 ≤18 字，按 4.5 字/秒排，句间 0.35 s；
  三句关键判断（谁在验／不数分母／测不出的那一半）单屏 2.4 s 并压暗其余元素。新增 `narration.md`（121 句／993 字／时间码）。
- **三处画面判断**：剖面图甲列右侧加竖灰条＋“乙丙两列史料薄：能定位的人本来就少”；
  1.7“介质≠档位”改成两张并排小网格（同屏只亮右侧）；5.2 灰条下加“史料缺口清单：附录 F.6”。
- `check_shots.py` 升到 v3：六项（幕／刀／字／呼吸／打断／剖面点数）＋三处画面判断、标题口径、署名、禁词、`#hex`。exit 0。
- 骨架未动：6 幕 64 刀 300.1 s、七学者剖面、打断三档只一次。
- deleted assets/bgm/bed-echoes-of-time-v2.mp3 — 派生自 v2 的 −18 LUFS 床 — 由 bed-v3.mp3 取代（build_bgm.sh 可从源曲重建）

## 2026-12-11 · v2《三种世家：秦到宋的三百年换手》（副题口径有误，见 v3）

- 6 幕 64 刀 300.1 s；`wide.mp4` 1920×1080 ＋ `douyin.mp4` 1080×1920 ＋ `douyin-1..3.mp4` 各 100 s。
- `shots.json` 换 v2 结构：`meta`（时间轴 −221→1279／七位学者／曲目）＋ `acts[].beats[]`。
- `Scene.tsx` 重写：12 列栅格、常驻时间轴、幕标／出处、横竖两套版式、剖面图七点逐亮。
- 音频首次补上（−18.0 LUFS）；解说为字幕版。
- 片纲 `docs/brief-v2.md`，验收记录 `shots/README.md`。

## 2026-12-11 · v2《三种世家：秦到宋的三百年换手》

- 6 幕 64 刀 300.1 s；`wide.mp4` 1920×1080 ＋ `douyin.mp4` 1080×1920 ＋ `douyin-1..3.mp4` 各 100 s。
- `shots.json` 换 v2 结构：`meta`（时间轴 −221→1279／七位学者／曲目）＋ `acts[].beats[]`（每刀 sec／src／caps／els）。
  新增元素：`box`／`num`／`chart`；条带加 `frm`（生长）与 `brk`（折断）；字幕按刀等分，一行一次。
- `Scene.tsx` 重写为 v2 渲染器：12 列栅格、常驻时间轴（标记逐刀落下）、幕标／出处、横竖两套版式、剖面图七点逐亮。
- `check_shots.py` 重写：幕／刀长／字幕行长与密度（320–380 字/分）／每 30 s 年份与出处／灰条用法／
  呼吸间隔／打断三档只此一次／剖面七点序列／禁词／`#hex`。exit 0。
- 音频补上（v1 最大缺陷）：`assets/bgm/bed-echoes-of-time-v2.mp3`，Kevin MacLeod《Echoes of Time v2》，
  CC BY 4.0，60–62 BPM，285.2 s 源曲 → 300.2 s 循环床，**−18.0 LUFS**／真峰 −2.2 dBTP；
  `scripts/build_bgm.sh` 可复现；片尾 5.3 有署名行。
- 解说：未录，出**字幕版**（字幕即解说词，1618 字／323 字每分）。
- 片纲见 `docs/brief-v2.md`，验收记录见 `shots/README.md`。

## 2026-12-11 · v1《门阀之争：用中古动力学拆双方》90.1 s（已否）

- 8 段 26 刀 90.1 s，默片＋字幕，抖音与横版各一条。
- **否决四条**：没有 BGM、没有解说、内容错（讲争论而非讲理论）、密度过低。
- 保留作参照：`out/` 内文件已删除，源码留在此前的提交里。

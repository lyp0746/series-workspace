# 影视基地 版本流水

> 一行一期：日期 ＋ 改了什么。不建目录副本，不写 v1/v2 目录。

## 2026-12-16 · v6 论证动效落地 ＋ 五集齐（E0–E4）＋ 密度基线入库

- 规范：`docs/longform.md` 升 v6——§4.4 动效白名单只四类（条带生长／折断、游标推进、数字滚值、多值并排生长），
  装饰动效（粒子／发光／渐变／转场光效／缩放弹跳／旋转／逐字弹入／背景呼吸）出现即回退；§4.5 片头署名 3.0 s 与片尾出处；
  §4.6 防重叠硬门（字幕 ≤3 行、块底距时间轴 ≥10 px、元素字形盒不进时间轴带）。`docs/standard.md` 同步两条硬条款。
- 新增 `pipeline/layout.py`：五集唯一版式入口（落点、字号、动效规则统一），各集不再手写 y 与 size。
- 渲染器 `src/Scene.tsx`／`src/Root.tsx` 只加三个能力：游标推进、数字滚值、多值并排生长；不做任何装饰动效。
- 门禁：`check_shots.py` 全量覆盖 v6（幕数／总长／刀数／刀长／字数／关键句／打断参数／署名），阈值读 `meta.check`；
  `screen_check.py` 每幕 60 帧、interrupt 刀显式豁免。
- 密度基线（刀数口径，写入 `docs/SERIES-v5.md §8`）：纯字卡 E0 82.6%／E1 76.9%／E2 86.7%／E3 85.0%／E4 84.6%；
  单刀元素均 1.74／1.94／1.61／1.59／1.70。新集须落在 76–87%，高过 87% 是论证元素给少了。
- 交付：E0 596.7 s／92 刀；E1 880.9 s／108 刀；E2 931.9 s／165 刀；E3 924.7 s／160 刀；E4 954.3 s／182 刀。
  五集 `check_shots` 与 `screen_check` 均 exit 0；E4 仅 interrupt 刀（314.9 s）按设计越界并豁免。
- E4 过程：初版总长 986.2 s 超 960 上限，合并 10 组回声式短问答消除 4.2 s 刀长下限空窗；7 刀在 1.15x 下仍塞不下，
  逐刀加 `extra` 补足刀长（不删论证），终版 954.3 s。
- 音频：五集均 −14.0 LUFS／−1.2 dBTP，BGM LRA ≤5.3（阈值 10），语速中位 4.17 字/秒。
- 清理一次性产物：`tmp_base/`（三集旧 shots 快照）、`tmp_ovl.py`／`tmp_ovl2.py`（压轴测算）、`_t.wav`（试听残留）。
- 遗留（人工项，脚本判不了）：五集音色是否贴题材、BGM 有无副歌人声、是否用音乐代替论证——需人工听审。

## 2026-12-15 · BGM 换曲（Echoes of Time v2 → Rest Now）＋ 三集重制

- 换曲原因：旧曲听感被否（换床 12-14，三集重混重渲 12-15 收口）。新曲 `Rest Now`（Eugenio Mininni，Mixkit Stock Music Free License，免费商用、无需署名），
  源曲 LRA 5.3（全程平、无副歌推起、无密集鼓点），300.2 s 单段床 → 骑乘后 LRA 2.2。
- 母带链一字未动（人声 −16／BGM −18／duck 9 dB／loudnorm −14.0、TP −1.2）；只把 `build_bgm.sh` 的 `SRC_URL` 换成
  `https://assets.mixkit.co/music/584/584.mp3`，并支持 `SRC_URL=...` 临时覆盖。`assets/bgm` 由 39 MB 降到 9.2 MB（旧长床删除）。
- 片尾署名那一刀同步换词：E1 5.0 → 11.3 s、E2 10.66 → 11.26 s、E3 13.9 s（E3 只换文本）。
  其余台词与刀长一字未改；三集时长 E1 874.55→880.85 s、E2 931.28→931.88 s、E3 921.4→924.7 s。
- `check_shots.py` 的署名检查改读 `meta.check.credit_bgm`（缺省仍回落 Kevin MacLeod／CC BY 4.0）。
- 三集全部重混、重渲：母带均 −14.0 LUFS／−1.2 dBTP；BGM LRA E1 5.0／E2 4.7／E3 4.1（阈值 10）。

## 2026-12-13 · 验收门加固（不改成片）

- `screen_check.py` 重写：每幕 4 帧 → **60 帧**（4 帧采样会漏掉 4.7 s 宽的缺陷窗口，等于假绿）；
  幕数不再写死 6；`interrupt` 刀显式豁免（三档推近按设计越界），逐帧列出、不计入判据；
  抽检尺寸按被检文件实际画幅（douyin 9:16 不再按 16:9 拉伸）；`--file`／`--per` 支持空格与等号两种写法。
- `check_shots.py` 去片目硬编码：幕数／总长／刀数／刀长／说词字数／关键句词面／三档参数全改读
  `shots.json` 的 `meta.check`，缺省＝短片值；缺 `required_phrases` 时告警，不再静默跳过。
- `docs/standard.md` 贴边抽检与交付门同步为 360 帧（两片实测 356／354 帧过）；
  `docs/longform.md` 补 `meta.check` 键名表——长片过不了门的根因是阈值没进数据。
- `.gitignore` 补 `films/*/bgm/*.mp3`、`__pycache__/`。

## 2026-12-11 · v1《心灵的分岔：六个提问读一百五十年》

- 6 幕 61 刀 300.1 s；wide 1920×1080／douyin 1080×1920／douyin-1..3 各 100 s／sample30。
- 六核重读：看见／记住／跟上／选择／讲述／临界，每幕 10–11 刀；说词 1450 字，61 句逐刀吸附。
- 三色＝三类流派：甲 精神分析（蓝）／乙 行为与认知（橙）／丙 人本与系统（绿）；灰只用于“说不出”。
- 时间轴 1879→2026 常驻；剖面图 24 章 × 六核，逐刀点亮一章；临界列灰条“这里只有 1 章”。
- 打断三档 1.0→1.6→2.6 一次，钉在 5.3“2015 年 39/100”。
- 音频：人声 −16 LUFS、BGM −20 LUFS、duck −6 dB、成片 −14.0 LUFS／−1.2 dBTP；配音 edge-tts zh-CN-YunjianNeural。
- 两道门：`check_shots.py` exit 0；`screen_check.py` 24 帧 0.00% 边带墨点。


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
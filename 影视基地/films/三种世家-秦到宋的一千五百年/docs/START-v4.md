# 启动提示词（v4）

```
重做《三种世家：从秦到宋的一千五百年》为 v4：加 AI 配音、修屏幕完整性。
v3 已出片（300.1 s / 64 刀 / 字幕版 993 字 / −13.9 LUFS），骨架不动。

工作区 D:\0_Article\影视基地（多片流水线：films/<片目>/ 分片目，pipeline/ 共享脚本）。
先读：films\三种世家-秦到宋的一千五百年\docs\brief-v4.md（本轮只改什么）、
docs\rhythm.md、README.md（目录契约与命名）、assets\bgm\README.md（新音频口径）。
再看 v3 产物：films\<片目>\out\、shots.json、narration.md。

改两件：

1 解说（新口径：允许 AI 配音）
 · 台词按 5.0 字/秒写，300 s ≈ 1500 字（1450–1600），比 v3 的 993 字多一半；
   每幕的三件事见 brief-v4 §一，不许跳。
 · 配音：纪录片腔中低音、5.0 字/秒；片尾标「配音：<模型名>」，不冒充真人；真人录音不混用。
 · 对齐：TTS 生成后按句切，**每句吸附到刀界 ±0.3 s**，一句不跨刀；刀长不够改词不改刀。
 · 混音：人声 −16 LUFS、BGM −20 LUFS、人声段 duck 6 dB、整片 loudnorm 到 −14.0±0.5 LUFS、
   真峰 ≤ −1.0 dBTP；交 audio-report.txt（人声与成片各一份）与 voice.json（模型/音色/语速/日期）。
 · 字幕由解说稿生成，与配音逐句对齐，不再另写一套。
2 屏幕完整性
 · 安全区 y ∈ [0.02, 0.88]（竖版上下留 220 px）；单行估宽（中文 1em／西文 0.55em）不得超可用宽度；
   超了预切行或降字号，不许裁。
 · 字幕单行 ≤18 字，每刀字幕 ≤ 刀长×6 字/秒；长句在 shots.json 里切多行。
 · check_shots.py 已加这五条，exit 0 才渲染。

其余不动：6 幕 64 刀 300 秒、七学者剖面（每人一句“让出什么”）、打断式三档只一次（450 国史案）、
三色只用 theme.ts、禁 #hex/渐变/粒子、灰条=说不出、句尾快照日与出处。

流程：python pipeline\use.py <片目> → 改 shots.json（台词/字幕/对齐）→ python pipeline\check_shots.py <片目>
→ 出 30 秒样片验四条（人声可懂、字幕不截断、三色可辨、一镜一量）→ bash pipeline\render.sh <片目> all。

交付：<标题>-wide.mp4／-douyin.mp4／-douyin-1..3.mp4／-sample30.mp4／narration.md（句级时间码）／
audio-report.txt／voice.json／shots.json／check_shots.py exit 0；更新 versions\CHANGELOG.md 一行。
```

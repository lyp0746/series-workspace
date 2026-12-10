# -*- coding: utf-8 -*-
"""从 shots.json 生成 narration.md：字幕全文 + 时间码（供作者照读）。"""
import json, io, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import sys
P = f"D:/0_Article/影视基地/films/{sys.argv[1] if len(sys.argv)>1 else '三种世家-秦到宋的一千五百年'}/shots.json"
d = json.load(io.open(P, encoding="utf-8"))
acts = d["acts"]

def tc(t):
    m = int(t // 60); s = t - m * 60
    return "%d:%04.1f" % (m, s)

rows = []
t = 0.0
total_chars = 0
for a in acts:
    rows.append({"kind": "act", "t": t, "text": "幕 %s · %s" % (a["id"], a["title"])})
    for b in a["beats"]:
        caps = b["caps"]
        durs = [2.4 if b.get("key") else max(1.2, len(c) / 4.5) for c in caps]
        acc = t
        for c, du in zip(caps, durs):
            rows.append({"kind": "line", "t": acc, "dur": du, "text": c,
                         "beat": b["id"], "key": b.get("key", False)})
            acc += du + 0.35
            total_chars += len(c)
        t += b["sec"]

out = []
out.append("# 解说词（朗读级字幕全文）")
out.append("")
out.append("《%s》｜总长 %.1f s｜%d 句｜%d 字（%.0f 字/分）" %
           (d["meta"]["title"], t, sum(1 for r in rows if r["kind"] == "line"),
            total_chars, total_chars / (t / 60)))
out.append("")
out.append("**读法**：每屏一句，按每秒 4.5 字读，句间停 0.35 s；标 ★ 的三句单独停 2.4 s（画面其余元素同时压暗）。")
out.append("录完后把音轨交给 `assets/bgm/` 同一套混音参数：人声 −14 LUFS，BGM duck 到 −24 LUFS。")
out.append("")
out.append("## 全文与时间码")
out.append("")
out.append("| 时间码 | 时长 | 句 |")
out.append("|---|---|---|")
for r in rows:
    if r["kind"] == "act":
        out.append("| **%s** | | **%s** |" % (tc(r["t"]), r["text"]))
    else:
        out.append("| %s | %.1f s | %s%s |" % (tc(r["t"]), r["dur"], "★ " if r["key"] else "", r["text"]))
out.append("")
out.append("## 连读稿（不带时间码）")
out.append("")
buf = []
for r in rows:
    if r["kind"] == "act":
        if buf:
            out.append("")
            buf = []
        out.append("### %s" % r["text"])
        out.append("")
    else:
        out.append(("★ " if r["key"] else "") + r["text"])
out.append("")
io.open("D:/0_Article/影视基地/narration.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
print("narration.md:", len([r for r in rows if r["kind"] == "line"]), "句", total_chars, "字")

# -*- coding: utf-8 -*-
"""分镜自检 v2（6 幕 / 64 刀 / 300 s）。exit 0 = 过。

查：段与刀长、字幕密度与行长、每 30 秒的年份与出处、元素与颜色、
灰条用法、呼吸点间隔、打断式三档（全片一次）、剖面图七点、禁词。
"""
import json, os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOT = os.path.join(BASE, "shots", "shots.json")
PAL = {"paper", "ink", "sub", "gold", "line", "grey", "a", "b", "c"}
OK_TYPE = {"title", "sub", "text", "band", "grey", "box", "num", "chart", "arrow"}
BODY = {"text", "band", "grey", "box", "num", "arrow"}
BAN = ["必然", "注定", "不可避免", "无法消除", "死路"]
SCHOLARS = ["陈寅恪", "唐长孺", "田余庆", "川胜义雄", "谷川道雄", "祝总斌", "仇鹿鸣"]


def main():
    raw = open(SHOT, encoding="utf-8").read()
    d = json.loads(raw)
    meta, acts = d["meta"], d["acts"]
    bad, warn = [], []

    # ── 结构 ────────────────────────────────────────────────
    total = sum(a["sec"] for a in acts)
    if not (285 <= total <= 315):
        bad.append("总长 %.1fs 不在 285–315" % total)
    if len(acts) != 6:
        bad.append("幕数 %d ≠ 6" % len(acts))
    beats = [b for a in acts for b in a["beats"]]
    if len(beats) < 55:
        bad.append("刀数 %d < 55" % len(beats))
    for a in acts:
        s = sum(b["sec"] for b in a["beats"])
        if abs(s - a["sec"]) > 0.05:
            bad.append("幕 %s 标称 %.2f，刀和 %.2f" % (a["id"], a["sec"], s))
        for b in a["beats"]:
            if not (4.5 <= b["sec"] <= 5.0):
                bad.append("%s 刀长 %.3f 不在 4.5–5.0" % (b["id"], b["sec"]))

    # ── 字幕：行长、密度、单行时长 ───────────────────────────
    chars = 0
    for b in beats:
        caps = b.get("caps") or []
        if not (1 <= len(caps) <= 3):
            bad.append("%s 字幕 %d 行（1–3）" % (b["id"], len(caps)))
        slot = b["sec"] / max(1, len(caps))
        if slot < 1.6:
            bad.append("%s 单行 %.2fs < 1.6s" % (b["id"], slot))
        for L in caps:
            chars += len(L)
            if len(L) > 18:
                bad.append("%s 单行 %d 字 > 18：%s" % (b["id"], len(L), L))
        if not b.get("src"):
            bad.append("%s 缺出处" % b["id"])
    cpm = chars / (total / 60.0)
    if not (320 <= cpm <= 380):
        bad.append("解说密度 %.0f 字/分（320–380）" % cpm)

    # ── 元素与颜色 ─────────────────────────────────────────
    for b in beats:
        body = [e for e in b["els"] if e["k"] in BODY]
        if len(body) > 3:
            bad.append("%s 正文元素 %d > 3" % (b["id"], len(body)))
        for e in b["els"]:
            if e["k"] not in OK_TYPE:
                bad.append("%s 未知元素 %s" % (b["id"], e["k"]))
            c = e.get("c")
            if c and c not in PAL:
                bad.append("%s 颜色 %s 不在 theme" % (b["id"], c))
            if c == "grey" and e["k"] not in ("grey", "box", "band"):
                bad.append("%s 灰只用于说不出" % b["id"])
    if re.search(r"#[0-9a-fA-F]{3,6}", raw):
        bad.append("shots.json 里出现 #hex")

    # ── 禁词 ────────────────────────────────────────────────
    textblob = " ".join(" ".join(b.get("caps", [])) + " ".join(e.get("t", "") for e in b["els"]) for b in beats)
    for w in BAN:
        if w in textblob:
            bad.append("禁词：%s" % w)

    # ── 呼吸点：≥8 处，间隔 ≤35 s ────────────────────────────
    t, marks = 0.0, []
    for b in beats:
        if b.get("breathe"):
            marks.append((b["id"], round(t, 1), b["breathe"]))
            t += b["sec"]
        else:
            t += b["sec"]
    if len(marks) < 8:
        warn.append("呼吸点只有 %d 处（建议 ≥8，每 20–25 s 一次）" % len(marks))
    prev = 0.0
    for bid, at, kind in marks:
        if at - prev > 35:
            warn.append("呼吸 %s 距上一处 %.0fs（>35s）" % (bid, at - prev))
        prev = at

    # ── 打断式三档：全片一次 ────────────────────────────────
    iv = [(a["id"], b["id"], b["interrupt"]) for a in acts for b in a["beats"] if b.get("interrupt")]
    if len(iv) != 1:
        bad.append("打断式三档出现 %d 次（全片只允许 1 次）" % len(iv))
    else:
        aid, bid, c = iv[0]
        if aid != "3":
            bad.append("三档硬跳应在第 3 幕（折断），实际幕 %s" % aid)
        if c["scales"] != [1.0, 1.6, 2.6]:
            bad.append("三档应为 1.0→1.6→2.6")
        if c.get("last_hold", 0) < 45:
            bad.append("末档 hold %s < 45 帧" % c.get("last_hold"))
        if c.get("pulse", [0, 0])[1] != 2:
            bad.append("跳变脉冲应为 2 帧")

    # ── 剖面图：七点逐点亮 ─────────────────────────────────
    chart = [b for b in beats for e in b["els"] if e["k"] == "chart"]
    focus = [e["focus"] for b in beats for e in b["els"] if e["k"] == "chart"]
    if focus != list(range(7)):
        bad.append("剖面图焦点序列 %s ≠ 0..6" % focus)
    sch = meta.get("scholars", [])
    if [s["name"] for s in sch] != SCHOLARS:
        bad.append("七位学者不全或次序不对：%s" % [s["name"] for s in sch])
    for nm in SCHOLARS:
        if nm not in textblob:
            bad.append("正文未出现学者：%s" % nm)

    # ── 三介质各有一次生长/折断 ────────────────────────────
    grow = {c: 0 for c in "abc"}
    for b in beats:
        for e in b["els"]:
            if e["k"] == "band" and ("frm" in e or "brk" in e):
                grow[e["c"]] += 1
    for c in "abc":
        if grow[c] == 0:
            bad.append("介质 %s 没有一次生长或折断的可视动作" % c)

    # ── 每 30 秒：年份 + 出处 ──────────────────────────────
    t = 0.0
    bins = {}
    for b in beats:
        k = int(t // 30)
        has_year = ("year" in b) or any(re.search(r"\d", e.get("t", "")) for e in b["els"])
        bins.setdefault(k, [False, False])
        bins[k][0] = bins[k][0] or has_year
        bins[k][1] = True  # 每一刀都带 src
        t += b["sec"]
    for k, (hasy, hass) in sorted(bins.items()):
        if not hasy:
            warn.append("%d–%ds 段没有年份" % (k * 30, (k + 1) * 30))

    # ── 时间轴 ─────────────────────────────────────────────
    tl = meta.get("timeline", {})
    if (tl.get("from"), tl.get("to")) != (-221, 1279):
        bad.append("时间轴端点应为 −221→1279")
    ids = {b["id"] for b in beats}
    for m in tl.get("marks", []):
        if m["at"] not in ids:
            bad.append("时间轴标记 %s 指向不存在的刀" % m["label"])

    for x in bad:
        print("E ", x)
    for x in warn:
        print("w ", x)
    print("%d 幕｜%d 刀｜%.1fs｜字 %d（%.0f/分）｜呼吸 %d｜打断 %d 次｜剖面 %d 点"
          % (len(acts), len(beats), total, chars, cpm, len(marks), len(iv), len(focus)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

# -*- coding: utf-8 -*-
"""分镜自检 v3（6 幕 / 64 刀 / 300 s / 朗读级字幕）。exit 0 = 过。

六项主线：幕 / 刀 / 字（行长与 4.5 字秒节奏）/ 呼吸 / 打断 / 剖面点数。
另查：标题口径、三处画面判断、灰条用法、禁词、#hex、出处、署名。
"""
import json, os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILMS = os.path.join(BASE, "films")

def film_dir(argv):
    ds = sorted(d for d in os.listdir(FILMS) if os.path.isdir(os.path.join(FILMS, d)))
    if not argv:
        return os.path.join(FILMS, ds[0]) if ds else FILMS
    p = os.path.join(FILMS, argv[0])
    if not os.path.isdir(p):
        raise SystemExit("片目不存在：" + argv[0])
    return p

DIR = film_dir([a for a in os.sys.argv[1:] if not a.startswith("-")])
SHOT = os.path.join(DIR, "shots.json")
PAL = {"paper", "ink", "sub", "gold", "line", "grey", "a", "b", "c"}
OK_TYPE = {"title", "sub", "text", "band", "grey", "box", "num", "chart", "arrow", "grid"}
BODY = {"text", "band", "grey", "box", "num", "arrow"}
BAN = ["必然", "注定", "不可避免", "无法消除", "死路"]
SCHOLARS = ["陈寅恪", "唐长孺", "田余庆", "川胜义雄", "谷川道雄", "祝总斌", "仇鹿鸣"]
CPS = 4.5      # 字/秒
GAP = 0.35     # 句间
KEY = 2.4      # 关键句单屏


def main():
    raw = open(SHOT, encoding="utf-8").read()
    d = json.loads(raw)
    meta, acts = d["meta"], d["acts"]
    bad, warn = [], []
    beats = [b for a in acts for b in a["beats"]]
    total = sum(a["sec"] for a in acts)

    # ── 幕 ─────────────────────────────────────────────
    if len(acts) != 6:
        bad.append("幕数 %d ≠ 6" % len(acts))
    if not (285 <= total <= 315):
        bad.append("总长 %.1f s 不在 285–315" % total)
    for a in acts:
        s = sum(b["sec"] for b in a["beats"])
        if abs(s - a["sec"]) > 0.05:
            bad.append("幕 %s 标称 %.2f，刀和 %.2f" % (a["id"], a["sec"], s))

    # ── 刀 ─────────────────────────────────────────────
    if len(beats) < 55:
        bad.append("刀数 %d < 55" % len(beats))
    for b in beats:
        if not (4.5 <= b["sec"] <= 5.0):
            bad.append("%s 刀长 %.3f 不在 4.5–5.0" % (b["id"], b["sec"]))

    # ── 字：行长 + 4.5 字/秒节奏 ────────────────────────
    chars, keys = 0, []
    for b in beats:
        caps = b.get("caps") or []
        if not (1 <= len(caps) <= 3):
            bad.append("%s 字幕 %d 行（1–3）" % (b["id"], len(caps)))
        for c in caps:
            chars += len(c)
            if len(c) > 18:
                bad.append("%s 单行 %d 字 > 18：%s" % (b["id"], len(c), c))
        if b.get("key"):
            keys.append(b["id"])
            if len(caps) != 1:
                bad.append("%s 关键句应单屏" % b["id"])
            need = KEY
            if len(caps[0]) > KEY * CPS + 0.5:
                bad.append("%s 关键句 %d 字，2.4 s 读不完" % (b["id"], len(caps[0])))
        else:
            need = sum(len(c) / CPS for c in caps) + GAP * (len(caps) - 1)
        if need > b["sec"] - 0.05:
            bad.append("%s 字幕需要 %.2f s，刀长只有 %.2f s" % (b["id"], need, b["sec"]))
        if not b.get("src"):
            bad.append("%s 缺出处" % b["id"])
    if len(keys) != 3:
        bad.append("关键句 %d 处（应为 3：谁在验／不数分母／测不出的那一半）" % len(keys))
    joined = " ".join(" ".join(b.get("caps", [])) for b in beats)
    for w in ("不数分母", "谁在验", "测不出的那一半"):
        if w not in joined:
            bad.append("关键句缺席：%s" % w)
    cpm = chars / (total / 60.0)

    # ── 呼吸 ───────────────────────────────────────────
    t, marks = 0.0, []
    for b in beats:
        if b.get("breathe"):
            marks.append((b["id"], round(t, 1)))
        t += b["sec"]
    if len(marks) < 8:
        warn.append("呼吸点只有 %d 处" % len(marks))
    prev = 0.0
    for bid, at in marks:
        if at - prev > 35:
            warn.append("呼吸 %s 距上一处 %.0f s" % (bid, at - prev))
        prev = at

    # ── 打断：全片一次 ─────────────────────────────────
    iv = [(a["id"], b) for a in acts for b in a["beats"] if b.get("interrupt")]
    if len(iv) != 1:
        bad.append("打断式三档 %d 次（只允许 1 次）" % len(iv))
    else:
        aid, b = iv[0]
        c = b["interrupt"]
        if aid != "3" or b["id"] != "3.6":
            bad.append("三档应钉在 3.6（450 国史案）")
        if c["scales"] != [1.0, 1.6, 2.6]:
            bad.append("三档应为 1.0→1.6→2.6")
        if c.get("last_hold", 0) < 45:
            bad.append("末档 hold %s < 45 帧" % c.get("last_hold"))
        if c.get("pulse", [0, 0])[1] != 2:
            bad.append("跳变脉冲应为 2 帧")

    # ── 剖面：七点逐亮 + 灰条标注 ───────────────────────
    focus = [e["focus"] for b in beats for e in b["els"] if e["k"] == "chart"]
    if focus != list(range(7)):
        bad.append("剖面图焦点序列 %s ≠ 0..6" % focus)
    if [s["name"] for s in meta.get("scholars", [])] != SCHOLARS:
        bad.append("七位学者不全或次序不对")
    notes = [e.get("note") for b in beats for e in b["els"] if e["k"] == "chart"]
    if not any(n and "史料薄" in n for n in notes):
        bad.append("剖面图缺“史料薄”标注")

    # ── 三处画面判断 ───────────────────────────────────
    def beat(bid):
        return next(x for x in beats if x["id"] == bid)
    if not any(e["k"] == "grid" for e in beat("1.7")["els"]):
        bad.append("1.7 应为两张并排小网格")
    if sum(1 for e in beat("5.2")["els"] if e["k"] == "grey") != 1:
        bad.append("5.2 应保留灰条")
    if not any("附录 F.6" in (e.get("t") or "") for e in beat("5.2")["els"]):
        bad.append("5.2 缺“史料缺口清单：附录 F.6”")

    # ── 标题口径 ───────────────────────────────────────
    if "三百年" in meta.get("title", "") or "三百年" in raw.replace("三百年换手", ""):
        if "三百年" in meta.get("title", ""):
            bad.append("标题仍写“三百年”：%s" % meta["title"])
        else:
            warn.append("正文里仍有“三百年”，请确认指代")
    if "一千五百年" not in meta.get("title", ""):
        warn.append("标题未写“一千五百年”：%s" % meta.get("title"))

    # ── 元素与颜色 ─────────────────────────────────────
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

    # ── 禁词与署名 ─────────────────────────────────────
    blob = " ".join(" ".join(b.get("caps", [])) + " ".join(e.get("t", "") for e in b["els"]) for b in beats)
    for w in BAN:
        if w in blob:
            bad.append("禁词：%s" % w)
    if "Kevin MacLeod" not in blob or "CC BY 4.0" not in blob:
        bad.append("片尾缺 BGM 署名（CC BY 4.0）")
    if [s["name"] for s in meta.get("scholars", [])] and not all(n in blob for n in SCHOLARS):
        bad.append("正文未出现全部七位学者")

    # ── 三介质各有生长/折断 ────────────────────────────
    grow = {c: 0 for c in "abc"}
    for b in beats:
        for e in b["els"]:
            if e["k"] == "band" and ("frm" in e or "brk" in e):
                grow[e["c"]] += 1
    for c in "abc":
        if grow[c] == 0:
            bad.append("介质 %s 没有生长或折断" % c)

    for x in bad:
        print("E ", x)
    for x in warn:
        print("w ", x)
    print("%d 幕｜%d 刀｜%.1f s｜字 %d（%.0f 字/分，%.1f 字/秒节奏）｜呼吸 %d｜打断 %d｜剖面 %d 点｜关键句 %d"
          % (len(acts), len(beats), total, chars, cpm, CPS, len(marks), len(iv), len(focus), len(keys)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

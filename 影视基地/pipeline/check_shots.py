# -*- coding: utf-8 -*-
"""分镜自检 v4：幕 / 刀 / 说词 / 屏幕完整性 / 呼吸 / 打断 / 剖面点数。exit 0 才渲染。

屏幕完整性五条（v4 新增）：
  1 安全区：元素 y ∈ [0.02, 0.88]，条带/框底 ≤ 0.90；字幕落点也在安全区内
  2 单行不截断：中文 1em、西文 0.55em 估宽 ≤ 可用宽度（横竖两套版式都算）
  3 字幕单行 ≤ 18 字
  4 每刀字幕 ≤ 刀长 × 6 字/秒
  5 长句必须在 shots.json 里切成多行（一句一行，不靠 SVG 折行）
说词：总字数 1450–1600；每刀 ≤ 刀长 × 5.6 字/秒；voice 与 caps 同源。
"""
import json, os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILMS = os.path.join(BASE, "films")
PAL = {"paper", "ink", "sub", "gold", "line", "grey", "a", "b", "c"}
OK_TYPE = {"title", "sub", "text", "band", "grey", "box", "num", "chart", "arrow", "grid"}
BODY = {"text", "band", "grey", "box", "num", "arrow"}
BAN = ["必然", "注定", "不可避免", "无法消除", "死路"]
SCHOLARS = ["陈寅恪", "唐长孺", "田余庆", "川胜义雄", "谷川道雄", "祝总斌", "仇鹿鸣"]

# 两套版式（与 src/Scene.tsx 的 prof() 一致）
PROF = {
    "wide":   {"W": 1920, "H": 1080, "left": 96, "cw": 1920 - 192, "fs": 0.72, "capFs": 50, "capLeft": 96,
               "capY": 812, "z0": 250, "z1": 720},
    "douyin": {"W": 1080, "H": 1920, "left": 96, "cw": 1080 - 192, "fs": 1.00, "capFs": 52, "capLeft": 64,
               "capY": 1268, "z0": 400, "z1": 1180},
}
CPS_MAX = 5.6      # 说词上限（字/秒）
CAP_CPS = 6.0      # 每刀字幕上限（字/秒）
CAP_LINE = 18      # 字幕单行上限
CAP_LINES = 3      # 字幕行数上限（4 行必压轴）
VOICE_MIN, VOICE_MAX = 1450, 1600
# 时间轴几何（与 src/Scene.tsx 的 prof() / BeatView 同步）
LINE_Y = {"wide": 936, "douyin": 1420}
CAP_Y = {"wide": 812, "douyin": 1268}


def film_dir(argv):
    ds = sorted(d for d in os.listdir(FILMS) if os.path.isdir(os.path.join(FILMS, d)))
    if not argv:
        return os.path.join(FILMS, ds[0]) if ds else FILMS
    p = os.path.join(FILMS, argv[0])
    if not os.path.isdir(p):
        raise SystemExit("片目不存在：" + argv[0])
    return p


def width_em(s):
    """估宽（em）：中文 1，西文 0.55。"""
    w = 0.0
    for ch in s:
        w += 1.0 if ord(ch) > 0x2E7F else 0.55
    return w


def el_box(e, P):
    """元素字形盒（设备像素）：(x0, y0, x1, y1)。与 Scene.tsx 的落点算法一致。"""
    k, S = e["k"], P["fs"]
    y = e.get("y")
    z0, z1 = P["z0"], P["z1"]
    dy = (0.0 if y is None else y) * (z1 - z0)
    if k == "title":
        size = (e.get("size") or 92) * S
        bl = z0 + dy + size * 0.8
    elif k == "sub":
        size = (e.get("size") or 44) * S
        bl = z0 + ((0.13 if y is None else y)) * (z1 - z0)
    elif k == "text":
        size = (e.get("size") or 52) * S
        bl = z0 + ((0.4 if y is None else y)) * (z1 - z0)
    elif k == "num":
        size = (e.get("size") or 140) * S
        bl = z0 + ((0.3 if y is None else y)) * (z1 - z0) + size * 0.75
    elif k == "band":
        size = 56 * S
        top = z0 + ((0.3 if y is None else y)) * (z1 - z0)
        return (P["left"] + (e.get("x") or 0) * P["cw"], top,
                P["left"] + ((e.get("x") or 0) + (e.get("w") or 0.5)) * P["cw"],
                top + size * (e.get("h") or 0.075) / 0.075)
    elif k == "box":
        h = 56 * S * (e.get("h") or 0.14) / 0.075
        top = z0 + ((0.3 if y is None else y)) * (z1 - z0)
        return (P["left"] + (e.get("x") or 0) * P["cw"], top,
                P["left"] + ((e.get("x") or 0) + (e.get("w") or 0.4)) * P["cw"], top + h)
    elif k == "grey":
        h = 26 * S * (e.get("h") or 0.022) / 0.022
        top = z0 + ((0.5 if y is None else y)) * (z1 - z0)
        return (P["left"] + (e.get("x") or 0) * P["cw"], top,
                P["left"] + ((e.get("x") or 0) + (e.get("w") or 0.34)) * P["cw"], top + h)
    else:
        return None
    x0 = P["left"] + (e.get("x") or 0) * P["cw"]
    w = width_em(e.get("t") or "") * size + len(e.get("t") or "")
    return (x0, bl - size * 0.88, x0 + w, bl + size * 0.12)


def cap_lines(b, P, has_prof):
    """字幕行盒（设备像素），并复算 Scene.tsx 的上提逻辑。"""
    n = len(b.get("caps") or [])
    fs = P["capFs"] * (1.24 if b.get("key") else 1.0)
    lh = fs * 1.28
    y0 = CAP_Y["wide" if P["fs"] < 0.9 else "douyin"] - (28 if has_prof else 0)
    line_y = LINE_Y["wide" if P["fs"] < 0.9 else "douyin"]
    tl_top = line_y - 56 * P["fs"]
    bot = y0 + (n - 1) * lh + fs * 0.12
    if bot > tl_top - 10 * P["fs"]:
        y0 -= bot - (tl_top - 10 * P["fs"])
    boxes = []
    for k in range(n):
        by = y0 + k * lh
        boxes.append((P["capLeft"], by - fs * 0.88, P["capLeft"] + width_em(b["caps"][k]) * fs, by + fs * 0.12))
    return boxes, tl_top


def overlap_errors(beats, meta):
    """v6 硬门：字幕不压轴、内容不压轴、字幕不压内容。两套版式都查。"""
    out = []
    has_prof = bool(meta.get("profile"))
    for name, P in PROF.items():
        tl_top = LINE_Y[name] - 56 * P["fs"]
        tl_bot = LINE_Y[name] + 30 * P["fs"] + 4
        for b in beats:
            boxes, tl2 = cap_lines(b, P, has_prof)
            for k, bx in enumerate(boxes):
                if bx[3] > tl2 - 1e-6:
                    out.append("[%s] %s 字幕第 %d 行压到时间轴（%.0f > %.0f）"
                               % (name, b["id"], k + 1, bx[3], tl2))
            for e in b["els"]:
                ex = el_box(e, P)
                if ex is None:
                    continue
                if ex[3] > tl_top and ex[1] < tl_bot:
                    out.append("[%s] %s %s「%s」压到时间轴（底 %.0f）"
                               % (name, b["id"], e["k"], (e.get("t") or "")[:10], ex[3]))
                for k, bx in enumerate(boxes):
                    ov_y = min(bx[3], ex[3]) - max(bx[1], ex[1])
                    ov_x = min(bx[2], ex[2]) - max(bx[0], ex[0])
                    if ov_y > 0.25 * (bx[3] - bx[1]) and ov_x > 0:
                        out.append("[%s] %s 字幕第 %d 行压住 %s「%s」"
                                   % (name, b["id"], k + 1, e["k"], (e.get("t") or "")[:10]))
    return out


def main():
    argv = [a for a in sys.argv[1:] if not a.startswith("-")]
    DIR = film_dir(argv)
    SHOT = os.path.join(DIR, "shots.json")
    raw = open(SHOT, encoding="utf-8").read()
    d = json.loads(raw)
    meta, acts = d["meta"], d["acts"]
    chk = meta.get("check") or {}
    legacy = not chk
    bad, warn = [], []
    beats = [b for a in acts for b in a["beats"]]
    total = sum(a["sec"] for a in acts)

    # ── 幕 / 刀（阈值读 meta.check，缺省＝短片 v4；长片在 film 里覆盖）──
    want_acts = int(chk.get("acts", 6))
    total_lo, total_hi = chk.get("total_sec", [285, 315])
    beats_min = int(chk.get("beats_min", 55))
    beat_lo, beat_hi = chk.get("beat_sec", [4.5, 5.0])
    if len(acts) != want_acts:
        bad.append("幕数 %d ≠ %d" % (len(acts), want_acts))
    if not (total_lo <= total <= total_hi):
        bad.append("总长 %.1f s 不在 %g–%g" % (total, total_lo, total_hi))
    for a in acts:
        s = sum(b["sec"] for b in a["beats"])
        if abs(s - a["sec"]) > 0.05:
            bad.append("幕 %s 标称 %.2f，刀和 %.2f" % (a["id"], a["sec"], s))
    if len(beats) < beats_min:
        bad.append("刀数 %d < %d" % (len(beats), beats_min))
    for b in beats:
        if not (beat_lo <= b["sec"] <= beat_hi):
            bad.append("%s 刀长 %.3f 不在 %g–%g" % (b["id"], b["sec"], beat_lo, beat_hi))

    # ── 说词（voice）与字幕（caps）────────────────────
    voice_chars, keys = 0, []
    for b in beats:
        caps = b.get("caps") or []
        v = b.get("voice") or "".join(caps)
        voice_chars += len(v)
        if not caps:
            bad.append("%s 没有字幕" % b["id"])
        # 3 单行 ≤18 em（与渲染器 fit() 同口径）
        for c in caps:
            if width_em(c) > CAP_LINE + 1e-6:
                bad.append("%s 字幕单行 %.1f em > %d：%s" % (b["id"], width_em(c), CAP_LINE, c))
        # 4 每刀字幕 ≤ 刀长×6
        if sum(width_em(c) for c in caps) > b["sec"] * CAP_CPS + 0.001:
            bad.append("%s 字幕 %.1f em > 刀长×6（%.1f）"
                       % (b["id"], sum(width_em(c) for c in caps), b["sec"] * CAP_CPS))
        # 6 字幕行数 ≤3（4 行在横竖两版都会把块顶进内容盒）
        if len(caps) > CAP_LINES:
            bad.append("%s 字幕 %d 行 > %d" % (b["id"], len(caps), CAP_LINES))
        # 5 长句必须切行
        if len(v) > CAP_LINE and len(caps) < 2 and not b.get("key"):
            bad.append("%s 说词 %d 字未切行（%s）" % (b["id"], len(v), v))
        # 说词节奏
        if len(v) > b["sec"] * CPS_MAX + 0.001:
            bad.append("%s 说词 %d 字 > 刀长×%.1f（%.1f）" % (b["id"], len(v), CPS_MAX, b["sec"] * CPS_MAX))
        if b.get("key"):
            keys.append(b["id"])
            if len(caps) != 1:
                bad.append("%s 关键句应单屏" % b["id"])
        if not b.get("src"):
            bad.append("%s 缺出处" % b["id"])
    vmin, vmax = chk.get("voice_chars", [VOICE_MIN, VOICE_MAX])
    if not (vmin <= voice_chars <= vmax):
        bad.append("说词总字数 %d 不在 %d–%d" % (voice_chars, vmin, vmax))
    want_keys = int(chk.get("key_count", 3))
    if len(keys) != want_keys:
        bad.append("关键句 %d 处（应为 %d）" % (len(keys), want_keys))
    joined = " ".join((b.get("voice") or "") + " " + " ".join(b.get("caps", [])) for b in beats)
    phrases = chk.get("required_phrases")
    if phrases is None:
        phrases = ["不数分母", "谁在验", "测不出的那一半"]
        if chk:
            warn.append("meta.check 未写 required_phrases，暂用短片默认三句（长片请覆盖）")
    for w in phrases:
        if w not in joined:
            bad.append("关键句缺席：%s" % w)

    # ── 屏幕完整性：安全区 + 估宽 ──────────────────────
    for name, P in PROF.items():
        for b in beats:
            for e in b["els"]:
                if e["k"] in ("chart", "grid", "arrow", "grey"):
                    continue
                y = e.get("y", 0.0)
                # 归一 y → 画幅比例（元素在内容盒里，安全区按画幅算）
                fy = (P["z0"] + y * (P["z1"] - P["z0"])) / P["H"]
                if not (0.02 <= fy <= 0.88):
                    bad.append("[%s] %s %s 纵位 %.2f 出安全区" % (name, b["id"], e["k"], fy))
                if e["k"] in ("band", "box"):
                    fy2 = (P["z0"] + (y + e.get("h", 0.075)) * (P["z1"] - P["z0"])) / P["H"]
                    if fy2 > 0.90:
                        bad.append("[%s] %s %s 底部 %.2f 出安全区" % (name, b["id"], e["k"], fy2))
                t = e.get("t") or ""
                if not t:
                    continue
                size = (e.get("size") or 52) * P["fs"]
                if e["k"] == "band":
                    size = 30 * P["fs"]
                avail = (1.0 - e.get("x", 0.0)) * P["cw"] - 24
                need = width_em(t) * size + len(t)  # + letterSpacing 1px/字
                # 渲染器会按比例收字（下限 0.62）；收到下限还放不下，才算设计错误
                if need > avail and avail / need < 0.62:
                    bad.append("[%s] %s %s 收字到底仍超宽（%.2f）：%s"
                               % (name, b["id"], e["k"], avail / need, t[:16]))
            # 字幕块
            capw = max([width_em(c) * P["capFs"] + len(c) for c in b.get("caps", [])] or [0])
            avail = P["W"] - P["capLeft"] - 32
            if capw > avail:
                bad.append("[%s] %s 字幕超宽 %.0f > %d" % (name, b["id"], capw, avail))
            h = P["capY"] - (28 if chk else 0) + (len(b.get("caps", [])) - 1) * P["capFs"] * 1.28 + 12
            if h > P["H"] * 0.92:
                bad.append("[%s] %s 字幕落点太低（%d）" % (name, b["id"], h))

    # ── 重叠（v6 新增）：字幕不得压时间轴，也不得压内容；内容不得压时间轴 ──
    bad += overlap_errors(beats, meta)

    # ── 片头署名（每集必须有：论文全名 + 作者）────────────
    cr = meta.get("credit")
    if not cr:
        bad.append("缺 meta.credit：片头必须出现论文全名与作者名")
    else:
        for key in ("paper", "author", "version", "date"):
            if not cr.get(key):
                bad.append("meta.credit 缺 %s" % key)
        sec = meta.get("credit_sec", 3.0)
        if not (2.4 <= sec <= 4.0):
            bad.append("片头署名 %.1f s 不在 2.4–4.0" % sec)
        if not any(w in (cr.get("paper") or "") for w in ("隔验",)):
            bad.append("meta.credit.paper 不是论文全名：%s" % cr.get("paper"))
        last = beats[-1]
        if not any(w in (last.get("src") or "") for w in ("隔验",)):
            bad.append("片尾未追加论文出处：%s" % (last.get("src") or ""))

    # ── 动效参数（v6）：只允许论证类，且不越界 ─────────────
    for b in beats:
        for e in b["els"]:
            if e.get("roll") and e["k"] != "num":
                bad.append("%s %s 用了 roll（只允许 num）" % (b["id"], e["k"]))
            if e.get("grp"):
                if e["k"] != "band":
                    bad.append("%s %s 用了 grp（只允许 band）" % (b["id"], e["k"]))
                elif len(e["grp"]) < 2 or any((q.get("w") or 0) <= 0 or not q.get("t") for q in e["grp"]):
                    bad.append("%s band.grp 至少两段，且每段要有 t 与正 w" % b["id"])

    # ── 呼吸 / 打断 / 剖面 ─────────────────────────────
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

    iv = [(a["id"], b) for a in acts for b in a["beats"] if b.get("interrupt")]
    if len(iv) != 1:
        bad.append("打断式三档 %d 次（只允许 1 次）" % len(iv))
    else:
        aid, b = iv[0]
        c = b["interrupt"]
        want = chk.get("interrupt_at", "3.6")
        if b["id"] != want:
            bad.append("三档应钉在 %s（现 %s）" % (want, b["id"]))
        want_scales = chk.get("interrupt_scales", [1.0, 1.6, 2.6])
        if c["scales"] != want_scales:
            bad.append("三档应为 %s" % "→".join(str(s) for s in want_scales))
        if c.get("last_hold", 0) < 45:
            bad.append("末档 hold %s < 45 帧" % c.get("last_hold"))
        if c.get("pulse", [0, 0])[1] != 2:
            bad.append("跳变脉冲应为 2 帧")

    focus = [e["focus"] for b in beats for e in b["els"] if e["k"] == "chart"]
    notes = [e.get("note") for b in beats for e in b["els"] if e["k"] == "chart"]
    if chk:
        wantf = chk.get("chart_focus")
        if wantf is not None and focus != wantf:
            bad.append("剖面图焦点序列不符（%d 点，应为 %d 点）" % (len(focus), len(wantf)))
        rows = (meta.get("profile") or {}).get("rows") or []
        if chk.get("chart_rows") and len(rows) != chk["chart_rows"]:
            bad.append("剖面图行数 %d ≠ %d" % (len(rows), chk["chart_rows"]))
        note = chk.get("chart_note")
        if note and not any(n and note in n for n in notes):
            bad.append("剖面图缺标注：%s" % note)
    else:
        if focus != list(range(7)):
            bad.append("剖面图焦点序列 %s ≠ 0..6" % focus)
        if [s["name"] for s in meta.get("scholars", [])] != SCHOLARS:
            bad.append("七位学者不全或次序不对")
        if not any(n and "史料薄" in n for n in notes):
            bad.append("剖面图缺“史料薄”标注")

    # ── 三处画面判断 / 标题口径 ────────────────────────
    by_id = {b["id"]: b for b in beats}
    if legacy:
        if not any(e["k"] == "grid" for e in by_id["1.7"]["els"]):
            bad.append("1.7 应为两张并排小网格")
        if sum(1 for e in by_id["5.2"]["els"] if e["k"] == "grey") != 1:
            bad.append("5.2 应保留灰条")
        if not any("附录 F.6" in (e.get("t") or "") for e in by_id["5.2"]["els"]):
            bad.append("5.2 缺“史料缺口清单：附录 F.6”")
        if "三百年" in meta.get("title", ""):
            bad.append("标题仍写“三百年”：%s" % meta["title"])
        if "一千五百年" not in meta.get("title", ""):
            warn.append("标题未写“一千五百年”")
    else:
        for bid, need in (chk.get("special") or {}).items():
            if bid not in by_id:
                bad.append("特殊刀 %s 不存在" % bid); continue
            els = by_id[bid]["els"]
            if need.get("grid") and not any(e["k"] == "grid" for e in els):
                bad.append("%s 应含 grid" % bid)
            if need.get("grey") and not any(e["k"] == "grey" for e in els):
                bad.append("%s 应含灰条" % bid)
            for txt in need.get("text", []):
                if not any(txt in (e.get("t") or "") for e in els):
                    bad.append("%s 缺文字：%s" % (bid, txt))
        tl = chk.get("timeline")
        if tl and [meta["timeline"]["from"], meta["timeline"]["to"]] != list(tl):
            bad.append("时间轴 %s→%s ≠ %s" % (meta["timeline"]["from"], meta["timeline"]["to"], tl))
        if chk.get("title_contains") and chk["title_contains"] not in meta.get("title", ""):
            bad.append("标题未写“%s”" % chk["title_contains"])

    # ── 颜色 / 禁词 / 署名 ─────────────────────────────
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

    blob = " ".join(" ".join(b.get("caps", [])) + " " + " ".join(e.get("t", "") for e in b["els"]) for b in beats)
    for w in BAN:
        if w in blob:
            bad.append("禁词：%s" % w)
    cred = chk.get("credit_bgm") or ["Kevin MacLeod", "CC BY 4.0"]
    if not all(x in blob for x in cred):
        bad.append("片尾缺 BGM 署名（%s）" % "／".join(cred))
    if "配音" not in blob:
        bad.append("片尾缺配音署名")
    if legacy and not all(n in blob for n in SCHOLARS):
        bad.append("正文未出现全部七位学者")
    for c in (chk.get("credits") or []):
        if c not in blob:
            bad.append("缺署名：%s" % c)

    grow = {c: 0 for c in "abc"}
    for b in beats:
        for e in b["els"]:
            if e["k"] == "band" and ("frm" in e or "brk" in e) and e.get("c") in grow:
                grow[e["c"]] += 1
    if legacy or chk.get("require_band_growth"):
        for c in "abc":
            if grow[c] == 0:
                bad.append("介质 %s 没有生长或折断" % c)

    for x in bad:
        print("E ", x)
    for x in warn:
        print("w ", x)
    print("%d 幕｜%d 刀｜%.1f s｜说词 %d 字（%.2f 字/秒）｜字幕 %d 行｜呼吸 %d｜打断 %d｜剖面 %d 点｜关键句 %d"
          % (len(acts), len(beats), total, voice_chars, voice_chars / total,
             sum(len(b["caps"]) for b in beats), len(marks), len(iv), len(focus), len(keys)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
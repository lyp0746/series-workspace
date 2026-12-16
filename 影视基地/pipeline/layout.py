# -*- coding: utf-8 -*-
"""v6 版式标准：每一刀的元素落点、字号、动效都走这一个函数。

四集共用同一套观感，所以不在各集手写 y 与 size，只写「这一刀讲什么」：

    from layout import lay
    b["els"] = lay(els, b["spk"], b.get("key"), b.get("interrupt"))

三层，从上往下：

    标题   0.00        一刀最多一个，字号按字数 100／92／84／76／68（关键句 +6）
    论证   0.30 起     条带／数字／框／灰条，只在台词真讲到的位置出现
    陈述   论证之下     第一条 54（无标题时的引句），其后 44／40

规则：

    1 有 title 元素就用它；没有就把最短的一条陈述提为标题（问句 ≤10 em、陈述 ≤6 em），
      其余的降为陈述行——一集里所有标题落在同一条左线上，标题与陈述永远不同级。
    2 标题一律 x=0，不居中、不缩进；字号只跟字数走，不跟情绪走。
    3 论证元素按原始 y 分行，同 y 的并排（x 保留），不同 y 的依次下移，
      这样「三样东西」是一列，「两个数」是一行，行内对比如实。
    4 动效只给正在被论证的那个量：同一行数字一起滚值；同一刀里多条各自生长的条带
      改成并排一条（一次生长）；细线（无字或 h<0.03 的条带）当分隔线，不动。
    5 一刀最多一处动效：多出来的生长／折断／滚值会被合并或去掉，不做装饰。

改这个文件等于改四集的观感，改完三集都要重跑 `python pipeline/check_shots.py`。
"""
import re

V_KIND = ("num", "band", "box", "grey", "chart", "arrow", "grid")
W_KIND = ("title", "sub", "text")
# 一行论证占的高度（归一，内容盒 0..1）
ROW_H = {"num": 0.17, "band": 0.14, "box": 0.22, "grey": 0.16,
         "chart": 0.22, "arrow": 0.12, "grid": 0.22}

TITLE_TOP = 0.0
AFTER_TITLE = 0.30      # 标题之后第一行论证／陈述的落点
NO_TITLE_TOP = 0.14     # 没有标题时第一行落点（E0 的引句位）
LEAD_SIZE = 54          # 无标题时第一行陈述
SUB_SIZE, SUB_SIZE2 = 44, 40
NUM_RE = re.compile(r"^\d+(\.\d+)?$")


def wem(s):
    """估宽（em）：中文 1，西文 0.55。与 check_shots.py 同口径。"""
    return sum(1.0 if ord(c) > 0x2E7F else 0.55 for c in s)


def title_size(w, key=False):
    s = 92 if w <= 4 else 88 if w <= 6 else 82 if w <= 8 else 76 if w <= 10 else 68
    return min(s + (6 if key else 0), 98)


def is_rule(e):
    """细线：无字或 h<0.03 的条带，当分隔线用，不参与论证。"""
    return e["k"] == "band" and (not (e.get("t") or "").strip() or (e.get("h") or 0.075) < 0.03)


def merge_grow(bands):
    """同一刀里多条各自生长的条带 → 并排一条，标签并进段里，只长一次。"""
    tot = sum(max(b.get("w") or 0.2, 0.02) for b in bands)
    segs = [{"t": b["t"], "w": round(max(b.get("w") or 0.2, 0.02) / tot * 0.9, 2),
             "c": b.get("c") or "a"} for b in bands]
    return {"k": "band", "t": "", "x": 0.0, "y": bands[0].get("y"),
            "w": 0.9, "h": max(b.get("h") or 0.05 for b in bands), "frm": 0.0, "grp": segs}


def lay(els, spk="B", key=False, interrupt=False):
    els = [dict(e) for e in els]
    rules = [e for e in els if is_rule(e)]
    body = [e for e in els if not is_rule(e)]

    # 多条各自生长 → 并排一条（一次动效）
    grown = [e for e in body if e["k"] == "band" and "frm" in e
             and (e.get("t") or "").strip() and not e.get("grp")]
    if len(grown) >= 2:
        at = min(body.index(e) for e in grown)
        body = [e for e in body if e not in grown]
        body.insert(at, merge_grow(grown))

    words = [e for e in body if e["k"] in W_KIND]
    solid = [e for e in body if e["k"] in V_KIND]

    # 标题：显式优先，否则提最短的那条陈述
    ti = None
    for e in words:
        if e["k"] == "title":
            ti = e
            break
    if ti is not None:
        words.remove(ti)
    elif words:
        w0 = wem(words[0]["t"])
        if (spk == "A" and w0 <= 10) or w0 <= 6:
            ti = words.pop(0)

    out = []
    if ti is not None:
        out.append({"k": "title", "t": ti["t"], "x": 0.0, "y": TITLE_TOP,
                    "size": title_size(wem(ti["t"]), key)})
    cur = AFTER_TITLE if ti is not None else NO_TITLE_TOP

    # 论证：同原始 y 的算一行
    rows = []
    for e in solid:
        y = e.get("y")
        if rows and y is not None and rows[-1][0] is not None and abs(rows[-1][0] - y) < 1e-6:
            rows[-1][1].append(e)
        else:
            rows.append((y, [e]))
    for _, row in rows:
        for e in row:
            e["y"] = round(cur, 2)
        out.extend(row)
        cur += ROW_H.get(row[0]["k"], 0.16)

    # 陈述：无标题时第一行是引句，字号大一档
    lead = ti is None
    for i, e in enumerate(words):
        e["x"] = 0.0
        e["size"] = LEAD_SIZE if (lead and i == 0) else (SUB_SIZE if i == 0 else SUB_SIZE2)
        e["y"] = round(cur, 2)
        out.append(e)
        cur += 0.16 if e["size"] >= 50 else 0.14

    # 分隔线排在内容之后，不动
    for e in rules:
        e["y"] = round(min(cur, 0.80), 2)
        out.append(e)
        cur += 0.06

    # 动效：同一行数字一起滚值（跨行数字各滚一次就成两处动效，不给）
    nums = [e for e in out if e["k"] == "num"]
    if nums and not interrupt and len({e["y"] for e in nums}) == 1:
        for e in nums:
            if NUM_RE.match((e.get("t") or "").strip()):
                e["roll"] = True
    return out
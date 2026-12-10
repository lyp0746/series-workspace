# -*- coding: utf-8 -*-
"""第二编码者的 κ：把另一份编码（人 或 异源 AI）与本文的 60 例对齐算一致率。

用法：
    "$PY" analysis/kappa.py data/cases_coder2.csv [data/cases.csv]

第二份文件只需三列：id, org_sep, dist_sep（level 由两分量按 A.2 表推出，也可直接给）。
缺列即报错，不猜。
"""
from __future__ import annotations

import csv
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LBL = ["Ⅰ", "Ⅱ", "Ⅲ", "Ⅳ"]
MAP = {("是", "是"): "Ⅰ", ("是", "否"): "Ⅱ", ("否", "是"): "Ⅲ", ("否", "否"): "Ⅳ"}


def rd(p):
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def kappa(a, b, labels):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labels)
    return po, ((po - pe) / (1 - pe) if pe < 1 else float("nan"))


def main(argv):
    if not argv:
        raise SystemExit(__doc__)
    p2 = argv[0] if os.path.isabs(argv[0]) else os.path.join(BASE, argv[0])
    p1 = os.path.join(BASE, argv[1] if len(argv) > 1 else "data/cases.csv")
    A = {r["id"]: r for r in rd(p1)}
    B = {r["id"]: r for r in rd(p2)}
    ids = sorted(set(A) & set(B))
    if not ids:
        raise SystemExit("两份文件没有共同的 id")
    if len(ids) != len(A):
        print(f"w 只对齐 {len(ids)}/{len(A)} 例（B 缺 {len(set(A) - set(B))} 例）")

    rows = []
    for i in ids:
        b = B[i]
        lvl = b.get("level") or b.get("level_ext") or ""
        if not lvl:
            key = (b.get("org_sep") or b.get("org_sep_ext"), b.get("dist_sep") or b.get("dist_sep_ext"))
            lvl = MAP.get(key, "")
        rows.append((i, A[i]["level"], lvl, A[i]["org_sep"],
                     (b.get("org_sep") or b.get("org_sep_ext")),
                     A[i]["dist_sep"], (b.get("dist_sep") or b.get("dist_sep_ext"))))

    for name, ai, bi in (("org_sep", 3, 4), ("dist_sep", 5, 6), ("level", 1, 2)):
        x = [r[ai] for r in rows]
        y = [r[bi] for r in rows]
        po, k = kappa(x, y, sorted(set(x) | set(y)))
        print(f"{name:9s} 一致 {sum(v == w for v, w in zip(x, y))}/{len(rows)} = {po:.3f}　κ = {k:.3f}")

    print("\n四档混淆（行＝本文，列＝第二编码）：")
    print("     " + "  ".join(f"{l:>3s}" for l in LBL))
    for la in LBL:
        print(f"  {la:>2s} " + "  ".join(
            f"{sum(1 for r in rows if r[1] == la and r[2] == lb):3d}" for lb in LBL))
    diff = [r[0] for r in rows if r[1] != r[2]]
    print(f"\n不一致 {len(diff)} 例：{'、'.join(diff) or '无'}")
    print("\n提醒：若这份编码来自同一族模型或作者本人，一致率会虚高（同源）；"
          "报数时须同时写模型名、温度、提示词版本。")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

# -*- coding: utf-8 -*-
"""两套编码的一致性：本文（A）对 外部文献转译（B）。

注意：这 **不是** 编码者间信度。B 由作者起草 A 时所用的同一批文献转译而来，
两套同源，一致率会虚高；它测的是"判断能否换成引用"，不是 κ。
真 κ 要一个未读本文的第二编码人（见附录 B）。
"""
import csv
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rd(name):
    with open(os.path.join(BASE, "data", name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def kappa(a, b, labels):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labels)
    return po, (po - pe) / (1 - pe) if pe < 1 else float("nan")


def main() -> int:
    A = {r["id"]: r for r in rd("cases.csv") if not r["id"].endswith("R")}
    B = {r["id"]: r for r in rd("cases_external.csv")}
    ids = sorted(set(A) & set(B))
    if len(ids) != len(A):
        print("E 两套 id 不齐：A", len(A), "B", len(B), "交集", len(ids))
        return 1

    labels = ["Ⅰ", "Ⅱ", "Ⅲ", "Ⅳ"]
    for col, a, b in (("org_sep", "org_sep", "org_sep_ext"),
                      ("dist_sep", "dist_sep", "dist_sep_ext"),
                      ("level", "level", "level_ext")):
        x = [A[i][a] for i in ids]
        y = [B[i][b] for i in ids]
        po, k = kappa(x, y, sorted(set(x) | set(y)))
        print(f"{col:9s} 一致 {sum(v == w for v, w in zip(x, y))}/{len(ids)} = {po:.3f}　κ = {k:.3f}")

    print("\n四档混淆（行＝本文，列＝外部）：")
    print("     " + "  ".join(f"{l:>3s}" for l in labels))
    for la in labels:
        row = [sum(1 for i in ids if A[i]["level"] == la and B[i]["level_ext"] == lb) for lb in labels]
        print(f"  {la:>2s} " + "  ".join(f"{v:3d}" for v in row))

    diff = [(i, A[i]["person"], A[i]["level"], B[i]["level_ext"]) for i in ids
            if A[i]["level"] != B[i]["level_ext"]]
    print(f"\n不一致 {len(diff)} 行：" + ("；".join(f"{p} {la}≠{lb}" for _, p, la, lb in diff) or "无"))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""命题 18.2 的可执行版：枚举 16 个轴符号格（A、N 各取两值），套十一步树，打印落点与计数。

判据：S1 4｜S2 1｜S3 4（其中 S3* 2）｜S4a 2｜S4b 2｜S0 1｜B1 1｜B2 1；一致 exit 0。
本脚本只做“符号格”枚举，不含贴线案例（σ̃∈[0.8,1.25]、θ∈[1,1.5]）——那些在正文表 18.2b 里单独处理。
"""
import itertools
import sys
from collections import Counter, defaultdict


def zone(k, r, s, t, a, n):
    """十一步树（两闸已过；M=0、G=0、L=0）。k/r/s/t 为 0/1：1 表示越过阈值。"""
    if r == 0 and k == 1:
        return "S1"                                   # 步 3：容量面
    if r == 0 and s == 1 and t == 1:
        return "B1"                                   # 步 4
    if r == 0 and s == 1 and t == 0:
        return "S2"                                   # 步 5
    if r == 1 and t == 1:
        return "S4b" if a else "S4a"                  # 步 6/7
    if r == 1 and t == 0:
        return "S3" if n else "S3*"                   # 步 8/9
    if r == 0 and s == 0 and t == 1:
        return "B2"                                   # 步 10
    return "S0"                                       # 步 11


def main():
    cells = list(itertools.product((0, 1), repeat=4))  # κ, ρ, σ̃, θ
    per_cell, weight = {}, defaultdict(float)
    for (k, r, s, t) in cells:
        got = {zone(k, r, s, t, a, n) for a in (0, 1) for n in (0, 1)}
        per_cell[(k, r, s, t)] = got
        for z in got:
            weight[z] += 1.0 / len(got)
    print("格  κ>1 ρ>1 σ̃>1 θ>θ*   落点（A、N 取值后）")
    for c in cells:
        k, r, s, t = c
        print(f"{c}  {int(k)}   {int(r)}   {int(s)}   {int(t)}    {'/'.join(sorted(per_cell[c]))}")
    want = {"S1": 4, "S2": 1, "S3": 2, "S3*": 2, "S4a": 2, "S4b": 2, "S0": 1, "B1": 1, "B2": 1}
    got = {z: round(weight[z], 2) for z in want}
    print("\n计数（16 格，A、N 归一）：")
    for z in ("S1", "S2", "S3", "S3*", "S4a", "S4b", "S0", "B1", "B2"):
        print(f"  {z:4s} {got[z]:>4}")
    print(f"  S3 合计 {round(got['S3'] + got['S3*'], 2)}（其中 S3* {got['S3*']}）")
    ok = all(abs(got[z] - want[z]) < 1e-9 for z in want)
    print("\n与命题 18.2 逐格比对：" + ("一致，exit 0" if ok else "不一致，exit 1"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

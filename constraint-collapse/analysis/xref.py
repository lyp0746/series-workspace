#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""台账 → 正文 的交叉核对：每个案例是否被引用、引用的文件里是否出现它的区号。

用法：python analysis/xref.py [--quiet]；不符项退出码 1。
别名表在 data/case_aliases.json（台账名与正文用词不同，别名不改台账）。
"""
import csv
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data/cases.csv"), encoding="utf-8-sig")))
    aliases = {re.sub(r"（.*?）", "", k).strip(): v for k, v in
               json.load(open(os.path.join(ROOT, "data/case_aliases.json"), encoding="utf-8")).items()}
    files = {os.path.basename(p): open(p, encoding="utf-8").read()
             for p in sorted(glob.glob(os.path.join(ROOT, "source/ch*.html")))}
    missing, mismatch = [], []
    for r in rows:
        name = r["案例"]
        base = re.sub(r"（.*?）", "", name).split("/")[0].strip()
        keys = [base] + aliases.get(base, [])
        hits = [f for f, t in files.items() if any(k in t for k in keys)]
        if not hits:
            missing.append(name)
            continue
        z = re.match(r"(S\d[ab]?|B1|B2)", r["区"])
        if z and not any(z.group(1) in files[f] for f in hits):
            mismatch.append((name, z.group(1), hits[:3]))
    print(f"台账 {len(rows)} 行：未引用 {len(missing)}，区号不符 {len(mismatch)}")
    for n in missing:
        print("  [未引用]", n)
    for n, z, h in mismatch:
        print(f"  [区号不符] {n}（台账 {z}，引用文件 {','.join(h)}）")
    return 0 if not missing and not mismatch else 1


if __name__ == "__main__":
    sys.exit(main())

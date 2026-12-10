# -*- coding: utf-8 -*-
"""把 data/ 的表与 assets/figures 的图注入 source/paper.md，产出根目录合并稿。

占位符（写作时直接写在 source/paper.md 里）：
    {{TABLE:name}}               → data/table_name.md 的内容
    {{FIG:fig01|图 1　图题}}     → ![图题](assets/figures/fig01_*.png)

缺源即报错，不静默跳过（缺图缺表是错误，不是"还没写"）。
"""
from __future__ import annotations

import glob
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "source", "paper.md")
DATA = os.path.join(BASE, "data")
FIGS = os.path.join(BASE, "assets", "figures")
OUT = os.path.join(BASE, "隔验_粗码与裂图之间的那一层.md")


def table(name: str) -> str:
    p = os.path.join(DATA, f"table_{name}.md")
    if not os.path.exists(p):
        raise SystemExit(f"缺表：{p}")
    return open(p, encoding="utf-8").read().strip()


def figure(key: str, caption: str) -> str:
    hits = sorted(glob.glob(os.path.join(FIGS, f"{key}_*.png")))
    if not hits:
        raise SystemExit(f"缺图：assets/figures/{key}_*.png")
    rel = os.path.relpath(hits[0], BASE).replace(os.sep, "/")
    return f"![{caption}]({rel})\n\n*{caption}*"


def main() -> int:
    text = open(SRC, encoding="utf-8").read()
    n_t = n_f = 0

    def rt(m):
        nonlocal n_t
        n_t += 1
        return table(m.group(1).strip())

    def rf(m):
        nonlocal n_f
        n_f += 1
        key, _, cap = m.group(1).partition("|")
        return figure(key.strip(), cap.strip() or key.strip())

    text = re.sub(r"\{\{TABLE:([A-Za-z0-9_]+)\}\}", rt, text)
    text = re.sub(r"\{\{FIG:([^}]+)\}\}", rf, text)

    left = re.findall(r"\{\{(?:TABLE|FIG):[^}]+\}\}", text)
    if left:
        raise SystemExit("还有未解析的占位符：\n  " + "\n  ".join(left))

    open(OUT, "w", encoding="utf-8", newline="\n").write(text)
    print(f"wrote {os.path.basename(OUT)}（{len(text):,} 字符；注入表 {n_t}、图 {n_f}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())

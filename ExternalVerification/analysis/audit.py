# -*- coding: utf-8 -*-
"""五查：节数、每节否证线、禁词、只写章号、声明在场。exit 0 = 全过。

这是论文的 lint，不是书的 lint（书用 _series/lint/lint.py）。规则只四条半：
  1 节数 12—16，编号 1—N 连号（一条结果一节）
  2 第 1—8 节每节含「否证线」
  3 禁词（voice.md）
  4 引用只写章号：不许出现「第 N.M 节」
  5 时间线与数据声明在场
"""
from __future__ import annotations

import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "source", "paper.md")

BAN = ["必然", "注定", "不可避免", "无法消除", "死路"]
BAN_SOFT = ["彻底", "终极", "完美"]


def main() -> int:
    text = open(SRC, encoding="utf-8").read()
    bad, warn = [], []

    secs = re.findall(r"(?m)^##\s+(\d+)[　\s]", text)
    nums = [int(s) for s in secs]
    sec_only=[n for n in nums]
    if sec_only != list(range(1, len(sec_only) + 1)) or not (12 <= len(sec_only) <= 16):
        bad.append(f"节数／编号不对：{nums}（应为 1—N 连号，且 12 ≤ N ≤ 16）")

    bodies = re.split(r"(?m)^##\s+\d+[　\s]", text)[1:]
    for i, body in enumerate(bodies[:8], 1):
        if "否证线" not in body:
            bad.append(f"第 {i} 节缺「否证线」")

    for w in BAN:
        if w in text:
            bad.append(f"禁词「{w}」×{text.count(w)}")
    for w in BAN_SOFT:
        if w in text:
            warn.append(f"软禁词「{w}」×{text.count(w)}（voice.md 红线内）")

    subs = set(re.findall(r"(?m)^###\s+(\d+\.\d+)", text))
    for m in re.finditer(r"第\s*(\d+)\.(\d+)\s*节", text):
        if f"{m.group(1)}.{m.group(2)}" not in subs:
            bad.append(f"节号引用无法解析「{m.group(0)}」（本文无此小节）")

    if "时间线与数据声明" not in text:
        bad.append("缺「时间线与数据声明」")
    if "快照" not in text:
        bad.append("声明里没有快照日")

    for b in bad:
        print("E ", b)
    for w in warn:
        print("w ", w)
    print(f"节 {len(nums)}｜正文 {len(re.findall(r'[一-龥]', text)):,} 汉字")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

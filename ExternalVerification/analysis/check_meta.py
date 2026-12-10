# -*- coding: utf-8 -*-
"""元信息自检（Zenodo 惯例）：标题、描述、字段、禁词。

约定（照 _series/AGENTS.md §7）：
  1 标题 = 中文题名：副题 / English Title: Subtitle，含 " / " 且长度 > 60
  2 description 首段以 <p><b>中文摘要。</b> 开头；中文十段左右 + 英文对应；收尾 <p><b>版本信息。</b>
  3 description 不含 "*"（星号会进 Zenodo 描述）
  4 rights / subjects / languages / publisher / resource_type 与 legacy（license / keywords）同写
  5 creators 与 related_identifiers 非空；version 等于真实日期
退出码 1 = 不合格。
"""
import itertools
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Z = os.path.join(BASE, ".zenodo.json")


def main() -> int:
    d = json.load(open(Z, encoding="utf-8"))
    t = d.get("title", "")
    desc = d.get("description", "")
    bad, warn = [], []

    if " / " not in t:
        bad.append("标题缺「 / 」中英分隔")
    if len(t) <= 60:
        bad.append(f"标题长度 {len(t)} ≤ 60")
    if not desc.startswith("<p><b>中文摘要。</b>"):
        bad.append("描述首段不是「<p><b>中文摘要。</b>」")
    if desc.count("*"):
        bad.append(f"描述含 {desc.count('*')} 个星号")
    if "版本信息" not in desc and "Edition" not in desc:
        bad.append("描述缺版本收尾（版本信息／Edition）")
    n_cn = desc.count("<p>")
    if n_cn < 8:
        warn.append(f"描述段落偏少：{n_cn}")

    for k in ("rights", "subjects", "languages", "publisher", "resource_type"):
        if not d.get(k):
            bad.append(f"缺 {k}")
    for k in ("license", "keywords"):
        if not d.get(k):
            warn.append(f"缺 legacy 字段 {k}（兼容用，建议同写）")
    if not d.get("creators") and not d.get("creators_rdm"):
        bad.append("缺 creators")
    if not d.get("related_identifiers"):
        bad.append("缺 related_identifiers")
    if d.get("version") != d.get("publication_date"):
        bad.append(f"version（{d.get('version')}）≠ publication_date（{d.get('publication_date')}）")

    for w in ("必然", "注定", "不可避免", "无法消除", "死路"):
        if w in desc:
            bad.append(f"禁词「{w}」")

    for b in bad:
        print("E ", b)
    for w in warn:
        print("w ", w)
    print(f"标题 {len(t)} 字｜描述 {len(desc)} 字／{n_cn} 段｜related {len(d.get('related_identifiers', []))} 条")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

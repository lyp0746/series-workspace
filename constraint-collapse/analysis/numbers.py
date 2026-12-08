#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""核对 docs/NUMBERS.md 与实物：章、台账、图、术语、索引、案卷、附录、字数。exit 0 = 一致。"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CJK = re.compile(r"[\u4e00-\u9fff]")


def cn(p):
    return len(CJK.findall(re.sub(r"<[^>]+>", "", open(p, encoding="utf-8").read())))


def main():
    src = os.path.join(ROOT, "source")
    ch = sorted(glob.glob(os.path.join(src, "ch*.html")))
    figs = sum(len(re.findall(r"<figure\b", open(p, encoding="utf-8").read())) for p in glob.glob(os.path.join(src, "*.html")))
    glossary = open(os.path.join(src, "back_glossary.html"), encoding="utf-8").read().count('<tr><td class="l">')
    cases = sum(1 for _ in open(os.path.join(ROOT, "data/cases.csv"), encoding="utf-8-sig")) - 1
    book = open(os.path.join(src, "back_failures.html"), encoding="utf-8").read()
    fail = len(re.findall(r"<h3>案[一二三四五六七八九十]", book))
    ci = open(os.path.join(src, "back_caseindex.html"), encoding="utf-8").read().count("<tr><td")
    apps = len(glob.glob(os.path.join(src, "appendix_*.html")))
    words = sum(cn(p) for p in ch)
    try:
        ix = len(json.load(open(os.path.join(ROOT, "output", ".indexmap.json"), encoding="utf-8")))
    except Exception:
        ix = None
    real = {"章": len(ch), "台账行": cases, "图": figs, "术语表行": glossary, "附录件": apps,
            "案卷例": fail, "案例索引条": ci, "正文汉字": words, "索引条": ix}
    md = open(os.path.join(ROOT, "docs/NUMBERS.md"), encoding="utf-8").read()
    claim = {}
    for k, v in re.findall(r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|", md, re.M):
        if re.fullmatch(r"\d+", v.strip()):
            claim[k.strip()] = int(v.strip())
    bad = []
    for k, v in real.items():
        if k in claim and v is not None and claim[k] != v:
            bad.append(f"{k}：表 {claim[k]} ≠ 实 {v}")
    if ix is None:
        print("（未构建，索引未核）")
    print("核对：", "一致，exit 0" if not bad else "；".join(bad))
    for k in ("章", "台账行", "图", "术语表行", "附录件", "案卷例", "案例索引条", "正文汉字", "索引条"):
        print(f"  {k:6s} 实 {real[k]}")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

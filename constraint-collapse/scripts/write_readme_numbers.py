#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""README 数字由脚本写（不手抄）：版本 / 付印 / DOI / 引用 / 校次。

测量：source/*.html、source/parts.json、source/book.json、output/book*.pdf、
output/book.epub、output/markdown、lint --item。
用法：python scripts/write_readme_numbers.py   （build 之后、release 之前跑）
"""
import glob
import io
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CJK = re.compile(r"[\u4e00-\u9fff]")


def strip(h):
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h, flags=re.S | re.I)
    return re.sub(r"<[^>]+>", "", h)


def pages(path):
    try:
        import pypdf
        return len(pypdf.PdfReader(path).pages)
    except Exception:
        return "?"


def main():
    src = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "source", "*.html"))):
        src[os.path.basename(p)] = io.open(p, encoding="utf-8").read()
    chs = sorted(f for f in src if re.fullmatch(r"ch\d+\.html", f))
    body = sum(len(CJK.findall(strip(src[f]))) for f in chs)
    parts = json.load(io.open(os.path.join(ROOT, "source", "parts.json"), encoding="utf-8"))
    book = json.load(io.open(os.path.join(ROOT, "source", "book.json"), encoding="utf-8"))
    npart = len(parts)
    nch = len(chs)
    figs = sum(t.count("<figure") or t.count("<img") for t in src.values())
    tables = sum(t.count("<caption") for t in src.values())
    secs = sum(len(c.get("sections", [])) for p in parts for c in p.get("chapters", []))
    date = book.get("date", "")
    p_print = pages(os.path.join(ROOT, "output", "book.pdf"))
    p_ereader = pages(os.path.join(ROOT, "output", "book-ereader.pdf"))
    epub = os.path.join(ROOT, "output", "book.epub")
    epub_mb = round(os.path.getsize(epub) / 1024 / 1024, 1) if os.path.exists(epub) else "?"
    md_dir = os.path.join(ROOT, "output", "markdown")
    md_num = sum(1 for _, _, fs in os.walk(md_dir) for f in fs if f.endswith(".md")) if os.path.isdir(md_dir) else 0
    reg = json.load(io.open(os.path.join(ROOT, "..", "_zenodo", "registry.json"), encoding="utf-8"))
    row = next((u for u in reg.get("unpublished", []) if u.get("slug") == "constraint-collapse"), {})
    doi = row.get("最新版本DOI", "")
    cdoi = row.get("概念DOI", "")
    py = sys.executable
    lint_line = ""
    try:
        r = subprocess.run([py, os.path.join(ROOT, "..", "_series", "lint", "lint.py"),
                            "--item", "constraint-collapse"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        m = re.search(r"error\s+(\d+)\s*/\s*warn\s+(\d+)", r.stdout or "")
        if m:
            lint_line = "%s error / %s warn" % (m.group(1), m.group(2))
    except Exception:
        pass

    p = os.path.join(ROOT, "README.md")
    t = io.open(p, encoding="utf-8").read()
    out = []
    for ln in t.split("\n"):
        if ln.startswith("> **本版 DOI**："):
            ln = ("> **本版 DOI**：[%s](https://doi.org/%s)　·　**概念 DOI**：[%s](https://doi.org/%s)"
                  % (doi, doi, cdoi, cdoi))
        elif ln.startswith("> **版本**："):
            ln = ("> **版本**：%s　·　%d 章 / %d 部分 / %d 图（含 2 张整页图版）/ %s 汉字"
                  % (date, nch, npart, figs, format(body, ",")))
        elif ln.startswith("> **付印**："):
            ln = ("> **付印**：印刷版 %s 页 A4　·　电阅版 %s 页 B5　·　EPUB 3 / 网页版 / Markdown / 单文件工作台齐备"
                  % (p_print, p_ereader))
        elif ln.startswith("python _series/lint/lint.py --item constraint-collapse"):
            ln = "python _series/lint/lint.py --item constraint-collapse   # %s" % (lint_line or "见 _series/lint/REPORT.md")
        elif ln.startswith('"$PY" _series/lint/lint.py --item constraint-collapse'):
            ln = '"$PY" _series/lint/lint.py --item constraint-collapse   # %s' % (lint_line or "见 _series/lint/REPORT.md")
        elif ln.startswith("李毅芃（2026）。*真空球"):
            ln = ("李毅芃（2026）。*真空球：把理想一条条抽掉，看真实世界先塌在哪里——四轴、四开关与七区的反向分类*。Zenodo。"
                  "版本 DOI [%s](https://doi.org/%s)；概念 DOI [%s](https://doi.org/%s)。" % (doi, doi, cdoi, cdoi))
        elif ln.startswith("Li Yipeng (2026). *The Vacuum Sphere"):
            ln = ("Li Yipeng (2026). *The Vacuum Sphere: Ablating the Idealizations, One by One — Reverse Classification into Four Axes, "
                  "Four Switches, and Seven Zones*. Zenodo. https://doi.org/%s (concept DOI %s)." % (doi, cdoi))
        out.append(ln)
    io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out))
    print("README: 版本 %s｜%d 章 %d 部分 %d 图 %d 表 %d 节 %s 汉字｜%s/%s 页｜EPUB %s MB｜MD %d｜DOI %s"
          % (date, nch, npart, figs, tables, secs, format(body, ","), p_print, p_ereader, epub_mb, md_num, doi))


if __name__ == "__main__":
    main()

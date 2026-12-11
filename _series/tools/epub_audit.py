#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""EPUB 配图体检：每个 EPUB 里的图必须是 PNG，引用必须能解析，内联 SVG 必须为零。

为什么要有这一条：读者端（Kindle / 多看 / 部分 Kobo / 微信读书）不渲染
`<img src="x.svg">`；而内联 `<svg>` 经 HTML 解析器进 XHTML 时，`viewBox` 会被
小写成 `viewbox`、SVG 命名空间会丢，结果同样是整张空白。两种坏法都不会让构建
报错，只能在成品上验。

用法：
    "$PY" _series/tools/epub_audit.py            # 全书 + 合集
    "$PY" _series/tools/epub_audit.py 合集        # 只查指定仓

退出码 0 = 全部通过；1 = 有失败项（逐条列在表后）。
"""
from __future__ import annotations

import glob
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def pick_epub(repo):
    cands = glob.glob(os.path.join(ROOT, repo, "release", "*.epub"))
    cands += glob.glob(os.path.join(ROOT, repo, "output", "*.epub"))
    return max(cands, key=os.path.getmtime) if cands else None


def source_figures(repo):
    n = 0
    for f in glob.glob(os.path.join(ROOT, repo, "source", "*.html")):
        with open(f, encoding="utf-8") as fh:
            t = fh.read()
        n += len(re.findall(r"<img\b", t)) + len(re.findall(r"<svg\b", t))
    return n


def audit(repo):
    path = pick_epub(repo)
    if not path:
        return None
    out = {"repo": repo, "file": os.path.relpath(path, ROOT), "fails": []}
    try:
        z = zipfile.ZipFile(path)
    except Exception as e:
        out["fails"].append(f"打不开：{e}")
        return out
    names = set(z.namelist())
    if z.read("mimetype") != b"application/epub+zip":
        out["fails"].append("mimetype 不是 application/epub+zip")

    imgs = [n for n in names if n.lower().endswith((".png", ".svg", ".jpg", ".jpeg", ".gif"))]
    pngs = [n for n in imgs if n.lower().endswith(".png")]
    svgs = [n for n in imgs if n.lower().endswith(".svg")]
    xh = [n for n in names if n.endswith((".xhtml", ".html"))]

    refs = svg_refs = inline = missing = bad_png = 0
    for n in xh:
        s = z.read(n).decode("utf-8", "replace")
        inline += len(re.findall(r"<svg\b", s))
        for m in re.finditer(r'<img\b[^>]*\bsrc="([^"]+)"', s):
            u = m.group(1)
            if u.startswith("data:"):
                continue
            refs += 1
            if u.lower().endswith(".svg"):
                svg_refs += 1
            rel = os.path.normpath(os.path.join(os.path.dirname(n), u)).replace("\\", "/")
            if rel not in names:
                missing += 1
    for n in pngs:
        d = z.read(n)
        if d[:8] != b"\x89PNG\r\n\x1a\n" or len(d) < 2000:
            bad_png += 1

    if svgs:
        out["fails"].append(f"包内有 {len(svgs)} 个 .svg（读者端不渲染）")
    if svg_refs:
        out["fails"].append(f"{svg_refs} 处 <img src=...svg>（应位图化）")
    if inline:
        out["fails"].append(f"{inline} 处内联 <svg>（viewBox 会被解析器改写）")
    if missing:
        out["fails"].append(f"{missing} 处图片引用指向不存在的条目")
    if bad_png:
        out["fails"].append(f"{bad_png} 个 PNG 头不对或小于 2 KB（可能是空白图）")
    if refs and not pngs:
        out["fails"].append("有图片引用但包内没有 PNG")

    out.update(png=len(pngs), svg=len(svgs), refs=refs, inline=inline,
               missing=missing, src=source_figures(repo))
    return out


def main(argv):
    repos = argv or [d for d in sorted(os.listdir(ROOT))
                     if os.path.isdir(os.path.join(ROOT, d))
                     and (glob.glob(os.path.join(ROOT, d, "release", "*.epub"))
                          or glob.glob(os.path.join(ROOT, d, "output", "*.epub")))]
    rows, fails = [], []
    for r in repos:
        got = audit(r)
        if not got:
            continue
        rows.append(got)
        fails.extend(f"{r}: {m}" for m in got["fails"])
    print(f"{'仓库':28} {'PNG':>4} {'SVG':>4} {'引用':>4} {'内联':>4} {'缺':>3} 结果")
    for x in rows:
        ok = "ok" if not x["fails"] else "FAIL"
        print(f"{x['repo']:28} {x['png']:>4} {x['svg']:>4} {x['refs']:>4} "
              f"{x['inline']:>4} {x['missing']:>3} {ok}")
    print(f"\n{len(rows)} 个 EPUB；失败 {len(fails)} 项")
    for f in fails:
        print("  -", f)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main([a for a in sys.argv[1:] if not a.startswith("-")]))

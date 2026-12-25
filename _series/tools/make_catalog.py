# -*- coding: utf-8 -*-
"""作品总目录.html 生成器（2026-12-15 起：目录由脚本生成，不再手改）。

输入只读三样（别的手写）：
  1 `_zenodo/registry.json` —— works（slug／题名／类／页／DOI／记录ID）、collection、unpublished
  2 <作品集>/ 的目录结构 —— 一个子目录一节；目录里每个 PDF 一张卡片
  3 <作品集>/工作台/ —— 每个 <中文名>.html 一个「工作台 →」链接

输出：<作品集>/作品总目录.html（版式照原文件：style 原样、.wall/.card/.acts、页脚）
  · 题头计数由 registry 与本目录现算，不写死；
  · 每节标题「<目录名>（<PDF 数> 件）」（「研究纲领（2本）」→「研究纲领（2 件）」）；
  · 卡片：k＝类（学术 / 通俗、工作论文、双子卷、研究纲领、连接件、合集、单行本）、h3＝题名、
    m＝「N 页」（PDF 实测，退回 registry「页」）＋未发布标注、acts＝工作台链接＋PDF 链接；
  · 死链检查：href 指向的文件必须存在；不存在的打印出来、不写进卡片；
  · 页脚日期＝运行日（可用 --date 覆盖）。

用法：
  python _series/tools/make_catalog.py                 # 生成并写盘
  python _series/tools/make_catalog.py --check         # 只比对（新增/缺失/改字段/死链），不写盘；有差异 exit 1
  python _series/tools/make_catalog.py --date 2026-12-15 --drop-dir "C:/Users/16103/Downloads/李毅芃作品集"
"""
from __future__ import annotations

import argparse
import datetime as _dt
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # D:/0_Article
REG = os.path.join(HERE, "_zenodo", "registry.json")
DROP = r"C:\Users\16103\Downloads\李毅芃作品集"
OUT_NAME = "作品总目录.html"

# 节的次序与体制（结构配置；不含任何一件的数据）
SECTIONS = [
    ("专著", "学术 / 通俗", ""),
    ("工作论文", "工作论文", ""),
    ("双子卷", "双子卷", "不进合集"),
    ("研究纲领", "研究纲领", ""),
    ("论外·连接件", "连接件", ""),
    ("合集", "合集", ""),
    ("单行本", "单行本", ""),
]

CN = "零一二三四五六七八九"

STYLE = """:root{--ink:#1f3b57;--alt:#b5651d;--line:#e2dccd;--paper:#fbfaf7;--wash:#faf8f3}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:#1c1c1c;font:15px/1.7 "Noto Sans SC","Microsoft YaHei",sans-serif}
header{padding:34px 30px 8px}h1{font-size:26px;margin:0 0 6px;color:var(--ink)}
.sub{color:#6b6255;font-size:13px;max-width:900px;line-height:1.8}
h2{font-size:15px;color:var(--ink);margin:26px 30px 8px}
.wall{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px;padding:0 30px 10px}
.card{background:#fff;border:1px solid var(--line);border-radius:12px;padding:13px 15px}
.card .k{font-size:11px;color:var(--alt);letter-spacing:.08em}
.card h3{margin:4px 0 6px;font-size:16px}
.card .m{font-size:11.5px;color:#8c8c8c;line-height:1.7}
.acts{margin-top:10px;display:flex;gap:8px;flex-wrap:wrap}
.acts a{font-size:12px;padding:6px 11px;border-radius:999px;text-decoration:none}
.b1{background:var(--ink);color:#fff}.b3{background:#fff;color:var(--alt);border:1px solid #e8d4b4}
.help{margin:14px 30px;border:1px solid var(--line);border-radius:12px;background:#fff;padding:14px 18px;font-size:13px;color:#4a463d;line-height:1.85}
.help b{color:var(--ink)}
footer{margin:26px 30px 50px;border:1px solid var(--line);border-radius:12px;background:var(--wash);padding:14px 18px;font-size:12.5px;color:#4a463d}
"""

HELP = """<div class="help">
<b>工作台怎么用：</b>左边是正文，右上“读 / 图”切换线性章节与结构图；右边是可拖宽的检查台——
<b>沙盘</b>（把书里的式子搬上滑杆，改参数看读数）、<b>裁决</b>（可证伪登记簿：什么会推翻它）、<b>问</b>（AI 解读）。
AI 走你自己的接口：Base URL ＋ Key ＋ 模型名（OpenAI 兼容）；Key 只存本机，不上传。没有 Key 也能“复制上下文”。
沙盘拉到端点时会出现“把当前参数带进否证线去问”，一键把参数、章节与预言条款交给 AI 做质检；右上“导出”生成 Markdown 质检报告。
</div>
"""

SUB2 = "\n每一件给两样：<b>工作台</b>（读 / 图 / 沙盘 / 裁决 / 问，五件事在一屏）与 <b>PDF</b>（印刷版）。全部离线单文件，断网可开。"


def cn(n: int) -> str:
    """0–99 的中文数字（2 作「两」）。"""
    if n == 2:
        return "两"
    if n < 10:
        return CN[n]
    if n < 20:
        return "十" + (CN[n % 10] if n % 10 else "")
    return CN[n // 10] + "十" + (CN[n % 10] if n % 10 else "")


def page_count(pdf: str):
    """PDF 实测页数；读不到退回 None。"""
    try:
        import pypdf
        return len(pypdf.PdfReader(pdf).pages)
    except Exception:
        return None


def title_of(pdf: str) -> str:
    base = os.path.basename(pdf)[:-4]
    return base.split("：")[0].strip()


def load_reg():
    r = json.load(open(REG, encoding="utf-8"))
    works = r.get("works", [])
    unpub = {u.get("题名"): u for u in r.get("unpublished", [])}
    by_title = {w.get("题名"): w for w in works}
    return r, works, by_title, unpub


def collect(drop: str):
    """扫目录：返回 [{folder, base, kind, extra, pdfs:[...]}] 与死链清单。"""
    reg, works, by_title, unpub = load_reg()
    order = {w.get("题名"): i for i, w in enumerate(works)}
    out, dead = [], []
    dirs = [d for d in sorted(os.listdir(drop)) if os.path.isdir(os.path.join(drop, d)) and d != "工作台"]
    for pref, kind, extra in SECTIONS:
        hits = [d for d in dirs if d == pref or d.startswith(pref + "（") or d.startswith(pref + "(")]
        for d in hits:
            base = re.sub(r"[（(][^）)]*[）)]\s*$", "", d).strip()
            pdfs = sorted(glob.glob(os.path.join(drop, d, "*.pdf")))
            cards = []
            for p in pdfs:
                t = title_of(p)
                w = by_title.get(t)
                unp = unpub.get(t)
                n = page_count(p)
                if n is None and w and str(w.get("页") or "").strip():
                    m = re.match(r"\d+", str(w["页"]))
                    n = int(m.group(0)) if m else None
                row = {
                    "title": t,
                    "pdf": f"{d}/{os.path.basename(p)}",
                    "pages": n,
                    "unpub": bool(unp) and not (unp.get("最新版本DOI") or "").strip(),
                    "slug": (w or unp or {}).get("slug", ""),
                    "seq": order.get(t, 10 ** 6),
                    "mtime": os.path.getmtime(p),
                }
                cards.append(row)
            # 次序：registry 的「序」在先；不在 registry 的按落盘时间升序
            cards.sort(key=lambda c: (c["seq"], c["mtime"]))
            out.append({"folder": d, "base": base, "kind": kind, "extra": extra, "cards": cards})
    return reg, books_meta(works), out, dead


def books_meta(works):
    return {
        "n_books": sum(1 for w in works if w.get("类") == "书"),
        "n_papers": sum(1 for w in works if w.get("类") == "论文"),
        "n_coll": sum(1 for w in works if w.get("类") == "合集"),
    }


def esc(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def build_html(drop: str, date: str):
    reg, meta, secs, dead = collect(drop)
    no_wb = []
    st = {s["base"]: s for s in secs}

    def n_of(base):
        return len(st[base]["cards"]) if base in st else 0

    def titles_of(base):
        return [c["title"] for c in st[base]["cards"]] if base in st else []

    # 题头（计数现算）
    parts = [f"{cn(meta['n_books'])}本专著", f"{cn(meta['n_papers'])}篇工作论文"]
    if n_of("双子卷"):
        parts.append(f"{cn(n_of('双子卷'))}本双子卷")
    if n_of("研究纲领"):
        ts = "".join(f"《{t}》" for t in titles_of("研究纲领"))
        parts.append(f"{cn(n_of('研究纲领'))}部研究纲领（{ts}）")
    if n_of("论外·连接件"):
        ts = "".join(f"《{t}》" for t in titles_of("论外·连接件"))
        parts.append(f"{cn(n_of('论外·连接件'))}件论外·连接件（{ts}）")
    if meta["n_coll"]:
        parts.append(f"{cn(meta['n_coll'])}部合集")
    if n_of("单行本"):
        parts.append(f"{cn(n_of('单行本'))}册单行本")
    sub = "、".join(parts) + "。" + SUB2

    html = ['<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>李毅芃作品集 · 总目录</title>',
            "<style>", STYLE, "</style></head><body>",
            f'<header><h1>李毅芃作品集</h1>\n<div class="sub">{sub}</div></header>',
            HELP]

    for s in secs:
        head = f"{s['base']}（{s['extra'] + ' · ' if s['extra'] else ''}{len(s['cards'])} 件）"
        html.append(f'<h2>{head}</h2><div class="wall">')
        for c in s["cards"]:
            if not os.path.exists(os.path.join(drop, c["pdf"])):
                dead.append(c["pdf"]); continue
            cards = [f'<div class="card"><div class="k">{esc(s["kind"])}</div>'
                     f'<h3>{esc(c["title"])}</h3>']
            m = (f'{c["pages"]} 页' if c["pages"] else "")
            if c["unpub"]:
                m = (m + " · 未发布") if m else "未发布"
            cards.append(f'<div class="m">{esc(m)}</div><div class="acts">')
            ws = os.path.join(drop, "工作台", c["title"] + ".html")
            if os.path.exists(ws):
                cards.append(f'<a class="b1" href="工作台/{c["title"]}.html">工作台 →</a>')
            else:
                no_wb.append(c["title"])
            cards.append(f'<a class="b3" href="{c["pdf"]}">PDF →</a>')
            cards.append("</div></div>")
            html.append("".join(cards))
        html.append("</div>")

    # 图谱（非 registry 件，无 PDF；只在工作台目录里）
    if os.path.exists(os.path.join(drop, "工作台", "有限系统的账.html")):
        html.append('<h2>图谱（1 件）</h2><div class="wall">'
                    '<div class="card"><div class="k">图谱</div>'
                    '<h3>有限系统的账</h3>'
                    '<div class="m">内名 一炉图 · 单文件 · 离线</div>'
                    '<div class="acts"><a class="b1" href="工作台/有限系统的账.html">工作台 →</a></div>'
                    '</div></div>')

    html.append(f'<footer>件数与 DOI 以 <code>_zenodo/registry.json</code> 为准；'
                f'页数为 {date} 实测印刷版。本目录不含构建中间件与旧版三套页面。</footer>')
    html.append("</body></html>\n")
    return "".join(html), dead, no_wb


def cards_of(html: str):
    """抽卡片签名：题名 → (k, m, acts hrefs)。只用于 --check 比对。"""
    out = {}
    for m in re.finditer(r'<div class="card"><div class="k">(.*?)</div><h3>(.*?)</h3>'
                         r'<div class="m">(.*?)</div><div class="acts">(.*?)</div></div>', html, re.S):
        k, t, mm, acts = m.group(1), m.group(2), m.group(3), m.group(4)
        hrefs = re.findall(r'href="([^"]+)"', acts)
        out[t] = (k, mm, tuple(hrefs))
    return out


def sections_of(html: str):
    return re.findall(r"<h2>(.*?)</h2>", html)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--drop-dir", default=DROP)
    ap.add_argument("--date", default=_dt.date.today().isoformat())
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)

    drop = a.drop_dir
    path = os.path.join(drop, OUT_NAME)
    html, dead, no_wb = build_html(drop, a.date)
    old = open(path, encoding="utf-8").read() if os.path.exists(path) else ""

    if a.check:
        oc, nc = cards_of(old), cards_of(html)
        os_, ns_ = sections_of(old), sections_of(html)
        add = sorted(set(nc) - set(oc))
        gone = sorted(set(oc) - set(nc))
        chg = sorted(t for t in set(oc) & set(nc) if oc[t] != nc[t])
        # 死链：文件本身
        deadl = []
        for t, (k, mm, hrefs) in nc.items():
            for h in hrefs:
                if not os.path.exists(os.path.join(drop, h.replace("/", os.sep))):
                    deadl.append(f"{t} → {h}")
        diffs = []
        if not old:
            diffs.append("现有 作品总目录.html 不存在")
        if add:
            diffs.append("新增卡片：" + "、".join(add))
        if gone:
            diffs.append("缺失卡片：" + "、".join(gone))
        if chg:
            diffs.append("字段变化：" + "、".join(chg))
        if os_ != ns_:
            diffs.append("节标题变化：现有 " + " ｜ ".join(os_) + "　→　生成 " + " ｜ ".join(ns_))
        if deadl:
            diffs.append("死链：" + "；".join(deadl))
        if dead:
            diffs.append("PDF 未找到（未写进卡片）：" + "；".join(sorted(set(dead))))
        if old != html and not diffs:
            diffs.append("字节不一致（版式／题头／页脚或卡片次序不同）")
        print(f"目录：{path}")
        print(f"卡片：现有 {len(oc)} 张／生成 {len(nc)} 张")
        if diffs:
            print("有差异：")
            for d in diffs:
                print("  -", d)
            return 1
        print("一致：0 新增／0 缺失／0 改字段／0 死链。")
        if no_wb:
            print("无工作台（不写链接，不计差异）：" + "、".join(no_wb))
        return 0

    open(path, "w", encoding="utf-8").write(html)
    n = len(cards_of(html))
    print(f"wrote {path} （{len(html)} 字符／{n} 张卡片／页脚日期 {a.date}）")
    if dead:
        print("PDF 未找到（未写进卡片）：", *sorted(set(dead)), sep="\n  ")
    if no_wb:
        print("无工作台（不写链接）：" + "、".join(no_wb))
    return 0


if __name__ == "__main__":
    sys.exit(main())

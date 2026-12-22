#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""编号体检（numbering audit）：章／节／表／图／式／附录／目录／书签

用法：
    python _series/tools/number_audit.py            # 全部产物，写 _series/lint/NUMBERING.md
    python _series/tools/number_audit.py --item mind-forks

检查对象是**产物**（output/book.html 与 release/*.pdf），不是想象里的源文件：
书 + 论文 + 合集。退出码：有 error → 1。

查什么：
  N1 章号：连号、无重复、与 parts.json 章数一致
  N2 节号：章内连号、无重复；h4 的 x.y.z 挂在 x.y 下
  N3 表／图号：全书唯一；章内连号；前置 0.x 不重复
  N4 式号：章内唯一、连号
  N5 附录字母：唯一、升序、A–F、≤6；与 build_config 的条目一致
  N6 目录（成品 HTML）：锚点都解析得到；正文 h2/h3 不缺条；无重复条目；页码不缺
  N7 PDF 书签：无重复标题、章条齐全
  N8 交叉引用：表N.M／图N.M／第N.M节／式(N.M) 都能解析
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "_series", "lint")


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def load_json(p, default=None):
    if not os.path.exists(p):
        return default
    try:
        return json.loads(read(p))
    except Exception:
        return default


class Findings:
    def __init__(self):
        self.rows = []

    def add(self, item, code, sev, msg):
        self.rows.append((item, code, sev, msg))

    def of(self, item):
        return [r for r in self.rows if r[0] == item]


# ---------------------------------------------------------------- 书


def book_cfg(repo):
    cfg = {}
    p = os.path.join(ROOT, repo, "build_config.py")
    if not os.path.exists(p):
        return cfg
    src = read(p)
    ns = {}
    try:
        exec(compile(src, p, "exec"), ns)
    except Exception:
        return cfg
    cfg["front"] = [tuple(x) for x in ns.get("FRONT", ns.get("front", []))]
    cfg["back"] = [tuple(x) for x in ns.get("BACK", ns.get("back", []))]
    return cfg


def body_of(html):
    if "<body>" in html:
        return html.split("<body>", 1)[1]
    return html


def split_by(org):
    """把章节文本按「文件」切不开，改成按块提取：含锚点的块"""
    return org


CAP_RE = re.compile(r"<(?:caption|figcaption)[^>]*class=\"cap\"[^>]*>\s*(?:<b>)?\s*(表|图)\s*([0-9]+)\.([0-9]+)")
FIGCAP_RE = re.compile(r"<div class=\"cap\"[^>]*>\s*(?:<b>)?\s*(表|图)\s*([0-9]+)\.([0-9]+)")
ALTCAP_RE = re.compile(r'alt="\s*(表|图)\s*([0-9]+)\.([0-9]+)')


def audit_book(repo, F):
    html_p = os.path.join(ROOT, repo, "output", "book.html")
    if not os.path.exists(html_p):
        F.add(repo, "N0", "warn", "缺少 output/book.html（未构建）")
        return
    body = body_of(read(html_p))
    cfg = book_cfg(repo)
    parts = load_json(os.path.join(ROOT, repo, "source", "parts.json"), []) or []

    # --- 章号
    chs = [int(x) for x in re.findall(r'<h2[^>]*class="chapter"[^>]*>\s*第\s*(\d+)\s*章', body)]
    if not chs:
        chs = [int(x) for x in re.findall(r'<h2[^>]*>\s*第\s*(\d+)\s*章', body)]
    if chs:
        c = Counter(chs)
        dup = sorted(k for k, v in c.items() if v > 1)
        if dup:
            F.add(repo, "N1", "error", f"章号重复：{dup}")
        if chs != sorted(chs):
            F.add(repo, "N1", "error", "章号非升序")
        if sorted(set(chs)) != list(range(1, len(chs) + 1)):
            miss = sorted(set(range(1, max(chs) + 1)) - set(chs))
            F.add(repo, "N1", "error", f"章号缺号：{miss}")
        if parts:
            n_parts_ch = sum(len(p.get("chapters", p.get("ch", []))) for p in parts)
            if n_parts_ch != len(chs):
                F.add(repo, "N1", "error", f"parts.json 章表 {n_parts_ch} ≠ 成品章标题 {len(chs)}")

    # --- 节号（成品 h3）
    secs = [(int(a), int(b)) for a, b in re.findall(r"<h3[^>]*>\s*(\d+)\.(\d+)", body)]
    c = Counter(secs)
    dup = sorted(k for k, v in c.items() if v > 1)
    if dup:
        F.add(repo, "N2", "error", f"节号重复：{['%d.%d' % d for d in dup[:6]]}")
    per = defaultdict(list)
    for a, b in secs:
        per[a].append(b)
    for ch, ks in sorted(per.items()):
        ks = sorted(set(ks))
        if ks != list(range(1, len(ks) + 1)):
            miss = sorted(set(range(1, max(ks) + 1)) - set(ks))
            F.add(repo, "N2", "error", f"第 {ch} 章节号缺号：{['%d.%d' % (ch, m) for m in miss][:6]}")
    s4 = {(int(a), int(b), int(x)) for a, b, x in re.findall(r"<h4[^>]*>\s*(\d+)\.(\d+)\.(\d+)", body)}
    bad4 = sorted(k for k in s4 if (k[0], k[1]) not in set(secs))
    if bad4:
        F.add(repo, "N2", "error", f"四级节号无父节：{['%d.%d.%d' % b for b in bad4[:6]]}")

    # --- 表／图号
    caps = [(m.group(1), int(m.group(2)), int(m.group(3))) for m in CAP_RE.finditer(body)]
    caps += [(m.group(1), int(m.group(2)), int(m.group(3))) for m in FIGCAP_RE.finditer(body)]
    _have = {(k, a, b) for k, a, b in caps}
    caps += [(m.group(1), int(m.group(2)), int(m.group(3))) for m in ALTCAP_RE.finditer(body)
             if (m.group(1), int(m.group(2)), int(m.group(3))) not in _have]
    for kind in ("表", "图"):
        ks = [(c, n) for k, c, n in caps if k == kind]
        cc = Counter(ks)
        d = sorted(k for k, v in cc.items() if v > 1)
        if d:
            F.add(repo, "N3", "error",
                  f"{kind}号重复：{['%s %d.%d' % (kind, a, b) for a, b in d][:8]}")
        byc = defaultdict(list)
        for c_, n in ks:
            if c_ > 0:
                byc[c_].append(n)
        for ch, ns in sorted(byc.items()):
            ns_u = sorted(set(ns))
            if ns_u != list(range(1, len(ns_u) + 1)):
                miss = sorted(set(range(1, max(ns_u) + 1)) - set(ns_u))
                F.add(repo, "N3", "warn",
                      f"第 {ch} 章 {kind}号缺号：{['%s %d.%d' % (kind, ch, m) for m in miss][:6]}")

    # --- 表号全局序列（仅用于不按章编号的书：表 N，无小数点；可带字母后缀如 42b）
    _gt = [(int(m.group(1)), (m.group(2) or "").strip()) for m in
           re.finditer(r'<(?:caption|figcaption)[^>]*class="cap"[^>]*>\s*(?:<b>)?\s*表\s*(\d+)([a-z]?)(?![\d.])', body)]
    if _gt:
        base = sorted({n for n, suf in _gt if not suf})   # 无后缀的主号
        cg = Counter(n for n, suf in _gt if not suf)
        dg = sorted(k for k, v in cg.items() if v > 1)
        if dg:
            F.add(repo, "N3", "error", f"表号重复（全局序列）：{dg[:6]}")
        # 分段：遇大缺口切开（例如《裂图》底稿 0—45 与印张 36—106 两段并存，见 ch39 说明）
        segs, cur = [], [base[0]]
        for a, b in zip(base, base[1:]):
            if b - a > 10:
                segs.append(cur); cur = [b]
            else:
                cur.append(b)
        segs.append(cur)
        # 两段式表号（底稿号 / 印张号）：书里写明口径的书（《裂图》ch39）按段查
        two_seg = ("底稿号" in body and "印张号" in body)
        for seg in segs:
            miss = sorted(set(range(seg[0], seg[-1] + 1)) - set(seg))
            if miss:
                F.add(repo, "N3", "warn", f"表号缺号（全局序列 {seg[0]}—{seg[-1]}）：{miss[:8]}")
        if not two_seg and base and base[0] != 1:
            F.add(repo, "N3", "warn", f"表号从 {base[0]} 起（不按 1 起编）")
        if two_seg:
            # 印张号段（本段是「页上那张表」的号）仍须按阅读顺序递增
            seq = [n for n, suf in _gt if not suf and n >= 46]
            ooo = [(seq[i - 1], seq[i]) for i in range(1, len(seq)) if seq[i] < seq[i - 1]]
            if ooo:
                F.add(repo, "N3", "warn", f"印张号不按阅读顺序递增：{ooo[:4]}（共 {len(ooo)} 处逆序）")
        else:
            seq = [n for n, suf in _gt if not suf]
            ooo = [(seq[i - 1], seq[i]) for i in range(1, len(seq)) if seq[i] < seq[i - 1]]
            if ooo:
                F.add(repo, "N3", "warn", f"表号不按阅读顺序递增：{ooo[:4]}（共 {len(ooo)} 处逆序）")

    # --- 式号
    eqs = [(int(a), int(b)) for a, b in
           re.findall(r'<span class="num">\s*\((\d+)\.(\d+)\)', body)]
    cc = Counter(eqs)
    d = sorted(k for k, v in cc.items() if v > 1)
    if d:
        F.add(repo, "N4", "error", f"式号重复：{['(%d.%d)' % x for x in d][:6]}")
    byc = defaultdict(list)
    for a, b in eqs:
        byc[a].append(b)
    for ch, ks in sorted(byc.items()):
        ks_u = sorted(set(ks))
        if ks_u != list(range(1, len(ks_u) + 1)):
            miss = sorted(set(range(1, max(ks_u) + 1)) - set(ks_u))
            F.add(repo, "N4", "warn",
                  f"第 {ch} 章式号缺号：{['(%d.%d)' % (ch, m) for m in miss][:6]}")

    # --- 附录字母
    appx = re.findall(r"<h2[^>]*>\s*附录\s*([A-Z])", body)
    ca = Counter(appx)
    d = sorted(k for k, v in ca.items() if v > 1)
    if d:
        F.add(repo, "N5", "error", f"附录字母重复：{d}")
    letters = [x for x in appx if x in ca]
    if letters != sorted(letters):
        F.add(repo, "N5", "error", f"附录非升序：{appx}")
    bad = [x for x in appx if not ("A" <= x <= "F")]
    if bad:
        F.add(repo, "N5", "error", f"附录字母越界（只许 A–F）：{bad}")
    if len(appx) > 6:
        F.add(repo, "N5", "error", f"附录件数 {len(appx)} > 6")
    # 与 build_config 的附录条目对照
    cfg_app = [(t, f_) for t, f_, a in cfg.get("back", []) if f_.startswith("appendix")]
    cfg_letters = [re.search(r"附录\s*([A-Z])", t).group(1) for t, _ in cfg_app if re.search(r"附录\s*([A-Z])", t)]
    if cfg_letters and cfg_letters != appx:
        F.add(repo, "N5", "warn", f"build_config 附录序 {cfg_letters} ≠ 成品 {appx}")

    # --- 目录（成品）
    toc_start = body.find('<div class="toc">')
    toc_html = body[toc_start:] if toc_start >= 0 else ""
    toc_end = toc_html.find('\n</div>')
    if toc_end > 0:
        toc_html = toc_html[:toc_end]
    entries = re.findall(
        r'<div class="l(\d)"[^>]*><a href="#([^"]+)">(.*?)</a>(?:<span class="folio">(.*?)</span>)?',
        toc_html, re.S)
    if not entries:
        F.add(repo, "N6", "warn", "成品目录未找到条目")
    ids = set(re.findall(r'\sid="([^"]+)"', body))
    dead = [h for _, h, _, _ in entries if h not in ids]
    if dead:
        F.add(repo, "N6", "error", f"目录锚点在正文找不到：{dead[:6]}（共 {len(dead)}）")
    ce = Counter(h for _, h, _, _ in entries)
    d = sorted(k for k, v in ce.items() if v > 1)
    if d:
        F.add(repo, "N6", "error", f"目录条目重复：{d[:6]}")
    nofolio = [t for lvl, h, t, fo in entries if not (fo or "").strip()]
    if nofolio:
        F.add(repo, "N6", "warn", f"目录缺页码：{len(nofolio)} 条（首条：{nofolio[0][:30]}）")
    # 正文 h2/h3 是否都进了目录
    heads = re.findall(r'<h([23])[^>]*id="([^"]+)"', body)
    toc_hrefs = {h for _, h, _, _ in entries}
    # 只查正文章节：chN / part / secN-k（附录 secA-k 与 h4 本来就不进目录）
    missing = [h for lv, h in heads
               if h not in toc_hrefs
               and (re.match(r"^(ch|part)\d+", h)
                    or (re.match(r"^sec\d+-\d+$", h) and not h.startswith("sec0-")))]
    # 「本章小结／本章文献」一类不进目录是设计（每章固定收尾）
    missing = [h for h in missing
               if not re.search(r'<h[23][^>]*id="%s"[^>]*>[^<]*(本章小结|本章文献)' % re.escape(h), body)]
    if missing:
        F.add(repo, "N6", "warn", f"正文标题未进目录：{missing[:6]}（共 {len(missing)}）")

    # --- PDF 书签
    pdfs = sorted(glob.glob(os.path.join(ROOT, repo, "release", "*-print.pdf")))
    if pdfs:
        try:
            import pymupdf
            doc = pymupdf.open(pdfs[0])
            toc = doc.get_toc() or []
            titles = [re.sub(r"\s+", "", t[1]) for t in toc]
            # 同级同父下重名才算重复（「本章小结」每章一个，是正常的）
            stack, paths = [], []
            for lvl, t, _p in toc:
                t = re.sub(r"\s+", "", t)
                while stack and stack[-1][0] >= lvl:
                    stack.pop()
                parent = stack[-1][1] if stack else ""
                paths.append((parent,) + (t,))
                stack.append((lvl, "/".join(x[1] for x in stack) + "/" + t))
            ct = Counter(paths)
            d = sorted("/".join(k) for k, v in ct.items() if v > 1)
            if d:
                F.add(repo, "N7", "error", f"PDF 书签重复：{d[:5]}")
            chbm = [t for t in titles if re.match(r"^第\d+章", t)]
            if chs and len(chbm) < len(chs):
                F.add(repo, "N7", "warn", f"PDF 书签章条目 {len(chbm)} < 章数 {len(chs)}")
        except Exception as e:  # pragma: no cover
            F.add(repo, "N7", "warn", f"PDF 书签未能读取：{e}")

    # --- 交叉引用可解析
    tabset = {(c, n) for k, c, n in caps if k == "表"}
    figset = {(c, n) for k, c, n in caps if k == "图"}
    secset = set(secs)
    eqset = set(eqs)
    # 交叉引用扫描：先去掉目录、本章结构／本章路线清单与图表题注（它们自带编号串，会误配）
    scan = body
    if toc_start >= 0:
        _end = toc_start + toc_end if toc_end > 0 else toc_start
        scan = body[:toc_start] + " " + body[_end:]
    scan = re.sub(r'<div class="co-map">.*?</div>', " ", scan, flags=re.S)
    scan = re.sub(r'<div class="route">.*?</div>', " ", scan, flags=re.S)
    scan = re.sub(r'<p class="route">.*?</p>', " ", scan, flags=re.S)
    scan = re.sub(r'<div class="cap">.*?</div>', " ", scan, flags=re.S)
    scan = re.sub(r'<caption[^>]*>.*?</caption>', " ", scan, flags=re.S)
    txt = re.sub(r"<[^>]+>", " ", scan)
    _maxch = max(chs) if chs else 0

    def _cross(m, t, k=None):
        pre = t[max(0, m.start() - 14):m.start()]
        if ("《" in pre) or ("另一侧" in pre) or ("姊妹" in pre):
            return True
        if re.search(r"第\s*\d+\s*章\s*$", pre):
            return True
        # 段号超出本书章号 → 引的是别的书（跨书引用不进本书账）
        if k is not None and _maxch and k[0] > _maxch:
            return True
        return False

    for m in re.finditer(r"表[ \u3000]?(\d{1,2})\.(\d{1,2})(?!\d)", txt):
        k = (int(m.group(1)), int(m.group(2)))
        if _cross(m, txt, k):
            continue
        if k not in tabset:
            F.add(repo, "N8", "warn", f"引用了不存在的表：表 {k[0]}.{k[1]}")
            break
    for m in re.finditer(r"图[ \u3000]?(\d{1,2})\.(\d{1,2})(?!\d)", txt):
        k = (int(m.group(1)), int(m.group(2)))
        if _cross(m, txt, k):
            continue
        if k not in figset:
            F.add(repo, "N8", "warn", f"引用了不存在的图：图 {k[0]}.{k[1]}")
            break
    for m in re.finditer(r"式[ \u3000]?\((\d+)\.(\d+)\)", txt):
        k = (int(m.group(1)), int(m.group(2)))
        if eqset and k not in eqset:
            F.add(repo, "N8", "warn", f"引用了不存在的式：式({k[0]}.{k[1]})")
            break
    for m in re.finditer(r"第[ \u3000]?(\d+)\.(\d+)[ \u3000]?节", txt):
        k = (int(m.group(1)), int(m.group(2)))
        if k not in secset:
            F.add(repo, "N8", "warn", f"引用了不存在的节：第 {k[0]}.{k[1]} 节")
            break


# ---------------------------------------------------------------- 论文


def audit_paper(repo, F):
    p = os.path.join(ROOT, repo, "source", "paper.md")
    if not os.path.exists(p):
        P = sorted(glob.glob(os.path.join(ROOT, repo, "paper.md")))
        if not P:
            F.add(repo, "N0", "warn", "找不到 paper.md")
            return
        p = P[0]
    md = read(p)
    # 一级节号
    h2 = [int(m.group(1)) for m in re.finditer(r"^##\s+(\d+)\s", md, re.M)]
    if h2:
        c = Counter(h2)
        d = sorted(k for k, v in c.items() if v > 1)
        if d:
            F.add(repo, "N1", "error", f"一级节号重复：{d}")
        if h2 != sorted(h2):
            F.add(repo, "N1", "error", f"一级节号非升序：{h2[:10]}")
        if sorted(set(h2)) != list(range(1, len(h2) + 1)):
            miss = sorted(set(range(1, max(h2) + 1)) - set(h2))
            F.add(repo, "N1", "error", f"一级节号缺号：{miss}")
    # 子节号
    parent = None
    subs = defaultdict(list)
    bad = []
    for line in md.splitlines():
        m = re.match(r"^##\s+(\d+)\s", line)
        if m:
            parent = int(m.group(1))
            continue
        m = re.match(r"^#{3,4}\s+(\d+)\.(\d+)\s", line)
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            if parent is not None and a != parent:
                bad.append(f"{a}.{b}⊄{parent}")
            subs[a].append(b)
    if bad:
        F.add(repo, "N2", "error", f"子节号与父节不符：{bad[:5]}")
    for a, bs in sorted(subs.items()):
        bu = sorted(set(bs))
        c = Counter(bs)
        d = sorted(k for k, v in c.items() if v > 1)
        if d:
            F.add(repo, "N2", "error", f"子节号重复：{['%d.%d' % (a, x) for x in d][:5]}")
        if bu != list(range(1, len(bu) + 1)):
            miss = sorted(set(range(1, max(bu) + 1)) - set(bu))
            F.add(repo, "N2", "warn", f"子节号缺号：{['%d.%d' % (a, x) for x in miss][:5]}")
    # 表／图号
    for kind, pat in (("表", r"表\s*(\d+)[\.\-](\d+)"), ("图", r"图\s*(\d+)[\.\-](\d+)")):
        ks = [(int(a), int(b)) for a, b in re.findall(pat, md)]
        c = Counter(ks)
        d = sorted(k for k, v in c.items() if v > 1)
        if d:
            F.add(repo, "N3", "error", f"{kind}号重复：{['%s %d.%d' % (kind, a, b) for a, b in d][:6]}")
    # 附录字母
    appx = re.findall(r"^##\s*附录\s*([A-Z])", md, re.M)
    c = Counter(appx)
    d = sorted(k for k, v in c.items() if v > 1)
    if d:
        F.add(repo, "N5", "error", f"附录字母重复：{d}")
    if appx and appx != sorted(appx):
        F.add(repo, "N5", "error", f"附录非升序：{appx}")
    if len(appx) > 6:
        F.add(repo, "N5", "error", f"附录件数 {len(appx)} > 6")
    # 产物：HTML 目录 / PDF 书签
    htmls = sorted(glob.glob(os.path.join(ROOT, repo, "*.html")))
    for h in htmls:
        t = read(h)
        if "toc" not in t.lower():
            continue
        ids = set(re.findall(r'\sid="([^"]+)"', t))
        hrefs = re.findall(r'href="#([^"]+)"', t)
        dead = [x for x in hrefs if x not in ids]
        if dead:
            F.add(repo, "N6", "warn", f"{os.path.basename(h)} 锚点找不到：{dead[:4]}")
        break


# ---------------------------------------------------------------- 合集


def audit_collection(F):
    p = os.path.join(ROOT, "合集", "build_collection.py")
    if not os.path.exists(p):
        return
    try:
        import pymupdf
    except Exception:
        return
    pdfs = sorted(glob.glob(os.path.join(ROOT, "合集", "release", "*.pdf")))
    if not pdfs:
        return
    doc = pymupdf.open(pdfs[0])
    toc = doc.get_toc() or []
    titles = [re.sub(r"\s+", "", t[1]) for t in toc]
    c = Counter(titles)
    d = sorted(k for k, v in c.items() if v > 1)
    if d:
        F.add("合集", "N7", "error", f"PDF 书签重复：{d[:5]}")


# ---------------------------------------------------------------- 主流程


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--item")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()

    F = Findings()
    repos = []
    for repo in sorted(os.listdir(ROOT)):
        d = os.path.join(ROOT, repo)
        if not os.path.isdir(d):
            continue
        src = os.path.join(d, "source")
        if not os.path.isdir(src):
            continue
        if os.path.exists(os.path.join(src, "book.json")):
            repos.append((repo, "book"))
        elif os.path.exists(os.path.join(src, "paper.md")):
            repos.append((repo, "paper"))
    if a.item:
        repos = [r for r in repos if r[0] == a.item]

    for repo, kind in repos:
        if kind == "book":
            audit_book(repo, F)
        else:
            audit_paper(repo, F)
    if not a.item:
        audit_collection(F)

    errs = [r for r in F.rows if r[2] == "error"]
    warns = [r for r in F.rows if r[2] == "warn"]
    # 写报告
    lines = ["# 编号体检（number_audit）", "",
             f"对象：{len(repos)} 件（书 / 论文）+ 合集",
             f"**error {len(errs)}　warn {len(warns)}**", "",
             "| 件 | 代码 | 级别 | 说明 |", "|---|---|---|---|"]
    for item, code, sev, msg in sorted(F.rows):
        lines.append(f"| {item} | {code} | {sev} | {msg} |")
    if not F.rows:
        lines.append("| — | — | — | 无冲突②重复③缺漏 |")
    os.makedirs(OUT, exist_ok=True)
    if not a.item:
        with open(os.path.join(OUT, "NUMBERING.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

    if not a.quiet:
        for item, code, sev, msg in sorted(F.rows):
            print(f"{sev:5s} {code} {item:24s} {msg}")
    print(f"error {len(errs)} / warn {len(warns)}"
          + ("" if a.item else " → _series/lint/NUMBERING.md"))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())

# -*- coding: utf-8 -*-
"""一炉图：把 _series/atlas/src/*.md 与 atlas.json 合成一份单文件 HTML（工作台同款外形）。

用法：
    python _series/tools/make_atlas.py
    python _series/tools/make_atlas.py --check

纪律：
- 唯一源：_series/atlas/src/*.md（正文）与 _series/atlas/atlas.json（表）。
- 产物：合集/atlas/atlas.html（单文件，内联 CSS 与 JS，无外链）。
- 不写件数；每个判断带等级；禁词不入正文。
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_MD = os.path.join(ROOT, "_series", "atlas", "src")
SRC_JSON = os.path.join(ROOT, "_series", "atlas", "atlas.json")
OUT_DIR = os.path.join(ROOT, "合集", "atlas")
OUT_HTML = os.path.join(OUT_DIR, "atlas.html")

BAN = ["必然", "注定", "不可避免", "无法消除", "死路"]

# 抽屉三格（工作台同款右轨）；其余进中间阅读区
DRAWER = {
    "20-cheatsheet.md": ("速查", "p-cheat"),
    "15-glossary.md": ("术语", "p-gloss"),
    "21-quests.md": ("自测", "p-quiz"),
}

PARTS = [
    ("入门（先看例子）", ["00-overview.md", "00b-zero.md", "17-walk.md", "12-concepts.md", "00c-howto.md"]),
    ("进阶：核对者视图（公式与表）", ["01-furnace.md", "01b-six.md", "02-limits.md", "03-growth.md", "04-derived.md", "05-cube.md"]),
    ("对照", ["06-symbols.md", "07-reductions.md", "08-gaps.md"]),
    ("判尺与外部", ["09-judges.md", "10-periphery.md", "16-external.md"]),
    ("用与教", ["11-branches.md", "18-faq.md"]),
    ("卷", ["13-works.md", "19-works-deep.md"]),
    ("附录（纪律与复核）", ["99-appendix.md"]),
]

ADV = {"01-furnace.md", "01b-six.md", "02-limits.md", "03-growth.md", "04-derived.md",
       "05-cube.md", "06-symbols.md", "07-reductions.md"}


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


def badge(g):
    g = str(g)
    cls = "ga" if g.startswith("A") else ("gb" if g.startswith("B") else "gc")
    return '<span class="g %s">%s</span>' % (cls, esc(g))


# ---------------------------------------------------------------- inline md
def inline(t):
    t = esc(t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return t


def split_row(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def md(src):
    lines = src.split("\n")
    out = []
    i = 0
    n = len(lines)
    while i < n:
        ln = lines[i]
        st = ln.strip()
        if not st:
            i += 1
            continue
        if st.startswith("```"):
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            out.append('<pre class="f">%s</pre>' % esc("\n".join(buf)))
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", st)
        if m:
            lv = len(m.group(1))
            out.append("<h%d>%s</h%d>" % (lv, inline(m.group(2)), lv))
            i += 1
            continue
        if st.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append('<div class="note">%s</div>' % "<br>".join(inline(x) for x in buf))
            continue
        if st.startswith("|") and i + 1 < n and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip()):
            head = split_row(st)
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            out.append("<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (
                "".join("<th>%s</th>" % inline(c) for c in head),
                "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in r) for r in rows)))
            continue
        if re.match(r"^[-*]\s+", st):
            items = []
            while i < n and re.match(r"^[-*]\s+", lines[i].strip()):
                items.append(re.sub(r"^[-*]\s+", "", lines[i].strip()))
                i += 1
            out.append("<ul>%s</ul>" % "".join("<li>%s</li>" % inline(x) for x in items))
            continue
        if re.match(r"^\d+\.\s+", st):
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s+", "", lines[i].strip()))
                i += 1
            out.append("<ol>%s</ol>" % "".join("<li>%s</li>" % inline(x) for x in items))
            continue
        buf = [st]
        i += 1
        while i < n and lines[i].strip() and not re.match(r"^(#|>|\||[-*]\s|\d+\.\s|```)", lines[i].strip()):
            buf.append(lines[i].strip())
            i += 1
        out.append("<p>%s</p>" % inline(" ".join(buf)))
    return "\n".join(out)


# ---------------------------------------------------------------- data tables
def jtable(rows_html, head, fid=None):
    f = ""
    tb = ""
    if fid:
        f = '<div><input class="q" data-filter="%s" placeholder="筛…"></div>' % fid
        tb = ' id="%s"' % fid
    return (f + "<table><thead><tr>%s</tr></thead><tbody%s>%s</tbody></table>"
            % ("".join("<th>%s</th>" % h for h in head), tb, rows_html))


def data_table(d, key):
    if key == "works":
        rows = "".join(
            "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
            % (esc(w["title"]), esc(w["kind"]), esc(w["L"]), esc(w["one"]), esc(w["q"]))
            for w in d["works"])
        return jtable(rows, ["卷", "类", "挂哪条限度", "它出的限度句", "它给的量"], "tbw")
    if key == "limits":
        rows = "".join(
            "<tr><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
            % (esc(L["id"] + " " + L["name"]), esc(L["one"]), esc(L["works"]),
               esc(L["falsify"]), badge(L["grade"]),
               "；".join(esc(a[0] + " " + a[1]) for a in L["src"]))
            for L in d["limits"])
        return jtable(rows, ["限度", "限度句", "做功的卷", "否证线", "等级", "三种写法出处"])
    if key == "derived":
        rows = "".join(
            "<tr><td><code>%s</code></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td>"
            "<td class=\"sm\">%s</td><td>%s</td></tr>"
            % (esc(x["sym"]), esc(x["name"]), esc(x["what"]), esc(x["in"]),
               esc(x["thr"]), esc(x["src"]), badge(x["grade"]))
            for x in d["derived"])
        return jtable(rows, ["记号", "名", "定义", "在炉里", "阈值", "出处", "等级"], "tbd")
    if key == "collisions":
        rows = "".join(
            "<tr><td><code>%s</code></td><td>%s</td></tr>"
            % (esc(c["sym"]), "；".join(esc(m) for m in c["meanings"]))
            for c in d["collisions"])
        return jtable(rows, ["字母", "各卷的义项"], "tbc")
    if key == "borrows":
        rows = "".join(
            "<tr><td>%s</td><td>%s</td><td>%s</td></tr>"
            % (esc(b["sym"]), esc(b["spread"]), badge(b["grade"]))
            for b in d["borrows"])
        return jtable(rows, ["符号或装置", "传播到哪几卷", "等级"])
    if key == "conventions":
        rows = "".join(
            "<tr><td><code>%s</code></td><td>%s</td><td>%s</td><td class=\"sm\">%s</td></tr>"
            % (esc(c["k"]), esc(c["v"]), esc(c["src"]), esc(c["note"]))
            for c in d["conventions"])
        return jtable(rows, ["量", "取值", "依据", "出处"])
    if key == "gaps":
        rows = "".join(
            "<tr><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
            % (esc(g["id"]), esc(g["name"]), esc(g["what"]), esc(g["state"]),
               esc(g["fix"]), badge(g["grade"]))
            for g in d["gaps"])
        return jtable(rows, ["号", "缺口", "是什么", "现状", "补它要什么", "等级"])
    if key == "reductions":
        rows = "".join(
            "<tr><td><code>%s</code></td><td>%s</td><td>%s</td><td>%s</td><td class=\"sm\">%s</td><td>%s</td></tr>"
            % (esc(r["id"]), esc(r["gen"]), esc(r["sp"]), esc(r["price"]),
               esc(r["probe"]), badge(r["grade"]))
            for r in d["reductions"])
        return jtable(rows, ["号", "一般式", "特例或同义", "价位", "断裂探针", "等级"], "tbr")
    if key == "periphery":
        rows = "".join(
            "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
            % (esc(p["t"]), esc(p["at"]), esc(p["iface"]), esc(p["probe"]), badge(p["grade"]))
            for p in d["periphery"])
        return jtable(rows, ["既有理论", "落点", "与哪卷接口", "断裂探针", "等级"], "tbp")
    if key == "quotes":
        rows = "".join(
            "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
            % (esc(s["q"]), esc(s["at"]), esc(s["fix"]), esc(s["ex"]))
            for s in d["outputs"]["quotes"]["samples"])
        return jtable(rows, ["流行说法", "落在哪一卷", "改成什么", "例"], "tbq")
    if key == "synonyms":
        return "".join(
            '<div class="card"><h4>%s</h4><p class="sm">%s</p><p class="sm">%s</p>'
            '<p><b>归约句</b>：%s %s</p></div>'
            % (esc(s["name"]), " ／ ".join(esc(n) for n in s["names"]),
               esc(s["judge"]), esc(s["reduce"]), badge(s["grade"]))
            for s in d["synonyms"])
    return ""


# ---------------------------------------------------------------- SVG
SVG = {}

SVG["ledger"] = """<svg viewBox="0 0 900 260" width="900" height="260" font-family="inherit" font-size="14">
<rect x="10" y="10" width="880" height="240" fill="none" stroke="#e2dccd"/>
<text x="450" y="36" text-anchor="middle" fill="#1f3b57" font-size="16">一笔账：F(q) = w·D + (T+λ)·R + γ·qᵀL(A)q　（约束 |q| ≤ K，换码付 C）</text>
<rect x="40" y="70" width="190" height="80" rx="8" fill="#fff" stroke="#c7d3de"/>
<text x="135" y="98" text-anchor="middle" fill="#1f3b57">w·D(q)</text>
<text x="135" y="120" text-anchor="middle" fill="#6b6255">分错了付多少</text>
<text x="135" y="140" text-anchor="middle" fill="#b5651d">看见</text>
<rect x="250" y="70" width="190" height="80" rx="8" fill="#fff" stroke="#c7d3de"/>
<text x="345" y="98" text-anchor="middle" fill="#1f3b57">(T+λ)·R(q)</text>
<text x="345" y="120" text-anchor="middle" fill="#6b6255">分细要谁的时间</text>
<text x="345" y="140" text-anchor="middle" fill="#b5651d">记住 · 跟上</text>
<rect x="460" y="70" width="190" height="80" rx="8" fill="#fff" stroke="#c7d3de"/>
<text x="555" y="98" text-anchor="middle" fill="#1f3b57">γ·qᵀL(A)q</text>
<text x="555" y="120" text-anchor="middle" fill="#6b6255">跟别人不一样付多少</text>
<text x="555" y="140" text-anchor="middle" fill="#b5651d">选择</text>
<rect x="670" y="70" width="190" height="80" rx="8" fill="#fff" stroke="#e6d2bd"/>
<text x="765" y="98" text-anchor="middle" fill="#1f3b57">块数上限与 C</text>
<text x="765" y="120" text-anchor="middle" fill="#6b6255">容量与换码成本</text>
<text x="765" y="140" text-anchor="middle" fill="#b5651d">临界</text>
<text x="450" y="196" text-anchor="middle" fill="#6b6255">一项读成一个提问；六个提问不是六个并列视角，是同一笔账上的位置。</text>
<text x="450" y="220" text-anchor="middle" fill="#6b6255">两套映射互相对得上：粗码第 3 章坐回泛函；守墓 §25.4 回到基模型六分量。</text>
<text x="450" y="242" text-anchor="middle" fill="#b5651d" font-size="12">等级：泛函与一阶条件 A；六核心对应 C（构造）</text>
</svg>"""

SVG["ladder"] = """<svg viewBox="0 0 900 470" width="900" height="470" font-family="inherit" font-size="13.5">
<text x="20" y="26" fill="#1f3b57" font-size="16">生长链：一项一项加进去，看谁被逼出来</text>
<line x1="120" y1="50" x2="120" y2="440" stroke="#c7d3de"/>
<text x="30" y="80" fill="#b5651d">1</text><text x="140" y="80" fill="#1f3b57">只放 w·D　→　失真与分辨率</text>
<text x="30" y="128" fill="#b5651d">2</text><text x="140" y="128" fill="#1f3b57">加 (T+λ)·R　→　v*、k* 的两条标度律</text>
<text x="30" y="176" fill="#b5651d">3</text><text x="140" y="176" fill="#1f3b57">加 γ·qᵀL(A)q　→　γ*=δ、β₁/β₂、λ₂</text>
<text x="30" y="224" fill="#b5651d">4</text><text x="140" y="224" fill="#1f3b57">加换码成本 C　→　宽 2C 的带（迟滞）</text>
<text x="30" y="272" fill="#b5651d">5</text><text x="140" y="272" fill="#1f3b57">加反身 p(q)　→　ρ、Φ 俘获、η 符号反转</text>
<text x="30" y="320" fill="#b5651d">6</text><text x="140" y="320" fill="#1f3b57">加场域与两本账　→　L=Vol/Cap、Γ</text>
<text x="30" y="368" fill="#b5651d">7</text><text x="140" y="368" fill="#1f3b57">加 Ψ̂（重建）　→　χ、η、三只乘子</text>
<text x="30" y="416" fill="#b5651d">8</text><text x="140" y="416" fill="#1f3b57">加复制子与 Dyn　→　σ̃、保留、变异</text>
<text x="620" y="80" fill="#6b6255" font-size="12">话术：不写「由此导出某卷」，</text>
<text x="620" y="100" fill="#6b6255" font-size="12">只写「某卷的那个量是这一步的截面」。</text>
<text x="620" y="140" fill="#6b6255" font-size="12">两项落空：−VOI、ν&lt;0</text>
<text x="620" y="160" fill="#6b6255" font-size="12">三处未接：Γ、c、约定阈值</text>
</svg>"""

SVG["reduce"] = """<svg viewBox="0 0 900 250" width="900" height="250" font-family="inherit" font-size="14">
<text x="20" y="26" fill="#1f3b57" font-size="16">归约写法：一般式 → 特例或同义 → 价位 → 断裂探针</text>
<defs><marker id="ah" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#b5651d"/></marker></defs>
<rect x="20" y="50" width="250" height="90" rx="8" fill="#fff" stroke="#c7d3de"/>
<text x="145" y="76" text-anchor="middle" fill="#1f3b57">一般式</text>
<text x="145" y="98" text-anchor="middle" fill="#6b6255">出处：卷·章</text>
<text x="145" y="120" text-anchor="middle" fill="#6b6255">（写死条件，不写「近似」）</text>
<line x1="280" y1="95" x2="330" y2="95" stroke="#b5651d" marker-end="url(#ah)"/>
<rect x="340" y="50" width="220" height="90" rx="8" fill="#fff" stroke="#c7d3de"/>
<text x="450" y="76" text-anchor="middle" fill="#1f3b57">特例或同义</text>
<text x="450" y="98" text-anchor="middle" fill="#6b6255">写死特例条件</text>
<text x="450" y="120" text-anchor="middle" fill="#6b6255">或同一物的两个名字</text>
<line x1="570" y1="95" x2="620" y2="95" stroke="#b5651d" marker-end="url(#ah)"/>
<rect x="630" y="50" width="250" height="90" rx="8" fill="#fff" stroke="#e6d2bd"/>
<text x="755" y="76" text-anchor="middle" fill="#1f3b57">价位</text>
<text x="755" y="98" text-anchor="middle" fill="#6b6255">严格 / 伴随 / 函子 / 比喻</text>
<text x="755" y="120" text-anchor="middle" fill="#6b6255">答不出判据就降一档</text>
<text x="20" y="180" fill="#1f3b57">断裂探针（必要条件式）：给不出探针，就等于没有结构声明，只是修辞。</text>
<text x="20" y="206" fill="#6b6255" font-size="13">实测：严格 12 · 伴随 5 · 函子 12 · 比喻 11（纺锤）；负迁移 17%／60%／50%／36%</text>
<text x="20" y="232" fill="#6b6255" font-size="13">等级：A 可复算 · B 公开估计 · C 稀疏/构造/思辨</text>
</svg>"""

SVG["layers"] = """<svg viewBox="0 0 900 300" width="900" height="300" font-family="inherit" font-size="14">
<text x="20" y="26" fill="#1f3b57" font-size="16">这张图的四层：地图 · 内容 · 尺 · 输出</text>
<rect x="20" y="44" width="560" height="52" rx="8" fill="#fff" stroke="#c7d3de"/>
<text x="36" y="66" fill="#1f3b57">地图层</text><text x="140" y="66" fill="#6b6255">三条轴：限度 · 生长 · 卷</text>
<text x="140" y="86" fill="#6b6255" font-size="12">回答：读哪一页、先问什么</text>
<rect x="20" y="104" width="560" height="70" rx="8" fill="#fff" stroke="#c7d3de"/>
<text x="36" y="126" fill="#1f3b57">内容层</text><text x="140" y="126" fill="#6b6255">一炉 · 七限度 · 生长链 · 派生量表 · 符号 · 归约 · 缺漏 · 外围 · 卷目</text>
<text x="140" y="148" fill="#6b6255" font-size="12">每一项都有一句断言、一个出处、一个等级</text>
<rect x="20" y="182" width="560" height="52" rx="8" fill="#fdf6ee" stroke="#e6d2bd"/>
<text x="36" y="204" fill="#b5651d">尺层</text><text x="140" y="204" fill="#6b6255">真→善→美 · 四价位 · PROGRAM 五条 · 理解/统摄/干预</text>
<text x="140" y="224" fill="#6b6255" font-size="12">只判决，不进派生链</text>
<rect x="20" y="242" width="560" height="44" rx="8" fill="#fff" stroke="#c7d3de"/>
<text x="36" y="268" fill="#1f3b57">输出层</text><text x="140" y="268" fill="#6b6255">对外接口 · 通俗降维 · 名言与流行说法 · 概念拆解对照</text>
<text x="620" y="70" fill="#6b6255" font-size="12">等级：</text>
<text x="620" y="90" fill="#1f7a4d" font-size="12">A 官方可复现</text>
<text x="620" y="110" fill="#1f3b57" font-size="12">B 稳定公开估计</text>
<text x="620" y="130" fill="#b5651d" font-size="12">C 稀疏 · 构造 · 思辨</text>
<text x="620" y="170" fill="#6b6255" font-size="12">禁令：不写「由此导出」；</text>
<text x="620" y="190" fill="#6b6255" font-size="12">不写件数；禁词不入正文；</text>
<text x="620" y="210" fill="#6b6255" font-size="12">六量×一序不互配。</text>
</svg>"""


def svg_map(d):
    """七条限度 ↔ 各卷 的地图（由数据生成）。"""
    rows = []
    for L in d["limits"]:
        ws = [w["title"] for w in d["works"] if w["L"] == L["id"]]
        rows.append((L["id"] + " " + L["name"], L["one"], ws))
    W = 980
    y = 40
    parts = ['<svg viewBox="0 0 980 %d" width="980" font-family="inherit">' % (60 + 74 * len(rows)),
             '<text x="16" y="24" fill="#1f3b57" font-size="16">七条限度 ↔ 各卷（按「挂哪条限度」排）</text>']
    for name, one, ws in rows:
        parts.append('<rect x="16" y="%d" width="200" height="58" rx="8" fill="#fff" stroke="#c7d3de"/>' % y)
        parts.append('<text x="28" y="%d" fill="#1f3b57" font-size="14">%s</text>' % (y + 24, esc(name)))
        parts.append('<text x="28" y="%d" fill="#6b6255" font-size="11">%s</text>' % (y + 44, esc(one[:20])))
        x = 236
        ty = y + 10
        for t in ws:
            wd = 13 * len(t) + 16
            if x + wd > W - 16:
                x = 236
                ty += 26
            parts.append('<rect x="%d" y="%d" width="%d" height="22" rx="6" fill="#faf8f3" stroke="#e2dccd"/>' % (x, ty, wd))
            parts.append('<text x="%d" y="%d" fill="#3a3a3a" font-size="12">%s</text>' % (x + 8, ty + 15, esc(t)))
            x += wd + 6
        y += 74
    parts.append('</svg>')
    return "".join(parts)


# ---------------------------------------------------------------- widgets
def widget(name, d):
    if name.startswith("svg:"):
        return ('<div class="fig">%s<div class="figcap">本图示意（C）；文本出处见正文。</div></div>'
                % SVG.get(name[4:], ""))
    if name == "model":
        return ('<div class="widget"><div class="sl" id="model">'
                '<label>失真价格 w<input id="mw" type="range" min="0.2" max="6" step="0.05" value="1"></label>'
                '<label>时间与力气 T+λ<input id="mt" type="range" min="0.2" max="6" step="0.05" value="1.2"></label>'
                '<label>切点成本 b<input id="mb" type="range" min="0" max="0.6" step="0.01" value="0.05"></label>'
                '<label>容量预算 K<input id="mk" type="range" min="0.4" max="6" step="0.05" value="1"></label>'
                '</div><div class="outres">v*＝<b id="ov">—</b>　k*＝<b id="ok">—</b>　κ＝<b id="oq">—</b>'
                '　<span class="sm" id="ovs"></span>　<span class="sm" id="okn"></span></div>'
                '<p class="sm">v*=(T+λ)/(2w ln2)；k* 解 w=(T+λ)k²/(2ln2)+(T+λ)b·k³/2；κ=|q|c/K（取 |q|c=1）。'
                '出处：粗码附录 A §A.2、§A.4；真空球 §2.1。参数域为示意，C 级。</p></div>')
    if name == "walk":
        items = d.get("walk", [])
        doms = []
        cards = []
        for i, w in enumerate(items):
            if w["d"] not in doms:
                doms.append(w["d"])
            cards.append(
                '<div class="wcard" data-l="%s" data-d="%s" data-i="%d">'
                '<div class="whead"><span class="wtag">%s</span>'
                '<span class="wtag l">%s</span><b>%s</b></div>'
                '<p class="sm">看得到：%s</p><p class="sm">断在：%s</p></div>'
                % (esc(w["L"]), esc(w["d"]), i, esc(w["d"]), esc(w["L"]),
                   esc(w["ex"]), esc(w["see"]), esc(w["brk"])))
        chips = '<button class="chip on" data-l="all">全部</button>' + "".join(
            '<button class="chip" data-l="L%d">L%d</button>' % (k, k) for k in range(1, 8))
        sel = '<select id="wdom"><option value="all">全部领域</option>' + "".join(
            '<option value="%s">%s</option>' % (esc(x), esc(x)) for x in doms) + '</select>'
        return ('<div class="widget" id="walkwidget"><div class="wbar">%s %s '
                '<button id="wrand">随机抽一个</button> <span class="sm" id="wcount"></span></div>'
                '<div id="wspot" class="wspot" style="display:none"></div>'
                '<div class="wlist" id="wlist">%s</div></div>'
                % (chips, sel, "".join(cards)))
    if name == "switches":
        rows = []
        for sw in d.get("switches", []):
            rows.append('<label class="sw"><input type="checkbox" data-k="%s"> %s</label>'
                        % (esc(sw["k"]), esc(sw["name"])))
        preds = "".join('<li data-p="%d">%s</li>' % (i, esc(t))
                        for i, t in enumerate(d.get("predictions", [])))
        return ('<div class="widget" id="switches"><div class="sw-list">%s</div>'
                '<div class="sw-out"><b>五句旧预言</b><ul id="sw-pred">%s</ul></div>'
                '<div class="sw-out"><b>被逼出来的量（掉出来的东西）</b><ul id="sw-gets"></ul></div>'
                '<p><button id="sw-reset">复位</button> <span class="sm" id="sw-count"></span></p></div>'
                % ("".join(rows), preds))
    if name == "hero":
        return ('<div class="hero"><div class="hh">%s</div><div class="hs">%s</div>'
                '<div class="chips"><span>看见</span><span>记住</span><span>跟上</span><span>选择</span>'
                '<span>讲述</span><span>临界</span><span>七条限度</span><span>四把尺</span>'
                '<span>三条分支</span></div>'
                '<div class="sm">一笔账的三种写法：粗码的泛函 · 真空球的基模型 · 启封的两条原理。'
                '读法：先用限度定位，再用生长看它从哪一步来，最后用四把尺判这一句能不能这么说。</div></div>'
                % (esc(d["meta"]["title"]), esc(d["meta"]["subtitle"])))
    if name == "growth":
        gh = [{"n": g["n"], "add": g["add"], "gets": g["gets"],
               "works": g["works"], "src": g["src"], "grade": g["grade"]}
              for g in d["growth"]]
        return ('<div class="widget"><div class="stepbox" id="stepbox"></div>'
                '<p><button id="prev">上一步</button> <button id="next">下一步</button> '
                '<span class="sm" id="stepno"></span></p>'
                '<script>window.__GROWTH__=%s;</script></div>'
                % json.dumps(gh, ensure_ascii=False))
    if name == "cube":
        return ('<div class="widget"><div class="sl">'
                '<label>κ<input id="ck" type="range" min="0.25" max="4" step="0.01" value="1.6"></label>'
                '<label>γ/δ<input id="cg" type="range" min="0.25" max="4" step="0.01" value="1.2"></label>'
                '<label>θ<input id="ct" type="range" min="0.25" max="4" step="0.01" value="1.5"></label>'
                '<button id="cauto">暂停旋转</button></div>'
                '<canvas id="cubecanvas" width="560" height="420"></canvas>'
                '<p class="sm" id="cube-read"></p>'
                '<p class="sm">拖动旋转；滑块改数值。三轴是三个比值的余量，中心为 1。'
                '读数例：鳕鱼 θ 约 30；npm 保留比 2.7；语义棘轮 54:1；床位 85%、公路 v/c=1。'
                '任何一处没有读数就记 N/A。</p></div>')
    return ""


def expand(text, d):
    toks = {}

    def rep(m):
        kind, _, arg = m.group(1).partition(":")
        if kind == "table":
            html = data_table(d, arg.split("|")[0])
        elif kind == "widget":
            html = widget(arg, d)
        else:
            html = ""
        key = "ZZWIDX%dZZ" % len(toks)
        toks[key] = html
        return key

    out = re.sub(r"@@((?:table|widget):[^\n]+)", rep, text)
    return out, toks


# ---------------------------------------------------------------- CSS（工作台同款）
CSS = """
:root{--ink:#1f3b57;--alt:#b5651d;--line:#e2dccd;--paper:#fbfaf7;--wash:#faf8f3;--muted:#6b6255;--ok:#1f7a4d;--bad:#c94f4f}
*{box-sizing:border-box}
html,body{height:100%;max-width:100%;overflow-x:hidden}
body{margin:0;background:var(--paper);color:#22201c;
 font:15px/1.78 "Noto Sans SC","Microsoft YaHei",system-ui,sans-serif;overflow:hidden}
a{color:var(--alt);text-decoration:none}
#bar{position:fixed;left:0;top:0;height:3px;background:var(--alt);width:0;z-index:40}
.top{display:flex;align-items:center;gap:10px;padding:10px 16px;border-bottom:1px solid var(--line);
 background:#fff;height:54px;position:relative;z-index:30}
.top h1{font-size:16px;margin:0;white-space:nowrap;color:var(--ink)}
.top .sub{font-size:12px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.seg{display:flex;border:1px solid var(--line);border-radius:999px;overflow:hidden;background:var(--wash)}
.seg button{border:0;background:transparent;padding:6px 14px;font:inherit;font-size:13px;cursor:pointer;color:#4a463d}
.seg button.on{background:var(--ink);color:#fff}
.sp{flex:1}
.btn{border:1px solid var(--ink);background:var(--ink);color:#fff;border-radius:999px;padding:6px 14px;
 font:inherit;font-size:13px;cursor:pointer}
.btn.s{background:var(--wash);color:#4a463d;border-color:var(--line);font-size:12.5px;padding:5px 11px}
input.q{border:1px solid var(--line);border-radius:8px;padding:5px 9px;font:inherit;font-size:12.5px;width:180px;background:#fff}
.srch{position:relative}
#sres{position:absolute;top:32px;right:0;background:#fff;border:1px solid var(--line);max-height:320px;
 overflow:auto;width:420px;display:none;z-index:50;box-shadow:0 2px 10px rgba(0,0,0,.1);border-radius:8px}
#sres a{display:block;padding:6px 10px;font-size:13px;color:var(--ink)}
#sres a:hover{background:var(--wash)}
.main{display:grid;grid-template-columns:250px minmax(0,1fr) 5px 380px;height:calc(100% - 54px);min-height:0}
.rail{overflow:auto;min-height:0;min-width:0;border-right:1px solid var(--line);padding:10px 8px 40px 12px;background:#fff}
.rail .part{font-size:11px;color:var(--alt);letter-spacing:.08em;margin:12px 0 3px}
.rail a{display:block;padding:4px 8px;border-radius:8px;font-size:12.8px;color:#3b3830;line-height:1.4}
.rail a:hover{background:#f1ece1}
.rail a.on{background:#eef2f7;color:var(--ink);font-weight:600}
.stage{overflow:auto;min-height:0;min-width:0;max-width:100%;padding:22px 34px 90px;scroll-behavior:smooth;overflow-wrap:anywhere}
.stage h1{font-size:24px;color:var(--ink);margin:.1em 0 .2em}
.hero{background:linear-gradient(135deg,#f6f2e8 0%,#fdf6ee 60%,#f7fbf8 100%);
 border:1px solid var(--line);border-radius:16px;padding:22px 24px;margin:8px 0 18px;
 box-shadow:0 2px 10px rgba(31,59,87,.05)}
.hero .hh{font-size:30px;color:var(--ink);letter-spacing:1px;font-weight:700}
.hero .hs{font-size:14px;color:var(--muted);margin:4px 0 12px}
.hero .chips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 10px}
.hero .chips span{font-size:12.5px;color:var(--ink);background:#fff;border:1px solid var(--line);
 border-radius:999px;padding:3px 11px}
.stage h2{font-size:20px;margin:1.4em 0 .4em;color:var(--ink);border-left:3px solid var(--alt);padding-left:9px;scroll-margin-top:12px}
.stage h3{font-size:16px;margin:1.3em 0 .4em;color:#2b4b6a}
.stage h4{font-size:14.5px;margin:1em 0 .3em;color:#3a3a3a}
.stage p{margin:.6em 0}
.stage ul,.stage ol{padding-left:1.4em}
.stage li{margin:.28em 0}
.stage table{border-collapse:collapse;width:100%;margin:.9em 0 1.2em;font-size:13px;
 border-radius:8px;overflow:hidden;box-shadow:0 1px 4px rgba(31,59,87,.04)}
.stage tbody tr:nth-child(even){background:#fcfbf8}
.stage th,.stage td{border-bottom:1px solid var(--line);padding:5px 8px;text-align:left;vertical-align:top}
.stage th{background:var(--wash);color:var(--ink);font-weight:600}
.stage tbody tr:hover{background:var(--wash)}
.stage code,.stage .f{font-family:ui-monospace,Consolas,monospace;font-size:12.5px}
.stage .f{border-left:3px solid var(--line);background:var(--wash);padding:9px 12px;margin:.8em 0;white-space:pre-wrap;overflow:auto}
.note{border-left:3px solid var(--alt);background:#fffdf8;padding:9px 13px;margin:1em 0;font-size:13.8px;color:#4a463d;border-radius:6px}
.warn{border-left:3px solid var(--alt);background:#fdf6ee;padding:9px 13px;margin:1em 0;font-size:13.8px;border-radius:6px}
.sm{font-size:12.5px;color:var(--muted)}
.g{display:inline-block;min-width:16px;text-align:center;font-size:11.5px;padding:0 4px;margin-left:4px;
 border:1px solid var(--line);border-radius:8px;color:var(--muted);background:#fff}
.g.ga{color:var(--ok);border-color:#bfe0cc}
.g.gb{color:var(--ink);border-color:#c7d3de}
.g.gc{color:var(--alt);border-color:#e6d2bd}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}
.card{border:1px solid var(--line);background:#fff;padding:12px 14px;border-radius:10px;
 box-shadow:0 1px 4px rgba(31,59,87,.04)}
.card h4{margin:0 0 6px;color:var(--ink)}
.fig{margin:14px 0;text-align:center}
.fig svg{max-width:100%;height:auto;background:var(--wash);border:1px solid var(--line);border-radius:10px;
 box-shadow:0 2px 8px rgba(31,59,87,.05)}
.figcap{font-size:12px;color:var(--muted);margin-top:4px}
.widget{margin:14px 0}
.sl{display:flex;flex-wrap:wrap;gap:14px;margin:10px 0;align-items:flex-end}
.sl label{font-size:12.5px;color:var(--muted);display:flex;flex-direction:column;gap:4px}
.sl input[type=range]{width:140px}
.outres{display:flex;flex-wrap:wrap;gap:16px;font-size:13.5px;color:var(--ink);margin:8px 0}
.outres b{color:var(--alt);font-variant-numeric:tabular-nums}
#cubecanvas{display:block;width:100%;max-width:560px;height:420px;background:var(--wash);border:1px solid var(--line);border-radius:10px;touch-action:none}
.stepbox{border:1px solid var(--line);background:#fff;padding:12px 14px;border-radius:10px;min-height:132px}
button{font-family:inherit;font-size:13px;padding:5px 12px;border:1px solid var(--line);background:#fff;color:var(--ink);cursor:pointer;border-radius:999px}
button:hover{border-color:var(--alt);color:var(--alt)}
.grab{width:5px;cursor:col-resize;background:linear-gradient(90deg,transparent 2px,var(--line) 2px,var(--line) 3px,transparent 3px)}
.drawer{min-width:0;min-height:0;border-left:1px solid var(--line);background:#fff;display:flex;flex-direction:column}
.dtabs{display:flex;gap:6px;padding:8px 12px;border-bottom:1px solid var(--line);background:#fff;position:sticky;top:0}
.dtabs button{border:1px solid var(--line);background:var(--wash);border-radius:999px;padding:5px 12px;font-size:12.5px;color:#4a463d}
.dtabs button.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.dbody{overflow:auto;padding:12px 14px 50px;flex:1;min-height:0}
.dbody h2{font-size:17px;color:var(--ink);margin:.2em 0 .5em;border:0;padding:0}
.dbody h3{font-size:14.5px;color:var(--ink);margin:1em 0 .3em}
.dbody table{width:100%;border-collapse:collapse;margin:.6em 0;font-size:12.4px}
.dbody th,.dbody td{border-bottom:1px solid var(--line);padding:4px 6px;text-align:left;vertical-align:top}
.dbody th{background:var(--wash);color:var(--ink)}
.dbody h4{font-size:13.5px;margin:.8em 0 .2em}
.dbody .note{border-left:3px solid var(--alt);background:#fffdf8;padding:8px 10px;margin:.7em 0;font-size:12.8px}
.dbody p,.dbody li{font-size:13px}
.pane{display:none}
.pane.on{display:block}
.sw-list{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:6px 14px;margin:8px 0}
.sw{font-size:13.5px;color:#3a3a3a;display:flex;gap:6px;align-items:flex-start;border:1px solid var(--line);
 background:#fff;border-radius:8px;padding:6px 10px;cursor:pointer}
.sw:hover{border-color:var(--alt)}
.sw input{margin-top:3px}
.sw-out{background:var(--wash);border:1px solid var(--line);border-radius:8px;padding:8px 12px;margin:8px 0;font-size:13.5px}
.sw-out ul{margin:4px 0 0 1.1em}
.sw-out li.gone{color:#9a938a;text-decoration:line-through}
.sw-out li.new{color:var(--alt)}
body[data-mode="plain"] .sec.adv{display:none}
body[data-mode="plain"] .f{display:none}
.rail a.advlink{color:#9a938a}
body[data-mode="plain"] .rail a.advlink{display:none}
.wbar{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:6px 0 10px}
.chip{border:1px solid var(--line);background:#fff;border-radius:999px;padding:3px 11px;font-size:12.5px;color:#4a463d;cursor:pointer}
.chip.on{background:var(--ink);color:#fff;border-color:var(--ink)}
select{border:1px solid var(--line);border-radius:999px;padding:4px 10px;font:inherit;font-size:12.5px;background:#fff}
.wlist{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:10px}
.wcard{border:1px solid var(--line);background:#fff;border-radius:10px;padding:10px 12px;box-shadow:0 1px 4px rgba(31,59,87,.04)}
.wcard b{color:var(--ink)}
.whead{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin-bottom:4px}
.wtag{font-size:11.5px;border:1px solid var(--line);border-radius:999px;padding:1px 8px;color:var(--muted);background:var(--wash)}
.wtag.l{color:var(--alt);border-color:#e6d2bd}
.wspot{border:2px solid var(--alt);background:#fffdf8;border-radius:10px;padding:10px 14px;margin:8px 0}
#pracview{display:none}
body[data-v="prac"] .sec.read{display:none}
body[data-v="prac"] #pracview{display:block}
.qcard{border:1px solid var(--line);background:#fff;border-radius:10px;padding:12px 14px;margin:10px 0}
.qcard p{margin:.3em 0}
.qopts{display:flex;gap:8px;margin:6px 0}
.qopts button{border-radius:999px}
.qopts button.ok{background:#eaf6ef;border-color:#bfe0cc;color:var(--ok)}
.qopts button.bad{background:#fdeeee;border-color:#e6c0c0;color:var(--bad)}
.qwhy{font-size:13px;color:#4a463d;background:var(--wash);border-left:3px solid var(--alt);padding:6px 10px;border-radius:4px;display:none}
.qprog{font-size:13px;color:var(--muted);margin:6px 0}
.term{border-bottom:1px dashed var(--alt);cursor:help}
.rail a.done::after{content:" ✓";color:var(--ok)}
#prog{font-size:12px;color:var(--muted);white-space:nowrap}
@media print{
 body{overflow:visible;height:auto}
 html,body{height:auto}
 .top,.rail,.drawer,.grab,#bar,#topbtn,#sres,#pracview,#mapview{display:none !important}
 .main{display:block;height:auto}
 .stage{overflow:visible;height:auto;padding:0;max-width:100%}
 .sec.read{display:block !important}
 table{page-break-inside:avoid}
}
#mapview svg{max-width:100%;height:auto}
body[data-v="map"] .sec.read{display:none}
body[data-v="map"] #mapview{display:block}
#topbtn{position:fixed;right:14px;bottom:14px;z-index:35;background:#fff;border:1px solid var(--line);
 border-radius:50%;width:38px;height:38px;line-height:36px;text-align:center;color:var(--ink);cursor:pointer;display:none}
@media(max-width:980px){
  .main{grid-template-columns:minmax(0,1fr)}
  .grab{display:none}
  .rail{display:none}
  .drawer{position:fixed;left:0;right:0;bottom:0;height:58vh;border-left:0;border-top:1px solid var(--line);
    border-radius:16px 16px 0 0;transform:translateY(calc(100% - 44px));transition:transform .25s;z-index:30;
    box-shadow:0 -6px 20px rgba(0,0,0,.08)}
  .drawer.open{transform:translateY(0)}
  .stage{padding:16px 18px 70px}
  .top{padding:8px 10px;gap:8px}
  .top .sub{display:none}
  .dtabs{justify-content:space-between}
}
"""

# ---------------------------------------------------------------- JS
APP_JS = r"""
(function(){
  var D = window.__ATLAS__ || {};
  var body = document.body;
  // 视图：读 / 图
  function setView(v){
    body.setAttribute('data-v', v);
    document.getElementById('v-read').className = (v==='read')?'on':'';
    document.getElementById('v-map').className = (v==='map')?'on':'';
    var vp = document.getElementById('v-prac');
    if(vp) vp.className = (v==='prac')?'on':'';
    document.querySelector('.stage').scrollTop = 0;
  }
  document.getElementById('v-read').onclick = function(){ setView('read'); };
  document.getElementById('v-map').onclick = function(){ setView('map'); };
  var vp = document.getElementById('v-prac');
  if(vp) vp.onclick = function(){ setView('prac'); };
  // 抽屉三格
  var tabs = document.querySelectorAll('.dtabs button');
  tabs.forEach(function(b){
    b.onclick = function(){
      tabs.forEach(function(x){ x.className = (x===b)?'on':''; });
      document.querySelectorAll('.pane').forEach(function(p){
        p.className = 'pane' + ((p.id===b.getAttribute('data-p'))?' on':'');
      });
    };
  });
  var dt = document.getElementById('drawerToggle');
  if(dt) dt.onclick = function(){ document.getElementById('drawer').classList.toggle('open'); };
  // 进度条 + 回顶
  var stage = document.querySelector('.stage');
  var bar = document.getElementById('bar');
  function onScroll(){
    var h = stage.scrollHeight - stage.clientHeight;
    bar.style.width = (h>0 ? (stage.scrollTop/h*100) : 0) + '%';
    var tb = document.getElementById('topbtn');
    if(tb) tb.style.display = stage.scrollTop>500 ? 'block' : 'none';
    sync();
  }
  stage.addEventListener('scroll', onScroll);
  var tb = document.getElementById('topbtn');
  if(tb) tb.onclick = function(){ stage.scrollTo({top:0, behavior:'smooth'}); };
  // 轨道高亮
  var links = Array.prototype.slice.call(document.querySelectorAll('.rail a'));
  var secs = Array.prototype.slice.call(document.querySelectorAll('.sec.read'));
  var done = {};
  try{ done = JSON.parse(localStorage.getItem('atlas_done') || '{}'); }catch(e){}
  function saveDone(){ try{ localStorage.setItem('atlas_done', JSON.stringify(done)); }catch(e){} }
  function sync(){
    if(document.body.getAttribute('data-v')!=='read') return;
    var top = stage.getBoundingClientRect().top + 30;
    var vis = secs.filter(function(s){ return s.offsetParent !== null; });
    var cur = null, seen = 0;
    vis.forEach(function(s){
      if(s.getBoundingClientRect().top <= top){
        cur = s.id;
        if(!done[s.id]){ done[s.id] = 1; }
      }
      if(done[s.id]) seen++;
    });
    links.forEach(function(a){
      var id = a.getAttribute('href').slice(1);
      a.className = ((a.getAttribute('href')==='#'+cur)?'on ':'') + (done[id]?'done':'');
    });
    var pr = document.getElementById('prog');
    if(pr) pr.textContent = '已读 ' + seen + '／' + vis.length;
    saveDone();
  }
  links.forEach(function(a){
    a.onclick = function(e){
      var id = a.getAttribute('href').slice(1);
      var el = document.getElementById(id);
      if(!el) return;
      if(el.closest('#pracview') || el.closest('#mapview')){ setView('read'); }
      if(el.classList.contains('sec') && !el.classList.contains('read')){
        var drawer = document.getElementById('drawer');
        var target = el.closest('.pane');
        if(drawer) drawer.classList.add('open');
        if(target){ document.querySelectorAll('.dtabs button').forEach(function(b){
          b.className = (b.getAttribute('data-p')===target.id)?'on':''; });
          document.querySelectorAll('.pane').forEach(function(p){
            p.className = 'pane' + ((p===target)?' on':''); });
        }
        el.scrollIntoView({behavior:'smooth'});
        e.preventDefault();
        return;
      }
      setView('read');
      e.preventDefault();
      el.scrollIntoView({behavior:'smooth'});
    };
  });
  onScroll();
  // 搜索
  var idx = [];
  document.querySelectorAll('h2,h3').forEach(function(h){
    if(!h.id) h.id = 'h' + idx.length;
    idx.push({id:h.id, t:h.textContent});
  });
  var sq = document.getElementById('sq'), sres = document.getElementById('sres');
  if(sq){
    sq.addEventListener('input', function(){
      var q = sq.value.trim().toLowerCase();
      if(!q){ sres.style.display='none'; return; }
      var hit = idx.filter(function(x){ return x.t.toLowerCase().indexOf(q)>=0; }).slice(0,20);
      sres.innerHTML = hit.map(function(x){ return '<a href="#'+x.id+'">'+x.t+'</a>'; }).join('') ||
        '<a>没有找到</a>';
      sres.style.display='block';
    });
    sres.addEventListener('click', function(e){
      if(e.target.tagName==='A' && e.target.getAttribute('href')){
        var id = e.target.getAttribute('href').slice(1);
        var el = document.getElementById(id);
        if(el){ setView('read'); el.scrollIntoView({behavior:'smooth'}); }
        sres.style.display='none'; sq.value='';
        e.preventDefault();
      }
    });
    document.addEventListener('click', function(e){ if(!sq.contains(e.target)&&!sres.contains(e.target)) sres.style.display='none'; });
  }
  // 可拖动分隔
  var grab = document.getElementById('grab');
  if(grab){
    var drag=false;
    grab.addEventListener('pointerdown', function(e){ drag=true; grab.setPointerCapture(e.pointerId); });
    grab.addEventListener('pointermove', function(e){
      if(!drag) return;
      var w = Math.max(240, Math.min(640, window.innerWidth - e.clientX));
      document.documentElement.style.setProperty('--drawer', w+'px');
      document.querySelector('.main').style.gridTemplateColumns =
        '250px minmax(0,1fr) 5px ' + w + 'px';
    });
    grab.addEventListener('pointerup', function(){ drag=false; });
  }
  // 表内过滤
  document.querySelectorAll('[data-filter]').forEach(function(inp){
    var t = document.getElementById(inp.getAttribute('data-filter'));
    if(!t) return;
    inp.addEventListener('input', function(){
      var q = inp.value.trim().toLowerCase();
      t.querySelectorAll('tr').forEach(function(tr){
        tr.style.display = (!q || tr.textContent.toLowerCase().indexOf(q)>=0) ? '' : 'none';
      });
    });
  });
  // 生长链
  var G = window.__GROWTH__ || [];
  if(G.length){
    var i=0, box=document.getElementById('stepbox'), info=document.getElementById('stepno');
    function draw(){
      var s=G[i], g=String(s.grade||'');
      box.innerHTML = '<div class="sm">第 '+s.n+' 步／共 '+G.length+' 步</div>' +
        '<h4 style="margin:4px 0;color:#1f3b57">加：'+s.add+'</h4>' +
        '<p>被逼出来：'+s.gets+' <span class="g '+(g[0]==='A'?'ga':(g[0]==='B'?'gb':'gc'))+'">'+g+'</span></p>' +
        '<p>出现于：'+s.works+'</p><p class="sm">出处：'+s.src+'</p>';
      if(info) info.textContent='第 '+s.n+' 步';
      document.getElementById('prev').disabled=(i===0);
      document.getElementById('next').disabled=(i===G.length-1);
    }
    document.getElementById('prev').onclick=function(){ if(i>0){i--;draw();} };
    document.getElementById('next').onclick=function(){ if(i<G.length-1){i++;draw();} };
    draw();
  }
  // 小模型
  function bisectK(w, Tl, b){
    if(b<=0) return Math.sqrt(2*Math.LN2*w/Tl);
    var lo=1e-4, hi=1e4;
    for(var k=0;k<80;k++){ var m=(lo+hi)/2;
      var f=Tl*m*m/(2*Math.LN2)+Tl*b*m*m*m/2-w; if(f<0) lo=m; else hi=m; }
    return (lo+hi)/2;
  }
  var mv=document.getElementById('model');
  if(mv){
    var w=document.getElementById('mw'), Tl=document.getElementById('mt'),
        b=document.getElementById('mb'), Kk=document.getElementById('mk');
    function drawM(){
      var W=+w.value, T=+Tl.value, B=+b.value, KK=+Kk.value;
      var v=T/(2*W*Math.LN2), kstar=bisectK(W,T,B), kap=1/KK;
      document.getElementById('ov').textContent=v.toFixed(3);
      document.getElementById('ok').textContent=kstar.toFixed(2);
      document.getElementById('oq').textContent=kap.toFixed(2);
      document.getElementById('ovs').textContent=(v>1?'更细':'更粗');
      document.getElementById('okn').textContent=(kstar>3?'类别多，切点贵':'类别少，粗码');
    }
    [w,Tl,b,Kk].forEach(function(x){ x.addEventListener('input', drawM); });
    drawM();
  }
  // 阈值立方
  var cv=document.getElementById('cubecanvas');
  if(cv){
    var ctx=cv.getContext('2d'), rot={x:-0.55,y:0.62}, drag=false, last=null, auto=true;
    var pt={k:1.6,g:1.2,t:1.5};
    function norm(v){ var t=Math.log(Math.max(1e-3,v))/Math.LN2/2; return Math.max(-1,Math.min(1,t)); }
    function proj(x,y,z){
      var cx=Math.cos(rot.y), sy=Math.sin(rot.y);
      var X=x*cx-z*sy, Z=x*sy+z*cx;
      var cx2=Math.cos(rot.x), sx2=Math.sin(rot.x);
      var Y=y*cx2-Z*sx2, Z2=y*sx2+Z*cx2;
      var d=4.2/(4.2-Z2);
      return {x:cv.width/2+X*d*150, y:cv.height/2+Y*d*150};
    }
    function line(a,b){ var p=proj(a[0],a[1],a[2]), q=proj(b[0],b[1],b[2]);
      ctx.strokeStyle='#c7c0ae'; ctx.lineWidth=1;
      ctx.beginPath(); ctx.moveTo(p.x,p.y); ctx.lineTo(q.x,q.y); ctx.stroke(); }
    function face(pts,fill){ ctx.beginPath();
      pts.forEach(function(v,i){ var p=proj(v[0],v[1],v[2]); if(i===0) ctx.moveTo(p.x,p.y); else ctx.lineTo(p.x,p.y); });
      ctx.closePath(); ctx.fillStyle=fill; ctx.fill(); }
    function draw(){
      ctx.clearRect(0,0,cv.width,cv.height);
      face([[-1,0,-1],[1,0,-1],[1,0,1],[-1,0,1]],'rgba(31,59,87,0.07)');
      face([[0,-1,-1],[0,1,-1],[0,1,1],[0,-1,1]],'rgba(181,101,29,0.07)');
      face([[-1,-1,0],[1,-1,0],[1,1,0],[-1,1,0]],'rgba(31,122,77,0.06)');
      var V=[]; for(var i=0;i<8;i++){ V.push([(i&1)?1:-1,(i&2)?1:-1,(i&4)?1:-1]); }
      var E=[[0,1],[0,2],[0,4],[1,3],[1,5],[2,3],[2,6],[3,7],[4,5],[4,6],[5,7],[6,7]];
      E.forEach(function(e){ line(V[e[0]],V[e[1]]); });
      ctx.font='13px sans-serif'; ctx.fillStyle='#6b6255';
      [[1.18,0,0,'κ'],[0,1.18,0,'γ/δ'],[0,0,1.18,'θ']].forEach(function(a){
        var p=proj(a[0],a[1],a[2]); ctx.fillText(a[3],p.x,p.y); });
      var p=proj(norm(pt.k),norm(pt.g),norm(pt.t));
      ctx.beginPath(); ctx.arc(p.x,p.y,7,0,Math.PI*2); ctx.fillStyle='#b5651d'; ctx.fill();
      ctx.strokeStyle='#fff'; ctx.lineWidth=2; ctx.stroke();
      ctx.fillStyle='#1f3b57';
      ctx.fillText('κ='+pt.k.toFixed(2)+'  γ/δ='+pt.g.toFixed(2)+'  θ='+pt.t.toFixed(2), p.x+10, p.y-8);
      var el=document.getElementById('cube-read');
      if(el){
        var on=[];
        if(pt.k>1) on.push('κ>1：容量击穿（稀缺区）');
        if(pt.g>1) on.push('γ/δ>1：双稳（两套码都站得住）');
        if(pt.t>1) on.push('θ>1：迟滞（慢变量追不上决策）');
        el.textContent = on.length ? '当前越过：'+on.join('；')+'。' : '当前都在 1 以下：真空区（怎么切都一样）。';
      }
    }
    ['ck','cg','ct'].forEach(function(id){
      var e=document.getElementById(id);
      if(e) e.addEventListener('input', function(){ pt[id[1]]=+e.value; draw(); });
    });
    function local(e){ var r=cv.getBoundingClientRect();
      return {x:(e.clientX-r.left)*cv.width/r.width, y:(e.clientY-r.top)*cv.height/r.height}; }
    cv.addEventListener('pointerdown', function(e){ drag=true; last=local(e); cv.setPointerCapture(e.pointerId); });
    cv.addEventListener('pointermove', function(e){
      if(!drag) return; var p=local(e);
      rot.y += (p.x-last.x)*0.008; rot.x += (p.y-last.y)*0.008; last=p; draw(); });
    cv.addEventListener('pointerup', function(){ drag=false; });
    (function tick(){ if(auto && !drag){ rot.y += 0.0035; draw(); } requestAnimationFrame(tick); })();
    var ab=document.getElementById('cauto');
    if(ab) ab.onclick=function(){ auto=!auto; ab.textContent=auto?'暂停旋转':'自动旋转'; };
    draw();
  }
  // 大白话 / 核对者视图
  var mb = document.getElementById('modebtn');
  function applyMode(m){
    document.body.setAttribute('data-mode', m);
    if(mb) mb.textContent = (m==='full') ? '大白话视图' : '核对者视图';
    try{ localStorage.setItem('atlas_mode', m); }catch(e){}
    if(window.__swredraw) window.__swredraw();
  }
  try{ var sm = localStorage.getItem('atlas_mode'); if(sm) applyMode(sm); }catch(e){}
  if(mb) mb.onclick = function(){
    applyMode(document.body.getAttribute('data-mode')==='full' ? 'plain' : 'full');
  };
  // rail 点击 adv 链接时自动切到核对者视图
  document.querySelectorAll('.rail a.advlink').forEach(function(a){
    a.addEventListener('click', function(){ applyMode('full'); });
  });
  // 开关沙盘
  var sww = document.getElementById('switches');
  if(sww){
    var SW = window.__SWITCHES__ || [], PRED = window.__PREDS__ || [];
    var st = {};
    try{ st = JSON.parse(localStorage.getItem('atlas_sw') || '{}'); }catch(e){}
    function swdraw(){
      var on = {}; var gets = [];
      var mode = document.body.getAttribute('data-mode') || 'plain';
      SW.forEach(function(sw){
        if(st[sw.k]){
          if(mode === 'full') gets.push(sw.k + '：' + (sw.gets_sym || sw.gets));
          else gets.push(sw.gets_plain || sw.gets);
          sw.breaks.forEach(function(b){ on[b]=1; });
        }
      });
      sww.querySelectorAll('#sw-pred li').forEach(function(li){
        var t = li.textContent;
        var broken = !!on[t];
        var wasNew = broken && !li.getAttribute('data-seen');
        li.className = broken ? ('gone' + (li.getAttribute('data-seen')?'':' new')) : '';
        if(broken) li.setAttribute('data-seen','1');
      });
      var ul = document.getElementById('sw-gets');
      if(ul) ul.innerHTML = gets.length ? gets.map(function(x){ return '<li>'+x+'</li>'; }).join('')
                                       : '<li class="sm">还没有开关被打开：先点一条，看哪一句先塌。</li>';
      var c = document.getElementById('sw-count');
      if(c) c.textContent = '已开 ' + gets.length + '／' + SW.length + ' 个开关';
      try{ localStorage.setItem('atlas_sw', JSON.stringify(st)); }catch(e){}
    }
    SW.forEach(function(sw){
      var cb = sww.querySelector('input[data-k="'+sw.k+'"]');
      if(!cb) return;
      if(st[sw.k]) cb.checked = true;
      cb.addEventListener('change', function(){ st[sw.k] = cb.checked ? 1 : 0; swdraw(); });
    });
    var rb = document.getElementById('sw-reset');
    if(rb) rb.onclick = function(){
      st = {}; sww.querySelectorAll('input[data-k]').forEach(function(x){ x.checked = false; });
      sww.querySelectorAll('#sw-pred li').forEach(function(li){ li.className=''; li.removeAttribute('data-seen'); });
      swdraw();
    };
    window.__swredraw = swdraw;
    swdraw();
  }
  // 跨域游走：按限度／领域筛 + 随机抽
  var ww = document.getElementById('walkwidget');
  if(ww){
    var curL = 'all';
    function wapply(){
      var dom = document.getElementById('wdom').value;
      var n = 0;
      ww.querySelectorAll('.wcard').forEach(function(c){
        var ok = (curL==='all' || c.getAttribute('data-l')===curL) &&
                 (dom==='all' || c.getAttribute('data-d')===dom);
        c.style.display = ok ? '' : 'none';
        if(ok) n++;
      });
      var el = document.getElementById('wcount');
      if(el) el.textContent = '显示 ' + n + '／' + ww.querySelectorAll('.wcard').length + ' 个例子';
    }
    ww.querySelectorAll('.chip').forEach(function(ch){
      ch.onclick = function(){
        curL = ch.getAttribute('data-l');
        ww.querySelectorAll('.chip').forEach(function(x){ x.className = (x===ch)?'chip on':'chip'; });
        wapply();
      };
    });
    var wd = document.getElementById('wdom');
    if(wd) wd.onchange = wapply;
    var wr = document.getElementById('wrand');
    if(wr) wr.onclick = function(){
      var vis = Array.prototype.slice.call(ww.querySelectorAll('.wcard')).filter(function(c){ return c.style.display !== 'none'; });
      if(!vis.length) return;
      var c = vis[Math.floor(Math.random()*vis.length)];
      var spot = document.getElementById('wspot');
      if(!spot) return;
      spot.style.display = 'block';
      spot.innerHTML = '<div class="sm">随机抽到的一个例子</div>' + c.innerHTML;
      c.scrollIntoView({behavior:'smooth', block:'center'});
    };
    wapply();
  }
  // 练一练
  var qwrap = document.getElementById('pracview');
  if(qwrap){
    var qdone = {};
    try{ qdone = JSON.parse(localStorage.getItem('atlas_quiz') || '{}'); }catch(e){}
    function qsync(){
      var cards = qwrap.querySelectorAll('.qcard'), ok = 0, ans = 0;
      cards.forEach(function(c){
        if(qdone[c.getAttribute('data-i')]){
          ans++; if(qdone[c.getAttribute('data-i')]==='1') ok++;
        }
      });
      var el = document.getElementById('qprog');
      if(el) el.textContent = '已答 ' + ans + '／' + cards.length + '；答对 ' + ok + '。';
    }
    qwrap.querySelectorAll('.qcard').forEach(function(c, idx){
      c.setAttribute('data-i', idx);
      var a = c.getAttribute('data-a');
      var why = c.querySelector('.qwhy');
      c.querySelectorAll('.qopts button').forEach(function(b){
        b.onclick = function(){
          var v = b.getAttribute('data-v');
          c.querySelectorAll('.qopts button').forEach(function(x){ x.className=''; });
          b.className = (v===a) ? 'ok' : 'bad';
          why.style.display = 'block';
          qdone[idx] = (v===a) ? '1' : '0';
          try{ localStorage.setItem('atlas_quiz', JSON.stringify(qdone)); }catch(e){}
          qsync();
        };
      });
    });
    qsync();
  }
  // 术语悬浮：把术语表里的词在正文第一次出现处加上提示
  (function(){
    var gloss = document.getElementById('p-gloss');
    if(!gloss) return;
    var map = {};
    gloss.querySelectorAll('tr').forEach(function(tr){
      var tds = tr.querySelectorAll('td');
      if(tds.length >= 2){
        var k = tds[0].textContent.trim();
        if(k.length >= 2 && k.length <= 10 && !map[k]) map[k] = tds[1].textContent.trim();
      }
    });
    var keys = Object.keys(map);
    var used = {};
    var stageEl = document.querySelector('.stage');
    if(!stageEl) return;
    var walker = document.createTreeWalker(stageEl, NodeFilter.SHOW_TEXT, null);
    var nodes = [];
    while(walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(function(n){
      if(!n.parentNode) return;
      if(/^(CODE|PRE|A|SCRIPT|STYLE)$/.test(n.parentNode.tagName)) return;
      var txt = n.nodeValue;
      for(var ki=0; ki<keys.length; ki++){
        var k = keys[ki];
        if(used[k]) continue;
        var i = txt.indexOf(k);
        if(i < 0) continue;
        used[k] = 1;
        var par = n.parentNode;
        var span = document.createElement('span');
        span.className = 'term';
        span.title = k + '：' + map[k];
        span.appendChild(document.createTextNode(k));
        par.insertBefore(document.createTextNode(txt.slice(0, i)), n);
        par.insertBefore(span, n);
        par.insertBefore(document.createTextNode(txt.slice(i + k.length)), n);
        par.removeChild(n);
        break;
      }
    });
  })();
})();
"""


def build(d):
    files = sorted(f for f in os.listdir(SRC_MD) if f.endswith(".md"))
    secs = {}
    for fn in files:
        txt = io.open(os.path.join(SRC_MD, fn), encoding="utf-8").read()
        txt, toks = expand(txt, d)
        h = md(txt)
        for k, v in toks.items():
            h = h.replace('<p>' + k + '</p>', k)
            h = h.replace(k, v)
        secs[fn] = h

    # 主阅读区：按 PARTS 排；其余未列文件兜底
    used = set()
    stage = []
    rail = []
    sid = [0]
    hid = [0]
    for part, fl in PARTS:
        blocks = []
        links = []
        for fn in fl:
            if fn not in secs:
                continue
            used.add(fn)
            html = secs[fn]
            # 每个 h2 给一个 id，并切成独立的 sec.read 块
            chunks = re.split(r"(<h2>)", html)
            # 重组：以 <h2> 为界
            pieces = []
            buf = ""
            i = 0
            tokens = re.split(r"(<h2>.*?</h2>)", html, flags=re.S)
            for tk in tokens:
                if tk.startswith("<h2>"):
                    if buf.strip():
                        pieces.append(buf)
                    buf = tk
                else:
                    buf += tk
            if buf.strip():
                pieces.append(buf)
            for pc in pieces:
                m = re.match(r"<h2>(.*?)</h2>", pc, re.S)
                sid[0] += 1
                elid = "s%d" % sid[0]
                if m:
                    title = re.sub(r"<[^>]+>", "", m.group(1))
                    cls = "sec read" + (" adv" if fn in ADV else "")
                    blocks.append('<section class="%s" id="%s">%s</section>' % (cls, elid, pc))
                    links.append('<a href="#%s"%s>%s</a>'
                                 % (elid, ' class="advlink"' if fn in ADV else "", esc(title)))
                else:
                    blocks.append('<section class="sec read">%s</section>' % pc)
        if blocks:
            stage.append("<h2 class='parthead' style='border:0;padding:0;color:#b5651d;font-size:13px;letter-spacing:.08em'>%s</h2>" % esc(part))
            stage.extend(blocks)
            rail.append('<div class="part">%s</div>%s' % (esc(part), "".join(links)))

    # 抽屉
    panes = []
    tabs = []
    first = True
    for fn, (label, pid) in DRAWER.items():
        if fn not in secs:
            continue
        tabs.append('<button data-p="%s"%s>%s</button>' % (pid, ' class="on"' if first else "", esc(label)))
        panes.append('<div class="pane%s" id="%s">%s</div>' % (" on" if first else "", pid, secs[fn]))
        first = False

    stage_html = "".join(stage)
    aliases = [("zero", "先别看公式"), ("walk", "跨域随机游走"), ("concepts", "概念拆解"),
               ("furnace", "一炉：一笔账"), ("limits", "七条限度"), ("growth", "生长链"),
               ("cube", "阈值立方"), ("gaps", "缺漏"), ("branch", "三条分支")]
    for al, needle in aliases:
        i = stage_html.find(needle)
        if i > 0:
            j = stage_html.rfind('<section ', 0, i)
            k = stage_html.find('>', j)
            stage_html = (stage_html[:k + 1] + '<span id="%s"></span>' % al
                          + stage_html[k + 1:])
    mapview = '<div id="mapview" class="sec">%s<p class="sm">本图由 atlas.json 生成：左列七条限度，右侧是按「挂哪条限度」归的卷。它不是相区表，不写读数。</p></div>' % svg_map(d)
    qcards = []
    for i, q in enumerate(d.get("quiz", []), 1):
        qcards.append(
            '<div class="qcard" data-a="%s"><p><b>%d.</b> %s</p>'
            '<div class="qopts"><button data-v="1">对</button><button data-v="0">错</button></div>'
            '<p class="qwhy">%s</p></div>'
            % ("1" if q["a"] else "0", i, esc(q["q"]), esc(q["why"])))
    pracview = ('<div id="pracview" class="sec"><h2>练一练：十四道判断（点选即判）</h2>'
                '<p class="lead">点「对」或「错」；点完立刻告诉你对不对，并给一句为什么。'
                '答错的，按那句为什么回对应小节。本页用浏览器本地记忆；关掉浏览器就清空。</p>'
                '<div class="qprog" id="qprog"></div>%s</div>' % "".join(qcards))

    html = (
        "<!doctype html>\n<html lang=\"zh-CN\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
        "<title>%s · 工作台</title>\n<style>%s</style>\n</head>\n<body data-v=\"read\" data-mode=\"plain\">\n"
        "<div id=\"bar\"></div>\n"
        "<div class=\"top\">"
        "<h1>%s</h1><span class=\"sub\">%s</span>"
        "<div class=\"seg\"><button id=\"v-read\" class=\"on\">读</button><button id=\"v-map\">图</button><button id=\"v-prac\">练</button></div><span id=\"prog\"></span>"
        "<div class=\"sp\"></div>"
        "<button class=\"btn s\" id=\"modebtn\" title=\"大白话只显示入门与例子；核对者视图显示公式与表\">核对者视图</button><div class=\"srch\"><input class=\"q\" id=\"sq\" placeholder=\"搜：迟滞、归约、学习路径…\">"
        "<div id=\"sres\"></div></div>"
        "<button class=\"btn s\" id=\"drawerToggle\">抽屉</button>"
        "</div>\n"
        "<div class=\"main\" id=\"main\">\n"
        "<nav class=\"rail\" id=\"rail\">%s</nav>\n"
        "<section class=\"stage\" id=\"stage\">%s\n%s%s</section>\n"
        "<div class=\"grab\" id=\"grab\"></div>\n"
        "<aside class=\"drawer\" id=\"drawer\">\n"
        "<div class=\"dtabs\">%s</div>\n"
        "<div class=\"dbody\">%s</div>\n"
        "</aside>\n</div>\n"
        "<div id=\"topbtn\" title=\"回到顶部\">↑</div>\n"
        "<div class=\"footnote\" style=\"display:none\">引文快照 %s · 由 _series/tools/make_atlas.py 生成 · "
        "唯一源 _series/atlas/src/*.md 与 atlas.json · 本图只做归并、对照与判据，不改原文；"
        "凡与原文冲突以原文为准；等级 A/B/C；禁词不入正文；对外不写件数。</div>\n"
        "<script>window.__ATLAS__=%s;window.__SWITCHES__=%s;window.__PREDS__=%s;</script>\n"
        "<script>%s</script>\n</body>\n</html>\n"
        % (esc(d["meta"]["title"]), CSS, esc(d["meta"]["title"]), esc(d["meta"]["subtitle"]),
           "".join(rail), stage_html, pracview, mapview,
           "".join(tabs), "".join(panes),
           esc(d["meta"]["snapshot"]), json.dumps({"t": d["meta"]["title"]}, ensure_ascii=False),
           json.dumps(d.get("switches", []), ensure_ascii=False),
           json.dumps(d.get("predictions", []), ensure_ascii=False), APP_JS))
    return html


def check(d, html):
    errs = []
    for w in BAN:
        for mm in re.finditer(re.escape(w), html):
            ctx = html[max(0, mm.start() - 80):mm.start()]
            if "禁词" not in ctx:
                errs.append("禁词：%s" % w)
                break
    if re.search(r"\d+\s*(件|篇|本)(?!年)", html):
        errs.append("疑似件数：正文不写件数")
    if re.search(r"https?://", html):
        errs.append("外链：站点必须自包含")
    for i in re.findall(r'href="#([A-Za-z][A-Za-z0-9_-]*)"', html):
        if ('id="%s"' % i) not in html:
            errs.append("锚点缺失：%s" % i)
    for x in d["works"]:
        if not x.get("one") or not x.get("q"):
            errs.append("卷目缺字段：%s" % x.get("title"))
    ids = [L["id"] for L in d["limits"]]
    for x in d["works"]:
        if x["L"] not in ids:
            errs.append("卷目挂了不存在的限度：%s" % x["title"])
    return errs


def main():
    d = json.load(io.open(SRC_JSON, encoding="utf-8"))
    html = build(d)
    errs = check(d, html)
    if "--check" in sys.argv:
        if errs:
            print("\n".join(errs))
            sys.exit(1)
        print("atlas check ok")
        return
    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)
    io.open(OUT_HTML, "w", encoding="utf-8", newline="\n").write(html)
    print("wrote %s (%d KB)" % (OUT_HTML, len(html) // 1024))


if __name__ == "__main__":
    main()

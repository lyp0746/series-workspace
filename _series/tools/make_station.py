# -*- coding: utf-8 -*-
"""工作台（三合一）：把 Reader / Explorer / Learn 合成一个单文件 SPA。

左轨：读（章正文，逐章切换，章目在侧栏）｜ 图（部×章结构图，点节点跳到该章）
右轨：检查与演算台（沙盘 / 裁决 / 问），随当前章切换；窄屏变底部抽屉。

设计约束（照 2026-12-02 的评审意见）：
  * 共享状态：当前章 = 唯一真值，沙盘/裁决/问三页都读它；
  * 参数反注：正文里的变量名（λ、w、T、c、L…）可点，点了右轨对应滑杆会亮一下；
  * 异常值直通：沙盘拉到端点时出现“把当前参数带进否证线去问”；
  * 统一本地存储：theory_os_v1_<slug>_*（章、视图、页签、每个沙盘的参数、对话）；
  * 内联一切；不依赖任何外部 CDN，断网可开。

用法：
  "$PY" _series/tools/make_station.py --all
  "$PY" _series/tools/make_station.py mind-forks graph-fracture
产出：<repo>/assets/<slug>-station.html
"""
import html
import io
import json
import os
import re
import sys

from bs4 import BeautifulSoup

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "_series", "tools"))
from learn_labs import LABS  # noqa: E402

BOOKS = ["entropy-spiral", "capacity-cascade", "distinction-evolution", "impossibility-triangle",
         "interpretation-tradeoff", "emergence-critical", "knowledge-tradeoffs", "mind-forks",
         "attention-sovereignty", "hotspot-bills", "graph-fracture", "resolution-grain", "prior-entrenchment", "memory-reconstruction", "settlement-time"]
PAPERS = ["BureauRotationCession", "CapacityProxies", "ComputingDemystified", "DomainCrossSection",
          "HarnessEcology", "HunanRelaySystem", "IsomorphismStrength", "LedgerReconciliation",
          "MemoryAnchor", "MemoryStressTest", "MonarchCompetition", "OptimizationBoundary",
          "SeamLedger", "SleepingResidue", "WorldPeriodization"]
# 手写工作台：外壳与交互件为定制品，不许被 build() 覆盖；改正文后跑
#   "$PY" _series/tools/refresh_station_data.py <repo>
# 只刷数据块（章节文本、卡片、结构），外壳与交互图一律不动。
# 论外·连接件（论文体例，单 source/paper.md），走 collect_paper
OUTSIDE = ["ExternalVerification"]
CUSTOM = {"constraint-collapse": "相位图交互为手写件（2026-12-08），不走 build()"}
REPOS = BOOKS + PAPERS + OUTSIDE

KEEP = {"p", "b", "strong", "i", "em", "sup", "sub", "code", "span", "br", "blockquote",
        "table", "thead", "tbody", "tr", "th", "td", "caption", "ul", "ol", "li", "div", "hr"}


def clean_html(frag):
    soup = BeautifulSoup(frag, "html.parser")
    for t in soup.find_all(True):
        if t.name not in KEEP:
            t.unwrap()
            continue
        for a in list(t.attrs):
            if a not in ("class", "colspan", "rowspan"):
                del t.attrs[a]
        if t.name == "div":
            cls = " ".join(t.get("class") or [])
            if not any(k in cls for k in ("box", "cap", "datasrc", "epi", "note")):
                t.unwrap()
    return str(soup)


def chapter_html(path):
    raw = io.open(path, encoding="utf-8").read()
    body = re.sub(r'<h2 class="chapter"[^>]*>.*?</h2>', "", raw, flags=re.S)
    return clean_html(body)


def extract_cards(path, no):
    raw = io.open(path, encoding="utf-8").read()
    soup = BeautifulSoup(raw, "html.parser")
    card = {"scene": "", "take": "", "ledger": ""}
    bq = soup.find("blockquote")
    if bq:
        card["scene"] = re.sub(r"\s+", " ", bq.get_text(" ", strip=True))[:400]
    else:
        q = soup.find("div", class_="box-question") or soup.find("div", class_="box box-question")
        if q:
            t = re.sub(r"\s+", " ", q.get_text(" ", strip=True))
            t = re.sub(r"^主提问框?\s*[：:　 ]*", "", t)
            card["scene"] = t[:300]
    if not card["scene"]:
        fp = soup.find("p", class_="lead") or soup.find("p")
        if fp:
            card["scene"] = re.sub(r"\s+", " ", fp.get_text(" ", strip=True))[:300]
    for div in soup.find_all("div"):
        cls = " ".join(div.get("class") or [])
        t = div.get_text(" ", strip=True)
        if "box-takeaway" in cls and not card["take"]:
            card["take"] = re.sub(r"\s+", " ", t)[:300]
        if "box-ledger" in cls and not card["ledger"]:
            card["ledger"] = re.sub(r"\s+", " ", t)[:300]
    return card


def extract_verdicts(appendix_files, src):
    rows = []
    for f in appendix_files:
        p = os.path.join(src, f)
        if not os.path.exists(p):
            continue
        soup = BeautifulSoup(io.open(p, encoding="utf-8").read(), "html.parser")
        for table in soup.find_all("table"):
            trs = table.find_all("tr")
            if len(trs) < 2:
                continue
            head = [td.get_text(" ", strip=True) for td in trs[0].find_all(["th", "td"])]
            while head and not head[0]:
                head = head[1:]
            kill_i = next((i for i, h in enumerate(head) if re.search(r"推翻|作废|否证|失效", h)), None)
            if kill_i is None:
                continue
            claim_i = next((i for i, h in enumerate(head) if re.search(r"主张|预言|命题|说法|断言", h)), 1)
            status_i = next((i for i, h in enumerate(head) if re.search(r"状态|实测|结果|现状", h)), len(head) - 1)
            for tr in trs[1:]:
                tds = [td.get_text(" ", strip=True) for td in tr.find_all(["td", "th"])]
                while tds and not tds[0]:
                    tds = tds[1:]
                if len(tds) <= kill_i or not tds[0]:
                    continue
                if not re.match(r"^[FP]?\d+$|^[A-Z]\d+$", tds[0]):
                    continue
                claim = tds[claim_i] if claim_i < len(tds) else ""
                if len(claim) < 6 and kill_i >= 1:
                    claim = tds[kill_i - 1]
                if len(claim) < 6:
                    continue
                rows.append({"id": tds[0], "claim": claim[:240],
                             "kill": tds[kill_i][:240],
                             "status": (tds[status_i] if status_i < len(tds) else "")[:60]})
    seen, out = set(), []
    for r in rows:
        k = (r["id"], r["claim"][:40])
        if k in seen:
            continue
        seen.add(k)
        out.append(r)
    return out


def collect_book(repo):
    root = os.path.join(HERE, repo)
    src = os.path.join(root, "source")
    book = json.load(io.open(os.path.join(src, "book.json"), encoding="utf-8"))
    parts = json.load(io.open(os.path.join(src, "parts.json"), encoding="utf-8"))
    chapters, cards, part_index = [], [], []
    for pi, pt in enumerate(parts, 1):
        part_index.append({"part": pt["part"], "ch": []})
        for ch in pt["chapters"]:
            f = os.path.join(src, ch["file"])
            if not os.path.exists(f) or not ch.get("written", True):
                continue
            chapters.append({"no": ch["no"], "title": ch["title"], "part": pt["part"],
                             "part_no": pi, "html": chapter_html(f),
                             "len": len(re.findall(r"[\u4e00-\u9fff]", re.sub(r"<[^>]+>", "", chapter_html(f))))})
            cards.append(dict(extract_cards(f, ch["no"]), no=ch["no"], title=ch["title"], part_no=pi))
            part_index[-1]["ch"].append(ch["no"])
    verdicts = extract_verdicts(sorted(f for f in os.listdir(src) if f.startswith("appendix")), src)
    if not verdicts:
        for pt in parts:
            for ch in pt["chapters"]:
                f = os.path.join(src, ch["file"])
                if not os.path.exists(f):
                    continue
                m = re.search(r'<div class="note">(.*?)</div>', io.open(f, encoding="utf-8").read(), re.S)
                if not m:
                    continue
                t = re.sub(r"<[^>]+>", "", m.group(1)).strip()
                if len(t) >= 10:
                    verdicts.append({"id": "第" + ch["no"] + "章", "claim": ch["title"][:120],
                                     "kill": t[:240], "status": ""})
    return {
        "slug": repo, "kind": "book",
        "title": book.get("title") or repo, "subtitle": book.get("subtitle") or "",
        "author": book.get("author") or "李毅芃", "date": book.get("date") or "",
        "chapters": chapters, "cards": cards, "parts": part_index,
        "verdicts": verdicts, "labs": LABS.get(repo, []),
    }


def collect_paper(repo):
    import markdown as _md
    root = os.path.join(HERE, repo)
    raw = io.open(os.path.join(root, "source", "paper.md"), encoding="utf-8").read()
    m = re.search(r"^#\s+(.+)$", raw, re.M)
    title = m.group(1).strip() if m else repo
    blocks = re.split(r"(?m)^##\s+", raw)
    chapters, cards = [], []
    for blk in blocks[1:]:
        head, _, body = blk.partition("\n")
        h = head.strip()
        if re.match(r"^附\s*录", h) or re.match(r"^参考", h) or re.match(r"^摘\s*要|^Abstract", h, re.I):
            continue
        html_body = _md.markdown(body, extensions=["tables", "fenced_code", "sane_lists"])
        num = re.match(r"^(\d+)\s*[、.．]?", h)
        no = num.group(1) if num else str(len(chapters) + 1)
        ttl = re.sub(r"^\d+\s*[、.．]?\s*", "", h).strip() or h
        plain = re.sub(r"<[^>]+>", " ", html_body)
        paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n{2,}", plain) if len(p.strip()) > 40]
        chapters.append({"no": no, "title": ttl, "part": "正文", "part_no": 1,
                         "html": html_body, "len": len(re.findall(r"[\u4e00-\u9fff]", plain))})
        cards.append({"no": no, "title": ttl, "part_no": 1,
                      "scene": (paras[0][:240] if paras else ""),
                      "take": (paras[-1][:240] if paras else ""), "ledger": ""})
    verdicts = []
    for mm in re.finditer(r"(?m)^(\|.*\|\s*\n\|[-: |]+\|\s*\n(?:\|.*\|\s*\n?)+)", raw):
        rows = [r.strip().strip("|").split("|") for r in mm.group(1).strip().split("\n")]
        head = [c.strip() for c in rows[0]]
        kill_i = next((i for i, c in enumerate(head) if re.search(r"推翻|作废|否证|失效", c)), None)
        if kill_i is None:
            continue
        claim_i = next((i for i, c in enumerate(head) if re.search(r"主张|预言|命题|断言", c)), 1)
        for r in rows[2:]:
            cells = [c.strip() for c in r]
            if len(cells) <= kill_i or not cells[0]:
                continue
            if not re.match(r"^[FP]?\d+$|^[A-Z]\d+$", cells[0]):
                continue
            claim = cells[claim_i] if claim_i < len(cells) else ""
            if len(claim) < 6:
                continue
            verdicts.append({"id": cells[0], "claim": claim[:240],
                             "kill": cells[kill_i][:240], "status": cells[-1][:60]})
    # 补充：若正文用「**否证线。**」体例（如论外·连接件），逐条取成裁决卡
    if not verdicts:
        for cm in re.finditer(r"(?m)^\*\*否证线。\*\*(.{10,260})", raw):
            txt = re.sub(r"\s+", " ", cm.group(1)).strip()
            ch = None
            for c in chapters:
                pass
            verdicts.append({"id": f"F{len(verdicts)+1:02d}", "claim": txt[:120],
                             "kill": txt[:240], "status": "在册"})
    return {
        "slug": repo, "kind": "paper", "title": title, "subtitle": "工作论文",
        "author": "李毅芃", "date": "", "chapters": chapters, "cards": cards,
        "parts": [{"part": "正文", "ch": [c["no"] for c in chapters]}],
        "verdicts": verdicts, "labs": LABS.get(repo, []),
    }


def annotate_vars(chapter_html_txt, labs):
    """把沙盘参数名（λ、w、T …）在正文里包成可点的 <span data-k>。"""
    keys = []
    for L in labs:
        if L.get("kind") == "num":
            for p in L.get("params", []):
                sym = p.get("sym") or p["k"]
                if 1 <= len(sym) <= 3:
                    keys.append((sym, p["k"]))
    for sym, k in keys:
        chapter_html_txt = re.sub(
            rf"(?<![\w>])({re.escape(sym)})(?![\w<])",
            rf'<span class="var" data-k="{k}">{sym}</span>', chapter_html_txt)
    return chapter_html_txt


def build(repo):
    data = collect_book(repo) if repo in BOOKS else collect_paper(repo)
    for c in data["chapters"]:
        c["html"] = annotate_vars(c["html"], data["labs"])
    out = TPL.replace("__TITLE__", data["title"]).replace("__DATA__", json.dumps(data, ensure_ascii=False))
    root = os.path.join(HERE, repo)
    dst = os.path.join(root, "assets", f"{repo}-station.html")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    io.open(dst, "w", encoding="utf-8").write(out)
    print(f"wrote {dst} ({len(out)//1024} KB) ch={len(data['chapters'])} labs={len(data['labs'])} F={len(data['verdicts'])}")


TPL = r"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__ · 工作台</title>
<style>
:root{--ink:#1f3b57;--alt:#b5651d;--line:#e2dccd;--paper:#fbfaf7;--wash:#faf8f3;--muted:#6b6255;--ok:#1f7a4d;--bad:#c94f4f}
*{box-sizing:border-box}
html,body{height:100%;max-width:100%;overflow-x:hidden}
body{margin:0;background:var(--paper);color:#22201c;font:15px/1.75 "Noto Sans SC","Microsoft YaHei",system-ui,sans-serif;overflow:hidden}
a{color:var(--ink)}
/* 顶栏 */
.top{display:flex;align-items:center;gap:12px;padding:10px 16px;border-bottom:1px solid var(--line);background:#fff;height:54px}
.top h1{font-size:16px;margin:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0;flex:0 1 auto}
.top .sub{font-size:12px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0;flex:0 1 auto}
.seg{display:flex;border:1px solid var(--line);border-radius:999px;overflow:hidden;background:var(--wash)}
.seg button{border:0;background:transparent;padding:6px 14px;font:inherit;font-size:13px;cursor:pointer;color:#4a463d}
.seg button.on{background:var(--ink);color:#fff}
.sp{flex:1}
.btn{border:1px solid var(--ink);background:var(--ink);color:#fff;border-radius:999px;padding:6px 14px;font:inherit;font-size:13px;cursor:pointer}
.btn.g{background:#fff;color:var(--ink)}
.btn.s{background:var(--wash);color:#4a463d;border-color:var(--line);font-size:12.5px;padding:5px 11px}
/* 主体 */
.main{overflow:hidden;width:100%;display:grid;grid-template-columns:230px minmax(0,1fr) 5px var(--drawer,400px);height:calc(100% - 54px)}
.rail{overflow:auto;min-width:0;border-right:1px solid var(--line);padding:10px 8px 40px 12px;background:#fff}
.rail .part{font-size:11px;color:var(--alt);letter-spacing:.08em;margin:12px 0 3px}
.rail a{display:block;padding:4px 8px;border-radius:8px;text-decoration:none;font-size:12.8px;color:#3b3830;line-height:1.4}
.rail a:hover{background:#f1ece1}
.rail a.on{background:#eef2f7;color:var(--ink);font-weight:600}
/* 阅读区 */
.stage{overflow:auto;min-width:0;max-width:100%;padding:22px 34px 90px;scroll-behavior:smooth;overflow-wrap:anywhere;word-break:break-word}
.stage h2{font-size:21px;margin:.1em 0 .4em;color:var(--ink)}
.stage h3{font-size:16px;margin:1.3em 0 .4em;color:#2b4b6a}
.stage p{margin:.65em 0}
.stage table{border-collapse:collapse;width:100%;max-width:100%;margin:1em 0;font-size:13px}
.stage img{max-width:100%;height:auto}
.stage pre{max-width:100%;overflow:auto}
.stage th,.stage td{border:1px solid var(--line);padding:5px 8px;text-align:left;vertical-align:top}
.stage th{background:var(--wash)}
.stage blockquote{margin:1em 0;padding:9px 13px;border-left:3px solid var(--alt);background:#fffdf8;color:#4a463d}
.stage .box{background:#fff;border:1px solid var(--line);border-radius:10px;padding:9px 13px;margin:1em 0}
.stage .box-takeaway{background:#f7fbf8;border-color:#cfe6d8}
.stage .box-ledger{background:#fffdf6;border-color:#eaddc0}
.stage .datasrc,.stage .cap{font-size:12.5px;color:var(--muted)}
.stage .epi{color:var(--muted);font-size:13.5px}
.var{cursor:pointer;border-bottom:1px dashed var(--alt);color:var(--alt)}
.var.hit{background:#fdf1dc}
.navrow{display:flex;gap:10px;margin-top:30px;border-top:1px solid var(--line);padding-top:14px}
/* 拓扑图 */
.map{padding:18px 24px}
.map .maph{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:10px}
.map svg{width:100%;height:auto;background:#fff;border:1px solid var(--line);border-radius:12px}
.map .node{cursor:pointer}
.map .node:hover text{fill:#000}
/* 右轨 */
.drawer{min-width:0;border-left:1px solid var(--line);background:#fff;display:flex;flex-direction:column;min-width:0}
.dtabs{display:flex;gap:6px;padding:8px 12px;border-bottom:1px solid var(--line);background:#fff;position:sticky;top:0}
.dtabs button{border:1px solid var(--line);background:var(--wash);border-radius:999px;padding:5px 12px;font:inherit;font-size:12.5px;cursor:pointer;color:#4a463d}
.dtabs button.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.dbody{overflow:auto;padding:12px 14px 40px;flex:1}
.lab{background:var(--wash);border:1px solid var(--line);border-radius:12px;padding:12px 13px;margin:10px 0}
.lab h4{margin:0 0 4px;font-size:14px;color:var(--ink)}
.lab .f{font-family:ui-monospace,Consolas,monospace;background:#fff;border:1px solid var(--line);border-radius:8px;padding:6px 8px;margin:6px 0;font-size:12.5px;overflow:auto}
.lab .row{display:flex;gap:8px;align-items:center;margin:6px 0}
.lab label{font-size:12.3px;color:#4a463d;min-width:104px}
.lab input[type=range]{flex:1}
.lab .out{font-size:19px;color:var(--ink);font-variant-numeric:tabular-nums}
.lab .note{font-size:12px;color:var(--muted);margin-top:4px}
.flash{animation:fl 1s}
@keyframes fl{0%{background:#fdf1dc}100%{background:transparent}}
table.v{width:100%;border-collapse:collapse;font-size:12.3px}
table.v td,table.v th{border-bottom:1px solid var(--line);padding:6px 6px;vertical-align:top;text-align:left}
table.v td:first-child{color:var(--alt);white-space:nowrap;font-family:ui-monospace,monospace}
.msgs{max-height:34vh;overflow:auto;border:1px solid var(--line);border-radius:10px;padding:8px;background:var(--paper);margin:8px 0}
.msg{margin:6px 0;padding:8px 10px;border-radius:9px;font-size:13.4px;white-space:pre-wrap}
.msg.u{background:#eef2f7;margin-left:10%}
.msg.a{background:#fff;margin-right:6%}
.msg.s{background:#fdf6ec;font-size:12.4px;color:var(--muted)}
.hint{font-size:12.3px;color:var(--muted);line-height:1.75}
input[type=text],input[type=password],textarea,select{border:1px solid var(--line);border-radius:8px;padding:6px 8px;font:inherit;background:#fff;color:#22201c;width:100%}
.grab{width:5px;cursor:col-resize;background:linear-gradient(90deg,transparent 2px,var(--line) 2px,var(--line) 3px,transparent 3px)}
@media(max-width:900px){
  .main{grid-template-columns:minmax(0,1fr);height:calc(100% - 54px)}
  .grab{display:none}
  .rail{display:none}
  .drawer{position:fixed;left:0;right:0;bottom:0;height:58vh;border-left:0;border-top:1px solid var(--line);border-radius:16px 16px 0 0;transform:translateY(calc(100% - 44px));transition:transform .25s;z-index:20;box-shadow:0 -6px 20px rgba(0,0,0,.08)}
  .drawer.open{transform:translateY(0)}
  .dtabs{justify-content:space-between}
  .stage{padding:16px 18px 70px;width:100%}
  .top{padding:8px 10px;gap:8px}
  .top .sub{display:none}
  .top h1{font-size:14.5px;flex:1 1 0;min-width:0}
  .seg button{padding:5px 10px;font-size:12.5px}
  @media(max-width:520px){ #drawerToggle{display:none} .seg{flex:0 0 auto} }
}
</style></head><body>
<div class="top">
  <h1 id="ttl"></h1><span class="sub" id="sub"></span>
  <div class="seg"><button id="v-read" class="on">读</button><button id="v-map">图</button></div>
  <div class="sp"></div>
  <button class="btn s" id="drawerToggle">检查台</button>
</div>
<div class="main" id="main">
  <nav class="rail" id="rail"></nav>
  <section class="stage" id="stage"></section>
  <div class="grab" id="grab" title="拖动调整宽度"></div>
  <aside class="drawer" id="drawer">
    <div class="dtabs">
      <button data-t="lab" class="on">沙盘</button>
      <button data-t="verdict">裁决</button>
      <button data-t="ask">问</button>
      <span class="sp"></span>
      <button class="btn s" id="export" title="导出质检报告">导出</button>
    </div>
    <div class="dbody">
      <div class="pane" id="p-lab"></div>
      <div class="pane" id="p-verdict" style="display:none"></div>
      <div class="pane" id="p-ask" style="display:none">
        <div class="hint">用你自己的接口（OpenAI 兼容）：Base URL ＋ Key ＋ 模型名。Key 只存本机。没有 Key 也能“复制上下文”。</div>
        <div class="row" style="display:flex;gap:6px;margin:6px 0"><button class="btn s" id="preset">预置</button><button class="btn s" id="save">保存</button><button class="btn s" id="clear">清除</button></div>
        <div id="ai-fields"></div>
        <div class="row" id="quick" style="display:flex;gap:6px;flex-wrap:wrap;margin:8px 0"></div>
        <div class="msgs" id="msgs"></div>
        <textarea id="q" rows="3" placeholder="问这一章：依据是什么／给个反例／这条在我这行怎么读"></textarea>
        <div class="row" style="display:flex;gap:6px;margin-top:6px">
          <button class="btn" id="send">发送</button><button class="btn s" id="copy">复制上下文</button>
        </div>
        <div class="hint" id="aistate"></div>
      </div>
    </div>
  </aside>
</div>
<script>
const D = __DATA__;
const $ = s => document.querySelector(s);
const NS = 'theory_os_v1_' + D.slug + '_';
const S = {
  ch: +(localStorage.getItem(NS+'ch') || 0),
  view: localStorage.getItem(NS+'view') || 'read',
  tab: localStorage.getItem(NS+'tab') || 'lab',
  params: JSON.parse(localStorage.getItem(NS+'params') || '{}'),
  chat: JSON.parse(localStorage.getItem(NS+'chat') || '[]'),
  drawerW: +(localStorage.getItem(NS+'dw') || 400),
};
const save = () => {
  localStorage.setItem(NS+'ch', S.ch); localStorage.setItem(NS+'view', S.view);
  localStorage.setItem(NS+'tab', S.tab); localStorage.setItem(NS+'params', JSON.stringify(S.params));
  localStorage.setItem(NS+'chat', JSON.stringify(S.chat.slice(-40))); localStorage.setItem(NS+'dw', S.drawerW);
};
const esc = s => String(s).replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));

$('#ttl').textContent = D.title;
$('#sub').textContent = (D.subtitle ? D.subtitle + ' · ' : '') + D.author + (D.date ? ' · ' + D.date : '');

/* ---------- 章目 ---------- */
(function rail(){
  const r = $('#rail'); let last = '';
  D.chapters.forEach((c, i) => {
    if (c.part !== last) { last = c.part; const p = document.createElement('div'); p.className = 'part'; p.textContent = c.part; r.appendChild(p); }
    const a = document.createElement('a'); a.textContent = '第' + c.no + '章 ' + c.title; a.href = '#';
    a.dataset.i = i; a.onclick = e => { e.preventDefault(); go(i); }; r.appendChild(a);
  });
})();

function go(i){
  S.ch = Math.max(0, Math.min(D.chapters.length - 1, i)); save(); render();
}
function render(){
  const c = D.chapters[S.ch];
  $('#stage').innerHTML = '<h2>第' + c.no + '章　' + esc(c.title) + '</h2>' + c.html +
    '<div class="navrow"><button class="btn g" id="prev">← 上一章</button><button class="btn g" id="next">下一章 →</button>' +
    '<button class="btn s" id="toLab">用沙盘看这一章</button></div>';
  $('#prev').onclick = () => go(S.ch - 1);
  $('#next').onclick = () => go(S.ch + 1);
  $('#toLab').onclick = () => { setTab('lab'); const d=$('#drawer'); d.classList.add('open'); };
  document.querySelectorAll('#rail a').forEach(a => a.classList.toggle('on', +a.dataset.i === S.ch));
  document.querySelectorAll('.var').forEach(el => el.onclick = () => { setTab('lab'); flashParam(el.dataset.k); });
  $('#stage').scrollTop = 0;
  renderLab(); renderVerdict();
  $('#v-read').classList.toggle('on', S.view === 'read');
  $('#v-map').classList.toggle('on', S.view === 'map');
  if (S.view === 'map') renderMap();
}

/* ---------- 读 / 图 ---------- */
$('#v-read').onclick = () => { S.view = 'read'; save(); document.querySelector('#stage').style.overflow='auto'; render(); };
$('#v-map').onclick = () => { S.view = 'map'; save(); renderMap(); };

function renderMap(){
  // 部 × 章：每部一条带，章为方块，面积随字数，点击跳章
  const W = 900, pad = 26, rowH = 54, maxLen = Math.max(...D.chapters.map(c => c.len || 1));
  const rows = D.parts.length, H = pad * 2 + rows * rowH;
  let y = pad, svg = '<svg viewBox="0 0 ' + W + ' ' + H + '" xmlns="http://www.w3.org/2000/svg">';
  D.parts.forEach((pt, pi) => {
    const chs = D.chapters.filter(c => c.part_no === pi + 1);
    svg += '<text x="0" y="' + (y + 11) + '" font-size="10.5" fill="#b5651d">' + esc(pt.part.slice(0, 14)) + '</text>';
    let x = 0;
    chs.forEach(c => {
      const w = Math.max(26, 620 * (c.len || 1) / maxLen);
      const i = D.chapters.indexOf(c);
      svg += '<g class="node" data-i="' + i + '"><rect x="' + x + '" y="' + (y + 16) + '" width="' + w + '" height="24" rx="6" fill="#eef2f7" stroke="#dbe4ee"/>'
          + '<text x="' + (x + 6) + '" y="' + (y + 32) + '" font-size="10.5" fill="#1f3b57">' + esc(String(c.no)) + '</text></g>';
      x += w + 6;
    });
    y += rowH;
  });
  svg += '</svg>';
  $('#stage').innerHTML = '<div class="map"><div class="maph"><b>结构图</b><span class="hint">块宽＝本章字数；点一块跳到该章。部序自上而下。</span></div>' + svg + '</div>';
  document.querySelector('#stage').style.overflow = 'auto';
  document.querySelectorAll('#stage .node').forEach(n => n.onclick = () => { S.view='read'; save(); go(+n.dataset.i); });
}

/* ---------- 右轨：沙盘 ---------- */
function labsForChapter(){
  // 若沙盘声明了 chapters 就只在该章显示；否则常驻
  return (D.labs || []).filter(L => !L.chapters || L.chapters.includes(D.chapters[S.ch].no));
}
function renderLab(){
  const box = $('#p-lab');
  const labs = labsForChapter();
  if (!labs.length) { box.innerHTML = '<p class="hint">这一章没有可搬上滑杆的式子。翻到有沙盘的章，或去“裁决/问”。</p>'; return; }
  box.innerHTML = '';
  labs.forEach((L, li) => {
    const d = document.createElement('div'); d.className = 'lab';
    if (L.kind === 'num') {
      const key = D.slug + ':' + L.title;
      const st = S.params[key] || {};
      d.innerHTML = '<h4>' + esc(L.title) + '</h4><div class="f">' + esc(L.formula) + '</div>' +
        L.params.map((p, pi) => {
          const v = st[p.k] !== undefined ? st[p.k] : p.value;
          return '<div class="row"><label>' + esc(p.label) + '</label><input type="range" data-lab="' + li + '" data-pi="' + pi + '" min="' + p.min + '" max="' + p.max + '" step="' + p.step + '" value="' + v + '"><span class="hint" style="min-width:52px" id="pv' + li + '_' + pi + '">' + v + '</span></div>';
        }).join('') +
        '<div class="row"><span class="out" id="po' + li + '"></span><span class="hint" id="pn' + li + '"></span></div>' +
        '<div class="row" id="pf' + li + '"></div>' +
        (L.note ? '<div class="note">' + esc(L.note) + '</div>' : '');
      box.appendChild(d);
      d.querySelectorAll('input[type=range]').forEach(r => r.oninput = () => update(li, L));
      update(li, L, true);
    } else {
      d.innerHTML = '<h4>' + esc(L.title) + '</h4><p class="hint">' + esc(L.prompt || '') + '</p>' +
        L.options.map((o, oi) => '<label style="display:block;font-size:12.5px;margin:3px 0"><input type="checkbox" data-lab="' + li + '" data-oi="' + oi + '" data-w="' + (o.w||0) + '"> ' + esc(o.label) + '</label>').join('') +
        '<div class="row"><button class="btn s" data-judge="' + li + '">裁决</button></div><div class="hint" id="jr' + li + '"></div>' +
        (L.note ? '<div class="note">' + esc(L.note) + '</div>' : '');
      box.appendChild(d);
      d.querySelector('[data-judge]').onclick = () => {
        let picked = [], sum = 0;
        d.querySelectorAll('input[type=checkbox]').forEach(cb => { if (cb.checked) { sum += +(cb.dataset.w||0); picked.push(cb.parentNode.textContent.trim()); } });
        let msg;
        if (L.rule === 'sum2') msg = sum > L.cap ? ('合计 ' + sum + '，超过上限 ' + L.cap + '：这一组在本坐标里不能同时成立。') : ('合计 ' + sum + ' ≤ ' + L.cap + '：可以同时成立。');
        else msg = '你选了 ' + picked.length + ' 项：' + (picked.join('、') || '（无）') + '。' + (L.verdict || '');
        $('#jr' + li).textContent = msg;
      };
    }
  });
}
function readParams(li, L){
  const d = $('#p-lab').children[li];
  const st = {};
  d.querySelectorAll('input[type=range]').forEach(r => { st[L.params[+r.dataset.pi].k] = +r.value; $('#pv' + li + '_' + r.dataset.pi).textContent = r.value; });
  return st;
}
function update(li, L, first){
  const st = readParams(li, L);
  const key = D.slug + ':' + L.title; S.params[key] = st; save();
  const tryEval = (o) => { try { return Function(...Object.keys(o), 'return (' + L.expr + ')')(...Object.values(o)); } catch (e) { return NaN; } };
  const v = tryEval(st);
  $('#po' + li).textContent = (L.out.label ? L.out.label + ' ' : '') + (isFinite(v) ? (+v).toFixed(L.out.dp ?? 2) : '—') + (L.out.unit ? ' ' + L.out.unit : '');
  $('#pn' + li).textContent = L.out.hint || '';
  // 异常值：任一滑杆贴边 → 出现“带去质询”按钮
  let extreme = L.params.some(p => { const x = st[p.k]; return x === p.min || x === p.max; });
  const fbox = $('#pf' + li);
  if (extreme) {
    fbox.innerHTML = '<button class="btn s" style="border-color:#c94f4f;color:#c94f4f">把当前参数带进否证线去问 →</button>';
    fbox.firstChild.onclick = () => askWithParams(L, st, v);
  } else { fbox.innerHTML = ''; }
}
function flashParam(k){
  const el = document.querySelector('#p-lab input[type=range]') ? $('#p-lab') : null;
  if (!el) return;
  const lab = [...el.querySelectorAll('.lab')].find(l => l.querySelector('input[type=range]'));
  if (!lab) return;
  lab.classList.remove('flash'); void lab.offsetWidth; lab.classList.add('flash');
  lab.scrollIntoView({block:'nearest', behavior:'smooth'});
}

/* ---------- 右轨：裁决 ---------- */
function renderVerdict(){
  const box = $('#p-verdict');
  if (!D.verdicts.length) { box.innerHTML = '<p class="hint">这本书的登记簿没有可解析的表格行；去读附录里的“可证伪登记”。</p>'; return; }
  const chNo = D.chapters[S.ch].no;
  const hit = D.verdicts.filter(v => v.id === '第' + chNo + '章' || v.claim.includes('第' + chNo + '章'));
  const head = '<p class="hint">' + (hit.length ? '先列与本章相关的 ' + hit.length + ' 条，再列全部 ' + D.verdicts.length + ' 条。' : '全部 ' + D.verdicts.length + ' 条。') + '</p>';
  const rows = (hit.length ? hit : D.verdicts);
  box.innerHTML = head + '<table class="v"><thead><tr><th>号</th><th>主张</th><th>什么会推翻它</th><th>状态</th></tr></thead><tbody>' +
    rows.map(v => '<tr><td>' + esc(v.id) + '</td><td>' + esc(v.claim) + '</td><td>' + esc(v.kill) + '</td><td>' + esc(v.status) + '</td></tr>').join('') +
    '</tbody></table>';
}

/* ---------- 右轨：问 ---------- */
const AK = {base: NS+'base', model: NS+'model', key: NS+'key'};
function aiFields(){
  $('#ai-fields').innerHTML =
    '<div style="margin:6px 0"><label class="hint">Base URL</label><input type="text" id="ai-base" value="' + esc(localStorage.getItem(AK.base)||'') + '" placeholder="https://api.deepseek.com/v1"></div>' +
    '<div style="margin:6px 0"><label class="hint">模型</label><input type="text" id="ai-model" value="' + esc(localStorage.getItem(AK.model)||'') + '" placeholder="deepseek-chat"></div>' +
    '<div style="margin:6px 0"><label class="hint">API Key</label><input type="password" id="ai-key" value="' + esc(localStorage.getItem(AK.key)||'') + '"></div>';
  $('#aistate').textContent = localStorage.getItem(AK.key) ? '已保存（仅本机）' : '未保存';
}
function setTab(t){ S.tab = t; save(); document.querySelectorAll('.dtabs button[data-t]').forEach(b => b.classList.toggle('on', b.dataset.t === t)); ['lab','verdict','ask'].forEach(x => $('#p-' + x).style.display = (x === t ? 'block' : 'none')); }
document.querySelectorAll('.dtabs button[data-t]').forEach(b => b.onclick = () => setTab(b.dataset.t));
function say(cls, text){ const d = document.createElement('div'); d.className = 'msg ' + cls; d.textContent = text; $('#msgs').appendChild(d); $('#msgs').scrollTop = 1e9; const m = {c:cls,t:text}; S.chat.push(m); save(); return d; }
function ctxText(){
  const c = D.chapters[S.ch];
  const div = document.createElement('div'); div.innerHTML = c.html;
  return '《' + D.title + '》第' + c.no + '章　' + c.title + '\n\n' + div.textContent.replace(/\n{3,}/g, '\n\n').trim();
}
function sysPrompt(){
  return '你是《' + D.title + '》的导读兼质检员。规则：①只依据我给的本章原文与该书立场，原文没有的写“书中未写”；②先结论、再依据（引原句）、再一个能推翻它的反例；③区分定理/读数（A/B）与作者解读（C）；④不吹捧；⑤中文短句，≤400 字。';
}
async function callAI(userMsg){
  const base = ($('#ai-base')?.value || '').replace(/\/+$/, '');
  const key = $('#ai-key')?.value || '';
  const model = $('#ai-model')?.value || '';
  if (!base || !key || !model) { say('s', '没有填 API：已把“本章原文＋问题”复制到剪贴板。'); copyCtx(userMsg); return; }
  localStorage.setItem(AK.base, base); localStorage.setItem(AK.model, model); localStorage.setItem(AK.key, key);
  const box = say('a', '…');
  try {
    const r = await fetch(base + '/chat/completions', {method:'POST', headers:{'Content-Type':'application/json','Authorization':'Bearer '+key},
      body: JSON.stringify({model, temperature:0.3, messages:[{role:'system',content:sysPrompt()},{role:'user',content:'【原文】\n'+ctxText().slice(0,9000)+'\n\n【问题】\n'+userMsg}]})});
    if (!r.ok) throw new Error('HTTP ' + r.status + ' ' + (await r.text()).slice(0,160));
    const j = await r.json();
    box.textContent = j.choices?.[0]?.message?.content || JSON.stringify(j).slice(0,400);
    S.chat = S.chat.filter(x => x.t !== '…'); save();
  } catch(e) { box.textContent = '调用失败：' + e.message + '（常见：Base URL 少 /v1、Key 无效、跨域被拦）'; }
}
function ask(q){ if (!q) q = $('#q').value.trim(); if (!q) return; say('u', q); $('#q').value=''; callAI(q); }
function askWithParams(L, st, v){
  const p = L.params.map(x => x.label + '=' + st[x.k] + (x.unit||'')).join('，');
  const q = '我把《' + D.title + '》第 ' + D.chapters[S.ch].no + ' 章的沙盘「' + L.title + '」推到这个配置：' + p +
    '，读数 ' + (isFinite(v) ? (+v).toFixed(3) : '—') + '。请以质检员身份判断：这个极端值是否落在本章否证线的推翻条件里？如果落在，请指出具体是哪一条、原文怎么写；如果没落在，请说明它只说明了什么。';
  setTab('ask'); say('u', q); callAI(q);
}
$('#send').onclick = () => ask();
$('#save').onclick = () => { ['base','model','key'].forEach(k => localStorage.setItem(AK[k], $('#ai-'+k).value.trim())); $('#aistate').textContent = '已保存（仅本机）'; };
$('#clear').onclick = () => { ['base','model','key'].forEach(k => localStorage.removeItem(AK[k])); aiFields(); };
$('#preset').onclick = () => {
  const P = [['DeepSeek','https://api.deepseek.com/v1','deepseek-chat'],['OpenAI','https://api.openai.com/v1','gpt-4o-mini'],
             ['Moonshot','https://api.moonshot.cn/v1','moonshot-v1-8k'],['Qwen','https://dashscope.aliyuncs.com/compatible-mode/v1','qwen-plus'],
             ['OpenRouter','https://openrouter.ai/api/v1','openai/gpt-4o-mini'],['本地 Ollama','http://localhost:11434/v1','qwen2.5:7b']];
  const i = (window.__pi = ((window.__pi||0)+1) % P.length);
  $('#ai-base').value = P[i][1]; $('#ai-model').value = P[i][2];
};
function copyCtx(q){
  const t = '【书】' + D.title + '\n【章】第' + D.chapters[S.ch].no + '章　' + D.chapters[S.ch].title + '\n\n【原文】\n' + ctxText().slice(0,9000) + '\n\n【问题】\n' + (q||'');
  navigator.clipboard?.writeText(t);
}
$('#copy').onclick = () => copyCtx($('#q').value.trim());
(function quick(){
  const qs = ['用一句话解释这一章', '给一个能推翻它的例子', '这一章的否证线是什么', '用我所在的行业重读这一章'];
  qs.forEach(q => { const b = document.createElement('button'); b.className = 'btn s'; b.textContent = q; b.onclick = () => ask(q); $('#quick').appendChild(b); });
})();
(function restoreChat(){
  S.chat.forEach(m => { const d = document.createElement('div'); d.className = 'msg ' + m.c; d.textContent = m.t; $('#msgs').appendChild(d); });
})();

/* ---------- 导出质检报告 ---------- */
$('#export').onclick = () => {
  const c = D.chapters[S.ch];
  const labs = (D.labs||[]).filter(L => !L.chapters || L.chapters.includes(c.no));
  let t = '# 质检报告 / 勘误存根\n\n- 书：《' + D.title + '》\n- 章：第' + c.no + '章　' + c.title + '\n- 导出：' + new Date().toISOString().slice(0,16).replace('T',' ') + '\n\n## 沙盘参数\n';
  labs.forEach(L => {
    if (L.kind !== 'num') return;
    const st = S.params[D.slug + ':' + L.title] || {};
    t += '- ' + L.title + '：' + L.params.map(p => p.label + '=' + (st[p.k] ?? p.value)).join('，') + '\n';
  });
  const hit = D.verdicts.filter(v => v.id === '第' + c.no + '章' || v.claim.includes('第' + c.no + '章'));
  if (hit.length) { t += '\n## 本章否证线\n'; hit.forEach(v => { t += '- ' + v.id + '：' + v.claim + '\n  - 推翻条件：' + v.kill + '\n'; }); }
  if (S.chat.length) { t += '\n## 对话\n'; S.chat.forEach(m => { t += (m.c === 'u' ? '**我**：' : m.c === 'a' ? '**AI**：' : '· ') + m.t + '\n\n'; }); }
  t += '\n---\n（本报告可提交到 Zenodo 或作者邮箱，作为理论 Issue。）\n';
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([t], {type:'text/markdown'}));
  a.download = '质检报告-' + D.slug + '-ch' + c.no + '.md'; a.click();
};

/* ---------- 抽屉宽度拖拽 ---------- */
(function drag(){
  const g = $('#grab'); if (!g) return;
  let dragging = false;
  g.onmousedown = e => { dragging = true; e.preventDefault(); };
  window.onmousemove = e => { if (!dragging) return; const w = Math.max(300, Math.min(680, window.innerWidth - e.clientX)); S.drawerW = w; document.documentElement.style.setProperty('--drawer', w + 'px'); };
  window.onmouseup = () => { if (dragging) { dragging = false; save(); } };
  document.documentElement.style.setProperty('--drawer', S.drawerW + 'px');
})();
$('#drawerToggle').onclick = () => $('#drawer').classList.toggle('open');

/* ---------- 启动 ---------- */
aiFields();
setTab(S.tab);
render();
if (S.view === 'map') renderMap();
</script></body></html>"""


def main():
    args = sys.argv[1:]
    repos = REPOS if (not args or "--all" in args) else [a for a in args if a in REPOS or a in CUSTOM]
    skipped = [r for r in repos if r in CUSTOM]
    for r in skipped:
        print(f"skip {r}：{CUSTOM[r]}（用 refresh_station_data.py）")
    repos = [r for r in repos if r not in CUSTOM]
    for r in repos:
        build(r)


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""学习台：每本一个 <slug>-learn.html（自包含、离线、可接读者自己的 AI API）。

结构：左栏章目 / 右栏五个页签
  读   章正文（可切换章节，保留表与框）
  算   演算沙盘（数值型：滑杆→公式→读数＋曲线；判定型：勾选→裁决）
  卡   实例卡片（场景、一句话、判据）
  裁决  可证伪登记簿（F 号 / 主张 / 什么会推翻它 / 状态）
  问   AI 解读接口（读者填自己的 base_url + key + model；不填也能用“复制上下文”）

用法：
  "$PY" _series/tools/make_learn.py mind-forks graph-fracture ...
  "$PY" _series/tools/make_learn.py --all
产出：
  <repo>/assets/<slug>-learn.html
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
         "hotspot-bills", "graph-fracture", "resolution-grain"]
PAPERS = ["BureauRotationCession", "CapacityProxies", "ComputingDemystified", "DomainCrossSection",
          "HarnessEcology", "HunanRelaySystem", "IsomorphismStrength", "LedgerReconciliation",
          "MemoryAnchor", "MemoryStressTest", "MonarchCompetition", "OptimizationBoundary",
          "SeamLedger", "SleepingResidue", "WorldPeriodization"]
REPOS = BOOKS + PAPERS

KEEP = {"p", "b", "strong", "i", "em", "sup", "sub", "code", "span", "br", "blockquote",
        "table", "thead", "tbody", "tr", "th", "td", "caption", "ul", "ol", "li", "div", "hr"}
DROP_ATTR = re.compile(r'^(?!class$|colspan$|rowspan$|href$).*')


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
        # 没有场景框的书（如粗码）：用作者写的主提问当卡片正面，不另编场景
        q = soup.find("div", class_="box-question") or soup.find("div", class_="box box-question")
        if q:
            t = re.sub(r"\s+", " ", q.get_text(" ", strip=True))
            t = re.sub(r"^主提问框?\s*[：:　 ]*", "", t)
            card["scene"] = t[:300]
    if not card["scene"]:
        # 再退一步：用本章第一段正文（作者原话）当卡片正面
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
    """表头驱动的登记簿抽取：只要有“推翻/作废/否证”这一列，就当裁决表。

    列名千变万化（F1–F20 / 号 | 章 | 预言 | 如果…就作废 | 实测），所以按表头语义定位，
    不按位置。这样每本书的登记簿都能进“裁决”页签，而不是只有 mind-forks。
    """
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
                head = head[1:]          # 去掉表首那个空 <td>（老表常见）
            if not head:
                continue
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
                ident = tds[0]
                if not re.match(r"^[FP]?\d+$|^[A-Z]\d+$", ident):
                    continue
                claim = tds[claim_i] if claim_i < len(tds) else ""
                if len(claim) < 6 and kill_i >= 1:
                    claim = tds[kill_i - 1]      # 5 列表：主张/预言就在“作废条件”左边
                if len(claim) < 6:
                    continue
                rows.append({"id": ident, "claim": claim[:220],
                             "kill": tds[kill_i][:220],
                             "status": (tds[status_i] if status_i < len(tds) else "")[:60]})
    # 去重（同一登记行可能在两处出现）
    seen, out = set(), []
    for r in rows:
        k = (r["id"], r["claim"][:40])
        if k in seen:
            continue
        seen.add(k)
        out.append(r)
    return out


def build(repo):
    root = os.path.join(HERE, repo)
    src = os.path.join(root, "source")
    book = json.load(io.open(os.path.join(src, "book.json"), encoding="utf-8"))
    parts = json.load(io.open(os.path.join(src, "parts.json"), encoding="utf-8"))
    chapters, cards = [], []
    for pt in parts:
        for ch in pt["chapters"]:
            f = os.path.join(src, ch["file"])
            if not os.path.exists(f) or not ch.get("written", True):
                continue
            chapters.append({"no": ch["no"], "title": ch["title"], "part": pt["part"],
                             "html": chapter_html(f), "sections": ch.get("sections") or []})
            cards.append(dict(extract_cards(f, ch["no"]), no=ch["no"], title=ch["title"]))
    verdicts = extract_verdicts(sorted(f for f in os.listdir(src) if f.startswith("appendix")), src)
    if not verdicts:
        # 退路：从每章的“若这条判据错了，会看到什么”取否证线
        for pt in parts:
            for ch in pt["chapters"]:
                f = os.path.join(src, ch["file"])
                if not os.path.exists(f):
                    continue
                raw = io.open(f, encoding="utf-8").read()
                m = re.search(r'<div class="note">(.*?)</div>', raw, re.S)
                if not m:
                    continue
                t = re.sub(r"<[^>]+>", "", m.group(1)).strip()
                if len(t) < 10:
                    continue
                verdicts.append({"id": "第" + ch["no"] + "章", "claim": ch["title"][:120],
                                 "kill": t[:240], "status": ""})
    labs = LABS.get(repo, [])
    data = {
        "slug": repo,
        "title": book.get("title") or repo,
        "subtitle": book.get("subtitle") or "",
        "author": book.get("author") or "李毅芃",
        "date": book.get("date") or "",
        "chapters": chapters,
        "cards": cards,
        "verdicts": verdicts,
        "labs": labs,
    }
    out = TPL.replace("__DATA__", json.dumps(data, ensure_ascii=False))
    dst = os.path.join(root, "assets", f"{repo}-learn.html")
    io.open(dst, "w", encoding="utf-8").write(out)
    print(f"wrote {dst} ({len(out)//1024} KB) chapters={len(chapters)} labs={len(labs)} F={len(verdicts)}")
    return dst


TPL = r"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__ · 学习台</title>
<style>
:root{--ink:#1f3b57;--alt:#b5651d;--line:#e2dccd;--paper:#fbfaf7;--wash:#faf8f3;--ok:#1f7a4d;--bad:#c94f4f}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:#22201c;font:15px/1.75 "Noto Sans SC","Microsoft YaHei",system-ui,sans-serif}
a{color:var(--ink)}
header{display:flex;align-items:baseline;gap:14px;padding:18px 26px 10px;border-bottom:1px solid var(--line);background:#fff}
header h1{font-size:19px;margin:0;color:var(--ink)}
header .sub{font-size:12.5px;color:#7a736a}
header .sp{flex:1}
.tabs{display:flex;gap:6px;padding:10px 26px;background:#fff;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:5}
.tab{padding:7px 15px;border-radius:999px;border:1px solid var(--line);background:var(--wash);cursor:pointer;font-size:13.5px;color:#4a463d}
.tab.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.wrap{display:grid;grid-template-columns:250px minmax(0,1fr);gap:0;min-height:calc(100vh - 108px)}
nav{position:sticky;top:52px;align-self:start;max-height:calc(100vh - 60px);overflow:auto;padding:14px 10px 30px 20px;border-right:1px solid var(--line)}
nav .part{font-size:11px;color:var(--alt);letter-spacing:.08em;margin:14px 0 4px}
nav a{display:block;padding:5px 8px;border-radius:8px;text-decoration:none;font-size:13.2px;color:#3b3830;line-height:1.45}
nav a:hover{background:#f1ece1}
nav a.on{background:#eef2f7;color:var(--ink);font-weight:600}
main{padding:20px 30px 80px;max-width:900px}
main h2{font-size:22px;margin:.2em 0 .5em;color:var(--ink)}
main h3{font-size:16.5px;margin:1.4em 0 .5em;color:#2b4b6a}
main p{margin:.7em 0}
main table{border-collapse:collapse;width:100%;margin:1em 0;font-size:13px}
main th,main td{border:1px solid var(--line);padding:5px 8px;text-align:left;vertical-align:top}
main th{background:var(--wash);font-weight:600}
main blockquote{margin:1em 0;padding:10px 14px;border-left:3px solid var(--alt);background:#fffdf8;color:#4a463d}
main .box{background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:1em 0}
main .box-takeaway{background:#f7fbf8;border-color:#cfe6d8}
main .box-ledger{background:#fffdf6;border-color:#eaddc0}
main .datasrc,main .cap{font-size:12.5px;color:#6b6255}
main .epi{color:#6b6255;font-size:13.5px}
.panel{display:none}.panel.on{display:block}
.row{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin:10px 0}
label{font-size:13px;color:#4a463d}
input[type=number],input[type=text],input[type=password],select,textarea{
 border:1px solid var(--line);border-radius:8px;padding:7px 9px;font:inherit;background:#fff;color:#22201c}
input[type=range]{width:200px}
button{border:1px solid var(--ink);background:var(--ink);color:#fff;border-radius:999px;padding:7px 15px;font:inherit;font-size:13.5px;cursor:pointer}
button.g{background:#fff;color:var(--ink)}
button.s{background:var(--wash);color:#4a463d;border-color:var(--line);font-size:12.5px;padding:5px 11px}
.lab{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin:14px 0}
.lab h4{margin:0 0 4px;font-size:15.5px;color:var(--ink)}
.lab .f{font-family:ui-monospace,Consolas,monospace;background:var(--wash);border:1px solid var(--line);border-radius:8px;padding:8px 10px;margin:8px 0;font-size:13px;overflow:auto}
.lab .out{font-size:22px;color:var(--ink);font-variant-numeric:tabular-nums}
.lab .note{font-size:12.5px;color:#6b6255;margin-top:6px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.card{background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.card h4{margin:0 0 6px;font-size:14.5px;color:var(--ink)}
.card .k{font-size:11px;color:var(--alt);letter-spacing:.06em}
.card p{margin:.45em 0;font-size:13px;color:#3b3830}
.card .q{color:#6b6255;font-size:12.5px}
table.verdicts{font-size:12.8px}
table.verdicts td:first-child{font-family:ui-monospace,monospace;color:var(--alt);white-space:nowrap}
.chat{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.msgs{max-height:46vh;overflow:auto;margin:10px 0;padding:6px}
.msg{margin:8px 0;padding:9px 12px;border-radius:10px;font-size:13.8px;white-space:pre-wrap}
.msg.u{background:#eef2f7;margin-left:12%}
.msg.a{background:var(--wash);margin-right:8%}
.msg.s{background:#fdf6ec;font-size:12.5px;color:#6b6255}
.hint{font-size:12.3px;color:#6b6255;line-height:1.8}
.warn{background:#fdf6ec;border:1px solid #e8d4b4;border-radius:8px;padding:8px 12px;font-size:12.5px;color:#6b4a17}
footer{margin:30px;border-top:1px solid var(--line);padding-top:12px;font-size:12px;color:#8c8c8c}
@media(max-width:760px){.wrap{grid-template-columns:1fr}nav{position:static;max-height:none;border-right:0;border-bottom:1px solid var(--line)}main{padding:16px}}
</style></head><body>
<header><h1 id="ttl"></h1><div class="sub" id="sub"></div><div class="sp"></div>
  <button class="s" id="btn-ai">⚙ AI 接口</button></header>
<div class="tabs">
  <div class="tab on" data-t="read">读</div>
  <div class="tab" data-t="calc">算</div>
  <div class="tab" data-t="card">卡</div>
  <div class="tab" data-t="verdict">裁决</div>
  <div class="tab" data-t="ask">问</div>
</div>
<div class="wrap">
  <nav id="nav"></nav>
  <main>
    <div class="panel on" id="p-read"><h2 id="ch-title"></h2><div id="ch-body"></div>
      <div class="row" style="margin-top:26px"><button class="g" id="prev">← 上一章</button>
      <button class="g" id="next">下一章 →</button><button id="ask-this">用 AI 问这一章</button></div>
    </div>
    <div class="panel" id="p-calc"><h2>演算沙盘</h2>
      <p class="hint">每个沙盘只算书里自己的式子。改一个参数，看读数怎么动——如果它不按书上说的动，那就是书错了（或者这里搬错了，欢迎在 AI 面板里追问）。</p>
      <div id="labs"></div></div>
    <div class="panel" id="p-card"><h2>实例卡片</h2>
      <p class="hint">每章一张：一个场景、一句带走、一条判据。点卡片标题跳到该章。</p>
      <div class="cards" id="cards"></div></div>
    <div class="panel" id="p-verdict"><h2>裁决与预言</h2>
      <p class="hint">可证伪登记簿：每条都写了“什么结果会推翻它”。读一条，等于拿到一把可以砍向这本书的刀。</p>
      <div id="verdicts"></div></div>
    <div class="panel" id="p-ask"><h2>AI 解读</h2>
      <div class="chat">
        <div class="hint">用你自己的 API：Base URL + Key + 模型名（OpenAI 兼容的 /chat/completions 都行，如 DeepSeek、Moonshot、Qwen、OpenRouter、本地 Ollama）。Key 只存在你这台机器的 localStorage，不上传。没有 Key 也能用：点“复制上下文”，粘到你惯用的聊天窗口。</div>
        <div class="row">
          <label>Base URL <input type="text" id="ai-base" size="34" placeholder="https://api.deepseek.com/v1"></label>
          <label>模型 <input type="text" id="ai-model" size="18" placeholder="deepseek-chat"></label>
        </div>
        <div class="row">
          <label>API Key <input type="password" id="ai-key" size="30" placeholder="sk-..."></label>
          <button class="s" id="ai-save">保存</button>
          <button class="s" id="ai-clear">清除</button>
          <span class="hint" id="ai-state"></span>
        </div>
        <div class="row" id="quick"></div>
        <div class="msgs" id="msgs"></div>
        <textarea id="q" rows="3" style="width:100%" placeholder="问这一章：这句的依据是什么？/ 举个能推翻它的例子 / 这条在我所在的行业里怎么读？"></textarea>
        <div class="row"><button id="send">发送</button>
          <button class="s" id="copy">复制上下文</button>
          <button class="s" id="dump">导出对话</button>
          <span class="hint" id="where"></span></div>
      </div></div>
  </main>
</div>
<footer id="foot"></footer>
<script>
const D = __DATA__;
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
let cur = 0;

/* ---------- 头部与章目 ---------- */
$('#ttl').textContent = D.title;
$('#sub').textContent = (D.subtitle ? D.subtitle + ' · ' : '') + D.author + (D.date ? ' · ' + D.date : '');
(function nav(){
  const nav = $('#nav'); let lastPart = '';
  D.chapters.forEach((c, i) => {
    if (c.part !== lastPart) { lastPart = c.part;
      const p = document.createElement('div'); p.className = 'part'; p.textContent = c.part; nav.appendChild(p); }
    const a = document.createElement('a'); a.textContent = '第' + c.no + '章 ' + c.title;
    a.href = '#'; a.dataset.i = i; a.onclick = e => { e.preventDefault(); show(i); };
    nav.appendChild(a);
  });
})();
function show(i){
  cur = Math.max(0, Math.min(D.chapters.length - 1, i));
  const c = D.chapters[cur];
  $('#ch-title').textContent = '第' + c.no + '章　' + c.title;
  $('#ch-body').innerHTML = c.html;
  document.querySelectorAll('nav a').forEach(a => a.classList.toggle('on', +a.dataset.i === cur));
  $('#where').textContent = '上下文：第' + c.no + '章';
  window.scrollTo({top: 0, behavior: 'smooth'});
  tab('read');
}
$('#prev').onclick = () => show(cur - 1);
$('#next').onclick = () => show(cur + 1);
$('#ask-this').onclick = () => { tab('ask'); ask('请用 200 字解释这一章在论证什么，再说一个能推翻它的反例。'); };

/* ---------- 页签 ---------- */
function tab(t){
  document.querySelectorAll('.tab').forEach(x => x.classList.toggle('on', x.dataset.t === t));
  document.querySelectorAll('.panel').forEach(p => p.classList.toggle('on', p.id === 'p-' + t));
}
document.querySelectorAll('.tab').forEach(x => x.onclick = () => tab(x.dataset.t));

/* ---------- 算：数值沙盘 + 判定沙盘 ---------- */
function labs(){
  const box = $('#labs');
  if (!D.labs.length) { box.innerHTML = '<p class="hint">这本书没有可搬上滑杆的式子。去“卡”和“裁决”两个页签：那里的交互是勾选与追问。</p>'; return; }
  D.labs.forEach((L, li) => {
    const d = document.createElement('div'); d.className = 'lab';
    if (L.kind === 'num') {
      d.innerHTML = '<h4>' + esc(L.title) + '</h4><div class="f">' + esc(L.formula) + '</div>' +
        L.params.map((p, pi) => '<div class="row"><label style="width:190px">' + esc(p.label) +
          ' <span id="v' + li + '_' + pi + '">' + p.value + '</span>' + (p.unit ? ' ' + esc(p.unit) : '') + '</label>' +
          '<input type="range" id="r' + li + '_' + pi + '" min="' + p.min + '" max="' + p.max + '" step="' + p.step + '" value="' + p.value + '"></div>').join('') +
        '<div class="row"><span class="out" id="o' + li + '"></span><span class="hint" id="n' + li + '"></span></div>' +
        '<canvas id="c' + li + '" width="820" height="220" style="width:100%;max-width:820px;border:1px solid var(--line);border-radius:8px;background:#fff"></canvas>' +
        (L.note ? '<div class="note">' + esc(L.note) + '</div>' : '');
      box.appendChild(d);
      const vals = L.params.map(p => p.value);
      const calc = () => {
        const o = {};
        L.params.forEach((p, i) => o[p.k] = +vals[i]);
        let v; try { v = Function(...Object.keys(o), 'return (' + L.expr + ')')(...Object.values(o)); } catch (e) { v = NaN; }
        $('#o' + li).textContent = (L.out.label ? L.out.label + ' ' : '') + (isFinite(v) ? (+v).toFixed(L.out.dp ?? 2) : '—') + (L.out.unit ? ' ' + L.out.unit : '');
        $('#n' + li).textContent = L.out.hint ? L.out.hint : '';
        draw(li, L, o, v);
      };
      L.params.forEach((p, pi) => {
        const r = $('#r' + li + '_' + pi);
        r.oninput = () => { vals[pi] = +r.value; $('#v' + li + '_' + pi).textContent = r.value; calc(); };
      });
      calc();
    } else if (L.kind === 'pick') {
      d.innerHTML = '<h4>' + esc(L.title) + '</h4><p class="hint">' + esc(L.prompt || '') + '</p>' +
        L.options.map((o, oi) => '<label style="display:block;margin:4px 0"><input type="checkbox" id="k' + li + '_' + oi + '" data-w="' + o.w + '"> ' + esc(o.label) + '</label>').join('') +
        '<div class="row"><button class="s" id="b' + li + '">裁决</button></div><div id="res' + li + '" class="hint"></div>' +
        (L.note ? '<div class="note">' + esc(L.note) + '</div>' : '');
      box.appendChild(d);
      $('#b' + li).onclick = () => {
        let picked = [], sum = 0;
        L.options.forEach((o, oi) => {
          const cb = $('#k' + li + '_' + oi);
          if (cb.checked) { picked.push(o.label); sum += +o.w; }
        });
        let msg;
        if (L.rule === 'sum2') {
          msg = sum > L.cap ? '以上选项合计 ' + sum + '，超过上限 ' + L.cap + '：按本书的读法，这不是“贪心”，是这条坐标里不允许同时成立。必须让出一项。'
                            : '合计 ' + sum + ' ≤ 上限 ' + L.cap + '：这一组在本坐标内可以同时成立。';
        } else {
          msg = '你选了 ' + picked.length + ' 项：' + (picked.join('、') || '（无）') + '。' + (L.verdict || '');
        }
        $('#res' + li).textContent = msg;
      };
    }
  });
}
function draw(li, L, o, v){
  const cv = document.getElementById('c' + li); if (!cv) return;
  const ctx = cv.getContext('2d'); const W = cv.width, H = cv.height;
  ctx.clearRect(0, 0, W, H);
  const xs = L.params.map(p => p.k);
  const xk = L.plot ? L.plot.x : xs[0];
  const yk = L.plot ? L.plot.y : L.out.k || 'y';
  const N = 160, x0 = +L.params.find(p => p.k === xk)?.min ?? 0, x1 = +L.params.find(p => p.k === xk)?.max ?? 1;
  const pts = [];
  for (let i = 0; i <= N; i++) {
    const x = x0 + (x1 - x0) * i / N;
    const env = Object.assign({}, o); env[xk] = x;
    let y; try { y = Function(...Object.keys(env), 'return (' + L.expr + ')')(...Object.values(env)); } catch (e) { y = NaN; }
    if (isFinite(y)) pts.push([x, y]);
  }
  if (!pts.length) return;
  const ymin = Math.min(...pts.map(p => p[1])), ymax = Math.max(...pts.map(p => p[1]));
  const px = x => 40 + (W - 60) * (x - x0) / (x1 - x0 || 1);
  const py = y => H - 26 - (H - 46) * ((y - ymin) / (ymax - ymin || 1));
  ctx.strokeStyle = '#e2dccd'; ctx.beginPath(); ctx.moveTo(40, H - 26); ctx.lineTo(W - 20, H - 26); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(40, 14); ctx.lineTo(40, H - 26); ctx.stroke();
  ctx.strokeStyle = '#1f3b57'; ctx.lineWidth = 2; ctx.beginPath();
  pts.forEach((p, i) => i ? ctx.lineTo(px(p[0]), py(p[1])) : ctx.moveTo(px(p[0]), py(p[1])));
  ctx.stroke();
  const cx = px(o[xk]), cy = py(v);
  if (isFinite(cx) && isFinite(cy)) { ctx.fillStyle = '#b5651d'; ctx.beginPath(); ctx.arc(cx, cy, 5, 0, 7); ctx.fill(); }
  ctx.fillStyle = '#6b6255'; ctx.font = '12px sans-serif';
  ctx.fillText(xk + '：' + (+o[xk]).toFixed(0) + ' → ' + (L.out.label || yk) + '：' + (isFinite(v) ? (+v).toFixed(2) : '—'), 46, 20);
}

/* ---------- 卡 ---------- */
(function cards(){
  const box = $('#cards');
  D.cards.forEach((c, i) => {
    const d = document.createElement('div'); d.className = 'card';
    d.innerHTML = '<div class="k">第' + c.no + '章</div><h4><a href="#" data-i="' + i + '">' + esc(c.title) + '</a></h4>' +
      (c.scene ? '<p><span class="q">场景｜</span>' + esc(c.scene) + '</p>' : '') +
      (c.take ? '<p><b>带走：</b>' + esc(c.take) + '</p>' : '') +
      (c.ledger ? '<p class="q"><b>判据：</b>' + esc(c.ledger) + '</p>' : '');
    d.querySelector('a').onclick = e => { e.preventDefault(); show(i); };
    box.appendChild(d);
  });
  if (!D.cards.length) box.innerHTML = '<p class="hint">这本书的章节里没有抽出卡片。</p>';
})();

/* ---------- 裁决 ---------- */
(function verdicts(){
  const box = $('#verdicts');
  if (!D.verdicts.length) { box.innerHTML = '<p class="hint">这本书的登记簿没有用 F 编号的表格行；去读附录里的“可证伪登记”。</p>'; return; }
  const t = document.createElement('table'); t.className = 'verdicts';
  t.innerHTML = '<thead><tr><th>号</th><th>主张</th><th>什么会推翻它</th><th>状态</th></tr></thead><tbody>' +
    D.verdicts.map(v => '<tr><td>' + esc(v.id) + '</td><td>' + esc(v.claim) + '</td><td>' + esc(v.kill) + '</td><td>' + esc(v.status) + '</td></tr>').join('') +
    '</tbody>'; box.appendChild(t);
})();

/* ---------- AI ---------- */
const K = {base:'bp_ai_base', model:'bp_ai_model', key:'bp_ai_key'};
function loadAI(){
  $('#ai-base').value = localStorage.getItem(K.base) || '';
  $('#ai-model').value = localStorage.getItem(K.model) || '';
  $('#ai-key').value = localStorage.getItem(K.key) || '';
  state();
}
function state(){
  const has = localStorage.getItem(K.key);
  $('#ai-state').textContent = has ? '已保存（仅本机）' : '未保存';
  $('#ai-state').style.color = has ? '#1f7a4d' : '#8c8c8c';
}
$('#btn-ai').onclick = () => { tab('ask'); };
$('#ai-save').onclick = () => {
  localStorage.setItem(K.base, $('#ai-base').value.trim());
  localStorage.setItem(K.model, $('#ai-model').value.trim());
  localStorage.setItem(K.key, $('#ai-key').value.trim());
  state(); say('s', '接口已保存到本机浏览器。');
};
$('#ai-clear').onclick = () => { Object.values(K).forEach(k => localStorage.removeItem(k)); loadAI(); say('s', '已清除。'); };
const PRESETS = [
  ['OpenAI', 'https://api.openai.com/v1', 'gpt-4o-mini'],
  ['DeepSeek', 'https://api.deepseek.com/v1', 'deepseek-chat'],
  ['Moonshot', 'https://api.moonshot.cn/v1', 'moonshot-v1-8k'],
  ['Qwen', 'https://dashscope.aliyuncs.com/compatible-mode/v1', 'qwen-plus'],
  ['OpenRouter', 'https://openrouter.ai/api/v1', 'openai/gpt-4o-mini'],
  ['本地 Ollama', 'http://localhost:11434/v1', 'qwen2.5:7b'],
];
(function quick(){
  const box = $('#quick');
  PRESETS.forEach(([n, b, m]) => {
    const bt = document.createElement('button'); bt.className = 's'; bt.textContent = n;
    bt.onclick = () => { $('#ai-base').value = b; $('#ai-model').value = m; };
    box.appendChild(bt);
  });
  const qs = ['用一句话解释这一章的核心主张', '给一个能推翻这一章的例子', '这一章的否证线是什么', '用我所在的行业重读这一章'];
  qs.forEach(q => {
    const bt = document.createElement('button'); bt.className = 's'; bt.textContent = q;
    bt.onclick = () => ask(q); box.appendChild(bt);
  });
})();
function say(cls, text){
  const d = document.createElement('div'); d.className = 'msg ' + cls; d.textContent = text;
  $('#msgs').appendChild(d); $('#msgs').scrollTop = 1e9; return d;
}
function ctxText(){
  const c = D.chapters[cur];
  const div = document.createElement('div'); div.innerHTML = c.html;
  return '《' + D.title + '》第' + c.no + '章　' + c.title + '\n\n' + div.textContent.replace(/\n{3,}/g, '\n\n').trim();
}
function systemPrompt(){
  return '你是《' + D.title + '》的导读助教。原则：①只依据我给的本章原文与这本书的立场说话，原文没有的，明说“书中未写”；' +
    '②先给一句话结论，再给依据（引用原句），再给一个能推翻它的反例；③区分“书里的定理/读数（A/B）”与“作者的解读（C）”；' +
    '④不吹捧，不写空话；⑤中文，短句，总长不超过 400 字。';
}
async function ask(q){
  if (!q) q = $('#q').value.trim();
  if (!q) return;
  say('u', q); $('#q').value = '';
  const base = ($('#ai-base').value || localStorage.getItem(K.base) || '').replace(/\/+$/, '');
  const key = $('#ai-key').value || localStorage.getItem(K.key) || '';
  const model = $('#ai-model').value || localStorage.getItem(K.model) || '';
  if (!base || !key || !model) {
    say('s', '没有填 API。已把“本章上下文 + 你的问题”放到剪贴板，粘到你惯用的聊天窗口即可。');
    copyCtx(q); return;
  }
  const box = say('a', '…');
  try {
    const r = await fetch(base + '/chat/completions', {
      method: 'POST',
      headers: {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + key},
      body: JSON.stringify({
        model,
        temperature: 0.3,
        messages: [
          {role: 'system', content: systemPrompt()},
          {role: 'user', content: '【本机记录】' + (D.slug || '') + ' 第' + D.chapters[cur].no + '章\n\n【原文】\n' + ctxText().slice(0, 9000) + '\n\n【问题】\n' + q}
        ]
      })
    });
    if (!r.ok) throw new Error('HTTP ' + r.status + ' ' + (await r.text()).slice(0, 200));
    const j = await r.json();
    box.textContent = (j.choices && j.choices[0] && j.choices[0].message && j.choices[0].message.content) || JSON.stringify(j).slice(0, 500);
  } catch (e) {
    box.textContent = '调用失败：' + e.message + '\n（常见原因：Base URL 少了 /v1、Key 无效、该模型不支持 /chat/completions、或浏览器拦截了跨域请求。）';
  }
}
$('#send').onclick = () => ask();
$('#q').addEventListener('keydown', e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) ask(); });
function copyCtx(q){
  const t = '【书】' + D.title + '\n【章】第' + D.chapters[cur].no + '章　' + D.chapters[cur].title +
    '\n\n【原文】\n' + ctxText().slice(0, 9000) + '\n\n【问题】\n' + (q || '');
  navigator.clipboard && navigator.clipboard.writeText(t);
  say('s', '已复制（约 ' + t.length + ' 字）。');
}
$('#copy').onclick = () => copyCtx($('#q').value.trim());
$('#dump').onclick = () => {
  const t = [...document.querySelectorAll('#msgs .msg')].map(m => (m.className.includes('u') ? '我：' : m.className.includes('a') ? 'AI：' : '· ') + m.textContent).join('\n\n');
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([t], {type: 'text/plain'}));
  a.download = D.slug + '-对话.txt'; a.click();
};

/* ---------- 启动 ---------- */
labs(); loadAI(); show(0);
/* 深链：#calc / #card / #verdict / #ask / #ch12 */
(function h(){
  const m = (location.hash || '').replace('#','');
  if (/^ch\d+$/.test(m)) {
    const i = D.chapters.findIndex(c => c.no === m.slice(2));
    if (i >= 0) show(i);
  } else if (['calc','card','verdict','ask'].includes(m)) tab(m);
})();
$('#foot').textContent = '学习台 · ' + D.title + ' · 单文件离线 · 演算与读数只依据本书；AI 只经由你自己的接口，本页不保存、不上传任何对话。';
</script></body></html>"""


def build_paper(repo):
    """论文：paper.md 是唯一来源；节 → 章，附录里的登记表 → 裁决。"""
    import markdown as _md
    root = os.path.join(HERE, repo)
    src = os.path.join(root, "source", "paper.md")
    raw = io.open(src, encoding="utf-8").read()
    meta_t = re.search(r"^#\s+(.+)$", raw, re.M)
    title = meta_t.group(1).strip() if meta_t else repo
    # 按 `## ` 切节
    parts = re.split(r"(?m)^##\s+", raw)
    chapters, cards = [], []
    for blk in parts[1:]:
        head, _, body = blk.partition("\n")
        h = head.strip()
        if re.match(r"^附\s*录", h) or re.match(r"^参考", h):
            continue
        if re.match(r"^摘\s*要|^Abstract", h, re.I):
            continue
        html = _md.markdown(body, extensions=["tables", "fenced_code", "sane_lists"])
        num = re.match(r"^(\d+)\s*[、.．]?", h)
        no = num.group(1) if num else str(len(chapters) + 1)
        ttl = re.sub(r"^\d+\s*[、.．]?\s*", "", h).strip() or h
        chapters.append({"no": no, "title": ttl, "part": "正文", "html": html, "sections": []})
        plain = re.sub(r"<[^>]+>", " ", html)
        paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n{2,}", plain) if len(p.strip()) > 40]
        cards.append({"no": no, "title": ttl,
                      "scene": (paras[0][:220] if paras else ""),
                      "take": (paras[-1][:220] if paras else ""), "ledger": ""})
    # 附录里的登记表（markdown 表格，表头含“推翻/作废”）
    verdicts = []
    for m in re.finditer(r"(?m)^(\|.*\|\s*\n\|[-: |]+\|\s*\n(?:\|.*\|\s*\n?)+)", raw):
        rows = [r.strip().strip("|").split("|") for r in m.group(1).strip().split("\n")]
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
            verdicts.append({"id": cells[0], "claim": claim[:220],
                             "kill": cells[kill_i][:220], "status": cells[-1][:60]})
    data = {"slug": repo, "title": title, "subtitle": "工作论文", "author": "李毅芃",
            "date": "", "chapters": chapters, "cards": cards, "verdicts": verdicts,
            "labs": LABS.get(repo, [])}
    out = TPL.replace("__TITLE__", title).replace("__DATA__", json.dumps(data, ensure_ascii=False))
    dst = os.path.join(root, "assets", f"{repo}-learn.html")
    os.makedirs(os.path.join(root, "assets"), exist_ok=True)
    io.open(dst, "w", encoding="utf-8").write(out)
    print(f"wrote {dst} ({len(out)//1024} KB) sections={len(chapters)} labs={len(data['labs'])} F={len(verdicts)}")


def main():
    args = sys.argv[1:]
    repos = REPOS if (not args or "--all" in args) else [a for a in args if a in REPOS]
    for r in repos:
        if r in PAPERS:
            build_paper(r)
        else:
            build(r)


if __name__ == "__main__":
    main()

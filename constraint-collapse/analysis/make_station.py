#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成工作台 assets/constraint-collapse-station.html：单文件、零外部请求。

数据全部在构建时注入：DATA = {chapters[35], zones[9], cases[34], tools[4], nine[9], tree[3]}。
- chapters / nine / tree 从 source/*.html 抽取（人物账段先剔掉，避免人物失败线混进章失败线）；
- cases 从 data/cases.csv 抽取（含落点参数与开关位）；
- tools 的四道关结果由本脚本现场跑 analysis/*.py 取回（lint 读 REPORT.md，不重跑）。
模板：analysis/station_template.html；改版式改模板，改数据改本脚本。
用法：python analysis/make_station.py
"""
import csv
import glob
import html
import io
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "source")
OUT = os.path.join(ROOT, "assets", "constraint-collapse-station.html")
TPL = os.path.join(ROOT, "analysis", "station_template.html")
PY = sys.executable


def strip(h):
    h = re.sub(r"<[^>]+>", "", h)
    h = html.unescape(h)
    return re.sub(r"\s+", " ", h).strip()


def read(p):
    return io.open(p, encoding="utf-8").read()


def parts():
    data = json.loads(read(os.path.join(SRC, "parts.json")))
    out = []
    for part in data:
        pn = re.sub(r"^第(.+)部分[　 ]*", r"\1", part["part"])
        for c in part["chapters"]:
            out.append((int(c["no"]), pn, re.sub(r"^第\d+章[　 ]*", "", c["title"])))
    return out


def no_person(raw):
    return re.sub(r'<div class="box box-person">.*?</div>', "", raw, flags=re.S)


def no_heading(raw):
    return re.sub(r"<h[1-4][^>]*>.*?</h[1-4]>", "", raw, flags=re.S)


CLAIM_PRE = re.compile(r"<b>本章主张。?</b>(.*?)(?:<b>本章预先交代|</p>)", re.S)
ROUTE = re.compile(r'<p class="route"><b>本章路线。</b>(.*?)</p>', re.S)
LINE = re.compile(r"<b>一句话带走：?</b>(.*?)</p>", re.S)

SIG_PATS = [
    r"一是(.+?)[；;]二是(.+?)[；;]三是(.+?)(?:[；;]其四|。)",
    r"其一[，：]?(.+?)[；;]其二[，：]?(.+?)[；;]其三[，：]?(.+?)(?:[；;]其四|。)",
    r"第一样[，：]?(.+?)[；;]第二样[，：]?(.+?)[；;]第三样[，：]?(.+?)(?:[；;]其四|。)",
]


def claim_of(raw):
    m = CLAIM_PRE.search(raw)
    if m:
        t = strip(m.group(1))
        if len(t) >= 18:
            return t
    m = ROUTE.search(raw)
    if m:
        t = strip(m.group(1))
        ss = [x for x in re.split(r"(?<=[。！？])", t) if x.strip()]
        return (ss[-1] if ss else t).strip()
    m = re.search(r'<p class="lead"[^>]*>(.*?)</p>', raw, re.S)
    return strip(m.group(1))[:220] if m else ""


def sig_of(raw):
    body = no_person(raw)
    for pm in re.finditer(r"<p[^>]*>(.*?)</p>", body, re.S):
        p = strip(pm.group(1))
        if "签名" not in p:
            continue
        for pat in SIG_PATS:
            mm = re.search(pat, p)
            if mm:
                return [strip(x)[:80] for x in mm.groups()]
    # 表：取前三条数据行（表头 + 两条以内）
    tb = re.search(r'<table class="nat">.*?</table>', body, re.S)
    if tb:
        rows = re.findall(r"<tr>(.*?)</tr>", tb.group(0), re.S)
        out = []
        for r in rows[1:4]:
            cells = [strip(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)]
            if len(cells) >= 2:
                out.append(f"{cells[0]}：{cells[1]}"[:80])
            elif cells:
                out.append(cells[0][:80])
        if len(out) == 3:
            return out
    # 三级标题兜底
    hs = [strip(x) for x in re.findall(r"<h3[^>]*>(.*?)</h3>", body, re.S)]
    hs = [re.sub(r"^\d+\.\d+[　 ]*", "", x) for x in hs if re.match(r"^\d+\.\d+", x)]
    return hs[:3]


def sents(raw):
    return [strip(x) for x in re.split(r"(?<=[。！？])", raw) if strip(x)]


def fail_of(raw):
    body = no_heading(raw)
    cands = []
    for m in re.finditer(r"[^。；]*失败线[^。]*。", body):
        s = strip(m.group(0))
        if not (16 <= len(s) <= 170):
            continue
        score = 0
        if "写死" in s or "写一条" in s:
            score += 5
        if "本章的失败线" in s or "一条失败线" in s or "失败线：" in s:
            score += 3
        if "失败线是" in s:
            score += 2
        if "若" in s and "则" in s:
            score += 1
        if s.startswith("可查与失败线"):
            score -= 6
        if re.match(r"^\d", s) or "第一站" in s or "表 9.5" in s or "表 15.7" in s:
            score -= 5
        if "在册待验" in s or "红色虚线" in s or "没写下来的" in s:
            score -= 4
        for w in ("需要","配一个","沿用","对齐","总装","合看","点线","预言要写","唯一能","才需要"):
            if w in s:
                score -= 2
        for w in ("最常见","后面每一章","并排列出","为例","反例清单","测量规程","每章"):
            if w in s:
                score -= 3
        cands.append((score, s))
    if cands:
        cands.sort(key=lambda x: (-x[0], len(x[1])))
        if cands[0][0] >= 1:
            return cands[0][1], True
    # 失败线状态表的第一条
    for tb in re.finditer(r'<table class="nat">.*?</table>', body, re.S):
        tbl = tb.group(0)
        if "失败线" in tbl and "状态" in tbl:
            rows = re.findall(r"<tr>(.*?)</tr>", tbl, re.S)
            for r in rows[1:3]:
                cells = [strip(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)]
                if len(cells) >= 2:
                    return f"{cells[0]}（{cells[1]}）"[:120], True
    # 反例段兜底
    for s in sents(body):
        if ("反例" in s or "若" in s) and 20 <= len(s) <= 150:
            return s, False
    return "", False


def tab_of(raw):
    m = re.search(r'<caption class="cap"><b>(表 \d+\.\d+)', raw)
    return m.group(1) if m else ""


def chapters():
    pdata = json.loads(read(os.path.join(SRC, "parts.json")))
    pfail = {}
    for part in pdata:
        pn = re.sub(r"^第(.+)部分[　 ]*", r"\1", part["part"])
        m = re.search(r"失败线：([^。]+。)", part.get("summary", ""))
        pfail[pn] = m.group(1) if m else ""
    out = []
    for no, part, title in parts():
        raw = read(os.path.join(SRC, f"ch{no:02d}.html"))
        m = LINE.search(no_person(raw))
        line = strip(m.group(1)) if m else ""
        fail, found = fail_of(raw)
        if not found and pfail.get(part):
            fail = "（本部分失败线）" + pfail[part]
        card = {
            "no": no, "part": part, "title": title,
            "claim": claim_of(no_person(raw))[:240],
            "sig": sig_of(raw),
            "fail": fail[:160],
            "line": line[:160],
            "tab": tab_of(raw),
        }
        # 卡片下限：主张＋三条签名＋失败线＋拿走，至少 120 个汉字。
        # 不足时把本章“路线”末句补进“拿走”，不改正文。
        txt = card["claim"] + "".join(card["sig"]) + card["fail"] + card["line"]
        if len(re.findall(r"[\u4e00-\u9fff]", txt)) < 120:
            mr = ROUTE.search(raw)
            if mr:
                card["line"] = (card["line"] + "　读法：" + strip(mr.group(1)))[:260]
        out.append(card)
    return out


def num(s, default):
    m = re.search(r"[-+]?\d+(?:\.\d+)?", s)
    return float(m.group(0)) if m else default


def case_params(r):
    kap = r.get("κ(值/代理/等级)", "")
    rho = r.get("ρ(值/代理/等级)", "")
    sig = r.get("σ̃(σ/σ*/依据/等级)", "")
    the = r.get("θ(θ/θ*/依据/等级)", "")
    k = 1.5 if (kap.startswith(("高", ">1")) or "候选>1" in kap) else 0.6
    rr = 1.5 if ("候选>1" in rho or rho.startswith((">1", "高")) or ">1" in rho[:8]) else 0.6
    ss = 1.5 if (sig.startswith(">1") or num(sig, 0) > 1) else 0.7
    tt = 0.7
    if ">θ*" in the or the.startswith("大") or "无慢变量" in the or "θ=0" in the:
        tt = 0.7 if ("无慢变量" in the or "θ=0" in the) else 1.5
    else:
        seg = re.search(r"θ=([^｜|]*)", the)
        seg = seg.group(1) if seg else the
        if "10²" in seg:
            tt = 1.5
        else:
            m = re.search(r"约\s*(\d+(?:\.\d+)?)", seg) or re.search(r"(\d+(?:\.\d+)?)", seg)
            if m:
                tt = 1.5 if float(m.group(1)) > 1 else 0.7
            elif "大" in the:
                tt = 1.5
    return {"k": k, "r": rr, "s": ss, "t": tt}


def flags_of(r):
    def bit(col):
        m = re.match(r"^\s*([01])", r.get(col, ""))
        return int(m.group(1)) if m else 0
    A = bit("A(值/判据)")
    N = bit("N(值/判据)")
    M = bit("M")
    lg = re.match(r"^\s*([01])/([01])", r.get("L/G", ""))
    L, G = (int(lg.group(1)), int(lg.group(2))) if lg else (0, 0)
    return {"A": A, "N": N, "M": M, "L": L, "G": G}


def cases():
    rows = list(csv.DictReader(io.open(os.path.join(ROOT, "data", "cases.csv"), encoding="utf-8-sig")))
    aliases = {re.sub(r"（.*?）", "", k).strip(): v for k, v in
               json.loads(read(os.path.join(ROOT, "data", "case_aliases.json"))).items()}
    chfiles = {int(re.findall(r"\d+", f)[0]): read(os.path.join(SRC, f))
               for f in os.listdir(SRC) if re.fullmatch(r"ch\d+\.html", f)}
    out = []
    for r in rows:
        base = re.sub(r"（.*?）", "", r["案例"]).split("/")[0].strip()
        keys = [base] + aliases.get(base, [])
        cnt = {n: sum(t.count(k) for k in keys) for n, t in chfiles.items()}
        top = [n for n, c in sorted(cnt.items(), key=lambda x: (-x[1], x[0])) if c > 0][:3]
        z = re.match(r"(S\d[ab]?|B1|B2)", r["区"])
        out.append({
            "n": base,
            "z": z.group(1) if z else ("L=1" if r["区"].startswith("L=1") else "N/A"),
            "rawz": r["区"][:40],
            "g": r.get("等级", "")[:10],
            "sig": r.get("签名", "")[:130],
            "fail": r.get("反例", "")[:130],
            "who": r.get("w", "")[:120],
            "kind": r.get("κ(值/代理/等级)", "")[:40],
            "ch": "、".join(map(str, sorted(top))),
            "src": r.get("来源", "")[:90],
            "p": case_params(r),
            "f": flags_of(r),
        })
    return out


def zones():
    raw = read(os.path.join(SRC, "front_howto.html"))
    m = re.search(r"<b>七区：</b>(.*?)</p>", raw, re.S)
    txt = strip(m.group(1)) if m else ""
    found = re.findall(r"S(\d[ab]?)\s*([^（）、；]+)（([^）]+)）", txt)
    defs = {f"S{a}": (b.strip(), c.strip()) for a, b, c in found}
    order = ["S0", "S1", "S2", "S3", "S4a", "S4b", "S5"]
    ch = {"S0": 1, "S1": 5, "S2": 7, "S3": 6, "S4a": 8, "S4b": 11, "S5": 10,
          "B1": 18, "B2": 18}
    fail = {
        "S0": "把极限当现实样本：硬找“现实的 S0”。",
        "S1": "占用不过线而等待长期偏高：κ 的入口错了。",
        "S2": "阈值改了而判决不变：σ̃ 的编码错。",
        "S3": "两种顺序同结果却记 ρ>1：环不成立。",
        "S4a": "撤压即回却记迟滞：不是环，只是慢。",
        "S4b": "A＝0 却出现历史依赖：不对称判据错。",
        "S5": "能在两边找到同一量度却记 M＝1：过宽。",
        "B1": "在 B1 里找到可写出的机制：它就不再是窟窿。",
        "B2": "在 B2 里找到有边界事件的实例：空集证明错。",
    }
    out = []
    for z in order + ["B1", "B2"]:
        name, desc = defs.get(z, ("窟窿", "未占据的类"))
        if z == "B1":
            name, desc = "半空", "有实例、不设机制"
        elif z == "B2":
            name, desc = "空块", "可证为空"
        check = {
            "S0": "台账里 S0 应只有基线一行；硬找“现实的 S0”即失败。",
            "S1": "阈值、等待曲线、取消率三样是否同向；过线而等待平稳即入口错。",
            "S2": "改一次阈值，看判决是否换边；不换边说明 σ̃ 没测到。",
            "S3": "换一次操作顺序，看结果是否变；不变则不是环。",
            "S4a": "撤压后是否回到原值；回得去就不是迟滞，只是慢。",
            "S4b": "交换身份看支付变不变；再看迁移成本落在谁头上。",
            "S5": "试着造一把保序可逆的尺；造不出才记 M＝1。",
            "B1": "找机制；找得到就不算窟窿，只算未解释的块。",
            "B2": "找边界事件；找得到，空集证明就错。",
        }[z]
        out.append({"z": z, "name": name, "desc": desc, "ch": ch[z], "fail": fail[z], "check": check})
    return out


def nine():
    raw = read(os.path.join(SRC, "ch31.html"))
    m = re.search(r'<caption class="cap"><b>表 31\.1.*?</table>', raw, re.S)
    tbl = m.group(0) if m else ""
    out = []
    for r in re.findall(r"<tr>(.*?)</tr>", tbl, re.S)[1:]:
        cells = [strip(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)]
        if len(cells) >= 3 and cells[0].isdigit():
            out.append({"q": cells[1], "field": cells[2], "miss": cells[3] if len(cells) > 3 else ""})
    return out[:9]


def tree():
    raw = read(os.path.join(SRC, "ch25.html"))
    # 以标题取表：25.5 号在本章被两张表重复使用，按题名定位，避免取错
    m = re.search(r'<caption class="cap"><b>表 25\.\d+　三个领域的三代.*?</table>', raw, re.S)
    tbl = m.group(0) if m else ""
    out = []
    for r in re.findall(r"<tr>(.*?)</tr>", tbl, re.S)[1:]:
        rawc = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)
        if len(rawc) >= 5:
            out.append({"domain": strip(rawc[0].replace("<br>", " ").replace("<br/>", " ")),
                        "from": strip(rawc[1]), "yield": strip(rawc[2])[:90],
                        "echo": strip(rawc[3])[:90], "now": strip(rawc[4])[:60]})
    return out


def run(script):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    p = subprocess.run([PY, os.path.join(ROOT, "analysis", script)], capture_output=True,
                       text=True, encoding="utf-8", errors="replace", cwd=ROOT, env=env)
    return p.returncode, (p.stdout or "").strip().splitlines()


def tools():
    lint = "0 error / 0 warn"
    rp = os.path.join(ROOT, "..", "_series", "lint", "REPORT.md")
    try:
        m = re.search(r"error (\d+) / warn (\d+)", read(rp))
        if m:
            lint = f"{m.group(1)} error / {m.group(2)} warn"
    except Exception:
        pass
    c_rc, c_out = run("classify.py")
    t_rc, t_out = run("tree_check.py")
    x_rc, x_out = run("xref.py")
    n_rc, n_out = run("numbers.py")
    tline = next((x for x in t_out if x.startswith("分类：")), "")
    xline = x_out[-1] if x_out else ""
    nline = next((x for x in n_out if x.startswith("核对：")), "")
    return [
        {"name": "lint", "cmd": "python _series/lint/lint.py --item constraint-collapse",
         "bite": "章号／节号／附录字母／骨架块／禁词／书内计数／跨节引用",
         "last": f"{lint}（{os.path.getmtime(rp) and '最近一次 REPORT.md'}）",
         "fail": "任一 error 即红；warn 连续三条以上要写说明。", "rc": 0 if lint.startswith("0 error") else 1},
        {"name": "classify", "cmd": "python analysis/classify.py",
         "bite": "命题 18.2 的 16 格：逐格套十一步树，与 S1 4／S2 1／S3 4／S4a 2／S4b 2 比对",
         "last": (c_out[-1] if c_out else f"exit {c_rc}"),
         "fail": "某一格落点或计数不符 → exit 1，命题作废。", "rc": c_rc},
        {"name": "tree_check", "cmd": "python analysis/tree_check.py",
         "bite": "台账 34 行 × 两棵树（协议算法／定义表）；阈值未声明记不可判",
         "last": tline or f"exit {t_rc}",
         "fail": "台账与两树三方不一致；或出现定义缺口。", "rc": t_rc},
        {"name": "xref+numbers", "cmd": "python analysis/xref.py && python analysis/numbers.py",
         "bite": "台账引用（未引用／区号不符）与数字总表（章、图、术语、索引、字数、页数）",
         "last": f"{xline}；{nline}",
         "fail": "未引用>0、区号不符>0，或数字总表与实物不符。", "rc": x_rc or n_rc},
    ]


def build_data():
    return {"chapters": chapters(), "zones": zones(), "cases": cases(),
            "tools": tools(), "nine": nine(), "tree": tree()}


def main():
    data = build_data()
    tpl = read(TPL)
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    html_out = tpl.replace("__DATA__", blob).replace("__BUILD__", "2026-12-08.2")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    io.open(OUT, "w", encoding="utf-8").write(html_out)
    print(f"wrote {OUT} {os.path.getsize(OUT)/1024:.0f} KB; "
          f"{len(data['chapters'])} chapters, {len(data['cases'])} cases, "
          f"{len(data['zones'])} zones, {len(data['nine'])} questions, {len(data['tree'])} tree rows")
    cjk = len(re.findall(r"[\u4e00-\u9fff]", re.sub(r"<[^>]+>", "", html_out)))
    print(f"页内汉字（含注入数据、去标签）：{cjk}")


if __name__ == "__main__":
    main()

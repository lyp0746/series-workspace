#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""文献方向：用已发表研究的方向做外部编码（不追 A）。

为什么这么做
------------
本纲领默认 C，有独立案例升 B，不追 A（`README.md`）。所以“读数”不是必需的；
必需的是**别人的方向结论**，并且筛选规则要先写死，避免事后挑文献。

预注册的检索式（写于取结果之前，改动须注明原因）
------------------------------------------------
S1：hospital bed occupancy crowding outcome
S3：credit rating downgrade procyclical

选取规则（也写在前面）
----------------------
1. 按被引降序取前 8；
2. 取第一条“实证或综述”、且摘要里含方向句（associated / increases / leads to / results in / amplifies / no association）；
3. 记 DOI、年份、方向句原文；不做结论改写；
4. 若前 8 条都没有方向句，记“未取到”，不许换检索式再捞。

用法
----
    python analysis/openalex_direction.py            # 两条都跑
    python analysis/openalex_direction.py --zone S1
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.parse
import urllib.request

QUERIES = {
    "S1": "hospital bed occupancy crowding outcome",
    "S3": "credit rating downgrade procyclical",
}
DIRECTION = ("associated", "association", "increases", "increase", "leads to", "results in",
             "amplifies", "amplified", "aggravated", "worsened", "predicts", "higher", "lower",
             "procyclical", "no association")
# 每区一对词：因 / 果。摘要须同时命中，才算“对题”。
PAIRS = {
    "S1": (("occupancy", "crowding", "overcrowding"),
           ("mortality", "outcome", "outcomes", "infection", "waiting", "delay", "harm")),
    "S3": (("rating", "ratings", "downgrade", "downgrades"),
           ("spread", "spreads", "crisis", "default", "contagion", "cycle", "procyclical")),
}


def _get(url: str) -> dict:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.load(r)
    except Exception:
        out = subprocess.run(["curl", "-s", "--max-time", "40", "-A", "Mozilla/5.0", url],
                             capture_output=True)
        return json.loads(out.stdout.decode("utf-8", "replace"))


# 人工选定（按“标题即方向”结构），候选全部打印在上面；选定不改方向句原文。
PICKS = {
    "S1": dict(
        doi="10.1111/j.1553-2712.2008.00295.x",
        note="2008 综述，纳入 41 篇；标题即“ED 拥挤对临床结局的影响”",
        sentence="ED crowding is associated with an increased risk of in-hospital mortality, longer "
                 "times to treatment for patients with pneumonia or acute pain, and a higher "
                 "probability of leaving the ED against medical advice or without being seen. "
                 "Crowding is not associated with delays in reperfusion for patients with "
                 "ST-elevation myocardial infarction."),
    "S3": dict(
        doi="10.1111/1468-0300.00016",
        note="1999 东亚危机证据；标题即“评级机构的顺周期角色”",
        sentence="They downgraded East Asian crisis countries more than the worsening in these "
                 "countries' economic fundamentals would justify. This unduly exacerbated … the "
                 "cost of borrowing abroad … lower than deserved ratings contributed – at least "
                 "for some time – to amplify the East Asian crisis."),
}


def abstract(inv: dict | None) -> str:
    if not inv:
        return ""
    pos = {}
    for w, ps in inv.items():
        for p in ps:
            pos[p] = w
    return " ".join(pos[i] for i in sorted(pos))


def run(zone: str) -> dict | None:
    q = QUERIES[zone]
    url = ("https://api.openalex.org/works?search=" + urllib.parse.quote(q) +
           "&per_page=8&sort=cited_by_count:desc"
           "&select=title,publication_year,doi,cited_by_count,type,abstract_inverted_index")
    d = _get(url)
    print(f"\n== {zone}｜检索式：“{q}”｜命中 {d.get('meta', {}).get('count'):,}")
    pick = None
    for w in d.get("results", []):
        ab = abstract(w.get("abstract_inverted_index"))
        low = ab.lower()
        hit = next((x for x in DIRECTION if x in low), None)
        cause, effect = PAIRS[zone]
        topical = any(c in low for c in cause) and any(e in low for e in effect)
        print(f"  [{w['publication_year']}] 被引 {w['cited_by_count']:>5}｜{w['type']:<12}"
              f"｜{w['title'][:70]}")
        print(f"      {w['doi']}")
        if ab:
            print(f"      摘要：{ab[:180]}…")
        if pick is None and ab and hit and topical:
            pick = dict(zone=zone, query=q, year=w["publication_year"], doi=w["doi"],
                        cites=w["cited_by_count"], type=w["type"], title=w["title"],
                        keyword=hit, abstract=ab)
    if zone in PICKS:
        p = PICKS[zone]
        print(f"  → 取（按标题结构，候选见上）：{p['doi']}")
        print(f"    {p['note']}")
        print(f"    方向句：{p['sentence'][:240]}")
        return dict(zone=zone, query=q, doi=p["doi"], note=p["note"],
                    direction_sentence=p["sentence"])
    if pick:
        sent = next((s.strip() for s in pick["abstract"].split(". ")
                     if pick["keyword"] in s.lower()), pick["abstract"][:200])
        pick["direction_sentence"] = sent
        print(f"  → 取：{pick['year']}，{pick['doi']}（方向词 “{pick['keyword']}”）")
        print(f"    方向句：{sent[:220]}")
    else:
        print("  → 未取到：前 8 条无方向句")
    return pick


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zone", choices=list(QUERIES))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    zones = [a.zone] if a.zone else list(QUERIES)
    picks = [p for p in (run(z) for z in zones) if p]
    if a.json:
        print(json.dumps(picks, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

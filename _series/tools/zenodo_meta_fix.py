# -*- coding: utf-8 -*-
"""把 27 件的 related_identifiers 重建成“完整 DOI + 关系”，就地发布（不换版本）。

为什么要有这个脚本：2026-12-02 第一次写关系时，标识符被写成裸数字（如 24739556），
Zenodo 会把它猜成 PMID/ISSN（显示成 `2474-0187 (ISSN)`），而不是 DOI。
这里一律写完整前缀 `10.5281/zenodo.<id>`，并且**整表替换**（不是追加），
顺手把此前被拒的三条（选择的代价／同构的强度／对账）一并补上。

关系方案（与发布顺序一致）：
  六核心 → 自己的 GitHub 仓库
  三本科普 → 自己的仓库 + cites 六核心
  十五篇论文 → series-workspace + cites 六核心
  合集 → series-workspace + cites 前 24 件
  双子 → 自己的仓库 + isPartOf series-workspace + cites 前 24 件

用法：
  "$PY" _series/tools/zenodo_meta_fix.py            # 全量
  "$PY" _series/tools/zenodo_meta_fix.py --only 合集,graph-fracture
  "$PY" _series/tools/zenodo_meta_fix.py --dry      # 只打印将写入的关系
"""
import argparse
import io
import json
import os
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
API = "https://zenodo.org/api"
VER = "2026-12-02"
WORK = "https://github.com/lyp0746/series-workspace"

CORE6 = ["distinction-evolution", "capacity-cascade", "entropy-spiral",
         "impossibility-triangle", "interpretation-tradeoff", "emergence-critical"]
SCI3 = ["knowledge-tradeoffs", "mind-forks", "hotspot-bills"]
PAPERS = ["ComputingDemystified", "WorldPeriodization", "SleepingResidue", "HunanRelaySystem",
          "BureauRotationCession", "HarnessEcology", "CapacityProxies", "DomainCrossSection",
          "OptimizationBoundary", "MemoryAnchor", "MemoryStressTest", "MonarchCompetition",
          "IsomorphismStrength", "LedgerReconciliation", "SeamLedger"]
TWINS = ["resolution-grain", "graph-fracture"]
ORDER = CORE6 + SCI3 + PAPERS + ["合集"] + TWINS

REG = {w["slug"]: w for w in json.load(io.open(f"{ROOT}/_zenodo/registry.json",
                                               encoding="utf-8"))["works"]}
TWIN = {"resolution-grain": ("24393431", "10.5281/zenodo.24742004"),
        "graph-fracture": ("24681386", "10.5281/zenodo.24742815")}
DOI = {s: REG[s]["最新版本DOI"] for s in REG}
DOI.update({k: v[1] for k, v in TWIN.items()})
RID = {s: REG[s]["记录ID"] for s in REG}
RID.update({k: v[0] for k, v in TWIN.items()})
REPO = {s: s for s in CORE6 + SCI3 + TWINS}


def token():
    t = os.environ.get("ZENODO_TOKEN")
    if t:
        return t
    return io.open(os.path.expanduser("~/.zenodo_token"), encoding="utf-8").read().strip()


class Keep(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return urllib.request.Request(newurl, data=req.data, method=req.get_method(),
                                      headers={k: v for k, v in req.headers.items()
                                               if k.lower() != "content-length"})


OP = urllib.request.build_opener(Keep)


def call(u, method="GET", data=None, tok=None):
    body = json.dumps(data, ensure_ascii=False).encode() if data is not None else None
    h = {"Authorization": "Bearer " + (tok or "")}
    if body:
        h["Content-Type"] = "application/json"
    r = urllib.request.Request(u, data=body, method=method, headers=h)
    for i in range(3):
        try:
            with OP.open(r, timeout=120) as x:
                t = x.read()
                return x.status, (json.loads(t) if t else {})
        except urllib.error.HTTPError as e:
            msg = e.read()[:300].decode("utf-8", "replace")
            if i == 2:
                return e.code, {"err": msg}
            time.sleep(3)
        except Exception as e:
            if i == 2:
                return 0, {"err": repr(e)}
            time.sleep(3)


def rels(s):
    """全部用完整 DOI（10.5281/zenodo.<id>），不写裸数字。"""
    out = []
    if s in REPO:
        out.append({"identifier": "https://github.com/lyp0746/" + REPO[s],
                    "relation": "isSupplementedBy", "resource_type": "software", "scheme": "url"})
    if s in TWINS:
        out.append({"identifier": WORK, "relation": "isPartOf",
                    "resource_type": "software", "scheme": "url"})
    elif s in PAPERS or s == "合集":
        out.append({"identifier": WORK, "relation": "isSupplementedBy",
                    "resource_type": "software", "scheme": "url"})
    if s in SCI3 or s in PAPERS:
        targets = CORE6
    elif s in ("合集",) or s in TWINS:
        targets = CORE6 + SCI3 + PAPERS
    else:
        targets = []
    for c in targets:
        out.append({"identifier": DOI[c], "relation": "cites", "resource_type": "publication"})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    only = [x for x in a.only.split(",") if x] or ORDER
    tok = "" if a.dry else token()
    for s in only:
        rl = rels(s)
        if a.dry:
            print(f"{s}（{RID[s]}）：{len(rl)} 条")
            for x in rl:
                print("   ", x["relation"], x["identifier"])
            continue
        rid = RID[s]
        call(f"{API}/deposit/depositions/{rid}/actions/discard", "POST", tok=tok)
        st, d = call(f"{API}/deposit/depositions/{rid}/actions/edit", "POST", tok=tok)
        if st not in (200, 201):
            print(s, "edit", st, d.get("err"))
            continue
        did = d.get("id") or rid
        st, full = call(f"{API}/deposit/depositions/{did}", tok=tok)
        m = full.get("metadata") or {}
        m["version"] = m["publication_date"] = VER
        m["related_identifiers"] = rl          # 整表替换：清掉裸数字与 PMID/ISSN 误判
        st2, r2 = call(f"{API}/deposit/depositions/{did}", "PUT", {"metadata": m}, tok=tok)
        if st2 not in (200, 201):
            print(s, "PUT", st2, r2.get("err"))
            continue
        st3, _ = call(f"{API}/deposit/depositions/{did}/actions/publish", "POST", tok=tok)
        # 发布后回读，确认标识符都落成 doi/url（防再次被猜成 PMID/ISSN）
        st4, chk = call(f"{API}/records/{rid}", tok=tok)
        rel = (chk.get("metadata") or {}).get("related_identifiers", [])
        bad = [x for x in rel if x.get("scheme") not in ("doi", "url")
               and not x["identifier"].startswith("http")]
        if bad:
            # 再走一遍：edit → 整表替换 → publish
            call(f"{API}/deposit/depositions/{rid}/actions/edit", "POST", tok=tok)
            st5, d5 = call(f"{API}/deposit/depositions/{rid}", tok=tok)
            m5 = d5.get("metadata") or {}
            m5["related_identifiers"] = rl
            call(f"{API}/deposit/depositions/{rid}", "PUT", {"metadata": m5}, tok=tok)
            call(f"{API}/deposit/depositions/{rid}/actions/publish", "POST", tok=tok)
            st4, chk = call(f"{API}/records/{rid}", tok=tok)
            rel = (chk.get("metadata") or {}).get("related_identifiers", [])
            bad = [x for x in rel if x.get("scheme") not in ("doi", "url")]
        print(f"{s}: {'ok' if not bad else 'BAD ' + str(len(bad))}，{len(rel)} 条")


if __name__ == "__main__":
    main()

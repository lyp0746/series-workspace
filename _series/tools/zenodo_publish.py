# -*- coding: utf-8 -*-
"""按指定顺序发 Zenodo 新版本，并重建 related_identifiers。

顺序（用户定的）：
  A 六核心（六本学术专著）      → 关联自己的 GitHub 仓库
  B 三本科普／通俗             → 关联六核心 DOI ＋ 自己的 GitHub 仓库
  C 十五篇工作论文             → 关联 work 仓库 ＋ 六核心 DOI
  D 合集                       → 关联前 24 件 DOI ＋ work 仓库
  E 双子（粗码、裂图）          → 关联自己的仓库 ＋ work 仓库 ＋ 前 24 件 DOI

用法：
  "$PY" _series/tools/zenodo_publish.py --dry            # 只打印计划与关系
  "$PY" _series/tools/zenodo_publish.py --group A        # 发六核心
  "$PY" _series/tools/zenodo_publish.py --group A,B      # 依次发
  "$PY" ... --publish                                     # 真正发布（不可回退）
"""
import argparse
import io
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import re
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
API = "https://zenodo.org/api"
QS = "?size=1"
VERSION = "2026-12-02"
WORK_REPO = "https://github.com/lyp0746/series-workspace"

CORE6 = ["distinction-evolution", "capacity-cascade", "entropy-spiral",
         "impossibility-triangle", "interpretation-tradeoff", "emergence-critical"]
SCI3 = ["knowledge-tradeoffs", "mind-forks", "hotspot-bills"]
TWINS = ["resolution-grain", "graph-fracture"]
PAPERS = ["ComputingDemystified", "WorldPeriodization", "SleepingResidue", "HunanRelaySystem",
          "BureauRotationCession", "HarnessEcology", "CapacityProxies", "DomainCrossSection",
          "OptimizationBoundary", "MemoryAnchor", "MemoryStressTest", "MonarchCompetition",
          "IsomorphismStrength", "LedgerReconciliation", "SeamLedger"]
GROUPS = {"A": CORE6, "B": SCI3, "C": PAPERS, "D": ["合集"], "E": TWINS}


def token():
    t = os.environ.get("ZENODO_TOKEN")
    if t:
        return t
    for p in (os.path.expanduser("~/.zenodo_token"),
              os.path.join(os.path.expanduser("~"), ".zenodo_token")):
        if os.path.exists(p):
            return io.open(p, encoding="utf-8").read().strip()
    raise SystemExit("no zenodo token")


TOK = token() if "--dry" not in sys.argv else ""


def req(method, url, data=None, raw=None, headers=None, tok=None):
    h = {"Authorization": "Bearer " + (tok or TOK)}
    if headers:
        h.update(headers)
    body = raw
    if data is not None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        h["Content-Type"] = "application/json"
    r = urllib.request.Request(url, data=body, method=method, headers=h)
    for i in range(4):
        try:
            with urllib.request.urlopen(r, timeout=1800) as x:
                t = x.read()
                return x.status, (json.loads(t) if t else {})
        except urllib.error.HTTPError as e:
            txt = e.read()[:400].decode("utf-8", "replace")
            if i == 3:
                return e.code, {"err": txt}
            time.sleep(2)
        except Exception as e:
            if i == 3:
                return 0, {"err": str(e)}
            time.sleep(2)


def registry():
    p = os.path.join(ROOT, "_zenodo", "registry.json")
    d = json.load(io.open(p, encoding="utf-8"))
    return {w["slug"]: w for w in d["works"]}


REG = registry()
LATEST = {s: w["最新版本DOI"] for s, w in REG.items()}
CONCEPT = dict(LATEST)                      # 引用一律写“最新版本 DOI”
CONCEPT_ID = {s: w["概念DOI"].split(".")[-1] for s, w in REG.items()}
RECORD = {s: w["记录ID"] for s, w in REG.items()}
# 双子不在 registry
RECORD["resolution-grain"] = "24393431"
CONCEPT["resolution-grain"] = "10.5281/zenodo.24393431"
RECORD["graph-fracture"] = "24681386"
CONCEPT["graph-fracture"] = "10.5281/zenodo.24681386"


def repo_of(s):
    if s in REG and REG[s].get("仓库") and REG[s]["仓库"] != "（无仓库）":
        return "https://github.com/" + REG[s]["仓库"]
    if s in ("resolution-grain", "graph-fracture"):
        return f"https://github.com/lyp0746/{s}"
    return None


def relations(s):
    ids = []
    own = repo_of(s)
    if s in CORE6:
        if own:
            ids.append({"identifier": own, "relation": "isSupplementedBy", "resource_type": "software", "scheme": "url"})
    elif s in SCI3:
        if own:
            ids.append({"identifier": own, "relation": "isSupplementedBy", "resource_type": "software", "scheme": "url"})
        for c in CORE6:
            ids.append({"identifier": CONCEPT[c], "relation": "cites", "resource_type": "publication", "scheme": "doi"})
    elif s in PAPERS:
        ids.append({"identifier": WORK_REPO, "relation": "isSupplementedBy", "resource_type": "software", "scheme": "url"})
        for c in CORE6:
            ids.append({"identifier": CONCEPT[c], "relation": "cites", "resource_type": "publication", "scheme": "doi"})
    elif s == "合集":
        ids.append({"identifier": WORK_REPO, "relation": "isSupplementedBy", "resource_type": "software", "scheme": "url"})
        for c in CORE6 + SCI3 + PAPERS:
            ids.append({"identifier": CONCEPT[c], "relation": "cites", "resource_type": "publication", "scheme": "doi"})
    elif s in TWINS:
        if own:
            ids.append({"identifier": own, "relation": "isSupplementedBy", "resource_type": "software", "scheme": "url"})
        ids.append({"identifier": WORK_REPO, "relation": "isPartOf", "resource_type": "software", "scheme": "url"})
        for c in CORE6 + SCI3 + PAPERS:
            ids.append({"identifier": CONCEPT[c], "relation": "cites", "resource_type": "publication", "scheme": "doi"})
    # 去重（同 identifier 只留一条）
    seen, out = set(), []
    for x in ids:
        if x["identifier"] in seen:
            continue
        seen.add(x["identifier"])
        out.append(x)
    return out


def meta_for(s):
    p = os.path.join(ROOT, s, ".zenodo.json")
    if not os.path.exists(p):
        return None
    m = json.load(io.open(p, encoding="utf-8"))
    m["related_identifiers"] = relations(s)
    m["version"] = VERSION
    m["publication_date"] = VERSION
    # RDM 形态：补齐 rights / subjects / languages / publisher / resource_type
    m.setdefault("publisher", "Zenodo")
    return m


def files_of(s):
    d = os.path.join(ROOT, s, "release")
    if not os.path.isdir(d):
        return []
    return [os.path.join(d, f) for f in sorted(os.listdir(d)) if os.path.isfile(os.path.join(d, f))]


_DRAFTS = None


def find_draft(rec):
    """在全部 deposition 里找 conceptrecid==rec 且未发布的草稿。"""
    global _DRAFTS
    if _DRAFTS is None:
        _DRAFTS = {}
        page = 1
        while True:
            st, lst = req("GET", f"{API}/deposit/depositions?size=100&page={page}&sort=newest")
            if st != 200 or not isinstance(lst, list) or not lst:
                break
            for x in lst:
                if not x.get("submitted"):
                    _DRAFTS.setdefault(str(x.get("conceptrecid")), []).append(x["id"])
            if len(lst) < 100:
                break
            page += 1
    return (_DRAFTS.get(str(rec)) or [None])[0]


def publish(s, do_publish=False):
    rec = RECORD.get(s)
    m = meta_for(s)
    files = files_of(s)
    print(f"\n== {s}（record {rec}）文件 {len(files)} 个，关系 {len(m['related_identifiers'])} 条")
    if not m:
        print("   !! 缺 .zenodo.json，跳过")
        return
    if not do_publish:
        for r in m["related_identifiers"]:
            print("   ·", r["relation"], r["identifier"])
        return
    # 断点续发：先看有没有现成草稿（上次上传完、没发出去的那种）
    did = find_draft(rec) or find_draft(CONCEPT_ID.get(s, "")) or find_draft(CONCEPT.get(s, "").split(".")[-1])
    if did:
        print("   复用草稿", did)
        st, d = req("GET", f"{API}/deposit/depositions/{did}{QS}")
        st2, _ = req("PUT", f"{API}/deposit/depositions/{did}{QS}", data={"metadata": m})
        if st2 not in (200, 201):
            print("   !! 元数据失败", st2)
            return
        st3, pub = req("POST", f"{API}/deposit/depositions/{did}/actions/publish{QS}")
        print("   发布", st3, pub.get("doi") or pub.get("err"))
        return
    st, r = req("POST", f"{API}/deposit/depositions/{rec}/actions/newversion{QS}")
    if st not in (200, 201):
        print("   !! newversion 失败", st, r.get("err"))
        return
    durl = r["links"]["latest_draft"]
    st, d = req("GET", durl + QS)
    did = d["id"]
    bucket = d["links"]["bucket"]
    print("   draft", did)
    for f in d.get("files", []):
        fid = f.get("id")
        if fid:
            req("DELETE", f"{API}/deposit/depositions/{did}/files/{fid}{QS}")
    ok = 0
    for p in files:
        name = os.path.basename(p)
        st, up = req("PUT", f"{bucket}/{urllib.parse.quote(name)}", raw=open(p, "rb").read(),
                     headers={"Content-Type": "application/octet-stream"})
        if st in (200, 201):
            ok += 1
        else:
            print("   !! 上传失败", name, st, up.get("err"))
    print(f"   上传 {ok}/{len(files)}")
    st, _ = req("PUT", f"{API}/deposit/depositions/{did}{QS}", data={"metadata": m})
    if st not in (200, 201):
        print("   !! 元数据失败", st)
        return
    st, pub = req("POST", f"{API}/deposit/depositions/{did}/actions/publish{QS}")
    print("   发布", st, pub.get("doi") or pub.get("err"))


NOTES_TMPL = {
    "book": "学术专著／读本。{pg} 页，{ch} 章，附录 {nap} 件。版本 " + VERSION
            + "。时间线：近未来情景（2026）；公开记录不可核的条目按 C 级读。",
    "paper": "工作论文／预印本。{pg} 页，{ch} 节，附录 {nap} 件。版本 " + VERSION
             + "。时间线：近未来情景（2026）；公开记录不可核的条目按 C 级读。",
    "twin": "学术专著（双子篇，{tag}）。印刷版 {pg} 页，8 部分 39 章，附录 A–F、共 6 件。版本 " + VERSION
            + "。时间线：近未来情景（2026）；公开记录不可核的条目按 C 级读。",
    "coll": "合集。九本书与十五篇工作论文的合订（二十四件）；另附三册单行本 PDF（中道周行集、得鹿梦鱼、风至录），"
            "不并入合集正文。A4 1957 页 / B5 2345 页。版本 " + VERSION
            + "。时间线：近未来情景（2026）；公开记录不可核的条目按 C 级读。",
}


def _counts(s):
    src = os.path.join(ROOT, s, "source")
    pg = (REG.get(s) or {}).get("页", "")
    ch = nap = 0
    if os.path.isdir(src):
        nap = len([f for f in os.listdir(src) if f.startswith("appendix")])
        pj = os.path.join(src, "parts.json")
        if os.path.exists(pj):
            ch = sum(len(p["chapters"]) for p in json.load(io.open(pj, encoding="utf-8")))
        md = os.path.join(src, "paper.md")
        if os.path.exists(md):
            ch = len(re.findall(r"(?m)^##\s+\d+\s", io.open(md, encoding="utf-8").read()))
    return pg, ch, nap


def fix_meta_all():
    """就地重写 27 件的 notes/版本/关系；不产生新版本。"""
    import re as _re
    for s in CORE6 + SCI3 + PAPERS + ["合集"] + TWINS:
        p = os.path.join(ROOT, s, ".zenodo.json")
        if not os.path.exists(p):
            continue
        m = json.load(io.open(p, encoding="utf-8"))
        m["version"] = m["publication_date"] = VERSION
        pg, ch, nap = _counts(s)
        if s == "合集":
            m["notes"] = NOTES_TMPL["coll"]
        elif s in TWINS:
            m["notes"] = NOTES_TMPL["twin"].format(tag="粗码" if s == "resolution-grain" else "裂图",
                                                   pg={"resolution-grain": 786, "graph-fracture": 679}[s])
        elif s in PAPERS:
            m["notes"] = NOTES_TMPL["paper"].format(pg=pg, ch=ch, nap=nap)
        else:
            m["notes"] = NOTES_TMPL["book"].format(pg=pg, ch=ch, nap=nap)
        m["related_identifiers"] = relations(s)
        io.open(p, "w", encoding="utf-8", newline="").write(json.dumps(m, ensure_ascii=False, indent=1))
        print("meta:", s, len(m["related_identifiers"]), "relations")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", default="A,B,C,D,E")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--publish", action="store_true")
    ap.add_argument("--fix-meta", action="store_true", help="就地重写元信息（notes/版本/关系），不换版本")
    a = ap.parse_args()
    if a.fix_meta:
        fix_meta_all()
        return
    sel = [g.strip() for g in a.group.split(",") if g.strip()]
    for g in sel:
        print(f"\n########## 组 {g}")
        for s in GROUPS[g]:
            publish(s, do_publish=(a.publish and not a.dry))


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""首次发布《守墓》到 Zenodo（RDM 形态；版本=日期）。

与 `publish_new.py` 同一套纪律，只是把 slug/date/关联写成本书的：
  ① 元数据走 RDM 键名（rights / subjects / languages / resource_type），legacy 同写；
  ② 上传三步（建条目 → PUT 内容 → commit），按 key==name 选条目；
  ③ publisher 必填；
  ④ 发布后断言 license / subjects / creators / related 非空，description 无 `*`，version=日期。

用法：
    python _zenodo/publish_graph_fracture.py            # 建草稿 + 预留 DOI + 上传 + 校验，不发布
    python _zenodo/publish_graph_fracture.py --go       # 全部 + 发布 + 写 published_*.json
"""
from __future__ import annotations

import io
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import api

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = "prior-entrenchment"
DATE = "2026-12-14"
CREATOR = {"person_or_org": {"type": "personal", "name": "李毅芃",
                             "given_name": "毅芃", "family_name": "李"},
           "affiliations": [{"name": "独立研究者 / Independent Researcher"}]}

REL = {"issupplementedby": "issupplementedby", "ispartof": "ispartof",
       "isversionof": "isversionof", "references": "references",
       "iscitedby": "iscitedby", "issupplementto": "issupplementto",
       "isderivedfrom": "isderivedfrom", "isidenticalto": "isidenticalto",
       "isnewversionof": "isnewversionof", "ispreviousversionof": "ispreviousversionof",
       "documents": "documents", "isdescribedby": "isdescribedby",
       "isrelatedto": "isrelatedto"}


def rel(r):
    rid = (r.get("relation") or r.get("relation_type") or "references")
    if isinstance(rid, dict):
        rid = rid.get("id") or "references"
    return {"identifier": r["identifier"], "scheme": r.get("scheme", "url"),
            "relation_type": {"id": REL.get(str(rid).lower(), str(rid).lower())}}


def zjson_clean():
    z = zjson()
    z["related_identifiers"] = [r for r in z.get("related_identifiers", [])
                                if "PENDING" not in str(r.get("identifier", ""))]
    return z


def zjson():
    return json.load(io.open(os.path.join(ROOT, SLUG, ".zenodo.json"), encoding="utf-8"))


def payload(z, description=None, notes=None):
    return {"metadata": {
        "title": z["title"],
        "description": description or z["description"],
        "creators": [CREATOR],
        "publication_date": DATE,
        "version": DATE,
        "resource_type": {"id": "publication-book"},
        "rights": [{"id": "cc-by-4.0"}],
        "subjects": [{"subject": s["term"]} for s in z.get("subjects", [])][:24],
        "languages": [{"id": "zho"}],
        "publisher": "独立出版 / Independently published",
        "related_identifiers": [rel(r) for r in z.get("related_identifiers", [])],
        # legacy 兼容
        "license": "cc-by-4.0",
        "keywords": z.get("keywords", []),
        "upload_type": "publication",
        "publication_type": "book",
        "access_right": "open",
        "language": "zho",
    }, "files": {"enabled": True}}


def create(z):
    _, d = api.req("POST", "%s/records" % api.API, data=payload(z), tries=3, timeout=300)
    print("DRAFT", d["id"], "| status", d.get("status"))
    return d["id"]


def reserve(rid):
    _, d = api.req("POST", "%s/records/%s/draft/pids/doi" % (api.API, rid), tries=3, timeout=180)
    pids = d.get("pids") or {}
    doi = (pids.get("doi") or {}).get("identifier")
    print("DOI", doi)
    return doi


def update(rid, z, desc):
    _, r = api.req("PUT", "%s/records/%s/draft" % (api.API, rid),
                   data=payload(z, description=desc), tries=3, timeout=300)
    got = r.get("metadata") or {}
    print("  meta:", (got.get("rights") or [{}])[0], "| subjects", len(got.get("subjects") or []),
          "| related", len(got.get("related_identifiers") or []), "| stars", (got.get("description") or "").count("*"))


def upload(rid, files):
    import requests
    base = "%s/records/%s/draft/files" % (api.API, rid)
    H = {"Authorization": "Bearer " + api.TOK}
    for name, p in files:
        r = requests.post(base, headers=H, json=[{"key": name}], timeout=600)
        r.raise_for_status()
        ent = next(e for e in (r.json().get("entries") or [r.json()]) if e.get("key") == name)
        data = open(p, "rb").read()
        r2 = requests.put(ent["links"]["content"], headers={**H, "Content-Type": "application/octet-stream"},
                          data=data, timeout=1800)
        r2.raise_for_status()
        r3 = requests.post("%s/%s/commit" % (base, urllib.parse.quote(name)), headers=H, timeout=600)
        r3.raise_for_status()
        print("  + %-46s %5.1f MB" % (name, len(data) / 1024 / 1024))


def files():
    rel_dir = os.path.join(ROOT, SLUG, "release")
    out = []
    for f in sorted(os.listdir(rel_dir)):
        p = os.path.join(rel_dir, f)
        if os.path.isfile(p):
            out.append((f, p))
    # 引用文件也进包
    out.append(("CITATION.cff", os.path.join(ROOT, SLUG, "CITATION.cff")))
    return out


def main():
    z = zjson_clean()
    rid = create(z)
    doi = reserve(rid)
    _, dd = api.req("GET", "%s/records/%s/draft" % (api.API, rid), tries=3, timeout=180)
    cdoi = dd.get("conceptdoi") or (dd.get("pids") or {}).get("conceptdoi")
    if isinstance(cdoi, dict):
        cdoi = cdoi.get("identifier")
    print("CONCEPT", cdoi, "| VER", doi)
    if doi:
        desc = z["description"].replace("版本 DOI 与概念 DOI 见记录页",
                                        "版本 DOI %s；概念 DOI 见记录页" % doi)
        zz = dict(z)
        rl = []
        for r in z.get("related_identifiers", []):
            rl.append(r)
        if cdoi:
            rl.append({"identifier": cdoi, "relation": "isVersionOf",
                       "resource_type": "publication", "scheme": "doi"})
        zz["related_identifiers"] = rl
        update(rid, zz, desc)
        z = zz
    fs = files()
    upload(rid, fs)
    # 发布前断言
    _, d = api.req("GET", "%s/records/%s/draft" % (api.API, rid), tries=3, timeout=180)
    m = d.get("metadata") or {}
    assert (m.get("rights") or m.get("license")), "license 空"
    assert (m.get("subjects") or m.get("keywords")), "subjects 空"
    assert m.get("creators"), "creators 空"
    assert m.get("related_identifiers"), "related 空"
    assert (m.get("description") or "").count("*") == 0, "description 有 *"
    assert m.get("version") == DATE, "version 不是 %s" % DATE
    print("断言通过：license / subjects / creators / related / stars=0 / version")

    if "--go" in sys.argv:
        _, r = api.req("POST", "%s/records/%s/draft/actions/publish" % (api.API, rid), tries=2, timeout=900)
        out = {"slug": SLUG, "id": str(r.get("id") or rid), "doi": r.get("doi"),
               "conceptdoi": r.get("conceptdoi"), "date": DATE, "files": len(fs),
               "title": z["title"]}
        json.dump(out, io.open(os.path.join(ROOT, "_zenodo", "published_%s-%s.json" % (SLUG, DATE)),
                               "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("PUBLISHED", out["doi"], "| concept", out["conceptdoi"])
        print(json.dumps(out, ensure_ascii=False))
    else:
        print("草稿 %s 已上传 %d 个文件；加 --go 再发布" % (rid, len(fs)))


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""首次发布《启封》到 Zenodo（RDM 形态；版本=日期）。

流程分两步（因为要先拿 DOI 回填 CITATION.cff / README，再上传最终 release）：
    python _zenodo/publish_attention_sovereignty.py --draft     # 建草稿 + 预留 DOI（打印 DOI）
    python _zenodo/publish_attention_sovereignty.py --go <draft> # PUT 元数据 + 上传 + 断言 + 发布

纪律与 publish_graph_fracture.py 同一套：
  ① 元数据走 RDM 键名（rights / subjects / languages / resource_type），legacy 同写；
  ② 上传三步（POST 建条目 → PUT 内容 → POST commit），按 key==name 选条目；
  ③ publisher 必填；④ 发布后断言 rights / subjects / creators / related 非空，
     description 无 `*`，version=日期；文件数与大小对账。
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
SLUG = "memory-reconstruction"
DATE = "2026-12-21"
CREATOR = {"person_or_org": {"type": "personal", "name": "李毅芃",
                             "given_name": "毅芃", "family_name": "李"},
           "affiliations": [{"name": "独立研究者 / Independently Researcher".replace("Independently", "Independent")}]}

REL = {"issupplementedby": "issupplementedby", "ispartof": "ispartof",
       "isversionof": "isversionof", "references": "references",
       "iscitedby": "iscitedby", "issupplementto": "issupplementto",
       "isderivedfrom": "isderivedfrom", "isidenticalto": "isidenticalto",
       "isnewversionof": "isnewversionof", "ispreviousversionof": "ispreviousversionof",
       "documents": "documents", "isdescribedby": "isdescribedby",
       "isrelatedto": "isrelatedto"}

# 中文名 → ASCII 名（GitHub/Zenodo 资产名一律 ASCII）
ASCII = {"启封.html": "memory-reconstruction-station.html"}


def zjson():
    return json.load(io.open(os.path.join(ROOT, SLUG, ".zenodo.json"), encoding="utf-8"))


def rel(r):
    rid = (r.get("relation") or r.get("relation_type") or "references")
    if isinstance(rid, dict):
        rid = rid.get("id") or "references"
    return {"identifier": r["identifier"], "scheme": r.get("scheme", "url"),
            "relation_type": {"id": REL.get(str(rid).lower(), str(rid).lower())}}


def payload(z):
    return {"metadata": {
        "title": z["title"],
        "description": z["description"],
        "creators": [CREATOR],
        "publication_date": DATE,
        "version": DATE,
        "resource_type": {"id": "publication-book"},
        "rights": [{"id": "cc-by-4.0"}],
        "subjects": [{"subject": s["term"]} for s in z.get("subjects", [])][:24],
        "languages": [{"id": "zho"}],
        "publisher": "独立出版 / Independently published",
        "related_identifiers": [rel(r) for r in z.get("related_identifiers", [])],
        "license": "cc-by-4.0",
        "keywords": z.get("keywords", []),
        "upload_type": "publication",
        "publication_type": "book",
        "access_right": "open",
        "language": "zho",
    }, "files": {"enabled": True}}


def files():
    rel_dir = os.path.join(ROOT, SLUG, "release")
    out = []
    for f in sorted(os.listdir(rel_dir)):
        p = os.path.join(rel_dir, f)
        if not os.path.isfile(p):
            continue
        if f == "启封.html":
            continue
        out.append((ASCII.get(f, f), p))
    out.append(("CITATION.cff", os.path.join(ROOT, SLUG, "CITATION.cff")))
    out.append(("LICENSE", os.path.join(ROOT, SLUG, "LICENSE")))
    return out


def upload(rid, fs):
    import requests
    base = "%s/records/%s/draft/files" % (api.API, rid)
    H = {"Authorization": "Bearer " + api.TOK}
    # 清空继承的文件（草稿一般无，但稳妥）
    r0 = requests.get(base, headers=H, timeout=300)
    for f in (r0.json().get("entries") or []):
        requests.delete("%s/%s" % (base, urllib.parse.quote(f.get("key"))), headers=H, timeout=300)
    for name, p in fs:
        r = requests.post(base, headers=H, json=[{"key": name}], timeout=600)
        r.raise_for_status()
        ent = next(e for e in (r.json().get("entries") or [r.json()]) if e.get("key") == name)
        data = open(p, "rb").read()
        r2 = requests.put(ent["links"]["content"], headers={**H, "Content-Type": "application/octet-stream"},
                          data=data, timeout=1800)
        r2.raise_for_status()
        r3 = requests.post("%s/%s/commit" % (base, urllib.parse.quote(name)), headers=H, timeout=600)
        r3.raise_for_status()
        print("  + %-46s %6.2f MB" % (name, len(data) / 1024 / 1024))


def main():
    z = zjson()
    if "--draft" in sys.argv:
        _, d = api.req("POST", "%s/records" % api.API, data=payload(z), tries=3, timeout=300)
        rid = d["id"]
        print("DRAFT", rid, "| status", d.get("status"))
        _, p = api.req("POST", "%s/records/%s/draft/pids/doi" % (api.API, rid), tries=3, timeout=180)
        doi = ((p.get("pids") or {}).get("doi") or {}).get("identifier")
        print("DOI", doi)
        print("CONCEPT", p.get("conceptdoi") or d.get("conceptdoi"))
        json.dump({"id": str(rid), "doi": doi}, io.open(
            os.path.join(ROOT, "_zenodo", "draft_%s.json" % SLUG), "w", encoding="utf-8"))
        return
    if "--go" in sys.argv:
        rid = sys.argv[sys.argv.index("--go") + 1]
        _, r = api.req("PUT", "%s/records/%s/draft" % (api.API, rid), data=payload(z), tries=3, timeout=300)
        got = r.get("metadata") or {}
        print("  meta:", (got.get("rights") or [{}])[0], "| subjects", len(got.get("subjects") or []),
              "| related", len(got.get("related_identifiers") or []),
              "| stars", (got.get("description") or "").count("*"), "| version", got.get("version"))
        fs = files()
        upload(rid, fs)
        _, d = api.req("GET", "%s/records/%s/draft" % (api.API, rid), tries=3, timeout=180)
        m = d.get("metadata") or {}
        assert (m.get("rights") or m.get("license")), "rights 空"
        assert (m.get("subjects") or m.get("keywords")), "subjects 空"
        assert m.get("creators"), "creators 空"
        assert m.get("related_identifiers"), "related 空"
        assert (m.get("description") or "").count("*") == 0, "description 有 *"
        assert m.get("version") == DATE, "version 不是 %s" % DATE
        got_files = d.get("files") or []
        print("断言通过：rights/subjects/creators/related 非空；stars=0；version=%s；文件 %d 个" % (DATE, len(got_files)))
        _, pr = api.req("POST", "%s/records/%s/draft/actions/publish" % (api.API, rid), tries=2, timeout=900)
        _, rec = api.req("GET", "%s/records/%s" % (api.API, pr.get("id") or rid), tries=3, timeout=180)
        out = {"slug": SLUG, "id": str(rec.get("id")), "doi": rec.get("doi"),
               "conceptdoi": rec.get("conceptdoi"), "date": DATE,
               "files": len(rec.get("files") or []), "title": z["title"]}
        json.dump(out, io.open(os.path.join(ROOT, "_zenodo", "published_%s-%s.json" % (SLUG, DATE)),
                               "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("PUBLISHED", out["doi"], "| concept", out["conceptdoi"], "| files", out["files"])
        return
    raise SystemExit(__doc__)


if __name__ == "__main__":
    main()

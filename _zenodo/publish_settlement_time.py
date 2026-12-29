# -*- coding: utf-8 -*-
"""首次发布《结算》到 Zenodo（RDM 形态；版本=日期 2026-12-29）。

两步（先拿 DOI 回填 CITATION/README/.zenodo.json，再上传最终 release 并发布）：
    python _zenodo/publish_settlement_time.py --draft
    python _zenodo/publish_settlement_time.py --go <draft_id>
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
SLUG = "settlement-time"
DATE = "2026-12-29"
CREATOR = {"person_or_org": {"type": "personal", "name": "李毅芃",
                             "given_name": "毅芃", "family_name": "李"},
           "affiliations": [{"name": "独立研究者 / Independent Researcher"}]}

REL = {"issupplementedby": "issupplementedby", "ispartof": "ispartof",
       "isversionof": "isversionof", "references": "references",
       "isnewversionof": "isnewversionof", "ispreviousversionof": "ispreviousversionof",
       "isderivedfrom": "isderivedfrom"}

ASCII = {"修订说明.md": "release-notes.md", "结算.html": "settlement-time-station.html"}


def zjson():
    return json.load(io.open(os.path.join(ROOT, SLUG, ".zenodo.json"), encoding="utf-8"))


def rel(r):
    rid = (r.get("relation") or r.get("relation_type") or "isrelatedto")
    if isinstance(rid, dict):
        rid = rid.get("id") or "isrelatedto"
    return {"identifier": r["identifier"], "scheme": r.get("scheme", "url"),
            "relation_type": {"id": REL.get(str(rid).lower(), "references")}}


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
        out.append((ASCII.get(f, f), p))
    out.append(("CITATION.cff", os.path.join(ROOT, SLUG, "CITATION.cff")))
    return out


def upload(rid, fs):
    import requests
    base = "%s/records/%s/draft/files" % (api.API, rid)
    H = {"Authorization": "Bearer " + api.TOK}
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
        json.dump({"id": str(rid), "doi": doi, "concept": p.get("conceptdoi") or d.get("conceptdoi")},
                  io.open(os.path.join(ROOT, "_zenodo", "draft_%s.json" % SLUG), "w", encoding="utf-8"))
        return
    if "--go" in sys.argv:
        rid = sys.argv[sys.argv.index("--go") + 1]
        _, r = api.req("PUT", "%s/records/%s/draft" % (api.API, rid), data=payload(z), tries=3, timeout=300)
        got = r.get("metadata") or {}
        print("  meta: rights", (got.get("rights") or [{}])[0], "| subjects", len(got.get("subjects") or []),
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

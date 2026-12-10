# -*- coding: utf-8 -*-
"""首次发布《隔验》到 Zenodo（RDM 形态；日期即版本）。

流程（照 publish_constraint_collapse.py 的纪律）：
  ① 建草稿（自动预留 DOI）→ ② 把 DOI 写进 CITATION.cff/README → ③ 上传 → ④ PUT 元数据
  → ⑤ 断言（rights/subjects/creators/related 非空；description 无 *；version=日期；标题 >60 且含 " / "）
  → ⑥ --go 才发布。

用法：
    "$PY" _zenodo/publish_validator_separation.py          # 建草稿 + 上传 + 元数据 + 断言，不发布
    "$PY" _zenodo/publish_validator_separation.py --go     # 全部 + 发布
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
SLUG = "ExternalVerification"
DATE = "2026-12-10"
CREATOR = {"person_or_org": {"type": "personal", "name": "李毅芃",
                             "given_name": "毅芃", "family_name": "李"},
           "affiliations": [{"name": "独立研究者 / Independent Researcher"}]}
REL = {"issupplementedby": "issupplementedby", "references": "references",
       "cites": "references", "ispartof": "ispartof", "isversionof": "isversionof"}


def rel(r):
    rid = r.get("relation") or "references"
    if isinstance(rid, dict):
        rid = rid.get("id") or "references"
    return {"identifier": r["identifier"], "scheme": r.get("scheme", "url"),
            "relation_type": {"id": REL.get(str(rid).lower(), "references")}}


def zjson():
    return json.load(io.open(os.path.join(ROOT, SLUG, ".zenodo.json"), encoding="utf-8"))


def payload(z, with_files=True):
    return {"metadata": {
        "title": z["title"],
        "description": z["description"],
        "creators": [CREATOR],
        "publication_date": DATE,
        "version": DATE,
        "resource_type": {"id": "publication", "subtype": "article"},
        "rights": [{"id": "cc-by-4.0"}],
        "subjects": [{"subject": s} for s in z.get("keywords", [])],
        "languages": [{"id": "zho"}],
        "publisher": "独立出版 / Independently published",
        "related_identifiers": [rel(r) for r in z.get("related_identifiers", [])],
        # legacy 兼容
        "license": "cc-by-4.0",
        "keywords": z.get("keywords", []),
        "upload_type": "publication",
        "publication_type": "preprint",
        "access_right": "open",
        "language": "zho",
    }, **({"files": {"enabled": True}} if with_files else {})}


def files():
    d = os.path.join(ROOT, SLUG, "release", "deposit")
    return [(f, os.path.join(d, f)) for f in sorted(os.listdir(d)) if os.path.isfile(os.path.join(d, f))]


def main():
    z = zjson()
    draft_file = os.path.join(ROOT, "_zenodo", "draft_%s.json" % SLUG)
    if os.path.exists(draft_file):
        rid = json.load(io.open(draft_file, encoding="utf-8"))["id"]
        print("复用草稿", rid)
    else:
        st, r = api.req("POST", "%s/records" % api.API, data=payload(z), tries=3, timeout=300)
        rid = r["id"]
        json.dump({"id": rid, "doi": r.get("doi"), "conceptdoi": r.get("conceptdoi")},
                  io.open(draft_file, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("新草稿", rid, "| DOI", r.get("doi"), "| concept", r.get("conceptdoi"))

    # 把 DOI 写进 CITATION.cff / README
    d = json.load(io.open(draft_file, encoding="utf-8"))
    if d.get("doi"):
        for rel_path, tag in (("CITATION.cff", "doi: "), ("README.md", None)):
            p = os.path.join(ROOT, SLUG, rel_path)
            s = io.open(p, encoding="utf-8").read()
            if d["doi"] not in s:
                if rel_path == "CITATION.cff":
                    s = s.replace("license: CC-BY-4.0", "doi: %s\nlicense: CC-BY-4.0" % d["doi"], 1)
                else:
                    s = s.replace("## 这是什么", "**DOI**：%s（概念 DOI %s）\n\n## 这是什么"
                                  % (d["doi"], d.get("conceptdoi")), 1)
                io.open(p, "w", encoding="utf-8", newline="\n").write(s)
                print("  DOI 写入", rel_path)

    # 元数据
    st, got = api.req("PUT", "%s/records/%s/draft" % (api.API, rid), data=payload(z), tries=3, timeout=300)
    m = got.get("metadata") or {}
    print("  meta: rights", (m.get("rights") or [{}])[0], "| subjects", len(m.get("subjects") or []),
          "| related", len(m.get("related_identifiers") or []), "| stars", (m.get("description") or "").count("*"))

    # 上传
    import requests
    base = "%s/records/%s/draft/files" % (api.API, rid)
    H = {"Authorization": "Bearer " + api.TOK}
    have = {e["key"] for e in ((api.req("GET", base, tries=2, timeout=120)[1] or {}).get("entries") or [])}
    for name, p in files():
        if name in have:
            print("  = 已存在", name); continue
        r = requests.post(base, headers=H, json=[{"key": name}], timeout=600); r.raise_for_status()
        ent = next(e for e in (r.json().get("entries") or [r.json()]) if e.get("key") == name)
        data = open(p, "rb").read()
        r2 = requests.put(ent["links"]["content"], headers={**H, "Content-Type": "application/octet-stream"},
                          data=data, timeout=1800); r2.raise_for_status()
        r3 = requests.post("%s/%s/commit" % (base, urllib.parse.quote(name)), headers=H, timeout=600)
        r3.raise_for_status()
        print("  + %-42s %5.1f MB" % (name, len(data) / 1024 / 1024))

    # 断言
    _, d2 = api.req("GET", "%s/records/%s/draft" % (api.API, rid), tries=3, timeout=180)
    mm = d2.get("metadata") or {}
    assert (mm.get("rights") or mm.get("license")), "license 空"
    assert (mm.get("subjects") or mm.get("keywords")), "subjects 空"
    assert mm.get("creators"), "creators 空"
    assert mm.get("related_identifiers"), "related 空"
    assert (mm.get("description") or "").count("*") == 0, "description 有 *"
    assert mm.get("version") == DATE, "version 不是 %s" % DATE
    assert " / " in (mm.get("title") or "") and len(mm.get("title") or "") > 60, "title 不合格"
    print("断言通过；草稿", rid, "DOI", d2.get("doi"))

    if "--go" in sys.argv:
        _, r = api.req("POST", "%s/records/%s/draft/actions/publish" % (api.API, rid), tries=2, timeout=900)
        out = {"slug": SLUG, "id": str(r.get("id") or rid), "doi": r.get("doi"),
               "conceptdoi": r.get("conceptdoi"), "date": DATE, "files": len(files()),
               "title": z["title"]}
        json.dump(out, io.open(os.path.join(ROOT, "_zenodo", "published_validator-separation-%s.json" % DATE),
                               "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("PUBLISHED", out["doi"], "| concept", out["conceptdoi"])
    else:
        print("加 --go 再发布")


if __name__ == "__main__":
    main()

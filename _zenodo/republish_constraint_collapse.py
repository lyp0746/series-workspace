# -*- coding: utf-8 -*-
"""《真空球》新版本（RDM 形态，version=2026-12-18；由 24977558 发，草稿 25246410）。

用法： python _zenodo/republish_constraint_collapse.py [--draft=25246410] [--go]
步骤：POST /api/records/24977558/versions（已建草稿 25246410，DOI 已预留 25246410）
      → 清空继承文件 → 上传 release/ 13 件 + CITATION.cff + LICENSE → PUT 元数据 → 断言 → 发布。"""
import io, json, os, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import api

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = "constraint-collapse"
V1_ID = "24977558"
DATE = "2026-12-18"
CREATOR = {"person_or_org": {"type": "personal", "name": "李毅芃",
                             "given_name": "毅芃", "family_name": "李"},
           "affiliations": [{"name": "独立研究者 / Independent Researcher"}]}
REL = {"issupplementedby": "issupplementedby", "ispartof": "ispartof",
       "isversionof": "isversionof", "references": "references",
       "iscitedby": "iscitedby", "issupplementto": "issupplementto",
       "isderivedfrom": "isderivedfrom", "isidenticalto": "isidenticalto",
       "isnewversionof": "isnewversionof", "ispreviousversionof": "ispreviousversionof",
       "documents": "documents", "isdescribedby": "isdescribedby",
       "isrelatedto": "isrelatedto", "cites": "references"}


def rel(r):
    rid = (r.get("relation") or r.get("relation_type") or "references")
    if isinstance(rid, dict):
        rid = rid.get("id") or "references"
    ident = r["identifier"]
    if ident.startswith("https://doi.org/"):
        ident = ident[len("https://doi.org/"):]
    return {"identifier": ident,
            "scheme": r.get("scheme") or ("doi" if ident.startswith("10.") else "url"),
            "relation_type": {"id": REL.get(str(rid).lower().replace("_", ""), "references")}}


def zjson():
    return json.load(io.open(os.path.join(ROOT, SLUG, ".zenodo.json"), encoding="utf-8"))


def payload(z):
    return {"metadata": {
        "title": z["title"],
        "description": z["description"],
        "creators": [CREATOR],
        "publication_date": DATE,
        "version": DATE,
        "resource_type": {"id": "publication-book"},
        "rights": [{"id": "cc-by-4.0"}],
        "subjects": [{"subject": s} for s in z.get("keywords", [])],
        "languages": [{"id": "zho"}, {"id": "eng"}],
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


def files():
    rel_dir = os.path.join(ROOT, SLUG, "release")
    out = [(f, os.path.join(rel_dir, f)) for f in sorted(os.listdir(rel_dir))
           if os.path.isfile(os.path.join(rel_dir, f))]
    out.append(("CITATION.cff", os.path.join(ROOT, SLUG, "CITATION.cff")))
    out.append(("LICENSE", os.path.join(ROOT, SLUG, "LICENSE")))
    return out


def _put_file(base, H, name, path, tries=5):
    import time, requests
    last = None
    for k in range(tries):
        try:
            r = requests.post(base, headers=H, json=[{"key": name}], timeout=600)
            r.raise_for_status()
            ent = next(e for e in (r.json().get("entries") or [r.json()]) if e.get("key") == name)
            data = open(path, "rb").read()
            r2 = requests.put(ent["links"]["content"],
                              headers={**H, "Content-Type": "application/octet-stream"},
                              data=data, timeout=3600)
            r2.raise_for_status()
            r3 = requests.post("%s/%s/commit" % (base, urllib.parse.quote(name)), headers=H, timeout=600)
            r3.raise_for_status()
            return len(data)
        except Exception as e:
            last = e
            print("     retry %d (%s): %s" % (k + 1, type(e).__name__, str(e)[:100]), flush=True)
            time.sleep(5 * (k + 1))
            try:
                requests.delete("%s/%s" % (base, urllib.parse.quote(name)), headers=H, timeout=300)
            except Exception:
                pass
    raise RuntimeError("upload failed %s: %s" % (name, last))


def main():
    import requests
    z = zjson()
    assert z["version"] == DATE, z.get("version")
    assert z["description"].count("*") == 0
    did = None
    for a in sys.argv:
        if a.startswith("--draft="):
            did = a.split("=", 1)[1]
    if not did:
        _, d = api.req("POST", "https://zenodo.org/api/records/%s/versions" % V1_ID, tries=2, timeout=180)
        did = d["id"]
        print("DRAFT", did, "| concept", d.get("conceptdoi"), flush=True)
    else:
        print("RESUME DRAFT", did, flush=True)
    base = "https://zenodo.org/api/records/%s/draft/files" % did
    H = {"Authorization": "Bearer " + api.TOK}
    r = requests.get(base, headers=H, timeout=300)
    for f in (r.json().get("entries") or []):
        requests.delete("%s/%s" % (base, urllib.parse.quote(f["key"])), headers=H, timeout=300)
        print("   -", f["key"], flush=True)
    fs = files()
    for name, p in fs:
        n = _put_file(base, H, name, p)
        print("  + %-46s %5.1f MB" % (name, n / 1024 / 1024), flush=True)
    _, rr = api.req("PUT", "https://zenodo.org/api/records/%s/draft" % did,
                    data=payload(z), tries=3, timeout=300)
    got = rr.get("metadata") or {}
    print("  meta:", (got.get("rights") or [{}])[0], "| subjects", len(got.get("subjects") or []),
          "| related", len(got.get("related_identifiers") or []),
          "| stars", (got.get("description") or "").count("*"), "| version", got.get("version"))
    m = got
    assert (m.get("rights") or m.get("license")), "license empty"
    assert m.get("subjects") or m.get("keywords"), "subjects empty"
    assert m.get("creators"), "creators empty"
    assert m.get("related_identifiers"), "related empty"
    assert (m.get("description") or "").count("*") == 0, "description has *"
    assert m.get("version") == DATE, "version wrong"
    assert " / " in (m.get("title") or "") and len(m.get("title") or "") > 60, "title wrong"
    print("断言通过：rights / subjects / creators / related / stars=0 / version=%s / title" % DATE)
    if "--go" in sys.argv:
        _, pub = api.req("POST", "https://zenodo.org/api/records/%s/draft/actions/publish" % did,
                         tries=2, timeout=900)
        out = {"slug": SLUG, "id": str(pub.get("id") or did), "doi": pub.get("doi"),
               "conceptdoi": pub.get("conceptdoi"), "date": DATE, "files": len(fs),
               "title": z["title"], "previous": V1_ID}
        json.dump(out, io.open(os.path.join(ROOT, "_zenodo", "published_%s-%s.json" % (SLUG, DATE)),
                               "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("PUBLISHED", out["doi"], "| concept", out["conceptdoi"], "| files", len(fs))
    else:
        print("草稿 %s 已上传 %d 个文件；加 --go 再发布" % (did, len(fs)))


if __name__ == "__main__":
    main()

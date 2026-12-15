# -*- coding: utf-8 -*-
"""真空球 2026-12-18 GitHub release：全仓只留一个 tag／一个 release，13 件 ASCII 资产。"""
import os, subprocess, sys
import requests

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GIT = os.environ.get("GIT_BIN", r"D:\Git\cmd\git.exe")
REPO = "lyp0746/constraint-collapse"
BOOK = "真空球"
DATE = "2026-12-18"
ASSETS = [
    ("release/constraint-collapse-print.pdf", "constraint-collapse-print.pdf"),
    ("release/constraint-collapse-ereader.pdf", "constraint-collapse-ereader.pdf"),
    ("release/constraint-collapse-ereader.html", "constraint-collapse-ereader.html"),
    ("release/constraint-collapse.html", "constraint-collapse.html"),
    ("release/constraint-collapse.md", "constraint-collapse.md"),
    ("release/constraint-collapse-markdown.zip", "constraint-collapse-markdown.zip"),
    ("release/constraint-collapse.epub", "constraint-collapse.epub"),
    ("release/constraint-collapse-station.html", "constraint-collapse-station.html"),
    ("release/constraint-collapse-cover.svg", "constraint-collapse-cover.svg"),
    ("release/README.md", "README.md"),
    ("release/MANIFEST.txt", "MANIFEST.txt"),
    ("release/SHA256SUMS", "SHA256SUMS"),
    ("release/RELEASE-NOTES.md", "RELEASE-NOTES.md"),
]


def get_token():
    out = subprocess.run([GIT, "credential", "fill"],
                         input="protocol=https\nhost=github.com\n\n",
                         capture_output=True, text=True,
                         env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    for line in out.stdout.splitlines():
        if line.startswith("password="):
            return line[len("password="):].strip()
    raise SystemExit("no token from git credential helper")


def api(tok, method, url, extra_headers=None, **kw):
    headers = {"Authorization": f"token {tok}",
               "Accept": "application/vnd.github+json",
               "User-Agent": "book-release"}
    if extra_headers:
        headers.update(extra_headers)
    return requests.request(method, url, headers=headers, timeout=900, **kw)


def main():
    tag = DATE
    base = f"https://api.github.com/repos/{REPO}"
    body = ("《真空球》2026-12-18 发布包。第 15 章增两节：15.11「A／N 的来源：对称破缺（假说，C）」"
            "（二十个实例的对照表、一条写死的否证线 15-A）与 15.12「方向性可干预」；"
            "附录 D 追加 F25。九条理想化、四轴、四开关、七区的名字未改。"
            "七部分 35 章；正文 241,162 汉字；印刷版 512 页 A4／电阅版 663 页 B5。"
            "读者资产 13 件（增 SHA256SUMS；不含 CHANGELOG、校对清单）。本仓只保留这一个 tag 与这一个 release。\n\n"
            "概念 DOI：10.5281/zenodo.24972266；本版版本 DOI：10.5281/zenodo.25246410。")
    tok = get_token()
    # 删掉其它 release（只留最新一个）
    for page in (1, 2):
        r = api(tok, "GET", f"{base}/releases", params={"per_page": 100, "page": page})
        if r.status_code != 200:
            break
        for rel in r.json():
            if rel.get("tag_name") != tag:
                d = api(tok, "DELETE", f"{base}/releases/{rel['id']}")
                print("[del release]", rel.get("tag_name"), d.status_code)
        if len(r.json()) < 100:
            break
    r = api(tok, "GET", f"{base}/releases/tags/{tag}")
    if r.status_code == 200:
        rel = r.json(); print("[reuse]", tag, rel["id"])
    else:
        rr = api(tok, "POST", f"{base}/releases", json={
            "tag_name": tag, "name": f"{BOOK}　{DATE}", "body": body,
            "draft": False, "prerelease": False})
        if rr.status_code not in (200, 201):
            raise SystemExit(f"create failed {rr.status_code} {rr.text[:300]}")
        rel = rr.json(); print("[new]", tag, rel["id"])
    have = {a["name"] for a in rel.get("assets", [])}
    for src, dst in ASSETS:
        p = os.path.join(HERE, src)
        if not os.path.exists(p):
            raise SystemExit("missing asset " + src)
        if dst in have:
            print("  [have]", dst); continue
        with open(p, "rb") as fh:
            up = api(tok, "POST",
                     f"https://uploads.github.com/repos/{REPO}/releases/{rel['id']}/assets",
                     params={"name": dst}, data=fh,
                     extra_headers={"Content-Type": "application/octet-stream"})
        print("  ", "ok" if up.status_code in (200, 201) else "FAIL", dst,
              "" if up.status_code in (200, 201) else f"{up.status_code} {up.text[:160]}")
    r2 = api(tok, "GET", f"{base}/releases/tags/{tag}")
    assets = r2.json().get("assets", [])
    print("assets:", len(assets))
    for a in assets:
        print("   -", a["name"], a["size"])


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""《结算》GitHub 收口：about（description/homepage/topics）、tag 2026-12-29、一个 release＋ASCII 资产。

用法：
  python _zenodo/github_release_settlement_time.py about
  python _zenodo/github_release_settlement_time.py release     # 先 git tag/push，再建 release 并上传
"""
import io, json, os, subprocess, sys, time
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "lyp0746/settlement-time"
SLUG = "settlement-time"
TAG = "2026-12-29"
DOI = "10.5281/zenodo.25764064"  # 占位，运行时覆盖
DOI = "10.5281/zenodo.25764093"
CONCEPT = "10.5281/zenodo.25764092"
GIT = os.environ.get("GIT_BIN", "git")
API = "https://api.github.com"
UPLOADS = "https://uploads.github.com"


def token():
    out = subprocess.run([GIT, "credential", "fill"], input="protocol=https\nhost=github.com\n\n",
                         capture_output=True, text=True, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    for line in out.stdout.splitlines():
        if line.startswith("password="):
            return line[len("password="):].strip()
    raise SystemExit("no github token from credential helper")


def api(tok, method, url, **kw):
    for i in range(4):
        r = requests.request(method, url, headers={"Authorization": "token " + tok, "Accept": "application/vnd.github+json"}, timeout=kw.pop("timeout", 300), **kw)
        if r.status_code in (429, 500, 502, 503, 504):
            print("  retry", r.status_code, url); time.sleep(4 * (i + 1)); continue
        if r.status_code >= 400:
            raise RuntimeError("HTTP %d %s %s\n%s" % (r.status_code, method, url, r.text[:500]))
        return r.json() if r.text.strip().startswith(("{", "[")) else r.text


def about(tok):
    body = {
        "description": "结算：主观时间的长度与厚度——低熵开放有限体的变分纲领 / Settlement: The Length and Thickness of Subjective Time: A Variational Program for Low-Entropy Open Finite Systems（研究纲领，C 级）",
        "homepage": "https://doi.org/" + DOI,
        "topics": ["research-program", "subjective-time", "variational", "entropy",
                   "cognitive-science", "complex-systems", "philosophy-of-time", "anchor-density"],
        "has_issues": True, "has_wiki": False, "has_discussions": False,
    }
    d = api(tok, "PATCH", f"{API}/repos/{REPO}", json=body)
    print("about:", d.get("description")[:60], "| homepage", d.get("homepage"), "| topics", d.get("topics"))


def assets():
    rel = os.path.join(ROOT, SLUG, "release")
    out = []
    for f in sorted(os.listdir(rel)):
        p = os.path.join(rel, f)
        if not os.path.isfile(p):
            continue
        name = "settlement-time-station.html" if f == "结算.html" else f
        if not all(ord(c) < 128 for c in name):
            raise SystemExit("非 ASCII 资产名: " + f)
        out.append((name, p))
    return out


def release(tok):
    sub = os.path.join(ROOT, SLUG)
    # tag（一个版本一个 tag；已存在则跳过）
    tags = subprocess.run([GIT, "-C", sub, "tag", "-l"], capture_output=True, text=True).stdout.split()
    if TAG not in tags:
        subprocess.run([GIT, "-C", sub, "tag", "-a", TAG, "-m", "结算 2026-12-29 首版（Zenodo DOI " + DOI + "）"], check=True)
    subprocess.run([GIT, "-C", sub, "push", "origin", TAG], check=False)
    body = io.open(os.path.join(sub, "docs", "RELEASE-NOTES.md"), encoding="utf-8").read()
    try:
        rel = api(tok, "POST", f"{API}/repos/{REPO}/releases",
                  json={"tag_name": TAG, "name": "2026-12-29 首版 · 结算", "body": body, "draft": False, "prerelease": False})
    except RuntimeError as e:
        if "already_exists" in str(e):
            rel = api(tok, "GET", f"{API}/repos/{REPO}/releases/tags/{TAG}")
        else:
            raise
    rid = rel["id"]
    cur = {a["name"]: a for a in rel.get("assets", [])}
    fs = assets()
    for name, p in fs:
        if name in cur:
            print("  = have", name); continue
        data = open(p, "rb").read()
        for i in range(4):
            r = requests.post(f"{UPLOADS}/repos/{REPO}/releases/{rid}/assets?name={name}",
                              headers={"Authorization": "token " + tok, "Content-Type": "application/octet-stream"}, data=data, timeout=1800)
            if r.status_code >= 500:
                print("  retry", r.status_code, name); time.sleep(5 * (i + 1)); continue
            if r.status_code >= 400:
                raise RuntimeError("HTTP %d %s\n%s" % (r.status_code, name, r.text[:300]))
            print("  + %-34s %6.2f MB" % (name, len(data) / 1024 / 1024)); break
    d = api(tok, "GET", f"{API}/repos/{REPO}/releases")
    t = api(tok, "GET", f"{API}/repos/{REPO}/tags")
    print("releases:", len(d), "| tags:", [x["name"] for x in t], "| assets:", len(d[0].get("assets", [])))
    print("release url:", d[0].get("html_url"))


if __name__ == "__main__":
    tok = token()
    if "about" in sys.argv:
        about(tok)
    if "release" in sys.argv:
        release(tok)

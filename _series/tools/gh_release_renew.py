# -*- coding: utf-8 -*-
"""gh_release_renew.py — 一个仓库一个 release、一个 tag（日期作 tag），旧的删掉、新的上传。

规则（AGENTS §7 / _series/BUILD.md §7）：
  · 一个版本一个 tag：tag = `<YYYY-MM-DD>`（合集仓沿用 `edition-<YYYY-MM-DD>`）；
  · 同名资产不能覆盖 → 先 DELETE release、再 DELETE tag ref，然后新建 release 并上传；
  · 资产名沿用上一次 release 的清单（不猜），逐个从本地 `release/`（或论文/单行本/合集）解析。

用法：
    "$PY" _series/tools/gh_release_renew.py --date 2026-12-23            # 全部 16 个仓库
    "$PY" _series/tools/gh_release_renew.py --date 2026-12-23 --only mind-forks
    "$PY" _series/tools/gh_release_renew.py --date 2026-12-23 --dry
"""
from __future__ import annotations

import argparse
import glob
import os
import subprocess
import sys
import time

import requests

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # D:/0_Article
GIT = os.environ.get("GIT_BIN", r"D:\Git\cmd\git.exe")
OWNER = "lyp0746"

# 仓库 → 本地目录（合集仓不叫 series-workspace 本地目录）
LOCAL = {"series-workspace": "合集"}
REPOS = [
    "knowledge-tradeoffs", "distinction-evolution", "capacity-cascade", "entropy-spiral",
    "impossibility-triangle", "interpretation-tradeoff", "emergence-critical", "mind-forks",
    "attention-sovereignty", "hotspot-bills", "graph-fracture", "resolution-grain",
    "constraint-collapse", "prior-entrenchment", "memory-reconstruction", "series-workspace",
]

CN = {
    "knowledge-tradeoffs": "只能选两样", "distinction-evolution": "区分的语言",
    "capacity-cascade": "遗忘的边界", "entropy-spiral": "错位的时间",
    "impossibility-triangle": "选择的代价", "interpretation-tradeoff": "诠释的权衡",
    "emergence-critical": "涌现的临界", "mind-forks": "心灵的分岔",
    "attention-sovereignty": "注意力的主权", "hotspot-bills": "热点的账单",
    "graph-fracture": "裂图", "resolution-grain": "粗码",
    "constraint-collapse": "真空球", "prior-entrenchment": "守墓",
    "memory-reconstruction": "启封", "series-workspace": "有限系统的取舍",
}

# 交付目录里工作台文件的中文名（与 publish_viz.py 同源）
STATION_CN = CN  # 书/纲领：release/<中文名>.html；合集无 station

# 合集仓（series-workspace）的资产映射
COLL_MAP = {
    "tradeoffs-of-finite-systems-print.pdf": "release/00-合集-印刷版.pdf",
    "tradeoffs-of-finite-systems-ereader.pdf": "release/01-合集-电子版.pdf",
    "tradeoffs-of-finite-systems.html": "release/02-合集.html",
    "tradeoffs-of-finite-systems.md": "release/03-合集.md",
    "tradeoffs-of-finite-systems-assets.zip": "release/04-assets.zip",
    "tradeoffs-of-finite-systems.epub": "release/合集.epub",
    "MANIFEST.txt": "release/MANIFEST.txt",
    "README.md": "release/README.md",
    "zhongdao-zhouxing-ji.pdf": "单行本/out/中道周行集.pdf",
    "de-lu-meng-yu.pdf": "单行本/out/得鹿梦鱼：五公里的单向时间、粗码与电子幽灵.pdf",
    "feng-yu-ji.pdf": "单行本/out/风至录：五十七天的日记与问对.pdf",
    "feng-zhi-lu.pdf": "单行本/out/封域记：剪枝算子、反例吞吐与两座不可干预之界.pdf",
}

DOC_ALIAS = {
    "DATA-GAPS-zh.md": ["release/数据缺口清单.md"],
    "WANTED-DATA-zh.md": ["release/欢迎补充数据.md"],
    "RELEASE-NOTES-zh.md": ["release/修订说明.md", "release/RELEASE-NOTES.md"],
    "SHA256SUMS.txt": ["release/SHA256SUMS", "release/SHA256SUMS.txt"],
    "SHA256SUMS": ["release/SHA256SUMS", "release/SHA256SUMS.txt"],
}



# 每个仓库的资产清单（照 2026-12-19/20/21 版 release 的账户名，不猜）
BOOKS10 = ["knowledge-tradeoffs", "distinction-evolution", "capacity-cascade", "entropy-spiral",
           "impossibility-triangle", "interpretation-tradeoff", "emergence-critical",
           "mind-forks", "attention-sovereignty", "hotspot-bills"]
ASSET_NAMES = {}
for _b in BOOKS10:
    ASSET_NAMES[_b] = [
        f"{_b}-print.pdf", f"{_b}-ereader.pdf", f"{_b}-ereader.html", f"{_b}-markdown.zip",
        f"{_b}.epub", f"{_b}.html", f"{_b}.md", f"{_b}-station.html",
        "cover.svg", "MANIFEST.txt", "README.md",
        "DATA-GAPS-zh.md", "RELEASE-NOTES-zh.md", "WANTED-DATA-zh.md",
    ] + (["SHA256SUMS.txt"] if _b == "attention-sovereignty" else [])
ASSET_NAMES["graph-fracture"] = [
    "graph-fracture-print.pdf", "graph-fracture-ereader.pdf", "graph-fracture-ereader.html",
    "graph-fracture-markdown.zip", "graph-fracture.epub", "graph-fracture.html",
    "graph-fracture.md", "graph-fracture-station.html", "graph-fracture-visuals.zip",
    "cover.svg", "MANIFEST.txt", "README.md", "DATA-GAPS.md", "OPEN-CONTRIBUTION.md",
    "RELEASE-NOTES.md", "SHA256SUMS",
]
for _b in ["resolution-grain", "prior-entrenchment", "memory-reconstruction"]:
    ASSET_NAMES[_b] = [
        f"{_b}-print.pdf", f"{_b}-ereader.pdf", f"{_b}-ereader.html", f"{_b}-markdown.zip",
        f"{_b}.epub", f"{_b}.html", f"{_b}.md", f"{_b}-station.html",
        "cover.svg", "MANIFEST.txt", "README.md", "RELEASE-NOTES-zh.md",
        "DATA-GAPS-zh.md", "WANTED-DATA-zh.md",
    ]
ASSET_NAMES["constraint-collapse"] = [
    "constraint-collapse-print.pdf", "constraint-collapse-ereader.pdf",
    "constraint-collapse-ereader.html", "constraint-collapse-markdown.zip",
    "constraint-collapse.epub", "constraint-collapse.html", "constraint-collapse.md",
    "constraint-collapse-station.html", "constraint-collapse-cover.svg",
    "MANIFEST.txt", "README.md", "RELEASE-NOTES.md", "SHA256SUMS",
]
# 纲领三件用 RELEASE-NOTES.md / <slug>-cover.svg 口径
for _b in ["prior-entrenchment", "memory-reconstruction"]:
    ASSET_NAMES[_b] = [
        f"{_b}-print.pdf", f"{_b}-ereader.pdf", f"{_b}-ereader.html", f"{_b}-markdown.zip",
        f"{_b}.epub", f"{_b}.html", f"{_b}.md", f"{_b}-station.html",
        f"{_b}-cover.svg", "MANIFEST.txt", "README.md", "RELEASE-NOTES.md", "SHA256SUMS",
    ]
ASSET_NAMES["series-workspace"] = [
    "BureauRotationCession.pdf", "CapacityProxies.pdf", "ComputingDemystified.pdf",
    "DomainCrossSection.pdf", "HarnessEcology.pdf", "HunanRelaySystem.pdf",
    "IsomorphismStrength.pdf", "LedgerReconciliation.pdf", "MemoryAnchor.pdf",
    "MemoryStressTest.pdf", "MonarchCompetition.pdf", "OptimizationBoundary.pdf",
    "SeamLedger.pdf", "SleepingResidue.pdf", "WorldPeriodization.pdf",
    "de-lu-meng-yu.pdf", "feng-yu-ji.pdf", "feng-zhi-lu.pdf",
    "zhongdao-zhouxing-ji.pdf", "tradeoffs-of-finite-systems-assets.zip",
    "tradeoffs-of-finite-systems-ereader.pdf", "tradeoffs-of-finite-systems-print.pdf",
    "tradeoffs-of-finite-systems.epub", "tradeoffs-of-finite-systems.html",
    "tradeoffs-of-finite-systems.md", "MANIFEST.txt", "README.md",
]


def token():
    out = subprocess.run([GIT, "credential", "fill"],
                         input="protocol=https\nhost=github.com\n\n",
                         capture_output=True, text=True,
                         env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    for line in out.stdout.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("未能取得 GitHub token（git credential fill）")


def api(tok, method, url, extra_headers=None, **kw):
    h = {"Authorization": f"token {tok}", "Accept": "application/vnd.github+json",
         "User-Agent": "iris-release-renew"}
    if extra_headers:
        h.update(extra_headers)
    return requests.request(method, url, headers=h, timeout=600, **kw)


def resolve(repo, asset):
    """把资产名解析成本地文件路径；解析不到返回 None。"""
    d = os.path.join(HERE, LOCAL.get(repo, repo))
    if repo == "series-workspace":
        if asset in COLL_MAP:
            p = os.path.join(d, COLL_MAP[asset])
            return p if os.path.exists(p) else None
        # 论文 PDF：<Slug>.pdf → <Slug>/release/00-*.pdf
        slug = asset[:-4]
        cand = sorted(glob.glob(os.path.join(HERE, slug, "release", "00-*.pdf")))
        return cand[0] if cand else None
    rel = os.path.join(d, "release")
    cands = []
    if asset in DOC_ALIAS:
        cands += [os.path.join(d, c) for c in DOC_ALIAS[asset]]
    cands += [os.path.join(rel, asset)]
    if asset in ("cover.svg", f"{repo}-cover.svg"):
        cands += [os.path.join(rel, "cover.svg"), os.path.join(rel, f"{repo}-cover.svg")]
    if asset == f"{repo}-station.html":
        cands += [os.path.join(rel, f"{repo}-station.html"),
                  os.path.join(rel, f"{CN[repo]}.html")]
    if asset == "REVISION-NOTES.md":
        cands += [os.path.join(rel, "修订说明.md")]
    if asset == "DATA-GAPS.md":
        cands += [os.path.join(rel, "数据缺口清单.md"), os.path.join(rel, "DATA-GAPS.md")]
    if asset == "CONTRIBUTING-DATA.md":
        cands += [os.path.join(rel, "欢迎补充数据.md")]
    if asset == "RELEASE-NOTES.md":
        cands += [os.path.join(rel, "RELEASE-NOTES.md"), os.path.join(rel, "修订说明.md")]
    for c in cands:
        if os.path.exists(c):
            return c
    return None


def renew(tok, repo, date, dry=False):
    base = f"https://api.github.com/repos/{OWNER}/{repo}"
    r = api(tok, "GET", f"{base}/releases")
    if r.status_code != 200:
        print(f"  [{repo}] releases 读取失败 {r.status_code}")
        return
    rels = r.json()
    if not rels:
        print(f"  [{repo}] 无 release，跳过")
        return []
    plan = []
    for rel in rels:
        old_tag = rel["tag_name"]
        assets = sorted(ASSET_NAMES.get(repo) or [a["name"] for a in rel.get("assets", [])])
        new_tag = ("edition-" + date) if old_tag.startswith("edition-") else date
        name = rel["name"]
        if old_tag in name:
            name = name.replace(old_tag, new_tag)
        elif date not in name:
            name = name + "\u3000" + date
        miss = [a for a in assets if not resolve(repo, a)]
        plan.append(dict(old_tag=old_tag, new_tag=new_tag, name=name, body=rel.get("body") or "",
                         assets=assets, miss=miss, id=rel["id"]))
    for p in plan:
        print(f"  [{repo}] {p['old_tag']} → {p['new_tag']}　资产 {len(p['assets'])} 件"
              + (f"　本地缺 {p['miss']}" if p['miss'] else ""))
        if p["miss"]:
            print("     !! 暂停该仓（有资产解析不到）")
            return []
    if dry:
        return plan
    # 删旧 release + 删旧 tag
    for p in plan:
        d = api(tok, "DELETE", f"https://api.github.com/repos/{OWNER}/{repo}/releases/{p['id']}")
        print(f"     del release {p['old_tag']}: {d.status_code}")
        t = api(tok, "DELETE", f"https://api.github.com/repos/{OWNER}/{repo}/git/refs/tags/{p['old_tag']}")
        print(f"     del tag {p['old_tag']}: {t.status_code}")
    made = []
    for p in plan:
        c = api(tok, "POST", f"{base}/releases",
                json={"tag_name": p["new_tag"], "name": p["name"], "body": p["body"],
                      "draft": False, "prerelease": False, "make_latest": "true"})
        if c.status_code not in (200, 201):
            print(f"     !! 建 release 失败 {c.status_code} {c.text[:200]}")
            continue
        rel = c.json()
        ok = 0
        for a in p["assets"]:
            src = resolve(repo, a)
            with open(src, "rb") as fh:
                data = fh.read()
            up = None
            for attempt in range(4):
                try:
                    up = api(tok, "POST",
                             f"https://uploads.github.com/repos/{OWNER}/{repo}/releases/{rel['id']}/assets",
                             params={"name": a}, data=data,
                             extra_headers={"Content-Type": "application/octet-stream"})
                    break
                except requests.exceptions.RequestException as e:
                    print(f"     [retry {attempt+1}/4] {a} {type(e).__name__}")
                    time.sleep(3 * (attempt + 1))
            if up is not None and up.status_code in (200, 201):
                ok += 1
            else:
                print(f"     [FAIL] {a} {getattr(up, 'status_code', '?')}")
        print(f"     new release {p['new_tag']} id={rel['id']} 上传 {ok}/{len(p['assets'])}")
        made.append((repo, p["new_tag"], rel["id"]))
    return made


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    repos = a.only or REPOS
    tok = token()
    for repo in repos:
        renew(tok, repo, a.date, dry=a.dry)


if __name__ == "__main__":
    main()

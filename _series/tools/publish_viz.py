# -*- coding: utf-8 -*-
"""把每件的「工作台」投递到三处：仓内 assets/（生成时写好）、release/、文集。

一源三投，一次生成，一处对账：
  源    <repo>/assets/<repo>-station.html   （三合一：读 / 图 / 沙盘 / 裁决 / 问）
  投 1  <repo>/release/<中文名>.html
  投 2  C:\\Users\\16103\\Downloads\\李毅芃作品集\\工作台\\<中文名>.html
  对账  _series/tools/viz-manifest.txt 与 viz-drop-manifest.txt（字节数＋SHA256 前 16 位）

**已停用**（2026-12-04 起，生成器仍在仓里但不再分发）：`-explorer`（结构地图）、`-reader`（阅读页）、`-learn`（学习台）三种旧页。
交付目录只放中文名的工作台一页；`PAPERS` 列表的第二列（旧 explorer 文件名）保留只为兼容旧脚本，不再使用。

用法：  "$PY" _series/tools/publish_viz.py [--check]
"""
from __future__ import annotations

import hashlib
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DROP = r"C:\Users\16103\Downloads\李毅芃作品集\工作台"   # 注意：Windows 路径，不是 /mnt/c

BOOKS = ["knowledge-tradeoffs", "capacity-cascade", "emergence-critical", "entropy-spiral",
         "interpretation-tradeoff", "impossibility-triangle", "distinction-evolution",
         "mind-forks", "attention-sovereignty", "hotspot-bills", "graph-fracture",
         "resolution-grain", "constraint-collapse", "ExternalVerification", "prior-entrenchment", "memory-reconstruction", "settlement-time"]   # 2026-12-08 入册：研究纲领《真空球》的工作台   # 2026-12-04 补：粗码的工作台此前从未进过分发（只发过旧的 knowledge-map.html）

# 论文：源文件（各自仓 interactive/ 下的原名）；5 篇用的是 section 名
PAPERS = [
    ("ComputingDemystified", "term-explorer.html"),
    ("WorldPeriodization", "periodization-explorer.html"),
    ("SleepingResidue", "sleeping-residue-explorer.html"),
    ("HunanRelaySystem", "hunan-explorer.html"),
    ("BureauRotationCession", "control-explorer.html"),
    ("HarnessEcology", "harness-explorer.html"),
    ("OptimizationBoundary", "optimization-boundary-explorer.html"),
    ("CapacityProxies", "capacity-proxies-explorer.html"),
    ("DomainCrossSection", "domains.html"),
    ("IsomorphismStrength", "motifs.html"),
    ("MemoryAnchor", "schemes.html"),
    ("MemoryStressTest", "steps.html"),
    ("MonarchCompetition", "monarch-competition-explorer.html"),
    ("SeamLedger", "seams.html"),
    ("LedgerReconciliation", "ledger-reconciliation-explorer.html"),
]

GRAIN = ("resolution-grain", "assets/knowledge-map.html")
COLL = ("合集", "合集-explorer.html")


def sha16(p: str) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()[:16]


def _cn_names():
    """中文名：交付目录只放中文名的工作台（三合一）。"""
    import json as _json
    p = os.path.join(ROOT, "_zenodo", "registry.json")
    m = {}
    if os.path.exists(p):
        for w in _json.load(open(p, encoding="utf-8")).get("works", []):
            m[w["slug"]] = w["题名"]
    m["resolution-grain"] = "粗码"
    m["graph-fracture"] = "裂图"
    m["constraint-collapse"] = "真空球"   # 未进 registry（不发布），在此显式给中文名
    m["ExternalVerification"] = "隔验"   # 论外·连接件，registry 不登记
    m["prior-entrenchment"] = "守墓"      # 论外第十三册，未发布（registry 只在 unpublished 留一行）
    m["memory-reconstruction"] = "启封"
    m["settlement-time"] = "结算"      # 研究纲领（未发布；registry unpublished 无此行，在此显式给中文名）   # 论外第十四册；研究纲领（与《守墓》互为对偶卷），未发布
    return m


def items():
    """只分发工作台（station）：交付目录不再放 reader / explorer / learn 三种旧页。"""
    cn = _cn_names()
    out = []
    for b in BOOKS:
        out.append((b, f"assets/{b}-station.html", f"{cn.get(b, b)}.html"))
    for repo, _fn in PAPERS:
        out.append((repo, f"assets/{repo}-station.html", f"{cn.get(repo, repo)}.html"))
    # 图谱（一炉图）：新作，non-registry；只投到交付目录，不做 release 副本（派生件只存一处）。
    out.append(("合集/atlas", "atlas.html", "有限系统的账.html"))
    return out


def main(argv):
    check = "--check" in argv
    os.makedirs(DROP, exist_ok=True)
    rows, missing = [], []
    for repo, rel, name in items():
        src = os.path.join(ROOT, repo, rel)
        if not os.path.exists(src):
            missing.append(f"{repo}/{rel}")
            continue
        rel_dir = os.path.join(ROOT, repo, "release")
        # constraint-collapse：GitHub release 资产名一律 ASCII（2026-12-08 定），
        # 交付目录仍用中文名；其余各件维持原名。
        rel_name = f"{repo}-station.html" if repo == "constraint-collapse" else name
        rel_dst = os.path.join(rel_dir, rel_name)
        drop_dst = os.path.join(DROP, name)
        if not check:
            if repo != "合集/atlas":
                os.makedirs(rel_dir, exist_ok=True)
                shutil.copy2(src, rel_dst)
            shutil.copy2(src, drop_dst)
        rows.append((name, os.path.getsize(src) / 1024, sha16(src)))
    if not check:
        with open(os.path.join(ROOT, "_series", "tools", "viz-drop-manifest.txt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("# 可视化对账单（2026-11-26）\n")
            fh.write("# 文件\tKB\tSHA256 前 16 位\n")
            for name, kb, h in sorted(rows):
                fh.write(f"{name}\t{kb:.0f}\t{h}\n")
        with open(os.path.join(ROOT, "_series", "tools", "viz-manifest.txt"), "w",
                  encoding="utf-8", newline="\n") as fh:
            fh.write("# 可视化源与哈希（2026-11-26）；三处同源，改一处跑一次 publish_viz.py\n")
            for name, kb, h in sorted(rows):
                fh.write(f"{name}\t{kb:.0f}\t{h}\n")
    total = sum(kb for _, kb, _ in rows)
    print(f"{len(rows)} 件投放{'(检查模式，未写盘)' if check else ''}；合计 {total / 1024:.1f} MB")
    if missing:
        print("缺源：", *missing, sep="\n  ")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

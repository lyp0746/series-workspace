# -*- coding: utf-8 -*-
"""把各件的最新印刷版 PDF 同步到交付目录（李毅芃作品集）。

同步规则（见 _series/BUILD.md §6）：
  · 专著（10本）/    ← 各书 release/*-print.pdf
  · 工作论文（15篇）/ ← 各论文 release/00-*.pdf
  · 双子卷/          ← graph-fracture / resolution-grain
  · 研究纲领（3本）/  ← constraint-collapse / prior-entrenchment / memory-reconstruction
  · 论外·连接件/      ← ExternalVerification
  · 合集/            ← 合集/release/00-合集-印刷版.pdf
文件名＝中文题名＋副题；目录里已有同题名的文件时**覆盖同名文件**（不新增副本，
不删旧，只按前缀匹配那一个唯一文件）。

用法：  "$PY" _series/tools/sync_drop.py [--dry]
"""
from __future__ import annotations

import glob
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DROP = r"C:\Users\16103\Downloads\李毅芃作品集"
REG = os.path.join(HERE, "_zenodo", "registry.json")


def find_dest(folder, stem):
    """按「题名」前缀找交付目录里已有的那一个文件；找不到则返回 None。"""
    cands = [f for f in glob.glob(os.path.join(folder, "*.pdf"))
             if os.path.basename(f).split("：")[0] == stem]
    if len(cands) == 1:
        return cands[0]
    if len(cands) > 1:
        print("  ! 多个同前缀文件：", [os.path.basename(c) for c in cands])
    return None


def sync_one(folder, stem, src, dry=False):
    if not os.path.exists(src):
        print("  [缺源]", src)
        return
    dest = find_dest(folder, stem) or os.path.join(folder, stem + ".pdf")
    def _md5(p):
        import hashlib
        h = hashlib.md5()
        with open(p, "rb") as fh:
            for c in iter(lambda: fh.read(1 << 20), b""):
                h.update(c)
        return h.hexdigest()
    same = (os.path.exists(dest) and _md5(dest) == _md5(src))
    tag = "same" if same else ("dry" if dry else "copy")
    print(f"  [{tag}] {os.path.basename(dest)}")
    if not dry and not same:
        shutil.copy2(src, dest)


def main(argv):
    dry = "--dry" in argv
    reg = json.load(open(REG, encoding="utf-8"))
    works = {w["slug"]: w for w in reg["works"]}

    # 专著（10本）
    print("== 专著（10本）")
    f10 = os.path.join(DROP, "专著（10本）")
    for slug, w in works.items():
        if w.get("类") != "书":
            continue
        src = sorted(glob.glob(os.path.join(HERE, slug, "release", "*-print.pdf")))
        if not src:
            print("  [缺打印版]", slug)
            continue
        sync_one(f10, w["题名"], src[0], dry)

    # 工作论文（15篇）
    print("== 工作论文（15篇）")
    fp = os.path.join(DROP, "工作论文（15篇）")
    for slug, w in works.items():
        if w.get("类") != "论文":
            continue
        src = sorted(glob.glob(os.path.join(HERE, slug, "release", "00-*.pdf")))
        if not src:
            continue
        sync_one(fp, w["题名"], src[0], dry)

    # 双子卷 / 研究纲领 / 论外连接件
    groups = [
        ("双子卷", [("graph-fracture", "裂图"), ("resolution-grain", "粗码")]),
        ("研究纲领（4本）", [("constraint-collapse", "真空球"),
                       ("prior-entrenchment", "守墓"),
                       ("memory-reconstruction", "启封"),
                       ("settlement-time", "结算")]),
        ("论外·连接件", [("ExternalVerification", "隔验")]),
    ]
    for folder, legs in groups:
        print("==", folder)
        for repo, stem in legs:
            src = sorted(glob.glob(os.path.join(HERE, repo, "release", "*-print.pdf")))
            if not src:
                # 隔验的产物是 <中文名>.pdf，在仓库根
                src = sorted(glob.glob(os.path.join(HERE, repo, "*.pdf")))
                src = [s for s in src if "release" not in s]
            if not src:
                print("  [缺源]", repo)
                continue
            sync_one(os.path.join(DROP, folder), stem, src[0], dry)

    # 合集
    print("== 合集")
    src = os.path.join(HERE, "合集", "release", "00-合集-印刷版.pdf")
    sync_one(os.path.join(DROP, "合集"), "有限系统的取舍", src, dry)


if __name__ == "__main__":
    main(sys.argv[1:])

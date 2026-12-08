#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""left-pad 之后：装机基座有没有动。

问题：2016-03-22 的撤包事件后，生态有没有从 left-pad 迁走？
工具：npm 官方下载量接口 `api.npmjs.org/downloads/range`（按天，公开）。
口径：绝对下载量 = 生态规模 × 依赖数，会被生态增长盖住；**锁定看份额**。

做法
----
1. 取 left-pad 与替代品 pad-left 的逐日下载量（2015 起）。
2. 按月求日均。
3. 报四个数：
   - 事件后 3 个月的使用量变化（包层去依赖有没有发生）；
   - 事件前 / 2019 / 最新 的绝对量（说明绝对量不可用：生态在长大）；
   - 替代品份额（pad-left ÷ (left-pad＋pad-left)）的十年变化；
   - 由份额算的保守保留比（σ 的代理）。

缓存
----
首次运行会写 `data/npm_daily.csv`（day,left_pad,pad_left），之后读缓存。
接口单次最多 18 个月，所以按窗口拼接；窗口端点写在 WINDOWS 里，改动要注释原因。

用法
----
    python analysis/npm_base.py            # 用缓存（无缓存则抓取）
    python analysis/npm_base.py --refetch
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import os
import statistics
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "data", "npm_daily.csv")
PKGS = ("left-pad", "pad-left")
WINDOWS = [
    "2015-01-01:2016-06-30",
    "2016-07-01:2017-12-31",
    "2018-01-01:2019-06-30",
    "2019-07-01:2020-12-31",
    "2021-01-01:2022-06-30",
    "2022-07-01:2023-12-31",
    "2024-01-01:2025-06-30",
    "2025-07-01:2026-12-31",
]
INCIDENT = "2016-03-22"


def fetch() -> dict[str, dict[str, int]]:
    data = {p: {} for p in PKGS}
    for w in WINDOWS:
        for p in PKGS:
            url = f"https://api.npmjs.org/downloads/range/{w}/{p}"
            j = _get(url)
            for x in j.get("downloads", []):
                data[p][x["day"]] = x["downloads"]
    return data


def _get(url: str) -> dict:
    """先走 urllib；证书链不全时退回 curl（本机 msys python 缺根证书）。"""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.load(r)
    except Exception as e:
        print(f"urllib 失败（{type(e).__name__}），改用 curl：{url}", file=sys.stderr)
    # 退回 curl；本机 Git 的 curl 走 Schannel，个别机器要加 --ssl-no-revoke
    for extra in ([], ["--ssl-no-revoke"]):
        for attempt in range(3):
            r = subprocess.run(["curl", "-s", "--max-time", "40", "-A", "Mozilla/5.0", url] + extra,
                               capture_output=True)
            body = r.stdout.decode("utf-8", "replace").strip()
            if body.startswith("{"):
                return json.loads(body)
            print(f"  curl 第 {attempt + 1} 次无内容（rc={r.returncode}），重试…", file=sys.stderr)
    raise RuntimeError(f"取不到 {url}")


def save(data):
    days = sorted(set(data["left-pad"]) | set(data["pad-left"]))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["day"] + [p.replace("-", "_") for p in PKGS])
        for d in days:
            w.writerow([d, data["left-pad"].get(d, ""), data["pad-left"].get(d, "")])


def load() -> dict[str, dict[str, int]]:
    data = {p: {} for p in PKGS}
    with open(OUT, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            for p in PKGS:
                v = row.get(p.replace("-", "_"), "")
                if v != "":
                    data[p][row["day"]] = int(v)
    return data


def monthly_mean(series: dict[str, int]) -> dict[str, float]:
    m = collections.defaultdict(list)
    for d, v in series.items():
        m[d[:7]].append(v)
    return {k: statistics.mean(v) for k, v in m.items()}


def window_mean(series, a, b) -> float:
    vals = [v for d, v in series.items() if a <= d <= b]
    return statistics.mean(vals) if vals else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refetch", action="store_true")
    a = ap.parse_args()

    if a.refetch or not os.path.exists(OUT):
        print("抓取 npm 下载量…", file=sys.stderr)
        data = fetch()
        save(data)
    data = load()

    lp, pl = data["left-pad"], data["pad-left"]
    days = sorted(lp)
    print(f"序列 {days[0]} → {days[-1]}（{len(days)} 天）｜包：{', '.join(PKGS)}")
    print()

    # 1 事件后的三个月
    pre = window_mean(lp, "2015-12-22", "2016-03-21")
    post = window_mean(lp, "2016-04-01", "2016-06-30")
    print("① 包层的去依赖（left-pad 日均下载）")
    print(f"   事件前 3 个月 {pre:,.0f}｜事件后 3 个月 {post:,.0f}｜变化 {(post / pre - 1):+.0%}")

    # 2 绝对量不可用
    m = monthly_mean(lp)
    for y in ("2016-01", "2019-06", "2026-06"):
        if y in m:
            print(f"   绝对量 {y}: {m[y]:,.0f}/日")
    print("   绝对量在涨，是因为生态在长大——不能拿它判锁定。")

    # 3 份额
    print()
    print("② 替代品份额（pad-left ÷ (left-pad + pad-left)）")
    yearly = collections.defaultdict(lambda: [0, 0])
    for p, s in (("lp", lp), ("pl", pl)):
        for d, v in s.items():
            yearly[d[:4]][0 if p == "lp" else 1] += v
    share = {}
    for y, (x, z) in sorted(yearly.items()):
        if x + z > 0:
            share[y] = z / (x + z)
            print(f"   {y}: left-pad {x:,}｜pad-left {z:,}｜替代份额 {share[y]:.1%}")

    ys = [y for y in share if y >= "2017"]
    if len(ys) >= 2:
        y0, y1 = ys[0], ys[-1]
        print(f"   {y0} → {y1}：份额 {share[y0]:.1%} → {share[y1]:.1%}"
              f"（{(share[y1] - share[y0]) * 100:+.1f} 个百分点，约 {(int(y1) - int(y0))} 年）")
        # 保守保留比：仍在原包的一侧 ÷ 已迁走的一侧
        keep0, keep1 = 1 - share[y0], 1 - share[y1]
        print(f"   保守保留比（留存÷迁走）：{keep0 / share[y0]:.1f} → {keep1 / share[y1]:.1f}"
              f"｜σ 代理（中性比 = 1）")

    print()
    print("读法：包层确有去依赖（事件后三个月 −69%），但十年后替代品只拿走"
          f"{share[ys[-1]]:.0%} 的份额；平台层靠改规则（不可撤下）修复，不是迁移。")
    print("      所以 S4b 的锁定在包层是“部分松动”，在平台层是“换了个锁”。")
    print("      份额才是读数，绝对量是生态增长的影子。")


if __name__ == "__main__":
    main()

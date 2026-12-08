#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""判定树核对器：把 `data/cases.csv` 逐行跑两棵树，与台账“区”列比对。

为什么要有它
------------
`PROTOCOL.md` §3 的判定树是算法；§2.3 的相区表是定义。两者已出现冲突
（`THEORY.md` §4.40／§4.42），散文里看不出来。这里把两棵树都写成代码：

  T_PROTOCOL  严格照 §3 的八步（不看 ρ，不设准入闸）
  T_DEF       照 §2.3 的表（要求 ρ>1 才进 S4；反身但无慢变量 → S3）

再统一套 `PROTOCOL.md` §2 的编码前规则（阈值未声明 → 区记“不可判”）。

输出三样
--------
1. 解析表：脚本从每行读到的 A/N/M/L/G/κ/θ/σ̃，以及读不出时的标注。
2. 两棵树的判决、台账“区”、以及三者是否一致。
3. 退出码：0 = 无不一致；1 = 有；2 = 数据读不到。

不做的事
--------
不改台账、不改树、不给新编码。发现不一致时只报，判断留给正文与
`THEORY.md`。这是刻意的：改结构要等第二个同类案例。

用法
----
    python analysis/tree_check.py
    python analysis/tree_check.py --json
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(os.path.dirname(HERE), "data", "cases.csv")

# ---------------------------------------------------------------- 解析

def first(cell: str) -> str:
    """取第一个字段（｜、；、, 之前），去空白与全角空格。"""
    s = re.split(r"[｜|；;]", cell.replace("　", " "), maxsplit=1)[0]
    return s.strip()


def reason(cell: str) -> str:
    return " ".join(x.strip() for x in re.split(r"[｜|]", cell)[1:])


def tri(cell: str, names: dict) -> tuple[str, str]:
    """把自由文本读成 >1 / ≤1 / N/A；读不出时返回 ('?', 原文)。"""
    s = first(cell)
    for pat, val in names.items():
        if re.search(pat, s):
            return val, reason(cell)
    return "?", cell


# κ 的读法：高/大 都只是“登记为超阈值”，不算读数；N/A 分两类
KAPPA = {
    r"^N/A": "N/A",
    r"^0$": "≤1",
    r"^≤1": "≤1",
    r"^>1": ">1",
    r"^高": ">1",     # 行内已写明代理与阈值时才算；见 interpretation 打印
    r"^低": "≤1",
}
SIGMA = {
    r"^N/A.*未声明": "未声明",
    r"^N/A": "≤1",    # 无变体选择：按“不超过 1”处理
    r"^≤1": "≤1",
    r"^>1": ">1",
    r"^0": "≤1",      # 定义上的 0：无变体选择
}
THETA = {
    r"^N/A.*未声明": "未声明",
    r"^N/A": "无时间维",  # 无恢复期可测：不满足 θ>θ*
    r"^>θ\*": ">θ*",
    r"^≤θ\*": "≤θ*",
    r"^小": "≤θ*",
    r"^中": "?",
    r"^大": "?",       # 只写“大”而未给 θ*：不算声明
    r"^θ\*": "?",      # θ*=1；θ=… 需要看是否写明比较
}


def parse_theta(cell: str) -> tuple[str, str]:
    """θ 单独解析：允许 'θ*=1；θ=…约 3—10' 这类写法。"""
    s = cell
    if "未声明" in s:
        return "未声明", reason(cell)
    if re.match(r"^\s*≤θ\*", s):
        return "≤θ*", reason(cell)
    if re.match(r"^\s*>θ\*", s):
        return ">θ*", reason(cell)
    if "无慢变量" in s or "θ=0" in s:
        return "≤θ*", reason(cell)
    m = re.search(r"约\s*([\d.]+)\s*[—\-–]\s*([\d.]+)", s)
    if m:
        return ">θ*" if float(m.group(2)) > 1 else "≤θ*", reason(cell)
    m = re.search(r"约\s*([\d.]+)", s)
    if m:
        return ">θ*" if float(m.group(1)) > 1 else "≤θ*", reason(cell)
    m = re.search(r"(小于|低于)\s*1", s)
    if m:
        return "≤θ*", reason(cell)
    m = re.search(r"约\s*10²", s)
    if m:
        return ">θ*", reason(cell)
    if re.match(r"^\s*N/A", s):
        return "无时间维", reason(cell)
    if re.match(r"^\s*小", s):
        return "≤θ*", reason(cell)
    return "?", cell


def binary(cell: str, field: str) -> tuple[str, str]:
    s = first(cell)
    m = re.match(r"^([01])(?:$|[^0-9])", s)
    if m:
        return m.group(1), reason(cell)
    return "?", cell


def lg(cell: str) -> tuple[str, str, str]:
    s = first(cell)
    if s == "N/A":
        return "N/A", "N/A", cell
    m = re.match(r"^([01])/([01])", s)
    if m:
        return m.group(1), m.group(2), reason(cell)
    return "?", "?", cell


# ---------------------------------------------------------------- 两棵树

def t_algo(M, G, A, N, theta, sigma, kappa, rho) -> str:
    """照修订后的 `PROTOCOL.md` §3（十一步，含 B1／B2）。"""
    if M == "1":
        return "S5"
    if G == "1":
        return "S6"
    if rho == "≤1" and kappa == ">1":
        return "S1"
    if rho == "≤1" and sigma == ">1" and theta == ">θ*":
        return "B1 空白"
    if rho == "≤1" and sigma == ">1" and theta == "≤θ*":
        return "S2"
    if rho == ">1" and theta == ">θ*" and A == "1":
        return "S4b"
    if rho == ">1" and theta == ">θ*" and A == "0":
        return "S4a"
    if rho == ">1" and theta == "≤θ*" and N == "1":
        return "S3"
    if rho == ">1" and theta == "≤θ*" and N == "0":
        return "S3（签名存疑）"
    if rho == "≤1" and sigma == "≤1" and theta == ">θ*":
        return "B2 空白"
    return "S0"


def t_def(M, G, A, N, theta, sigma, kappa, rho) -> str:
    """照 `THEORY.md` §2.3 的表逐格读。与 t_algo 应完全一致；不一致即回归。"""
    if M == "1":
        return "S5"
    if G == "1":
        return "S6"
    if rho == "?":
        return "定义缺口(ρ未编码)"
    if rho == "≤1":
        if kappa == ">1":
            return "S1"
        if sigma == ">1":
            return "B1 空白" if theta == ">θ*" else "S2"
        return "B2 空白" if theta == ">θ*" else "S0"
    # rho > 1
    if theta == ">θ*":
        return "S4b" if A == "1" else "S4a"
    return "S3" if N == "1" else "S3（签名存疑）"


def apply_threshold_rule(sigma, theta) -> str | None:
    """`PROTOCOL.md` §2：σ*、θ* 写不出 → 区记“不可判”。"""
    if sigma == "未声明" or theta == "未声明":
        return "不可判"
    return None


# ---------------------------------------------------------------- 主流程

def load():
    with open(CSV, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return rows


def run():
    rows = load()
    out = []
    for r in rows:
        A, _ = binary(r["A(值/判据)"], "A")
        N, _ = binary(r["N(值/判据)"], "N")
        M, _ = binary(r["M"], "M")
        L, G, _ = lg(r["L/G"])
        kappa, _ = tri(r["κ(值/代理/等级)"], KAPPA)
        sigma, _ = tri(r["σ̃(σ/σ*/依据/等级)"], SIGMA)
        theta, _ = parse_theta(r["θ(θ/θ*/依据/等级)"])
        rho_cell = first(r["ρ(值/代理/等级)"])
        if ">1" in rho_cell:
            rho = ">1"
        elif re.match(r"^(0|低|≤1|N/A)", rho_cell):
            rho = "≤1"
        else:
            rho = "?"
        recorded = first(r["区"])

        # 层图：L=1 是画法，不落单区；不进树
        if recorded.startswith("L=1"):
            out.append(dict(案例=r["案例"][:20], A=A, N=N, M=M, LG=f"{L}/{G}",
                            rho=rho, kappa=kappa, theta=theta, sigma=sigma,
                            t_algo="—", t_def="—", 台账=recorded, 判定="层图（不落区）"))
            continue
        # 准入：台账里写“N/A（不入区…）”的行不进树
        if recorded.startswith("N/A"):
            verdict = "不入区（准入不过）"
            out.append(dict(案例=r["案例"][:20], A=A, N=N, M=M, LG=f"{L}/{G}",
                            rho=rho, kappa=kappa, theta=theta, sigma=sigma,
                            t_algo="—", t_def="—", 台账=recorded, 判定=verdict))
            continue

        # 闸二只在判定依赖阈值时生效：M=1／G=1 不需要 σ̃、θ
        need_thr = not (M == "1" or G == "1")
        gate = apply_threshold_rule(sigma, theta) if need_thr else None
        tp = "不可判" if gate else t_algo(M, G, A, N, theta, sigma, kappa, rho)
        td = "不可判" if gate else t_def(M, G, A, N, theta, sigma, kappa, rho)

        zone_cell = r["区"]
        rec_norm = re.sub(r"（.*", "", recorded)
        provisional = ("暂定" in zone_cell) or ("候选" in zone_cell) or ("不可判" in zone_cell)
        if tp == td:
            if rec_norm == tp or tp.startswith(rec_norm + "（"):
                verdict = "一致"
            elif tp == "不可判" and provisional:
                verdict = "台账超前（阈值未声明）"
            else:
                verdict = "台账与两树都不一致"
        else:
            if "定义缺口" in td or "定义缺口" in tp:
                verdict = "定义缺口：算法与表冲突"
            elif rec_norm in (tp, td):
                verdict = f"树冲突（台账取 {rec_norm}）"
            else:
                verdict = "三方不一致"

        out.append(dict(案例=r["案例"][:20], A=A, N=N, M=M, LG=f"{L}/{G}",
                        rho=rho, kappa=kappa, theta=theta, sigma=sigma,
                        t_algo=tp, t_def=td, 台账=recorded, 判定=verdict))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not os.path.exists(CSV):
        print(f"读不到 {CSV}", file=sys.stderr)
        return 2
    rows = run()

    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
    else:
        hdr = ["案例", "A", "N", "M", "L/G", "ρ", "κ", "θ", "σ̃", "协议树", "定义树", "台账", "判定"]
        widths = [20, 1, 1, 1, 4, 3, 4, 6, 6, 7, 18, 12, 20]
        print("  ".join(h.ljust(w) for h, w in zip(hdr, widths)))
        print("-" * 120)
        for x in rows:
            vals = [x["案例"], x["A"], x["N"], x["M"], x["LG"], x["rho"], x["kappa"],
                    x["theta"], x["sigma"], x["t_algo"], x["t_def"], x["台账"], x["判定"]]
            print("  ".join(str(v).ljust(w) for v, w in zip(vals, widths)))

    from collections import Counter
    cat = Counter(x["判定"] for x in rows)
    skip = ("一致", "不入区（准入不过）", "层图（不落区）")
    bad = [x for x in rows if x["判定"] not in skip]
    print()
    print("分类：" + "｜".join(f"{k} {v}" for k, v in cat.items()))
    for x in bad:
        print(f"  - {x['案例']}：{x['判定']}（算法树 {x['t_algo']}／定义树 {x['t_def']}／台账 {x['台账']}）")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

# -*- coding: utf-8 -*-
"""《外验》图件：从 data/cases.csv 与两张手写小表现算，输出 assets/figures/figNN_*.png。

约定（与 _series/tools/figstyle.py 一致）：图里不写标题；一图回答一个问题；
示意图标明"示意"，不冒充读数。
"""
from __future__ import annotations

import csv
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "..", "_series", "tools"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from figstyle import setup, savefig, PALETTE  # noqa: E402

FIG = os.path.join(BASE, "assets", "figures")
os.makedirs(FIG, exist_ok=True)

LEVELS = ["Ⅰ", "Ⅱ", "Ⅲ", "Ⅳ"]
C = {"Ⅰ": PALETTE["blue"], "Ⅱ": PALETTE["green"], "Ⅲ": PALETTE["orange"], "Ⅳ": PALETTE["vermillion"]}


def rows():
    with open(os.path.join(BASE, "data", "cases.csv"), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def era(y: int) -> str:
    if y <= 265:
        return "汉末三国"
    if y <= 420:
        return "两晋"
    if y <= 589:
        return "南北朝"
    if y <= 755:
        return "隋至盛唐"
    if y <= 907:
        return "中晚唐"
    return "五代"


ERAS = ["汉末三国", "两晋", "南北朝", "隋至盛唐", "中晚唐", "五代"]


def fig01(R):
    n = {l: sum(1 for r in R if r["level"] == l) for l in LEVELS}
    fig, ax = plt.subplots(figsize=(6.0, 2.6))
    ax.barh(LEVELS[::-1], [n[l] for l in LEVELS[::-1]], color=[C[l] for l in LEVELS[::-1]], height=.62)
    for i, l in enumerate(LEVELS[::-1]):
        ax.text(n[l] + .3, i, f"{n[l]}（{n[l]/len(R):.0%}）", va="center", fontsize=8.5)
    ax.set_xlabel("例数（n=60）")
    ax.set_xlim(0, max(n.values()) * 1.28)
    savefig(os.path.join(FIG, "fig01_levels.png"))


def fig02(R):
    cnt = {e: {l: 0 for l in LEVELS} for e in ERAS}
    for r in R:
        cnt[era(int(r["year"]))][r["level"]] += 1
    fig, ax = plt.subplots(figsize=(6.4, 2.9))
    bottom = [0] * len(ERAS)
    for l in LEVELS:
        v = [cnt[e][l] for e in ERAS]
        ax.bar(ERAS, v, bottom=bottom, color=C[l], label=l, width=.62)
        bottom = [a + b for a, b in zip(bottom, v)]
    ax.set_ylabel("例数")
    ax.legend(ncol=4, fontsize=8, frameon=False, loc="upper left")
    ax.set_ylim(0, max(bottom) * 1.25)
    savefig(os.path.join(FIG, "fig02_era.png"))


def fig03(R):
    m = {(o, d): 0 for o in ("是", "否") for d in ("是", "否")}
    for r in R:
        m[(r["org_sep"], r["dist_sep"])] += 1
    fig, ax = plt.subplots(figsize=(4.2, 3.4))
    for (o, d), v in m.items():
        x = 0 if o == "是" else 1
        y = 0 if d == "是" else 1
        ax.add_patch(plt.Rectangle((x, y), 1, 1, facecolor=PALETTE["blue"], alpha=.08 + .5 * v / 30,
                                   edgecolor="white", linewidth=2))
        lvl = {"是是": "Ⅰ", "是否": "Ⅱ", "否是": "Ⅲ", "否否": "Ⅳ"}[o + d]
        ax.text(x + .5, y + .58, lvl, ha="center", va="center", fontsize=17, color="#222")
        ax.text(x + .5, y + .3, f"{v} 例", ha="center", va="center", fontsize=9.5, color="#444")
    ax.set_xlim(0, 2); ax.set_ylim(0, 2)
    ax.set_xticks([.5, 1.5]); ax.set_xticklabels(["组织分离＝是", "组织分离＝否"])
    ax.set_yticks([.5, 1.5]); ax.set_yticklabels(["分布分离＝是", "分布分离＝否"])
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    savefig(os.path.join(FIG, "fig03_grid.png"))


def fig04(R):
    fig, ax = plt.subplots(figsize=(6.6, 2.8))
    import random
    random.seed(7)
    for l in LEVELS:
        xs = [int(r["year"]) for r in R if r["level"] == l]
        ys = [LEVELS.index(l) + random.uniform(-.16, .16) for _ in xs]
        ax.scatter(xs, ys, s=26, color=C[l], alpha=.85, linewidths=0, label=l)
    ax.set_yticks(range(4)); ax.set_yticklabels(LEVELS)
    ax.set_xlabel("年份")
    ax.axvline(317, color="#999", lw=.8, ls=":")
    ax.axvline(907, color="#999", lw=.8, ls=":")
    ax.text(322, 3.35, "东晋立", fontsize=7.5, color="#777")
    ax.text(912, 3.35, "唐亡", fontsize=7.5, color="#777")
    ax.set_ylim(-.5, 3.6)
    savefig(os.path.join(FIG, "fig04_time.png"))


def fig05(R):
    gs = ["A", "B", "C"]
    m = [[sum(1 for r in R if r["level"] == l and r["grade"] == g) for g in gs] for l in LEVELS]
    fig, ax = plt.subplots(figsize=(3.6, 3.0))
    im = ax.imshow(m, cmap="Blues", aspect="auto")
    for i in range(len(LEVELS)):
        for j in range(len(gs)):
            ax.text(j, i, m[i][j], ha="center", va="center",
                    color="white" if m[i][j] > 8 else "#222", fontsize=9)
    ax.set_xticks(range(len(gs))); ax.set_xticklabels([f"{g} 级" for g in gs])
    ax.set_yticks(range(4)); ax.set_yticklabels(LEVELS)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    savefig(os.path.join(FIG, "fig05_grade.png"))


def fig06():
    """三卷接口：压缩 → 接缝 → 验证（示意）。"""
    fig, ax = plt.subplots(figsize=(6.6, 2.2))
    boxes = [("粗码\n压缩的价\nB≪H，2C", .17), ("裂图\n接缝的价\nk≤2√c", .5),
             ("外验（本文）\n验证的价\nΓ", .83)]
    for t, x in boxes:
        ax.add_patch(plt.Rectangle((x - .12, .3), .24, .44, facecolor="#f6f2e8",
                                   edgecolor="#8a6d2f", linewidth=1.1))
        ax.text(x, .52, t, ha="center", va="center", fontsize=9)
    for x0, x1, lab in ((.29, .38, "码的粗细"), (.62, .71, "谁被计入")):
        ax.annotate("", xy=(x1, .52), xytext=(x0, .52),
                    arrowprops=dict(arrowstyle="->", color="#555", lw=1.1))
        ax.text((x0 + x1) / 2, .60, lab, ha="center", fontsize=7.5, color="#555")
    ax.text(.5, .14, "示意：三卷各算一个价；本文只算第三个，不改前两个的公设与账",
            ha="center", fontsize=7.5, color="#666")
    ax.set_xlim(0, 1); ax.set_ylim(0, .8); ax.axis("off")
    savefig(os.path.join(FIG, "fig06_three.png"))


def fig07():
    """五阶段与十二个节点（示意时间轴；标签错层排，避免压字）。"""
    stages = [("一 经学垄断", 79, 220), ("二 大乱初起", 196, 280),
              ("三 南朝出清", 317, 589), ("四 北方重组", 450, 589), ("五 隋唐合流", 589, 907)]
    nodes = [(79, "白虎观"), (150, "马融郑玄"), (196, "屯田"), (215, "李典"),
             (220, "九品中正"), (317, "流民帅"), (330, "陶侃"), (399, "孙恩卢循"),
             (450, "国史案"), (465, "典签"), (486, "均田三长"), (581, "关陇禅代")]
    fig, ax = plt.subplots(figsize=(6.8, 3.4))
    for i, (name, a, b) in enumerate(stages):
        ax.add_patch(plt.Rectangle((a, i * .5), b - a, .3, facecolor=PALETTE["blue"],
                                   alpha=.16, edgecolor="none"))
        ax.text(a + 6, i * .5 + .15, name, fontsize=8, va="center", color="#1f3b57")
    for k, (y, lab) in enumerate(nodes):
        ax.plot([y], [3.0], "o", ms=5, color=PALETTE["vermillion"])
        dy = [0.12, 0.62, 1.12][k % 3]
        ax.annotate(lab, xy=(y, 3.0), xytext=(y - 18, 3.0 + dy), fontsize=7,
                    ha="right", va="bottom", rotation=55,
                    arrowprops=dict(arrowstyle="-", lw=.5, color="#999"))
    ax.set_xlim(60, 940); ax.set_ylim(-.2, 5.4)
    ax.set_yticks([]); ax.set_xlabel("年份")
    for s in ("left", "right", "top"):
        ax.spines[s].set_visible(False)
    savefig(os.path.join(FIG, "fig07_nodes.png"))


def fig08():
    """Γ 四档示意。"""
    fig, ax = plt.subplots(figsize=(4.4, 3.4))
    cells = {(0, 0): ("Ⅰ 分离", "规则／他审", C["Ⅰ"]), (0, 1): ("Ⅲ 弱分离", "饭碗被控", C["Ⅲ"]),
             (1, 0): ("Ⅱ 弱分离", "样本同源", C["Ⅱ"]), (1, 1): ("Ⅳ 自证", "两者皆失", C["Ⅳ"])}
    for (i, j), (t, s, col) in cells.items():
        ax.add_patch(plt.Rectangle((j, 1 - i), 1, 1, facecolor=col, alpha=.22, edgecolor="white", lw=2))
        ax.text(j + .5, 1 - i + .58, t, ha="center", fontsize=10.5)
        ax.text(j + .5, 1 - i + .34, s, ha="center", fontsize=8, color="#555")
    ax.set_xlim(0, 2); ax.set_ylim(0, 2)
    ax.set_xticks([.5, 1.5]); ax.set_xticklabels(["分布分离＝是", "分布分离＝否"])
    ax.set_yticks([1.5, .5]); ax.set_yticklabels(["组织分离＝是", "组织分离＝否"])
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    savefig(os.path.join(FIG, "fig08_gamma.png"))


def fig09():
    """三个判例 × 两分量（示意）。"""
    cases = [("中古门阀", "否", "否", "Ⅳ → Ⅲ 的反复"), ("评议结盟", "否", "否", "Ⅳ，三周内成形"),
             ("RLVR", "是", "否", "Ⅱ，程序判而同源")]
    fig, ax = plt.subplots(figsize=(6.2, 2.3))
    ax.set_xlim(0, 10); ax.set_ylim(0, 3)
    for i, (name, o, d, note) in enumerate(cases):
        y = 2.5 - i
        ax.text(.1, y, name, fontsize=9.5)
        ax.plot([2.4], [y], "o", ms=10, color=C[{"是是": "Ⅰ", "是否": "Ⅱ", "否是": "Ⅲ", "否否": "Ⅳ"}[o + d]])
        ax.text(2.75, y, f"组织 {o}　分布 {d}", fontsize=8.5, va="center")
        ax.text(6.0, y, note, fontsize=8.5, va="center", color="#444")
    ax.axis("off")
    savefig(os.path.join(FIG, "fig09_cases.png"))


def fig10():
    """验证成本 × 耦合：粗码的收益与协议化的门槛（示意）。"""
    import math
    xs = [i / 40 for i in range(1, 41)]
    fig, ax = plt.subplots(figsize=(5.6, 2.8))
    ax.plot(xs, [math.exp(-3 * x) for x in xs], color=PALETTE["blue"], label="粗码的收益（随验证成本上升）")
    ax.plot(xs, [0.15 + 0.8 * x for x in xs], color=PALETTE["orange"], label="协议化的门槛（随耦合加深）")
    ax.set_xlabel("验证成本／带宽倒数（示意）")
    ax.set_ylabel("强度（示意）")
    ax.legend(fontsize=7.5, frameon=False)
    ax.set_xticks([]); ax.set_yticks([])
    ax.text(.55, .62, "交点在：粗码开始收租", fontsize=8, color="#555")
    savefig(os.path.join(FIG, "fig10_protocol.png"))


def fig11():
    """否证线矩阵：哪条否证线打哪一节。"""
    lines = ["四档不可区分", "中间两档 < 20%", "盲测比例不超基线", "Ⅳ 档长期不退化",
             "四家已含等价物", "异议零调整"]
    secs = ["§3", "§6", "§8", "§9", "§10"]
    mat = [[1 if (i, j) in [(0, 0), (0, 4), (1, 0), (2, 1), (3, 2), (4, 3), (5, 2), (5, 4)] else 0
            for j in range(len(secs))] for i in range(len(lines))]
    fig, ax = plt.subplots(figsize=(4.6, 3.0))
    ax.imshow(mat, cmap="Oranges", aspect="auto")
    for i in range(len(lines)):
        for j in range(len(secs)):
            if mat[i][j]:
                ax.text(j, i, "●", ha="center", va="center", fontsize=9, color="#8a3b12")
    ax.set_xticks(range(len(secs))); ax.set_xticklabels(secs)
    ax.set_yticks(range(len(lines))); ax.set_yticklabels(lines, fontsize=8)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    savefig(os.path.join(FIG, "fig11_falsify.png"))


def fig12(R):
    """分朝代 × 档位的 100% 堆叠。"""
    cnt = {e: {l: 0 for l in LEVELS} for e in ERAS}
    for r in R:
        cnt[era(int(r["year"]))][r["level"]] += 1
    fig, ax = plt.subplots(figsize=(6.4, 2.7))
    bottom = [0.0] * len(ERAS)
    for l in LEVELS:
        v = [cnt[e][l] / max(1, sum(cnt[e].values())) * 100 for e in ERAS]
        ax.bar(ERAS, v, bottom=bottom, color=C[l], label=l, width=.62)
        bottom = [a + b for a, b in zip(bottom, v)]
    ax.set_ylabel("%")
    ax.set_ylim(0, 100)
    ax.legend(ncol=4, fontsize=8, frameon=False, loc="lower center", bbox_to_anchor=(.5, 1.0))
    savefig(os.path.join(FIG, "fig12_share.png"))


def fig13():
    """五维退回一维：漏斗（示意）。"""
    dims = ["信息压缩比", "能耗强度", "验证时滞", "观察方差", "纠错穿透率"]
    keep = [False, False, False, False, True]
    fig, ax = plt.subplots(figsize=(5.4, 2.6))
    for i, (d, k) in enumerate(zip(dims, keep)):
        y = 4 - i
        col = PALETTE["green"] if k else "#cfcfcf"
        ax.add_patch(plt.Rectangle((0, y - .32), 2.2, .64, facecolor=col, alpha=.55, edgecolor="none"))
        ax.text(1.1, y, d, ha="center", va="center", fontsize=8.5,
                color="#222" if k else "#777")
        if not k:
            ax.plot([0, 2.2], [y - .32, y + .32], color="#999", lw=.8)
    ax.annotate("", xy=(3.3, 2), xytext=(2.4, 2),
                arrowprops=dict(arrowstyle="->", color="#555", lw=1.2))
    ax.add_patch(plt.Rectangle((3.4, 1.55), 1.5, .9, facecolor=PALETTE["green"], alpha=.25,
                               edgecolor=PALETTE["green"]))
    ax.text(4.15, 2.0, "Γ", ha="center", va="center", fontsize=16)
    ax.text(4.15, .95, "史料估得出的\n只有一个", ha="center", fontsize=7.5, color="#555")
    ax.set_xlim(0, 5.1); ax.set_ylim(-.2, 4.6); ax.axis("off")
    savefig(os.path.join(FIG, "fig13_funnel.png"))


def fig14():
    """节点 → 档位：阶梯（示意，按第 6.6 节表）。"""
    seq = [("79", 2), ("150", 3), ("196", 3), ("215", 4), ("220", 4), ("317", 3),
           ("330", 3), ("399", 1), ("450", 2), ("465", 3), ("486", 3), ("581", 3)]
    names = ["白虎观", "马融郑玄", "屯田", "李典", "九品中正", "流民帅",
             "陶侃", "孙恩卢循", "国史案", "典签", "均田三长", "关陇禅代"]
    fig, ax = plt.subplots(figsize=(6.8, 2.4))
    ax.step(range(len(seq)), [v for _, v in seq], where="mid", color=PALETTE["blue"], lw=1.4)
    ax.plot(range(len(seq)), [v for _, v in seq], "o", ms=5, color=PALETTE["vermillion"])
    ax.set_xticks(range(len(seq)))
    ax.set_xticklabels([f"{n}" for n in names], fontsize=6.2, rotation=40, ha="right")
    ax.set_yticks([1, 2, 3, 4]); ax.set_yticklabels(["Ⅳ", "Ⅲ", "Ⅱ", "Ⅰ"])
    ax.set_ylabel("档位（数值越大越分离）")
    ax.set_ylim(.5, 4.6)
    savefig(os.path.join(FIG, "fig14_nodes_level.png"))


def fig15():
    """三周论战的时间轴（示意）。"""
    fig, ax = plt.subplots(figsize=(6.2, 1.9))
    days = ["第 1 周", "第 2 周", "第 3 周前", "第 3 周中", "第 3 周末"]
    trace = [0, 0, 2, 3, 4]
    ax.plot(range(len(days)), trace, "-o", color=PALETTE["orange"], lw=1.6, ms=5)
    ax.fill_between(range(len(days)), trace, color=PALETTE["orange"], alpha=.12)
    ax.set_xticks(range(len(days))); ax.set_xticklabels(days)
    ax.set_yticks([0, 2, 3, 4]); ax.set_yticklabels(["0 个痕迹", "2 个", "3 个", "4 个（含空白）"])
    ax.set_ylim(-.4, 4.8)
    savefig(os.path.join(FIG, "fig15_week.png"))


def fig16(R):
    """每 50 年一格的 Ⅳ 档占比（样本小，只画点不连线）。"""
    import collections
    bins = collections.defaultdict(lambda: [0, 0])
    for r in R:
        y = int(r["year"])
        b = (y // 50) * 50 + 25
        bins[b][0] += 1
        if r["level"] == "Ⅳ":
            bins[b][1] += 1
    xs = sorted(bins)
    ys = [bins[b][1] / bins[b][0] * 100 for b in xs]
    ns = [bins[b][0] for b in xs]
    fig, ax = plt.subplots(figsize=(6.4, 2.5))
    ax.scatter(xs, ys, s=[12 * n for n in ns], color=PALETTE["vermillion"], alpha=.75, linewidths=0)
    for x, y, n in zip(xs, ys, ns):
        ax.text(x, y + 3, f"n={n}", fontsize=6.5, ha="center", color="#666")
    ax.set_ylim(-5, 105)
    ax.set_xlabel("年份（每 50 年一格）")
    ax.set_ylabel("Ⅳ 档占比 %")
    savefig(os.path.join(FIG, "fig16_share4.png"))


def fig17():
    """Ⅰ 档失败的三种候选（示意，三条互斥路径）。"""
    fig, ax = plt.subplots(figsize=(5.6, 2.4))
    labels = ["规则与现实脱节", "被合法俘获", "分离成本上升"]
    for i, l in enumerate(labels):
        ax.add_patch(plt.Rectangle((.05 + i * 1.1, .25), .95, .5, facecolor=PALETTE["blue"],
                                   alpha=.14, edgecolor=PALETTE["blue"]))
        ax.text(.05 + i * 1.1 + .475, .5, l, ha="center", va="center", fontsize=8.5)
    ax.text(1.7, .07, "示意：三条候选都未被检验（第 13 节留的问题）", ha="center", fontsize=7.5, color="#666")
    ax.set_xlim(0, 3.4); ax.set_ylim(0, .9); ax.axis("off")
    savefig(os.path.join(FIG, "fig17_Ifail.png"))


def fig18():
    """官修史料 → 可计入的边 → Γ 偏高（示意：三段链）。"""
    fig, ax = plt.subplots(figsize=(6.8, 2.4))
    steps = [("官修纪传\n（生成者写的验证报告）", .12, PALETTE["blue"]),
             ("可计入的边有限\nCap ≪ Vol，差额 Δ 落账外", .42, PALETTE["orange"]),
             ("Γ 读数偏高\n组织分离被判成「是」", .72, PALETTE["vermillion"])]
    for txt, x, col in steps:
        ax.add_patch(plt.Rectangle((x, .35), .2, .42, facecolor=col, alpha=.16, edgecolor=col, lw=1.1))
        ax.text(x + .1, .56, txt, ha="center", va="center", fontsize=7.8)
    for x0, x1 in ((.32, .42), (.62, .72)):
        ax.annotate("", xy=(x1, .56), xytext=(x0, .56),
                    arrowprops=dict(arrowstyle="->", color="#555", lw=1.1))
    ax.text(.5, .18, "示意：粗码压掉选任过程，接缝只计可计的边，验证者的可见性因此被系统性低估",
            ha="center", fontsize=7.2, color="#666")
    ax.set_xlim(0, 1); ax.set_ylim(0, .8); ax.axis("off")
    savefig(os.path.join(FIG, "fig18_chain.png"))


def main():
    setup()
    R = rows()
    for fn in (fig01, fig02, fig03, fig04, fig05, fig12, fig16):
        fn(R)
    for fn in (fig06, fig07, fig08, fig09, fig10, fig11, fig13, fig14, fig15, fig17, fig18):
        fn()
    print("figures:", len([f for f in os.listdir(FIG) if f.endswith(".png")]))


if __name__ == "__main__":
    main()

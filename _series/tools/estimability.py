# -*- coding: utf-8 -*-
"""可估性工具 v3：β（分段幂律 + ΔBIC + 断点置换检验）与 ρ̂（含结构性残差率）。

改动（2026-12-05，按外部审读裁决）：
  · 废除「前/后半差 < 0.2」这个魔数，改为**两段连续折线 vs 单段**的 ΔBIC 与断点置换检验；
  · 无 N-序列的系统一律写 NaN，**禁止赋 β=0**（β=0 在标度理论里有确定含义，不能挪用）；
  · 纵轴量从 ρ̂ 深化为**结构性残差率** ρ̂_struct = ρ̂₀ · (1 − W)，W = 残差谱平坦度（白=1，有色=0）；
  · 保留 ρ̂₀（均值参照）与 ρ̂_frontier（前沿参照）两列；没有前沿模型时写 NaN。

用法：
    python estimability.py            # β（写 data 目录由调用方决定）
    python estimability.py --rho      # ρ̂₀ / W / ρ̂_struct
"""
import csv, json, math, os, random, sys

BASE = "D:/0_Article"
SEED = 20261205
N_BOOT = 600
N_PERM = 600
SIZES = 14


# ------------------------------------------------------------------ 载荷
def load_order_pairs():
    out = []
    p = os.path.join(BASE, "hotspot-bills/data/year_zhihu.json")
    if os.path.exists(p):
        d = json.load(open(p, encoding="utf-8"))
        days, first = {}, {}
        for i, (day, items) in enumerate(sorted(d.items())):
            for it in items:
                t = it[0] if isinstance(it, list) else str(it)
                days[t] = days.get(t, 0) + 1
                first.setdefault(t, i)
        out.append(("知乎话题上榜天数", sorted((first[t], float(days[t])) for t in days), "hotspot-bills"))
    p = os.path.join(BASE, "BureauRotationCession/data/control_all.csv")
    if os.path.exists(p):
        pairs = []
        for r in csv.DictReader(open(p, encoding="utf-8-sig")):
            try:
                pairs.append((float(r["start"]), float(r["end"]) - float(r["start"])))
            except Exception:
                pass
        out.append(("官制条目任期", sorted(pairs), "BureauRotationCession"))
    p = os.path.join(BASE, "WorldPeriodization/data/schemes.csv")
    if os.path.exists(p):
        cnt, yr = {}, {}
        for r in csv.DictReader(open(p, encoding="utf-8-sig")):
            s = r["source"]; cnt[s] = cnt.get(s, 0) + 1
            try:
                yr[s] = float(r["year_published"])
            except Exception:
                yr[s] = 0.0
        out.append(("史书分期数", sorted((yr[s], float(c)) for s, c in cnt.items()), "WorldPeriodization"))
    p = os.path.join(BASE, "graph-fracture/data/derived/fracture.csv")
    if os.path.exists(p):
        rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
        out.append(("断裂参数格 K（对照）",
                    [(float(i), float(r["K"])) for i, r in enumerate(rows) if r.get("K")], "graph-fracture"))
    return out


# ------------------------------------------------------------------ β
def scale_curve(xs, rng):
    """块均值曲线：log L → log Var/⟨X⟩²。"""
    N = len(xs); m = sum(xs) / N
    if N < 24 or m == 0:
        return []
    Ls, L = [], 2
    while L <= N // 4:
        Ls.append(L); L = int(round(L * 1.6))
    pts = []
    for L in Ls:
        means = []
        for _ in range(300):
            s = rng.randrange(0, N - L + 1)
            means.append(sum(xs[s:s + L]) / L)
        mm = sum(means) / len(means)
        var = sum((v - mm) ** 2 for v in means) / max(1, len(means) - 1)
        if var > 0 and mm:
            pts.append((math.log(L), math.log(var / (mm * mm))))
    return pts


def ols(pts):
    n = len(pts)
    mx = sum(p[0] for p in pts) / n; my = sum(p[1] for p in pts) / n
    sxx = sum((p[0] - mx) ** 2 for p in pts)
    b = sum((p[0] - mx) * (p[1] - my) for p in pts) / sxx
    a = my - b * mx
    sse = sum((p[1] - (a + b * p[0])) ** 2 for p in pts)
    return a, b, sse


def broken(pts, c):
    """两段连续折线（在 c 处连续，斜率可断）。"""
    left = [p for p in pts if p[0] <= c]
    right = [p for p in pts if p[0] > c]
    if len(left) < 2 or len(right) < 2:
        return None
    a, b1, sse1 = ols(left)
    y_c = a + b1 * c
    # 右段：以 c 为原点拟合
    r2 = [(p[0] - c, p[1] - y_c) for p in right]
    mx = sum(p[0] for p in r2) / len(r2); my = sum(p[1] for p in r2) / len(r2)
    sxx = sum((p[0] - mx) ** 2 for p in r2)
    if sxx == 0:
        return None
    b2 = sum((p[0] - mx) * (p[1] - my) for p in r2) / sxx
    sse2 = sum((p[1] - (y_c + b2 * (p[0] - c))) ** 2 for p in r2)
    return b1, b2, sse1 + sse2


def bic(sse, k, n):
    return n * math.log(max(sse, 1e-18) / n) + k * math.log(n)


def beta_report(pairs, rng):
    xs = [x for _, x in pairs]
    pts = scale_curve(xs, rng)
    if len(pts) < 5:
        return None
    n = len(pts)
    a, b, sse1 = ols(pts)
    best = None
    lo = sorted(p[0] for p in pts)[1]
    hi = sorted(p[0] for p in pts)[-2]
    for i in range(1, 40):
        c = lo + (hi - lo) * i / 40
        r = broken(pts, c)
        if r and (best is None or r[2] < best[2]):
            best = (c,) + r
    if not best:
        return dict(n=n, beta=-b, model="single", dbic=0.0, p=None, beta_low=None,
                    beta_high=None, n_star=None)
    c, b1, b2, sse2 = best
    dbic = bic(sse1, 2, n) - bic(sse2, 4, n)
    # 断点置换检验：单段模型下重抽残差，看 ΔSSE 超出的比例
    resid = [p[1] - (a + b * p[0]) for p in pts]
    cnt = 0
    for _ in range(N_PERM):
        rp = [(p[0], a + b * p[0] + rng.choice(resid)) for p in pts]
        a2, b2_, s1 = ols(rp)
        bb = None
        for i in range(1, 40):
            cc = lo + (hi - lo) * i / 40
            r = broken(rp, cc)
            if r and (bb is None or r[2] < bb[2]):
                bb = (cc,) + r
        if bb and (s1 - bb[2]) >= (sse1 - sse2):
            cnt += 1
    pval = (cnt + 1) / (N_PERM + 1)
    use_broken = (dbic > 6) and (pval < 0.05)
    return dict(n=n, beta=None if use_broken else -b,
                model="broken" if use_broken else "single",
                dbic=round(dbic, 2), p=round(pval, 3),
                beta_low=-b1 if use_broken else None,
                beta_high=-b2 if use_broken else None,
                n_star=round(math.exp(c), 1) if use_broken else None)


# ------------------------------------------------------------------ ρ̂
def _r2(y, h):
    n = len(y); m = sum(y) / n
    sst = sum((v - m) ** 2 for v in y) or 1e-12
    return 1 - sum((v - u) ** 2 for v, u in zip(y, h)) / sst


def spectral_flatness(res):
    """残差谱平坦度 W ∈[0,1]：白噪声 → 1；强自相关 → 0。
    用 DFT 功率谱的几何均值/算术均值（不依赖 scipy）。"""
    n = len(res)
    if n < 8:
        return None
    m = sum(res) / n
    x = [v - m for v in res]
    ps = []
    for k in range(1, n // 2 + 1):
        re = sum(x[t] * math.cos(2 * math.pi * k * t / n) for t in range(n))
        im = sum(x[t] * math.sin(2 * math.pi * k * t / n) for t in range(n))
        ps.append(re * re + im * im + 1e-12)
    geo = math.exp(sum(math.log(v) for v in ps) / len(ps))
    ari = sum(ps) / len(ps)
    return max(0.0, min(1.0, geo / ari))


def rho_report():
    out = []
    p = os.path.join(BASE, "graph-fracture/data/derived/fracture.csv")
    if os.path.exists(p):
        rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
        y = [float(r["K"]) for r in rows]; h = [float(r["K_pred"]) for r in rows]
        res = [a - b for a, b in zip(y, h)]
        r2 = _r2(y, h); W = spectral_flatness(res)
        out.append(dict(system="裂图 K_island", n=len(y), split="全样本（解析，无拟合）",
                        rho0=round(1 - r2, 3), rho_frontier="NaN", capped="否",
                        W=round(W, 3), rho_struct=round((1 - r2) * (1 - W), 3),
                        bias_sd=round(sum(res) / len(res) / max(1e-9, (sum(v ** 2 for v in res) / len(res)) ** .5, ), 2)))
    p = os.path.join(BASE, "capacity-cascade/data/exp_memory.json")
    if os.path.exists(p):
        d = json.load(open(p, encoding="utf-8"))
        curve = sorted(d["hopfield"]["curve"], key=lambda r: r["alpha"])
        f = d["fit"]; test = curve[int(len(curve) * .7):]
        y = [r["overlap"] for r in test]
        h = [f["Ainf"] + (1 - f["Ainf"]) * math.exp(-f["k"] * max(0, r["alpha"] - f["onset"])) for r in test]
        res = [a - b for a, b in zip(y, h)]
        r2 = _r2(y, h); W = spectral_flatness(res)
        out.append(dict(system="遗忘 hopfield 曲线", n=len(test), split="尾 30%%（alpha≥%.2f）" % test[0]["alpha"],
                        rho0=round(1 - r2, 3), rho_frontier="NaN", capped="否",
                        W="NaN" if W is None else round(W, 3),
                        rho_struct="NaN" if W is None else round((1 - r2) * (1 - W), 3),
                        bias_sd="NaN"))

    # 3 Ising |m|(T)：形式模型 = 均值场；SOTA = Onsager 精确解
    p = os.path.join(BASE, "emergence-critical/data/exp_ising.json")
    if os.path.exists(p):
        d = json.load(open(p, encoding="utf-8"))
        pts = sorted([r for r in d["coarse"] if r["L"] == 16], key=lambda r: r["T"])
        y = [r["m"] for r in pts]
        T = [r["T"] for r in pts]
        tc_mf, tc_exact = 4.0, d.get("tc_exact", 2.26919)

        def m_mf(t):
            if t >= tc_mf:
                return 0.0
            lo, hi = 0.0, 1.0
            for _ in range(200):
                mid = (lo + hi) / 2
                if mid - math.tanh(mid * tc_mf / t) > 0:
                    hi = mid
                else:
                    lo = mid
            return (lo + hi) / 2

        def m_exact(t):
            if t >= tc_exact:
                return 0.0
            s = math.sinh(2.0 / t)
            v = 1 - s ** -4
            return v ** 0.125 if v > 0 else 0.0

        h = [m_mf(v) for v in T]
        he = [m_exact(v) for v in T]
        var = sum((v - sum(y) / len(y)) ** 2 for v in y)
        mse = lambda z: sum((a - b) ** 2 for a, b in zip(y, z))
        r2 = 1 - mse(h) / var
        res = [a - b for a, b in zip(y, h)]
        W = spectral_flatness(res)
        rho0_raw = 1 - r2
        out.append(dict(system="Ising 磁化强度 vs 均值场", n=len(y),
                        split=f"L=16，{len(y)} 个温度点（T={T[0]:.1f}–{T[-1]:.1f}）",
                        rho0=round(min(1.0, rho0_raw), 3),
                        capped="是（R²<0，劣于均值）" if rho0_raw > 1 else "否",
                        rho_frontier=round((mse(h) - mse(he)) / var, 3),
                        W=round(W, 3), rho_struct=round(min(1.0, rho0_raw * (1 - W)), 3),
                        bias_sd=round(sum(res) / len(res) / max(1e-9, (sum(v * v for v in res) / len(res)) ** .5), 2)))


        # 注：分区算 ρ̂ 会失真——窄窗内 Var(D) 变小，MSE/Var 爆炸（实测三个分区全撞到 1.0 上限）。
        #     故 ρ̂ 只在**同一评估域**上算，不做子窗分解。此条已写进 §3。
    for r in out:
        print(f"  {r['system']:24s} n={r['n']:3d}  ρ̂₀={r['rho0']:+.3f}  Δρ̂={r['rho_frontier']}  W={r['W']}  ρ̂_struct={r['rho_struct']}")
    q = os.path.join(BASE, "_series/review/estimability-rho.csv")
    with open(q, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.DictWriter(fh, fieldnames=["system", "n", "split", "rho0", "capped", "rho_frontier", "W", "rho_struct", "bias_sd"])
        w.writeheader(); w.writerows(out)
    print("写了", q)


SINGULAR = [
    ("心理学流派（24）", 24, "无自然次序（按论题排，非时间）"),
    ("史学争论（30 场）", 30, "无自然次序"),
    ("二十个领域", 20, "无自然次序"),
    ("四十条同构声明", 40, "无自然次序"),
    ("被埋没案例（24）", 24, "次序=沉寂年份，但样本内重复取值多，块不可分"),
]


def main():
    if "--rho" in sys.argv:
        print("ρ̂₀ / W / ρ̂_struct")
        rho_report(); return
    rng = random.Random(SEED)
    rows = []
    print("β：单段 vs 两段连续折线（ΔBIC > 6 且置换检验 p<0.05 才算断裂）")
    for name, pairs, repo in load_order_pairs():
        r = beta_report(pairs, rng)
        if not r:
            print(f"  {name}: 点数不足，写 NaN"); continue
        print(f"  {name:20s} n_pts={r['n']:2d}  模型={r['model']:6s}  β={r['beta']}  "
              f"β_low={r['beta_low']} β_high={r['beta_high']} N*={r['n_star']} ΔBIC={r['dbic']} p={r['p']}")
        rows.append(dict(system=name, repo=repo, n_pts=r["n"], model=r["model"],
                         beta="NaN" if r["beta"] is None else round(r["beta"], 3),
                         beta_low="NaN" if r["beta_low"] is None else round(r["beta_low"], 3),
                         beta_high="NaN" if r["beta_high"] is None else round(r["beta_high"], 3),
                         n_star="NaN" if r["n_star"] is None else r["n_star"],
                         dbic=r["dbic"], p_perm=r["p"]))
    for name, n, why in SINGULAR:
        rows.append(dict(system=name, repo="—", n_pts=n, model="singular", beta="NaN",
                         beta_low="NaN", beta_high="NaN", n_star="NaN", dbic="NaN", p_perm="NaN"))
    q = os.path.join(BASE, "_series/review/estimability-beta.csv")
    with open(q, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.DictWriter(fh, fieldnames=["system", "repo", "n_pts", "model", "beta",
                                           "beta_low", "beta_high", "n_star", "dbic", "p_perm"])
        w.writeheader(); w.writerows(rows)
    print("写了", q)


if __name__ == "__main__":
    main()

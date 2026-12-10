# -*- coding: utf-8 -*-
"""成片响度报告：ebur128 的 100 ms 帧 → 10 秒窗最大/最小/CDF。用法：python scripts/audio_report.py out/wide.mp4"""
import subprocess, sys, re, io, os

FF = os.environ.get("FF", "ffmpeg")
src = sys.argv[1] if len(sys.argv) > 1 else "out/wide.mp4"
out = sys.argv[2] if len(sys.argv) > 2 else "audio-report.txt"

p = subprocess.run([FF, "-hide_banner", "-nostats", "-i", src, "-af", "ebur128=peak=true",
                    "-f", "null", "-"], stderr=subprocess.PIPE)
txt = p.stderr.decode("utf-8", "replace")

M, S, T = [], [], []
for line in txt.splitlines():
    m = re.search(r"t:\s*([0-9.]+).*?M:\s*(-?[0-9.]+)\s*S:\s*(-?[0-9.]+)", line)
    if m:
        T.append(float(m.group(1))); M.append(float(m.group(2))); S.append(float(m.group(3)))
summary = {}
for key, pat in (("I", r"I:\s*(-?[0-9.]+) LUFS"), ("LRA", r"LRA:\s*(-?[0-9.]+) LU"),
                 ("TP", r"Peak:\s*(-?[0-9.]+) dBFS")):
    mm = re.findall(pat, txt.split("Summary:")[-1] if "Summary:" in txt else txt)
    if mm: summary[key] = float(mm[-1])

def win(vals, ts, span=10.0):
    buckets = {}
    for v, t in zip(vals, ts):
        if v <= -70: continue
        k = int(t // span)
        buckets.setdefault(k, []).append(10 ** (v / 10.0))
    out = []
    for k in sorted(buckets):
        xs = buckets[k]
        if len(xs) < span * 5:   # 窗内样本不足 5 s，不报
            continue
        out.append((k * span, 10 * __import__("math").log10(sum(xs) / len(xs))))
    return out

W = win(M, T)
Mv = [v for v in M if v > -70]
Mv_sorted = sorted(Mv)
def pct(q):
    i = min(len(Mv_sorted) - 1, max(0, int(round(q * (len(Mv_sorted) - 1)))))
    return Mv_sorted[i]

lines = []
lines.append("响度报告 · %s" % src)
lines.append("生成：ffmpeg ebur128（100 ms 帧）→ 10 s 窗聚合；脚本 scripts/audio_report.py")
lines.append("")
lines.append("一 整片")
lines.append("  整合响度 I      %.1f LUFS      （目标 −14.0 ±0.5）" % summary.get("I", float("nan")))
lines.append("  真峰 TP         %.1f dBTP      （目标 −1.5 ~ −1.0）" % summary.get("TP", float("nan")))
lines.append("  响度范围 LRA    %.1f LU        （母带级骑行后；v2 是 16.1）" % summary.get("LRA", float("nan")))
lines.append("")
lines.append("二 10 秒窗（%d 个）" % len(W))
if W:
    vals = [v for _, v in W]
    lines.append("  最大 %.1f LUFS @ %d s" % (max(vals), W[vals.index(max(vals))][0]))
    lines.append("  最小 %.1f LUFS @ %d s" % (min(vals), W[vals.index(min(vals))][0]))
    lines.append("  极差 %.1f LU（验收：前后 10 秒差 ≤1.5 LU）" % (max(vals) - min(vals)))
    lines.append("  首窗 %.1f ／ 末窗 %.1f ／ 差 %.1f LU" % (vals[0], vals[-1], abs(vals[0] - vals[-1])))
    lines.append("  逐窗：")
    for at, v in W:
        bar = "█" * max(0, int(round((v + 20) * 3)))
        lines.append("    %3d–%3d s  %6.1f  %s" % (at, at + 10, v, bar))
lines.append("")
lines.append("三 瞬时响度 CDF（100 ms 帧，M）")
lines.append("  样本 %d" % len(Mv))
for q in (0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95):
    lines.append("  P%02d  %6.1f LUFS" % (int(q * 100), pct(q)))
lines.append("  ≥ −16 LUFS 的比例：%.0f%%" % (100.0 * sum(1 for v in Mv if v >= -16) / len(Mv)))
lines.append("  ≥ −18 LUFS 的比例：%.0f%%" % (100.0 * sum(1 for v in Mv if v >= -18) / len(Mv)))
lines.append("")
lines.append("四 自动化")
lines.append("  呼吸 16 处：−6 dB，0.25 s 斜坡，各压 1.2 s（不再整刀静音）")
lines.append("  声断 1 处：450 国史案折断瞬间，0.25 s 全静音（全片仅此一次）")
lines.append("  片头淡入 0.5 s；片尾淡出 0.9 s；BGM 无人声、无音效")
lines.append("")
io.open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
sys.stdout.reconfigure(encoding="utf-8", errors="replace"); print("\n".join(lines[:22]))

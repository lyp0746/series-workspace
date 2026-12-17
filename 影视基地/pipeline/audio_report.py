# -*- coding: utf-8 -*-
"""响度报告：人声与成片各一份（ebur128 100 ms 帧 → 10 s 窗 ＋ CDF）。

用法：python pipeline/audio_report.py [片目] [--voice voice.wav] [--master bgm/master.mp3]
"""
import json, io, math, os, re, subprocess, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILMS = os.path.join(BASE, "films")
FF = os.environ.get("FF", "ffmpeg")


def probe(path):
    p = subprocess.run([FF, "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    t = p.stderr
    M, S, T = [], [], []
    for line in t.splitlines():
        m = re.search(r"t:\s*([0-9.]+).*?M:\s*(-?[0-9.]+)\s*S:\s*(-?[0-9.]+)", line)
        if m:
            T.append(float(m.group(1))); M.append(float(m.group(2))); S.append(float(m.group(3)))
    tail = t.split("Summary:")[-1]
    I = float(re.findall(r"I:\s*(-?[0-9.]+) LUFS", tail)[-1]) if re.findall(r"I:\s*(-?[0-9.]+) LUFS", tail) else float("nan")
    LRA = float(re.findall(r"LRA:\s*(-?[0-9.]+) LU", tail)[-1]) if re.findall(r"LRA:\s*(-?[0-9.]+) LU", tail) else float("nan")
    TP = float(re.findall(r"Peak:\s*(-?[0-9.]+) dBFS", tail)[-1]) if re.findall(r"Peak:\s*(-?[0-9.]+) dBFS", tail) else float("nan")
    return {"I": I, "LRA": LRA, "TP": TP, "M": M, "T": T}


def windows(M, T, span=10.0):
    b = {}
    for v, t in zip(M, T):
        if v <= -70: continue
        b.setdefault(int(t // span), []).append(10 ** (v / 10.0))
    out = []
    for k in sorted(b):
        if len(b[k]) < span * 5: continue
        out.append((k * span, 10 * math.log10(sum(b[k]) / len(b[k]))))
    return out


def section(title, r, note=""):
    L = ["", "── %s ──%s" % (title, ("　" + note) if note else "")]
    L.append("  整合响度 I      %.1f LUFS" % r["I"])
    L.append("  真峰 TP         %.1f dBTP" % r["TP"])
    L.append("  响度范围 LRA    %.1f LU" % r["LRA"])
    W = windows(r["M"], r["T"])
    if W:
        vals = [v for _, v in W]
        L.append("  10 秒窗 %d 个：最大 %.1f（%ds）／最小 %.1f（%ds）／极差 %.1f LU"
                 % (len(W), max(vals), W[vals.index(max(vals))][0], min(vals),
                    W[vals.index(min(vals))][0], max(vals) - min(vals)))
    Mv = sorted(v for v in r["M"] if v > -70)
    if Mv:
        q = lambda p: Mv[min(len(Mv) - 1, max(0, int(round(p * (len(Mv) - 1)))))]
        L.append("  瞬时 CDF（%d 帧）：P10 %.1f／P50 %.1f／P90 %.1f"
                 % (len(Mv), q(0.10), q(0.50), q(0.90)))
        L.append("  ≥ −18 LUFS 的比例 %.0f%%" % (100.0 * sum(1 for v in Mv if v >= -18) / len(Mv)))
    return L


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    opts = dict(a[2:].split("=", 1) for a in argv if a.startswith("--"))
    ds = sorted(d for d in os.listdir(FILMS) if os.path.isdir(os.path.join(FILMS, d)))
    D = os.path.join(FILMS, args[0] if args else ds[0])
    vpath = opts.get("voice") or os.path.join(D, "voice.wav")
    mpath = opts.get("master") or os.path.join(D, "bgm", "master.mp3")
    voice = json.load(io.open(os.path.join(D, "voice.json"), encoding="utf-8")) \
        if os.path.exists(os.path.join(D, "voice.json")) else {}

    L = ["响度报告 · %s" % os.path.basename(D.rstrip("/\\")),
         "生成：ffmpeg ebur128（100 ms 帧）→ 10 s 窗聚合；脚本 pipeline/audio_report.py", ""]
    mixp = os.path.join(D, "bgm", "mix.json")
    mx = json.load(io.open(mixp, encoding="utf-8")) if os.path.exists(mixp) else {}
    L.append("一 混音目标")
    L.append("  人声 %+.1f LUFS｜BGM %+.1f LUFS｜人声段 duck %.0f dB｜整片 %.1f ±0.5 LUFS｜真峰 ≤ −1.0 dBTP"
             % (mx.get("voice_lufs", -16.0), mx.get("bgm_lufs", -18.0),
                mx.get("duck_db", -9.0), mx.get("master_lufs", -14.0)))
    if mx.get("bgm_segments_db"):
        L.append("  BGM 分段 %s dB（开场 %s／收束 %s）"
                 % (mx["bgm_segments_db"], mx.get("bgm_open_db"), mx.get("bgm_close_db")))
    if voice:
        plan = voice.get("voice_plan") or {}
        spk = voice.get("speakers") or {}
        desc = " / ".join("%s %s(%s)" % (k, p["voice"], p["rate"])
                          for k, p in sorted(plan.items()))
        L.append("  配音：%s · %s · %s" % (voice.get("model", "?"), voice.get("date", "?"), desc))
        L.append("  声部字数：" + "  ".join("%s %.0f%%" % (k, (v.get("share") or 0) * 100)
                                    for k, v in sorted(spk.items())))
        L.append("  说词 %d 字／%d 句；语音总长 %.0f s（%.2f 字/秒）"
                 % (voice.get("total_chars", 0), len(voice.get("lines", [])),
                    voice.get("speech_sec", 0),
                    voice.get("total_chars", 1) / max(1, voice.get("speech_sec", 1))))
    if mx.get("master_sec"):
        L.append("  音轨对位：分镜 %.2f s ＋ 片头署名 %.1f s = 画面 %.2f s｜master %.2f s｜差 %+.2f s（门 ≤ 0.30）"
                 % (mx["shots_sec"], mx.get("credit_sec", 0.0), mx["total_sec"],
                    mx["master_sec"], mx["master_sec"] - mx["total_sec"]))
    vr = probe(vpath)
    L += section("人声（voice.wav，混音前原始）", vr,
                 "mix.py 归一到 −16.0 LUFS（本片补 %+.1f dB）" % (mx.get("voice_lufs", -16.0) - vr["I"]))
    L += section("成片（master）", probe(mpath), "目标 −14.0 LUFS／TP ≤ −1.2")
    L += ["", "二 自动化", "  每句从刀首 +0.08 s 起播，不跨刀；人声段 BGM 自动 duck 9 dB（0.15 s 斜坡）",
          "  呼吸点（breathe）单刀 BGM 压 6 dB／1.2 s；片头淡入 0.5 s；片尾淡出 0.9 s（在 BGM 床上，混音前完成）", ""]
    out = os.path.join(D, "audio-report.txt")
    io.open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print("\n".join(L[:26]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
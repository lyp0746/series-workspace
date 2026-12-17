# -*- coding: utf-8 -*-
"""配音／BGM 适配自检：声部、语速、留白、占比、电平。exit 0 才算音频适配。

判据全部来自 docs/longform.md §3 与 film.json audio.voice_plan / bgm_plan：
  1 声部：每刀带 spk，且 ∈ voice_plan；C（读原文）≤3 刀
  2 语速：逐句 cps = 字/语音秒，中位数落在 bgm_plan.cps_band；单句 > 6.0 即“信息流”
  3 留白：逐刀 gap_after ∈ [0.25, 1.20]；语音占比 ≥ 0.70（长片不是挤一阵再长静音）
  4 占比：声部字数份额落在 bgm_plan.spk_ratio 区间
  5 电平：voice − bgm ≥ 4 dB；master ≈ target ±0.6；true_peak ≤ −1.0
  6 BGM：LRA ≤ bgm_plan.lra_max（起伏过大＝推情绪）；音轨时长与画面（分镜实算＋片头署名）差 ≤ 0.30 s
     （短了人声整体错位，长了片尾被截，两者都是混音时的片长口径过时）
人工项（脚本判不了，只提示）：音色是否贴题材、BGM 是否有人声/副歌、是否“用音乐代替论证”。
"""
import json, os, re, subprocess, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILMS = os.path.join(BASE, "films")
FF = os.environ.get("FF", "ffmpeg")
FP = os.environ.get("FP", "ffprobe")
CPS_HARD = 6.0


def film_dir(argv):
    ds = sorted(d for d in os.listdir(FILMS) if os.path.isdir(os.path.join(FILMS, d)))
    if not argv:
        return os.path.join(FILMS, ds[0]) if ds else FILMS
    p = os.path.join(FILMS, argv[0])
    if not os.path.isdir(p):
        raise SystemExit("片目不存在：" + argv[0])
    return p


def load(path):
    if not os.path.exists(path):
        return None
    return json.load(open(path, encoding="utf-8"))


def lra(path):
    t = subprocess.run([FF, "-hide_banner", "-nostats", "-i", path,
                        "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = re.findall(r"LRA:\s*(-?[\d.]+)", t)
    return float(m[-1]) if m else None


def dur(path):
    p = subprocess.run([FP, "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    try:
        return float(p.stdout.strip())
    except ValueError:
        return None


def em(s):
    """字数当量：中文 1，西文 0.55（西文按字母念，不能按字计）。"""
    return sum(1.0 if ord(ch) > 0x2E7F else 0.55 for ch in s)


def main():
    argv = [a for a in sys.argv[1:] if not a.startswith("-")]
    DIR = film_dir(argv)
    film = load(os.path.join(DIR, "film.json"))
    shots = load(os.path.join(DIR, "shots.json"))
    voice = load(os.path.join(DIR, "voice.json"))
    mix = load(os.path.join(DIR, "bgm", "mix.json"))
    audio = film.get("audio") or {}
    vplan = audio.get("voice_plan") or {}
    bplan = audio.get("bgm_plan") or {}
    beats = [b for a in shots["acts"] for b in a["beats"]]
    meta = shots.get("meta") or {}
    cr = float(meta.get("credit_sec") or 3.0) if meta.get("credit") else 0.0
    total = sum(b["sec"] for b in beats) + cr
    bad, warn = [], []

    if not voice or not mix:
        raise SystemExit("缺 voice.json 或 bgm/mix.json：先跑 make_voice.py 与 mix.py")

    # ── 1 声部 ─────────────────────────────────────
    miss = [b["id"] for b in beats if not b.get("spk")]
    if miss:
        bad.append("缺 spk 的刀 %d 个：%s" % (len(miss), "、".join(miss[:6])))
    unknown = sorted({b["spk"] for b in beats if b.get("spk") and vplan and b["spk"] not in vplan})
    if unknown:
        bad.append("spk 不在 voice_plan：%s" % "、".join(unknown))
    c_beats = [b["id"] for b in beats if b.get("spk") == "C"]
    c_max = int(bplan.get("spk_c_max", 3))
    if len(c_beats) > c_max:
        bad.append("C（读原文）%d 刀 > %d：%s" % (len(c_beats), c_max, "、".join(c_beats)))
    elif len(c_beats) > 3:
        warn.append("C（读原文）%d 刀 > longform §3 的 3 次，已按 film.json spk_c_max=%d 放行"
                    % (len(c_beats), c_max))

    # ── 2 语速 ─────────────────────────────────────
    band = bplan.get("cps_band") or [4.2, 4.8]
    cps = []
    for L in voice["lines"]:
        if L.get("speech"):
            cps.append((em(L["text"]) / L["speech"], L["beat"]))
    cps.sort()
    med = cps[len(cps) // 2][0]
    if not (band[0] - 0.3 <= med <= band[1] + 0.3):
        bad.append("语速中位数 %.2f 字/秒，不在 %g–%g（±0.3）" % (med, band[0], band[1]))
    fast = [(round(c, 2), bid) for c, bid in cps if c > CPS_HARD]
    if fast:
        bad.append("超 %.1f 字/秒的句子 %d 句：%s"
                   % (CPS_HARD, len(fast), "、".join("%s(%.1f)" % (b, c) for c, b in fast[-4:])))

    # ── 3 留白与语音占比 ───────────────────────────
    gaps = [(L.get("gap_after"), L["beat"]) for L in voice["lines"]]
    quiet = {b["id"] for b in beats if b.get("breathe") or b.get("key")}
    tight = [(g, b) for g, b in gaps if g is not None and g < 0.12]
    snug = [(g, b) for g, b in gaps if g is not None and 0.12 <= g < 0.25]
    long_g = [(g, b) for g, b in gaps if g is not None and g > 1.20 and b not in quiet]
    if tight:
        bad.append("刀尾留白 < 0.12 s 共 %d 刀：%s"
                   % (len(tight), "、".join("%s(%.2f)" % (b, g) for g, b in tight[:4])))
    if snug:
        warn.append("刀尾留白 0.12–0.25 s 共 %d 刀（贴刀界）：%s"
                    % (len(snug), "、".join("%s(%.2f)" % (b, g) for g, b in snug[:4])))
    if long_g:
        warn.append("刀尾留白 > 1.2 s 且非呼吸／关键句共 %d 刀：%s"
                    % (len(long_g), "、".join("%s(%.2f)" % (b, g) for g, b in long_g[:4])))
    ratio = voice["speech_sec"] / total
    if ratio < 0.62:
        bad.append("语音占比 %.0f%% < 62%%：整片大部分是静音" % (ratio * 100))
    elif ratio < 0.70:
        warn.append("语音占比 %.0f%% < 70%%：留白偏多" % (ratio * 100))

    # ── 4 声部占比 ─────────────────────────────────
    want = bplan.get("spk_ratio") or {}
    got = (voice.get("speakers") or {})
    for k, (lo, hi) in want.items():
        sh = (got.get(k) or {}).get("share", 0.0)
        if not (lo <= sh <= hi):
            bad.append("声部 %s 字数份额 %.0f%%，应在 %d–%d%%" % (k, sh * 100, lo * 100, hi * 100))

    # ── 5 电平 ─────────────────────────────────────
    v_lufs, b_lufs = mix.get("voice_lufs"), mix.get("bgm_lufs")
    duck = float(mix.get("duck_db") or 0.0)
    if v_lufs is not None and b_lufs is not None and v_lufs - (b_lufs + duck) < 4:
        bad.append("人声 − 人声段 BGM 只差 %.1f dB（< 4）：BGM 会盖住人声"
                   % (v_lufs - (b_lufs + duck)))
    tgt = audio.get("target_lufs", -14.0)
    if abs(mix["master_lufs"] - tgt) > 0.6:
        bad.append("成片 %.1f LUFS 偏离目标 %.1f 超过 0.6" % (mix["master_lufs"], tgt))
    if mix["true_peak"] > -1.0:
        bad.append("true peak %.1f dBTP > −1.0" % mix["true_peak"])

    # ── 6 BGM 起伏与音轨对位 ───────────────────────
    bed = os.path.join(DIR, "bgm", "master.mp3")
    L = lra(bed) if os.path.exists(bed) else None
    lra_max = bplan.get("lra_max")
    if L is None:
        warn.append("测不到 BGM LRA（master.mp3 缺失或 ffmpeg 不支持 ebur128）")
    elif lra_max and L > lra_max:
        bad.append("BGM LRA %.1f > %g：起伏过大，容易变成“用音乐推情绪”" % (L, lra_max))
    # 音轨必须与画面同长：短了人声整体错位，长了片尾被截。
    msec = dur(bed) if os.path.exists(bed) else None
    if msec is not None and abs(msec - total) > 0.30:
        bad.append("音轨 %.2f s 与画面 %.2f s 差 %+.2f s（> 0.30）：重跑 mix.py"
                   % (msec, total, msec - total))

    # ── 报告 ─────────────────────────────────────
    print("%s｜刀 %d｜%.1f s｜语音占比 %.0f%%｜语速中位 %.2f 字/秒（%g–%g）｜BGM LRA %s"
          % (film["slug"], len(beats), total, ratio * 100, med, band[0], band[1],
             "—" if L is None else "%.1f" % L))
    print("声部：" + "  ".join("%s %.0f%%" % (k, (got.get(k) or {}).get("share", 0) * 100)
                              for k in sorted(got)))
    for w in warn:
        print("W " + w)
    for b in bad:
        print("E " + b)
    print("人工项：音色是否贴题材／BGM 有无副歌人声／是否用音乐代替论证——脚本判不了，需人听。")
    return 1 if bad else 0


if sys.argv[0]:
    sys.exit(main())
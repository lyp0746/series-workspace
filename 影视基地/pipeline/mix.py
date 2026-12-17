# -*- coding: utf-8 -*-
"""混音：人声 −16 LUFS ＋ BGM −18 LUFS（人声段 duck 9 dB）→ 整片 loudnorm −14 LUFS / TP −1.2。

用法：python pipeline/mix.py [片目] [--keep]
产物：films/<片目>/bgm/master.mp3（渲染器只放这一条）、bgm/mix.json
     中间件（bgm/_mix 下 7 条 160 MB 级 WAV）默认在成片写出后删除，加 --keep 保留以便复查。

BGM 床：片目 bgm/bed-v3.mp3 ＞ bgm/bed.mp3 ＞ 共享 assets/bgm/bed-v3.mp3（同一首，跨集复用）。
床短于片长时按 6 s 等功率交叉淡化自动续接（先剥掉首尾 0.5／1.0 s 的淡入淡出，避免接缝二次衰减），
不再出现“片尾没有 BGM”。全片只用一首曲，续接是同曲接同曲，不是混剪。
"""
import io, json, math, os, re, shutil, struct, subprocess, sys, wave

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILMS = os.path.join(BASE, "films")
FF = os.environ.get("FF", "ffmpeg")
FP = os.environ.get("FP", "ffprobe")
SR = 48000
DUCK_DB = 9.0        # 人声段 BGM 压 9 dB
RAMP = 0.15          # 斜坡秒
XFADE = 6.0          # 床续接的交叉淡化秒
HEAD_CUT = 0.5       # 床首淡入被剥掉的秒数
TAIL_CUT = 1.0       # 床尾淡出被剥掉的秒数
VOICE_I = -16.0
BGM_I = -18.0
MASTER_I = -14.0
MASTER_TP = -1.2


def run(*a):
    p = subprocess.run([FF, "-v", "error", "-y"] + list(a), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise SystemExit("ffmpeg 失败（%d）：\n%s" % (p.returncode, p.stderr.strip()[-1200:]))


def loud(path, extra=""):
    p = subprocess.run([FF, "-hide_banner", "-nostats", "-i", path, "-af",
                        (extra + "," if extra else "") + "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    t = p.stderr
    i = re.findall(r"I:\s*(-?[0-9.]+) LUFS", t)
    tp = re.findall(r"Peak:\s*(-?[0-9.]+) dBFS", t)
    return (float(i[-1]) if i else float("nan")), (float(tp[-1]) if tp else float("nan"))


def norm2(src, dst, I, TP, LRA=11):
    """loudnorm 两遍。"""
    p = subprocess.run([FF, "-hide_banner", "-nostats", "-i", src, "-af",
                        "loudnorm=I=%s:TP=%s:LRA=%s:print_format=json" % (I, TP, LRA),
                        "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = p.stderr
    g = lambda k: re.search(r'"%s"\s*:\s*"?(-?[0-9.]+)"?' % k, m).group(1)
    run("-i", src, "-af",
        "loudnorm=I=%s:TP=%s:LRA=%s:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s" %
        (I, TP, LRA, g("input_i"), g("input_tp"), g("input_lra"), g("input_thresh"), g("target_offset")),
        "-ar", str(SR), "-ac", "2", dst)


def dur(path):
    p = subprocess.run([FP, "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    try:
        return float(p.stdout.strip())
    except ValueError:
        raise SystemExit("读不到时长（不是音频文件？）：" + path)


def bed_src(D):
    """BGM 床查找顺序：片目 bed-v3.mp3 ＞ 片目 bed.mp3 ＞ 共享 assets/bgm/bed-v3.mp3。"""
    for p in (os.path.join(D, "bgm", "bed-v3.mp3"), os.path.join(D, "bgm", "bed.mp3"),
              os.path.join(BASE, "assets", "bgm", "bed-v3.mp3")):
        if os.path.exists(p):
            return p
    raise SystemExit("找不到 BGM 床：先跑 build_bgm.sh，或放 assets/bgm/bed-v3.mp3")


def fit_bed(src, dst, total):
    """把床铺到片长：够长直接截，不够按 6 s 等功率交叉淡化续接。

    续接前先剥掉首 0.5 s／尾 1.0 s——床本身带淡入淡出，若留着，接缝处会二次衰减成凹坑。
    返回实际铺了几段（1 = 没续接）。
    """
    L = dur(src)
    unit = max(0.1, L - HEAD_CUT - TAIL_CUT)
    if L >= total - 0.05:
        run("-i", src, "-t", "%.3f" % total, "-ar", str(SR), "-ac", "2", dst)
        return 1, L
    n = 1
    while unit + (n - 1) * (unit - XFADE) < total - 0.05:
        n += 1
    ins = []
    for _ in range(n):
        ins += ["-i", src]
    parts = ["[%d:a]atrim=start=%.3f:end=%.3f,asetpts=PTS-STARTPTS,aresample=%d[s%d]"
             % (i, HEAD_CUT, L - TAIL_CUT, SR, i) for i in range(n)]
    prev = "s0"
    for i in range(1, n):
        parts.append("[%s][s%d]acrossfade=d=%.1f:c1=tri:c2=tri[x%d]" % (prev, i, XFADE, i))
        prev = "x%d" % i
    run(*ins, "-filter_complex", ";".join(parts), "-map", "[%s]" % prev,
        "-t", "%.3f" % total, "-ar", str(SR), "-ac", "2", dst)
    return n, L


def duck(src, dst, spans, duration):
    """按人声区间给人声段 BGM 压 DUCK_DB（含 0.15 s 斜坡）。"""
    w = wave.open(src, "rb"); n = w.getnframes(); ch = w.getnchannels()
    a = struct.unpack("<%dh" % (n * ch), w.readframes(n)); w.close()
    gain = [1.0] * n
    k = 10 ** (-DUCK_DB / 20.0)
    for (s, e) in spans:
        i0, i1 = int(s * SR), int(e * SR)
        r = int(RAMP * SR)
        for i in range(max(0, i0 - r), min(n, i0)):
            gain[i] = min(gain[i], 1 - (1 - k) * (i - (i0 - r)) / r)
        for i in range(i0, min(n, i1)):
            gain[i] = min(gain[i], k)
        for i in range(max(0, i1), min(n, i1 + r)):
            gain[i] = min(gain[i], k + (1 - k) * (i - i1) / r)
    out = [0] * (n * ch)
    for i in range(n):
        g = gain[i]
        for c in range(ch):
            out[i * ch + c] = max(-32768, min(32767, int(a[i * ch + c] * g)))
    o = wave.open(dst, "wb"); o.setnchannels(ch); o.setsampwidth(2); o.setframerate(SR)
    o.writeframes(struct.pack("<%dh" % (n * ch), *out)); o.close()


def seg_expr(bounds, gains, ramp=5.0):
    """按幕做分段电平：bounds 为分界秒，gains 为线性增益（段数 = 界数 + 1）。
    段界前后 ramp 秒线性过渡，返回 ffmpeg volume 表达式。"""
    e = "%.6f" % gains[-1]
    for i in range(len(bounds) - 1, -1, -1):
        b, gl, gr = bounds[i], gains[i], gains[i + 1]
        lo, hi = b - ramp, b + ramp
        e = ("if(lt(t,%.3f),%.6f,if(lt(t,%.3f),%.6f+(%.6f)*(t-%.3f)/%.3f,%s))"
             % (lo, gl, hi, gl, gr - gl, lo, 2 * ramp, e))
    return e


def db2g(db):
    return 10 ** (float(db) / 20.0)


def main(argv):
    dirs = sorted(d for d in os.listdir(FILMS) if os.path.isdir(os.path.join(FILMS, d)))
    D = os.path.join(FILMS, argv[0] if argv else dirs[0])
    film = json.load(io.open(os.path.join(D, "film.json"), encoding="utf-8"))
    voice = json.load(io.open(os.path.join(D, "voice.json"), encoding="utf-8"))
    shots = json.load(io.open(os.path.join(D, "shots.json"), encoding="utf-8"))
    tmp = os.path.join(D, "bgm", "_mix"); os.makedirs(tmp, exist_ok=True)
    # 片头署名卡：无旁白的一段，人声与幕段界整体后移 CR 秒；BGM 从第 0 帧就走
    meta = shots.get("meta") or {}
    CR = float(meta.get("credit_sec") or 3.0) if meta.get("credit") else 0.0
    # 片长以分镜实算为准：film.json 的 duration_sec 是抄写值，改分镜后不会自动跟着变，
    # 一旦过时就出现“音轨比画面短/长”，人声错位或片尾被截。这里实算并回写。
    shots_sec = sum(b["sec"] for a in shots["acts"] for b in a["beats"])
    total = shots_sec + CR
    old = film.get("duration_sec")
    if old is None or abs(float(old) - shots_sec) > 0.05:
        print("片长回写：film.json duration_sec %s → %.2f（按分镜实算）"
              % ("缺" if old is None else "%.2f" % float(old), shots_sec))
        film["duration_sec"] = round(shots_sec, 2)
        json.dump(film, io.open(os.path.join(D, "film.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=2)
    if CR:
        print("片头署名 %.1f s：人声后移 %.1f s，总长 %.1f s" % (CR, CR, total))

    vwav = os.path.join(D, "voice.wav")
    v16 = os.path.join(tmp, "voice-16.wav")
    norm2(vwav, v16, VOICE_I, -3.0, 9)
    v16b = os.path.join(tmp, "voice-16b.wav")
    d = VOICE_I - loud(v16)[0]
    run("-i", v16, "-af", "volume=%.2fdB" % d, "-ar", str(SR), "-ac", "2", v16b)
    v16 = v16b
    print("人声 %.1f LUFS（补 %.2f dB）" % (loud(v16)[0], d))

    bgm_src = bed_src(D)
    bfit = os.path.join(tmp, "bgm-fit.wav")
    n_bed, L_bed = fit_bed(bgm_src, bfit, total)
    if n_bed > 1:
        print("BGM 床 %.1f s < 片长 %.1f s → 同曲续接 %d 段（%.1f s 交叉淡化）"
              % (L_bed, total, n_bed, XFADE))
    b20 = os.path.join(tmp, "bgm-20.wav")
    run("-i", bfit, "-af", "loudnorm=I=%s:TP=-6:LRA=8" % BGM_I,
        "-ar", str(SR), "-ac", "2", b20)
    print("BGM", loud(b20))

    # 按幕分段电平（结构变化，不是情绪推起）
    bplan = (film.get("audio") or {}).get("bgm_plan") or {}
    a = shots["acts"]
    b1 = a[0]["sec"]
    b2 = b1 + a[1]["sec"]
    b3 = b2 + a[2]["sec"]
    sdb = bplan.get("segments_db") or [0.0] * 3
    open_sec = min(float(bplan.get("open_sec", 0)), b1 / 2)
    close_sec = min(float(bplan.get("close_sec", 0)), a[2]["sec"] / 2)
    bounds = [CR + open_sec, CR + b1, CR + b2, CR + b3 - close_sec]
    gains = [db2g(bplan.get("open_db", sdb[0])), db2g(sdb[0]), db2g(sdb[1]),
             db2g(sdb[2]), db2g(bplan.get("close_db", sdb[-1]))]
    expr = seg_expr(bounds, gains, float(bplan.get("seg_ramp", 5.0)))
    bseg = os.path.join(tmp, "bgm-seg.wav")
    run("-i", b20, "-af", "volume='%s':eval=frame" % expr, "-ar", str(SR), "-ac", "2", bseg)
    print("BGM 分段 %s dB（过渡 %.0f s）" % (sdb, float(bplan.get("seg_ramp", 5.0))))

    spans = [(l["start"] + CR, l["start"] + CR + l["speech"]) for l in voice["lines"]]
    bduck = os.path.join(tmp, "bgm-duck.wav")
    duck(bseg, bduck, spans, total)

    mixwav = os.path.join(tmp, "mix.wav")
    dly = ("[0:a]adelay=%d|%d[v0]" % (int(CR * 1000), int(CR * 1000))) if CR else "[0:a]anull[v0]"
    run("-i", v16, "-i", bduck, "-filter_complex",
        "%s;[v0][1:a]amix=inputs=2:duration=longest:normalize=0[a]" % dly, "-map", "[a]",
        "-t", "%.3f" % total, "-ar", str(SR), "-ac", "2", mixwav)
    master = os.path.join(tmp, "master.wav")
    norm2(mixwav, master, MASTER_I, MASTER_TP, 8)
    I, TP = loud(master)
    print("成片 %.1f LUFS / %.1f dBTP" % (I, TP))

    out = os.path.join(D, "bgm", "master.mp3")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    run("-i", master, "-c:a", "libmp3lame", "-b:a", "256k", out)
    json.dump({"mode": "master", "master": os.path.relpath(out, D).replace("\\", "/"),
               "bed": os.path.relpath(bgm_src, BASE).replace("\\", "/"),
               "bed_sec": round(L_bed, 2), "bed_segments": n_bed, "bed_xfade_sec": XFADE,
               "credit_sec": round(CR, 2), "shots_sec": round(shots_sec, 2),
               "total_sec": round(total, 2), "master_sec": round(dur(out), 2),
               "voice_lufs": VOICE_I, "bgm_lufs": BGM_I, "duck_db": -DUCK_DB,
               "bgm_segments_db": sdb, "bgm_open_db": bplan.get("open_db"),
               "bgm_close_db": bplan.get("close_db"),
               "master_lufs": round(I, 1), "true_peak": round(TP, 1)},
              io.open(os.path.join(D, "bgm", "mix.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("写出", out)
    if "--keep" not in sys.argv:
        shutil.rmtree(tmp, ignore_errors=True)
        print("清理中间件 bgm/_mix（加 --keep 保留）")
    return 0


if __name__ == "__main__":
    sys.exit(main([a for a in sys.argv[1:] if not a.startswith("-")]))
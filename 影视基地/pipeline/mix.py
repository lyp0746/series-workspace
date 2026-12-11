# -*- coding: utf-8 -*-
"""混音：人声 −16 LUFS ＋ BGM −20 LUFS（人声段 duck 6 dB）→ 整片 loudnorm −14 LUFS / TP −1.2。

用法：python pipeline/mix.py [片目]
产物：films/<片目>/bgm/master.mp3（渲染器只放这一条）、audio-report.txt
"""
import io, json, math, os, re, struct, subprocess, sys, wave

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILMS = os.path.join(BASE, "films")
FF = os.environ.get("FF", "ffmpeg")
SR = 48000
DUCK_DB = 6.0        # 人声段 BGM 压 6 dB
RAMP = 0.15          # 斜坡秒
VOICE_I = -16.0
BGM_I = -20.0
MASTER_I = -14.0
MASTER_TP = -1.2


def run(*a):
    subprocess.run([FF, "-v", "error", "-y"] + list(a), check=True)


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


def main(argv):
    dirs = sorted(d for d in os.listdir(FILMS) if os.path.isdir(os.path.join(FILMS, d)))
    D = os.path.join(FILMS, argv[0] if argv else dirs[0])
    film = json.load(io.open(os.path.join(D, "film.json"), encoding="utf-8"))
    voice = json.load(io.open(os.path.join(D, "voice.json"), encoding="utf-8"))
    tmp = os.path.join(D, "bgm", "_mix"); os.makedirs(tmp, exist_ok=True)
    total = film["duration_sec"]

    vwav = os.path.join(D, "voice.wav")
    vstem = os.path.join(D, "voice-16.wav")
    v16 = os.path.join(tmp, "voice-16.wav")
    norm2(vwav, v16, VOICE_I, -3.0, 9)
    v16b = os.path.join(tmp, "voice-16b.wav")
    d = VOICE_I - loud(v16)[0]
    run("-i", v16, "-af", "volume=%.2fdB" % d, "-ar", str(SR), "-ac", "2", v16b)
    v16 = v16b
    run("-i", v16, "-ar", str(SR), "-ac", "2", vstem)
    print("人声 %.1f LUFS（补 %.2f dB）" % (loud(vstem)[0], d))

    bgm_src = os.path.join(D, "bgm", "bed-v3.mp3")
    b20 = os.path.join(tmp, "bgm-20.wav")
    run("-i", bgm_src, "-t", "%.3f" % total, "-af", "loudnorm=I=%s:TP=-6:LRA=8" % BGM_I,
        "-ar", str(SR), "-ac", "2", b20)
    print("BGM", loud(b20))

    spans = [(l["start"], l["start"] + l["speech"]) for l in voice["lines"]]
    bduck = os.path.join(tmp, "bgm-duck.wav")
    duck(b20, bduck, spans, total)

    mixwav = os.path.join(tmp, "mix.wav")
    run("-i", v16, "-i", bduck, "-filter_complex",
        "[0:a][1:a]amix=inputs=2:duration=first:normalize=0[a]", "-map", "[a]",
        "-t", "%.3f" % total, "-ar", str(SR), "-ac", "2", mixwav)
    master = os.path.join(tmp, "master.wav")
    norm2(mixwav, master, MASTER_I, MASTER_TP, 8)
    I, TP = loud(master)
    print("成片 %.1f LUFS / %.1f dBTP" % (I, TP))

    out = os.path.join(D, "bgm", "master.mp3")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    run("-i", master, "-c:a", "libmp3lame", "-b:a", "256k", out)
    json.dump({"mode": "master", "master": os.path.relpath(out, D).replace("\\", "/"),
               "voice_lufs": VOICE_I, "bgm_lufs": BGM_I, "duck_db": -DUCK_DB,
               "master_lufs": round(I, 1), "true_peak": round(TP, 1)},
              io.open(os.path.join(D, "bgm", "mix.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("写出", out)
    return 0


if __name__ == "__main__":
    sys.exit(main([a for a in sys.argv[1:] if not a.startswith("-")]))

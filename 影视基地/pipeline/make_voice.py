# -*- coding: utf-8 -*-
"""配音：逐刀 TTS → 吸附刀界 → voice.wav ＋ voice.json。

用法：python pipeline/make_voice.py [片目] [--rate=+45%] [--voice=zh-CN-YunjianNeural]
要求：edge-tts（pip install edge-tts）；ffmpeg 在 PATH 或 FF 环境变量。
一句一刀：每句从刀首 +0.08 s 起播，不跨刀；刀长不够先 atempo 挤到 −0.12 s，再不够就报出来改词。
"""
import asyncio, io, json, os, subprocess, sys, datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILMS = os.path.join(BASE, "films")
FF = os.environ.get("FF", "ffmpeg")
FP = os.environ.get("FP", "ffprobe")
FPS = 30
LEAD = 0.08          # 句首留白（秒）
TAIL = 0.12          # 句尾必须留白（秒）
MAX_TEMPO = 1.12     # atempo 上限，超过就改词不改刀

VOICE = "zh-CN-YunjianNeural"
RATE = "+45%"
PITCH = "-2Hz"


def film_dir(argv):
    dirs = sorted(d for d in os.listdir(FILMS) if os.path.isdir(os.path.join(FILMS, d)))
    if not argv:
        return os.path.join(FILMS, dirs[0])
    p = os.path.join(FILMS, argv[0])
    if not os.path.isdir(p):
        raise SystemExit("片目不存在：" + argv[0])
    return p


def dur(path):
    return float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", path], capture_output=True, text=True).stdout)


async def tts(text, out, rate, voice, pitch):
    import edge_tts
    for i in range(3):
        try:
            await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(out)
            if os.path.getsize(out) > 2000:
                return True
        except Exception as e:
            print("  retry", i, e)
    return False


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    opts = dict(a[2:].split("=", 1) for a in argv if a.startswith("--"))
    D = film_dir(args)
    film = json.load(io.open(os.path.join(D, "film.json"), encoding="utf-8"))
    shots = json.load(io.open(os.path.join(D, "shots.json"), encoding="utf-8"))
    rate, voice, pitch = opts.get("rate", RATE), opts.get("voice", VOICE), opts.get("pitch", PITCH)
    vdir = os.path.join(D, "voice"); os.makedirs(vdir, exist_ok=True)
    tmp = os.path.join(vdir, "_tmp"); os.makedirs(tmp, exist_ok=True)

    beats = [b for a in shots["acts"] for b in a["beats"]]
    total = sum(b["sec"] for b in beats)
    gstart, t = {}, 0.0
    for b in beats:
        gstart[b["id"]] = t; t += b["sec"]

    lines, chars, fit_bad, tempo_fix = [], 0, [], []
    seg_paths = []
    for i, b in enumerate(beats):
        txt = b.get("voice") or "".join(b["caps"])
        chars += len(txt)
        raw = os.path.join(tmp, b["id"] + ".mp3")
        if not os.path.exists(raw):
            ok = asyncio.run(tts(txt, raw, rate, voice, pitch))
            if not ok:
                raise SystemExit("TTS 失败：" + b["id"])
        d = dur(raw)
        slot = b["sec"] - LEAD - TAIL
        fixed = raw
        if d > slot:
            k = d / slot
            if k > MAX_TEMPO:
                fit_bad.append((b["id"], round(d, 2), round(b["sec"], 2), len(txt)))
                k = MAX_TEMPO
            tempo_fix.append((b["id"], round(k, 3)))
            fixed = os.path.join(tmp, b["id"] + ".fit.wav")
            subprocess.run([FF, "-v", "error", "-y", "-i", raw, "-filter:a", "atempo=%.4f" % k,
                            "-ar", "48000", "-ac", "1", fixed], check=True)
            d = dur(fixed)
        # 每刀一段：静音 LEAD ＋ 语音 ＋ 静音补足到刀长
        seg = os.path.join(tmp, "%02d_%s.wav" % (i, b["id"]))
        subprocess.run([FF, "-v", "error", "-y", "-i", fixed,
                        "-af", "aresample=48000,adelay=%d|%d,apad" % (int(LEAD * 1000), int(LEAD * 1000)),
                        "-t", "%.3f" % b["sec"], "-ac", "1", "-ar", "48000", seg], check=True)
        seg_paths.append(seg)
        lines.append({"beat": b["id"], "start": round(gstart[b["id"]] + LEAD, 3),
                      "dur": round(dur(seg) - LEAD - (b["sec"] - LEAD - d), 2),
                      "speech": round(d, 2), "chars": len(txt), "text": txt})
        if (i + 1) % 8 == 0:
            print("  TTS %d/%d" % (i + 1, len(beats)))

    # 拼成整条 voice.wav
    lst = os.path.join(tmp, "list.txt")
    io.open(lst, "w", encoding="utf-8").write(
        "".join("file '%s'\n" % p.replace("\\", "/") for p in seg_paths))
    vwav = os.path.join(D, "voice.wav")
    subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                    "-ar", "48000", "-ac", "1", vwav], check=True)

    # 句级时长按“实际语音”重算（不把静音算进去）
    for L, b in zip(lines, beats):
        L["dur"] = L["speech"]
        L["gap_after"] = round(b["sec"] - LEAD - L["speech"], 2)

    meta = {
        "model": "edge-tts 7.4.2（Microsoft Edge 在线语音）",
        "voice": voice,
        "rate": rate,
        "pitch": pitch,
        "date": datetime.date.today().isoformat(),
        "note": "纪录片腔、中低音；片尾标注「配音：edge-tts · zh-CN-YunjianNeural」，不冒充真人。",
        "total_chars": chars,
        "total_sec": round(total, 2),
        "speech_sec": round(sum(L["speech"] for L in lines), 1),
        "lines": lines,
    }
    io.open(os.path.join(D, "voice.json"), "w", encoding="utf-8").write(
        json.dumps(meta, ensure_ascii=False, indent=1))
    print("voice.wav %.1fs｜%d 句｜%d 字｜语音 %.0fs（%.2f 字/秒）" %
          (dur(vwav), len(lines), chars, meta["speech_sec"], chars / meta["speech_sec"]))
    if tempo_fix:
        print("atempo 调整：", tempo_fix)
    if fit_bad:
        print("E 这些句子即使 %.2fx 也放不下，请改词：" % MAX_TEMPO)
        for x in fit_bad:
            print("   ", x)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

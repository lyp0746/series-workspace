# -*- coding: utf-8 -*-
"""从 shots.json ＋ voice.json 生成 narration.md（句级时间码，供照读与后期对轨）。

用法：python pipeline/make_narration.py [片目]
"""
import json, io, os, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILMS = os.path.join(BASE, "films")


def tc(t):
    return "%d:%04.1f" % (int(t // 60), t - 60 * int(t // 60))


def main(argv):
    ds = sorted(d for d in os.listdir(FILMS) if os.path.isdir(os.path.join(FILMS, d)))
    D = os.path.join(FILMS, argv[0] if argv else ds[0])
    film = json.load(io.open(os.path.join(D, "film.json"), encoding="utf-8"))
    shots = json.load(io.open(os.path.join(D, "shots.json"), encoding="utf-8"))
    vp = os.path.join(D, "voice.json")
    voice = json.load(io.open(vp, encoding="utf-8")) if os.path.exists(vp) else None
    vmap = {l["beat"]: l for l in voice["lines"]} if voice else {}

    acts = shots["acts"]
    meta = shots.get("meta") or {}
    CR = float(meta.get("credit_sec") or 3.0) if meta.get("credit") else 0.0
    t, total_chars = CR, 0
    L = []
    L.append("# 解说词（配音稿 ＋ 句级时间码）")
    L.append("")
    L.append("《%s：%s》｜%d 幕｜%.1f s（分镜 %.1f s ＋ 片头署名 %.1f s）"
             % (film["title"], film["subtitle"], len(acts), film["duration_sec"] + CR,
                film["duration_sec"], CR))
    if voice:
        L.append("")
        plan = voice.get("voice_plan") or {}
        spk = voice.get("speakers") or {}
        rows = []
        for k in sorted(plan):
            p = plan[k]
            sh = (spk.get(k) or {}).get("share")
            rows.append("%s＝%s（rate %s，pitch %s%s）"
                        % (k, p["voice"], p["rate"], p["pitch"],
                           "" if sh is None else "，%.0f%%" % (sh * 100)))
        L.append("配音：**%s**（%s，%s）——AI 语音，非真人。" % (" / ".join(rows), voice["model"], voice["date"]))
    L.append("")
    L.append("一句一刀：每句从刀首 +0.08 s 起播，不跨刀；时间码 = 句中语音的起点与时长（按成片计时，已含片头署名 %.1f s）。" % CR)
    L.append("")
    L.append("| 时间码 | 语音时长 | 刀 | 字幕 | 句 |")
    L.append("|---|---|---|---|---|")
    for a in acts:
        L.append("| **%s** | | | | **幕 %s · %s** |" % (tc(t), a["id"], a["title"]))
        for b in a["beats"]:
            v = vmap.get(b["id"])
            dur = "%.1f s" % v["speech"] if v else "—"
            caps = " / ".join(b["caps"])
            L.append("| %s | %s | %s | %s | %s |" % (tc(t), dur, b["id"], caps,
                                                    ("%s｜" % b.get("spk")) if b.get("spk") else ""))
            total_chars += len(b.get("voice") or "".join(b["caps"]))
            t += b["sec"]
    L.append("")
    L.append("共 %d 句｜%d 字｜%.1f s｜%.2f 字/秒（按整片时长）" %
             (sum(len(a["beats"]) for a in acts), total_chars, t, total_chars / t))
    L.append("")
    L.append("## 连读稿")
    L.append("")
    for a in acts:
        L.append("### 幕 %s · %s" % (a["id"], a["title"]))
        L.append("")
        for b in a["beats"]:
            L.append(b.get("voice") or "".join(b["caps"]))
        L.append("")
    io.open(os.path.join(D, "narration.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print("narration.md：%d 句 / %d 字 / %.1f s" % (sum(len(a["beats"]) for a in acts), total_chars, t))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
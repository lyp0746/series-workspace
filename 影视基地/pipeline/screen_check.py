# -*- coding: utf-8 -*-
"""屏幕完整性抽检：从成片抽帧，检查贴边/截断（外边框内不应有墨点）。

用法：python pipeline/screen_check.py [片目] [--per=60] [--file=out/<标题>-wide.mp4]
判据：画面外 2% 边带内，非纸色像素占比 < 0.5%（时间轴与页脚都在安全区内）。
豁免：`interrupt` 那一刀（三档跳切推近，条子按设计推出右边界）逐帧列出、不计入判据；
      全片只允许 1 处（`check_shots.py` 已钉死），豁免范围因此有界。
密度：每幕 60 帧（≈每 0.83 s 一帧）。旧版每幕 4 帧会漏掉 4.7 s 宽的缺陷窗口，
      那是假绿；采样不足时不许报“过”。
"""
import os, subprocess, sys, json, io

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILMS = os.path.join(BASE, "films")
FF = os.environ.get("FF", "ffmpeg")
PAPER = (247, 244, 236)      # theme.paper
TOL = 10                      # 与纸色的容差
SAMPLES = 60                  # 每幕抽几帧


def frame_rgb24(path, t, w, h):
    p = subprocess.run([FF, "-v", "error", "-ss", "%.2f" % t, "-i", path, "-frames:v", "1",
                        "-vf", "scale=%d:%d" % (w, h), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True)
    return p.stdout, w, h


def edge_frac(buf, w, h, band=0.02):
    bx, by = int(w * band), int(h * band)
    ink = tot = 0
    for y in range(h):
        edge_y = y < by or y >= h - by
        row = y * w * 3
        for x in range(w):
            if not (edge_y or x < bx or x >= w - bx):
                continue
            i = row + x * 3
            r, g, b = buf[i], buf[i + 1], buf[i + 2]
            tot += 1
            if abs(r - PAPER[0]) > TOL or abs(g - PAPER[1]) > TOL or abs(b - PAPER[2]) > TOL:
                ink += 1
    return ink / max(1, tot)


def main(argv):

    args, opts, i = [], {}, 0

    while i < len(argv):

        a = argv[i]

        if a.startswith("--"):

            if "=" in a:

                k, v = a[2:].split("=", 1)

            else:

                k = a[2:]

                i += 1

                v = argv[i] if i < len(argv) else ""

            opts[k] = v

        else:

            args.append(a)

        i += 1
    ds = sorted(d for d in os.listdir(FILMS) if os.path.isdir(os.path.join(FILMS, d)))
    D = os.path.join(FILMS, args[0] if args else ds[0])
    film = json.load(io.open(os.path.join(D, "film.json"), encoding="utf-8"))
    shots = json.load(io.open(os.path.join(D, "shots.json"), encoding="utf-8"))
    src = opts.get("file") or os.path.join(D, "out", "%s-wide.mp4" % film["title"])
    if not os.path.exists(src):
        raise SystemExit("找不到成片：" + src)
    per = int(opts.get("per", SAMPLES))
    band = 0.02
    # 抽检尺寸按被检文件的实际画幅（douyin 是 9:16，不能按 16:9 缩放）
    sizes = film.get("sizes") or {}
    tag = "douyin" if "douyin" in os.path.basename(src) else "wide"
    w0, h0 = sizes.get(tag) or (1920, 1080)
    fw = 480
    fh = int(round(fw * h0 / float(w0)))
    if fh < 1:
        fh = 1

    # 片头署名卡占前 CR 秒（无旁白），成片里的每一刀整体后移 CR 秒；
    # 抽帧时刻必须按成片时间落，否则整片错位 CR 秒（interrupt 豁免窗会漏判）。
    meta = shots.get("meta") or {}
    CR = float(meta.get("credit_sec") or 3.0) if meta.get("credit") else 0.0

    # 刀的时间窗（豁免范围由 interrupt 刀决定，幕数不再写死 6）
    beats, t = [], CR
    for a in shots["acts"]:
        for b in a["beats"]:
            beats.append((b["id"], t, t + b["sec"], bool(b.get("interrupt"))))
            t += b["sec"]
    iv_wins = [(bt0, bt1) for _, bt0, bt1, iv in beats if iv]

    bad, rows, exempt = [], [], []
    t0 = CR
    for a in shots["acts"]:
        for k in range(per):
            at = t0 + a["sec"] * (k + 0.5) / per
            buf, w, h = frame_rgb24(src, at, fw, fh)
            if len(buf) < w * h * 3:
                bad.append("取帧失败 t=%.1f" % at)
                continue
            frac = edge_frac(buf, w, h, band)
            if any(bt0 <= at < bt1 for bt0, bt1 in iv_wins):
                exempt.append((at, frac))
                continue
            rows.append((at, frac))
            if frac > 0.005:
                bad.append("t=%.1f 边带墨点 %.2f%%（>0.5%%）" % (at, frac * 100))
        t0 += a["sec"]

    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if CR:
        print("片头署名 %.1f s：抽帧与豁免窗已按成片时间后移 %.1f s" % (CR, CR))
    print("抽检 %d 帧（每幕 %d 帧），外 %d%% 边带墨点占比：" % (len(rows), per, int(band * 100)))
    for at, f in rows:
        print("  %6.1f s  %5.2f%%" % (at, f * 100))
    if exempt:
        print("豁免 %d 帧（interrupt 三档推近，条子按设计越出右边界）：" % len(exempt))
        for at, f in exempt:
            print("  %6.1f s  %5.2f%%  豁免" % (at, f * 100))
    if bad:
        print("E " + "\nE ".join(bad))
        return 1
    print("过：无贴边、无截断（时间轴与页脚都在 %d%% 安全区内）" % int(band * 100))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
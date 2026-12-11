# -*- coding: utf-8 -*-
"""屏幕完整性抽检：从成片抽帧，检查贴边/截断（外边框内不应有墨点）。

用法：python pipeline/screen_check.py [片目] [--per=4] [--file=out/<标题>-wide.mp4]
判据：画面外 2% 边带内，非纸色像素占比 < 0.5%（时间轴与页脚都在安全区内）。
"""
import os, subprocess, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILMS = os.path.join(BASE, "films")
FF = os.environ.get("FF", "ffmpeg")
PAPER = (247, 244, 236)      # theme.paper
TOL = 10                      # 与纸色的容差
SAMPLES = 4                   # 每幕抽几帧


def frame_rgb24(path, t, w=480):
    h = int(round(w * 9 / 16))
    p = subprocess.run([FF, "-v", "error", "-ss", "%.2f" % t, "-i", path, "-frames:v", "1",
                        "-vf", "scale=%d:%d" % (w, h), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True)
    return p.stdout, w, h


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    opts = dict(a[2:].split("=", 1) for a in argv if a.startswith("--"))
    ds = sorted(d for d in os.listdir(FILMS) if os.path.isdir(os.path.join(FILMS, d)))
    D = os.path.join(FILMS, args[0] if args else ds[0])
    import json, io
    film = json.load(io.open(os.path.join(D, "film.json"), encoding="utf-8"))
    src = opts.get("file") or os.path.join(D, "out", "%s-wide.mp4" % film["title"])
    if not os.path.exists(src):
        raise SystemExit("找不到成片：" + src)
    per = int(opts.get("per", SAMPLES))
    total = film["duration_sec"]
    band = 0.02

    bad, rows = [], []
    for act in range(6):
        t0 = total * act / 6.0
        for k in range(per):
            t = t0 + (total / 6.0) * (k + 0.5) / per
            buf, w, h = frame_rgb24(src, t)
            if len(buf) < w * h * 3:
                bad.append("取帧失败 t=%.1f" % t); continue
            bx, by = int(w * band), int(h * band)
            ink = 0; tot = 0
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
            frac = ink / max(1, tot)
            rows.append((t, frac))
            if frac > 0.005:
                bad.append("t=%.1f 边带墨点 %.2f%%（>0.5%%）" % (t, frac * 100))
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print("抽检 %d 帧（每幕 %d 帧），外 %d%% 边带墨点占比：" % (len(rows), per, int(band * 100)))
    for t, f in rows:
        print("  %6.1f s  %5.2f%%" % (t, f * 100))
    if bad:
        print("E " + "\nE ".join(bad)); return 1
    print("过：无贴边、无截断（时间轴与页脚都在 2%% 安全区内）")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

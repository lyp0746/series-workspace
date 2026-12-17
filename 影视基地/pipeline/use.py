# -*- coding: utf-8 -*-
"""切换当前片目：把 films/<dir>/film.json 与 shots.json 内联成 src/current.ts。

用法：python pipeline/use.py "三种世家-E5-秦到宋的一千五百年"
切换后 src/current.ts 变化，Remotion 立刻按新片渲染；不改渲染器。
"""
import io, json, os, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILMS = os.path.join(BASE, "films")

def main(argv):
    dirs = sorted(d for d in os.listdir(FILMS) if os.path.isdir(os.path.join(FILMS, d)))
    if not argv:
        print("可用片目："); [print("  ", d) for d in dirs]; return 0
    d = argv[0]
    p = os.path.join(FILMS, d)
    if not os.path.isdir(p):
        print("找不到片目：", d); return 1
    film = json.load(io.open(os.path.join(p, "film.json"), encoding="utf-8"))
    shots = json.load(io.open(os.path.join(p, "shots.json"), encoding="utf-8"))
    out = ('// 由 pipeline/use.py 生成，不要手改。\n'
           'export const FILM = ' + json.dumps(film, ensure_ascii=False, indent=2) + ' as const;\n'
           'export const SHOTS = ' + json.dumps(shots, ensure_ascii=False, indent=2) + ' as const;\n')
    io.open(os.path.join(BASE, "src", "current.ts"), "w", encoding="utf-8", newline="\n").write(out)
    beats = shots.get("beats") or [b for a in shots.get("acts", []) for b in a.get("beats", [])]
    total = sum(b.get("sec", 0) for b in beats)
    # BGM 复制到稳定路径：渲染器只认 assets/bgm/bed.mp3
    au = film.get("audio", {})
    src_bgm = os.path.join(p, au.get("master") or au.get("bgm", ""))
    if os.path.exists(src_bgm):
        import shutil
        dst = os.path.join(BASE, "assets", "bgm", "bed.mp3")
        if os.path.exists(dst):
            os.remove(dst)
        try:
            os.link(src_bgm, dst)
        except OSError:
            shutil.copyfile(src_bgm, dst)
    print(f"当前片目：{film['title']}：{film['subtitle']}（{len(beats)} 刀 / {total:.1f}s）")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
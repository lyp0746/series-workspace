# -*- coding: utf-8 -*-
"""只刷「手写工作台」的数据，不动外壳。

用途：有些仓库的工作台是手写的（带自定义交互图，例如《真空球》的相位图），
不能用 make_station.build() 覆盖——那样会丢掉交互件。改完正文后，用本工具
把 <repo>/assets/<repo>-station.html 里的 `const D = {...}` 重新按 source/ 生成，
外壳、脚本与交互图一律不动。

用法：
    "$PY" _series/tools/refresh_station_data.py constraint-collapse
    加 --check 只比对，不写盘。
"""
from __future__ import annotations

import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import make_station as MS  # noqa: E402

MARK = "const D = "


def find_blob(t: str):
    """返回 (起点, 终点)：`const D = ` 之后的第一个完整 JSON 对象。"""
    i = t.find(MARK)
    if i < 0:
        raise SystemExit("找不到 `const D = `（本仓工作台不是这一版模板？）")
    s = t.index("{", i)
    depth, k, in_str, esc = 0, s, False, False
    while k < len(t):
        c = t[k]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return s, k + 1
        k += 1
    raise SystemExit("数据块没有闭合")


def main(argv):
    check = "--check" in argv
    repos = [a for a in argv if not a.startswith("--")]
    if not repos:
        raise SystemExit(__doc__)
    for repo in repos:
        path = os.path.join(MS.HERE, repo, "assets", f"{repo}-station.html")
        t = io.open(path, encoding="utf-8").read()
        s, e = find_blob(t)
        old = json.loads(t[s:e])
        data = MS.collect_book(repo) if repo in MS.BOOKS or os.path.isdir(
            os.path.join(MS.HERE, repo, "source")) and os.path.exists(
            os.path.join(MS.HERE, repo, "source", "parts.json")) else MS.collect_paper(repo)
        for c in data["chapters"]:
            c["html"] = MS.annotate_vars(c["html"], data["labs"])
        # 只换与正文同源的部分，其余（手写交互用的键）保留
        for k in ("title", "subtitle", "author", "date", "chapters", "cards", "parts"):
            if k in data:
                old[k] = data[k]
        new = json.dumps(old, ensure_ascii=False)
        if check:
            print(f"{repo}: 旧 {e - s:,} 字符 / 新 {len(new):,} 字符 "
                  f"（{'有变化' if new != t[s:e] else '一致'}）")
            continue
        io.open(path, "w", encoding="utf-8").write(t[:s] + new + t[e:])
        print(f"wrote {path}（数据 {e - s:,} → {len(new):,} 字符；外壳未动）")


if __name__ == "__main__":
    main(sys.argv[1:])

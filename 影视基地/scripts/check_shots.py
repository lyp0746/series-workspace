# -*- coding: utf-8 -*-
"""分镜自检：时长、镜长分布、呼吸点、每镜元素与数字上限、颜色合法。exit 0 = 过。"""
import json, os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAL = {"paper","ink","sub","gold","line","grey","a","b","c"}
OK_TYPE = {"title","text","band","axis","dot","grey","arrow"}

def main():
    d = json.load(open(os.path.join(BASE, "shots", "shots.json"), encoding="utf-8"))
    bad, warn = [], []
    total = sum(s["sec"] for s in d)
    if abs(total - 90) > 0.5:
        warn.append(f"总时长 {total:.1f}s（目标 90s）")
    secs = [s["sec"] for s in d]
    for s in d:
        if not (8.0 <= s["sec"] <= 14.0):
            bad.append(f'{s["id"]} 段长 {s["sec"]}s 不在 8–14（段，不是刀）')
        n = s.get("cuts", 0)
        if not (2 <= n <= 4):
            bad.append(f'{s["id"]} 刀数 {n} 不在 2–4')
        else:
            cut = s["sec"] / n
            if not (2.8 <= cut <= 5.5):
                bad.append(f'{s["id"]} 每刀 {cut:.2f}s 不在 2.8–5.5')
        heads = [e for e in s["elements"] if e["type"] in ("text","band","arrow")]
        if len(heads) > 3:
            warn.append(f'{s["id"]} 正文元素 {len(heads)} 个（上限 3；标题/轴/点/灰条不计）')
        txt = " ".join(e.get("text","") for e in s["elements"])
        txt = re.sub(r"\d{4}\s*[-年]\s*\d{1,2}(\s*[-月]\s*\d{1,2})?\s*[—–-]?\s*(\d{1,2}-\d{1,2})?", "DATE", txt)
        nums = re.findall(r"\d+", txt)
        if len(nums) > 1:
            warn.append(f'{s["id"]} 出现 {len(nums)} 个数字：{nums}')
        for e in s["elements"]:
            if e["type"] not in OK_TYPE:
                bad.append(f'{s["id"]} 未知元素类型 {e["type"]}')
            c = e.get("color")
            if c and c not in PAL:
                bad.append(f'{s["id"]} 颜色 {c} 不在 theme 里')
    # 连续三镜同长
    for i in range(len(secs) - 2):
        if abs(secs[i]-secs[i+1]) < 0.2 and abs(secs[i+1]-secs[i+2]) < 0.2:
            bad.append(f"{d[i]['id']}–{d[i+2]['id']} 连续三段同长 {secs[i]}s")
    # 呼吸点
    marks = [(s["id"], s.get("breathe")) for s in d if s.get("breathe")]
    if len(marks) < 3:
        warn.append(f"呼吸点只有 {len(marks)} 处（建议 3 处：约 22／50／74 秒）")
    # 累计秒，核对呼吸点落位
    acc = 0.0
    for s in d:
        acc += s["sec"]
        if s.get("breathe"):
            print(f'  呼吸 {s["id"]} 结束于 {acc:.1f}s ({s["breathe"]})')
    for b in bad: print("E ", b)
    for w in warn: print("w ", w)
    print(f'{len(d)} 镜｜{total:.1f}s｜呼吸 {len(marks)}｜元素 {sum(len(s["elements"]) for s in d)}')
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())

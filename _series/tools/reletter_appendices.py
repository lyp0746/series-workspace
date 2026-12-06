# -*- coding: utf-8 -*-
"""把附录重排到 A–F 规范字母（对标《粗码》），并同步全书引用。

模型：
  · 一个“源块” = chapter 里的一个 <h2> 段（整个 appendix_x.html 或 `文件#k`）。
  · 表/图编号以**图注里的字母**为准（同一文件里可能换字母），逐条按出现顺序
    在目标字母内重编，得到 (旧字母, 旧号) → (新字母, 新号) 的唯一映射；
    若出现同一 (旧字母, 旧号) 指向两个不同结果，直接报冲突、不落盘。
  · 段号（h3 的 X.n）在目标字母内连续重编。
  · 全书 `附录 X`、`表 X.n`、`图 X.n`、`X.n 节` 按映射改写（占位符两阶段）。

用法：python reletter_appendices.py <book> [--write]
"""
import os, re, sys

BASE = "D:/0_Article"

PLAN = {
    "hotspot-bills": [
        ("D", ["appendix_a.html@可证伪登记簿"]),
        ("B", ["appendix_a.html@速查与数据", "appendix_a.html@可复算清单"]),
        ("E", ["appendix_b.html", "appendix_a.html@术语与合并词典", "appendix_c.html",
               "appendix_d.html", "appendix_a.html@速查与问答"]),
        ("F", ["appendix_a.html@边界、免责与延伸"]),
    ],
    "knowledge-tradeoffs": [
        ("E", ["appendix_a.html", "appendix_b.html", "appendix_d.html", "appendix_e.html"]),
        ("F", ["appendix_c.html", "appendix_f.html"]),
    ],
    "impossibility-triangle": [
        ("A", ["appendix_a.html"]),
        ("D", ["appendix_b.html"]),
        ("E", ["appendix_c.html", "appendix_e.html"]),
        ("F", ["appendix_d.html"]),
    ],
    "interpretation-tradeoff": [
        ("B", ["appendix_a.html"]),
        ("D", ["appendix_b.html"]),
        ("E", ["appendix_c.html", "appendix_d.html", "appendix_e.html"]),
        ("F", ["appendix_f.html"]),
    ],
    "capacity-cascade": [
        ("A", ["appendix_a.html"]),
        ("B", ["appendix_b.html"]),
        ("D", ["appendix_c.html"]),
        ("E", ["appendix_d.html", "appendix_e.html"]),
        ("F", ["appendix_f.html"]),
    ],
    "distinction-evolution": [
        ("A", ["appendix_a.html", "appendix_f.html"]),
        ("B", ["appendix_b.html"]),
        ("D", ["appendix_e.html"]),
        ("E", ["appendix_d.html", "appendix_f2.html"]),
    ],
    "entropy-spiral": [
        ("A", ["appendix_a.html"]),
        ("B", ["appendix_b.html"]),
        ("C", ["appendix_c.html"]),
        ("D", ["appendix_d.html"]),
        ("E", ["appendix_e.html"]),
        ("F", ["appendix_f.html"]),
    ],
}

TITLES = {
    "A": "形式化与证明", "B": "数据与复现", "C": "协议与稳健性",
    "D": "可证伪登记簿", "E": "工具与清单", "F": "否证线总表",
}


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s)


def split_file(text):
    out = []
    for p in re.split(r"(?=<h2)", text):
        m = re.match(r"<h2[^>]*>(.*?)</h2>", p, re.S)
        if not m:
            continue
        body = p[m.end():]
        subs = re.split(r"(?=<h3)", body)
        out.append((m.group(1), subs[0], [x for x in subs[1:] if x.strip()]))
    return out


def renum_captions(text, tmap, fmap):
    """把 text 里的 表/图 X.n 换成映射后的编号（未命中的原样保留）。"""
    def rep(m):
        kind, lt, num = m.group(1), m.group(2), int(m.group(3))
        v = (tmap if kind == "表" else fmap).get((lt, num))
        return f"{kind} {v[0]}.{v[1]}" if v else m.group(0)
    return re.sub(r"(表|图) ([A-F])\.(\d+)", rep, text)


def main():
    book = sys.argv[1]
    write = "--write" in sys.argv
    src = os.path.join(BASE, book, "source")
    plan = PLAN[book]

    cache = {}

    def get(f):
        if f not in cache:
            cache[f] = open(os.path.join(src, f), encoding="utf-8").read()
        return cache[f]

    blocks = []
    for target, specs in plan:
        for spec in specs:
            if "@" in spec:
                f, _, key = spec.partition("@")
                chunks = split_file(get(f))
                k = next(i for i, c in enumerate(chunks) if key in c[0])
            elif "#" in spec:
                f, _, idx = spec.partition("#")
                chunks = split_file(get(f))
                k = int(idx)
            else:
                f = spec
                chunks = split_file(get(f))
                k = 0
            blocks.append((target, f, k) + chunks[k])

    # ---- 表/图映射：逐条按出现顺序
    tmap, fmap = {}, {}
    conflicts = []
    tn, fn = 1, 1
    last_tg = None
    for (tg, f, k, h2, pre, secs) in blocks:
        if tg != last_tg:          # 每个目标字母从 1 起
            tn, fn = 1, 1
            last_tg = tg
        body = pre + "".join(secs)
        # 题注的判据：编号后面紧跟全角空格（“表 A.1　标题”）；不带空格的多为引用
        caps = "".join(f"表 {a}.{b}\u3000" for a, b in re.findall(r"表 ([A-F])\.(\d+)\u3000", body))
        figc = "".join(f"图 {a}.{b}\u3000" for a, b in re.findall(r"图 ([A-F])\.(\d+)\u3000", body))
        src_map = {"表": caps, "图": figc}
        for kind, mp, counter in (("表", tmap, "t"), ("图", fmap, "f")):
            for m in re.finditer(rf"{kind} ([A-F])\.(\d+)", src_map[kind]):
                key = (m.group(1), int(m.group(2)))
                if key in mp:
                    if mp[key][0] != tg:
                        conflicts.append((kind, key, mp[key], tg))
                    continue
                n = tn if counter == "t" else fn
                mp[key] = (tg, n)
                if counter == "t":
                    tn += 1
                else:
                    fn += 1

    # ---- 段号映射 + 组装
    sec_map = {}
    out = {}
    for target in [t for t, _ in plan]:
        pre_parts, sec_parts, sec_next = [], [], 1
        for (tg, f, k, h2, pre, secs) in [b for b in blocks if b[0] == target]:
            pre_parts.append(renum_captions(pre, tmap, fmap) if pre.strip() else "")
            for s in secs:
                m = re.match(r"(<h3[^>]*>)([A-F])\.(\d+)(\u3000)", s)
                if m:
                    key = (m.group(2), int(m.group(3)))
                    sec_map[key] = (target, sec_next)
                    s = s[:m.start(3)] + str(sec_next) + s[m.end(3):]
        # 段内引用要能看到最终段号：先把 X.n 占位，稍后统一替换
                s = renum_captions(s, tmap, fmap)
                sec_parts.append(s)
                sec_next += 1
        out[target] = (f'<h2 class="chapter">附录 {target}\u3000{TITLES[target]}</h2>'
                       + "".join(pre_parts) + "".join(sec_parts))

    before = sum(len(strip_tags(get(f))) for f in cache)
    after = sum(len(strip_tags(v)) for v in out.values())
    print(f"[{book}] 源 {before} 字符 → 新 {after}（差 {after - before}）")
    for t in [x for x, _ in plan]:
        print(f"   附录 {t}: {len(strip_tags(out[t]))} 字符")
    print(f"   表 {len(tmap)} 条 / 图 {len(fmap)} 条 / 段 {len(sec_map)} 条")
    if conflicts:
        print("   !! 编号冲突（未落盘）:", conflicts[:5])
        return
    if not write:
        return

    tmp = os.path.join(src, "_relabel_tmp")
    os.makedirs(tmp, exist_ok=True)
    for t, content in out.items():
        open(os.path.join(tmp, f"appendix_{t.lower()}.html"), "w", encoding="utf-8").write(content)

    letter_map = {}
    for (tg, f, k, h2, pre, secs) in blocks:
        # 源字母取 h2 的“附录 X”；没有就用图注字母兜底
        m0 = re.search(r"附录\s*([A-F])", h2)
        body = pre + "".join(secs)
        letters = {m0.group(1)} if m0 else {
            m.group(1) for m in re.finditer(r"(?:表|图) ([A-F])\.\d+", body)}
        for lt in letters:
            # 一个源字母若被拆到多个目标，取“含该字母的块”的目标；冲突即报
            if lt in letter_map and letter_map[lt] != tg:
                print(f"   !! 附录 {lt} 字母拆到多个目标：{letter_map[lt]} / {tg}，引用请人工核对")
            letter_map.setdefault(lt, tg)

    touched = 0
    for f in [x for x in os.listdir(src) if x.endswith(".html")]:
        p = os.path.join(src, f)
        t0 = open(p, encoding="utf-8").read()
        t = t0
        t = re.sub(r"表 ([A-F])\.(\d+)", lambda m: f"\x01T{m.group(1)}{m.group(2)}\x02", t)
        t = re.sub(r"图 ([A-F])\.(\d+)", lambda m: f"\x01F{m.group(1)}{m.group(2)}\x02", t)
        t = re.sub(r"([A-F])\.(\d+) 节", lambda m: f"\x01S{m.group(1)}{m.group(2)}\x02", t)
        t = re.sub(r"附录 ([A-F])", lambda m: f"\x01L{m.group(1)}0\x02", t)

        def sub(m):
            kind, lt, num = m.group(1), m.group(2), int(m.group(3))
            if kind == "T":
                v = tmap.get((lt, num)); return f"表 {v[0]}.{v[1]}" if v else m.group(0)
            if kind == "F":
                v = fmap.get((lt, num)); return f"图 {v[0]}.{v[1]}" if v else m.group(0)
            if kind == "S":
                v = sec_map.get((lt, num)); return f"{v[0]}.{v[1]} 节" if v else m.group(0)
            v = letter_map.get(lt); return f"附录 {v}" if v else f"附录 {lt}"

        t = re.sub(r"\x01([TFSL])([A-F])(\d+)\x02", sub, t)
        if t != t0:
            open(p, "w", encoding="utf-8").write(t)
            touched += 1

    for f in os.listdir(src):
        if f.startswith("appendix_") and os.path.isfile(os.path.join(src, f)):
            os.remove(os.path.join(src, f))
    for f in os.listdir(tmp):
        os.rename(os.path.join(tmp, f), os.path.join(src, f))
    os.rmdir(tmp)
    print(f"   落盘：引用改写 {touched} 个文件")


if __name__ == "__main__":
    main()

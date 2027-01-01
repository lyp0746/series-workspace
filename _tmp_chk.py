import io, os, re
skipdirs = (".git", "__pycache__", "versions", "release", "_temp", "output", "atlas")
exts = (".md", ".py", ".json", ".csv", ".cff", ".txt", ".html")
pat = re.compile(r"优化的边界")
num = re.compile(r"\d+\s*例|\d+/\d+")
for dp, dn, fn in os.walk("."):
    if any(x in dp for x in skipdirs):
        continue
    if dp.startswith(".\\OptimizationBoundary"):
        continue
    for f in fn:
        if not f.endswith(exts) or f.startswith("_build"):
            continue
        p = os.path.join(dp, f)
        try:
            t = io.open(p, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        for i, line in enumerate(t.split("\n")):
            if pat.search(line) and num.search(line):
                print(p, i + 1, line.strip()[:150])

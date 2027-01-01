import io
P = r"DomainCrossSection\source\paper.md"
t = io.open(P, encoding="utf-8").read()
subs = [
 ("并统计二十个越界案例", "并统计二十四个越界案例"),
 ("那篇的 20 例里预算越界只有 2 例", "那篇的 24 例里预算越界只有 4 例"),
]
miss = []
for a, b in subs:
    if a in t:
        t = t.replace(a, b)
    else:
        miss.append(a)
io.open(P, "w", encoding="utf-8", newline="\n").write(t)
print("miss:", miss)

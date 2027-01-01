import io
P1 = r"DomainCrossSection\source\paper.md"
t = io.open(P1, encoding="utf-8").read()
a = "那篇统计二十个优化越界案例时，预算越界只有 2 例，是四类里最少的"
b = "那篇统计二十四个优化越界案例时，预算越界只有 4 例，是四类里最少的"
assert a in t
io.open(P1, "w", encoding="utf-8", newline="\n").write(t.replace(a, b))
print("DCS ok")

P2 = r"_series\atlas\src\19-works-deep.md"
t2 = io.open(P2, encoding="utf-8").read()
a2 = "二十例：目标越界 7/20、停止规则越界 5 例全是不可逆损失；B"
b2 = "二十四例：目标越界 8/24、停止规则越界 6 例中 5 例为不可逆损失；B"
assert a2 in t2
io.open(P2, "w", encoding="utf-8", newline="\n").write(t2.replace(a2, b2))
print("atlas ok")

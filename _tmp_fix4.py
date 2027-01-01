import io
P = r"LedgerReconciliation\data\ledger.py"
t = io.open(P, encoding="utf-8").read()
subs = [
 ('"20 例能否归入四出口","20/20 可归入"', '"24 例能否归入四出口","24/24 可归入"'),
 ('"案例分布","7/20"', '"案例分布","8/24"'),
 ('"停止类中「重」的比例","4/5"', '"停止类中「重」的比例","5/6"'),
 ('"记录数 vs 实际","仅 2 例"', '"记录数 vs 实际","仅 4 例"'),
]
miss = []
for a, b in subs:
    if a in t:
        t = t.replace(a, b)
    else:
        miss.append(a)
io.open(P, "w", encoding="utf-8", newline="\n").write(t)
print("miss:", miss)

import io, re
subs = [
 (r"LedgerReconciliation\README.md", "89 页", "90 页"),
 (r"LedgerReconciliation\.zenodo.json", "89 页", "90 页"),
]
for P, a, b in subs:
    t = io.open(P, encoding="utf-8", newline="").read()
    n = t.replace(a, b)
    io.open(P, "w", encoding="utf-8", newline="").write(n)
    print(P, t.count(a))

P = r"_zenodo\registry.json"
t = io.open(P, encoding="utf-8", newline="").read()
pat = re.compile(r'("slug": "LedgerReconciliation",[^}]*?"页":\s*")89(")')
n, c = pat.subn(lambda m: m.group(1) + "90" + m.group(2), t)
io.open(P, "w", encoding="utf-8", newline="").write(n)
print("registry LedgerReconciliation 89->90:", c)

#!/usr/bin/env bash
# 质量门禁：术语/编号/交叉引用校对 + EPUB 结构校验
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
[ -f .env.build ] && . ./.env.build
PY="${PYTHON:-${PY:-python}}"

echo "== 全书校对 =="
if [ -f analysis/audit.py ]; then
  "$PY" analysis/audit.py
else
  echo "（本书无 analysis/audit.py，跳过自动校对；结构校验照常）"
fi

echo "== 台账 ↔ 正文 交叉核对 =="
if [ -f analysis/xref.py ]; then "$PY" analysis/xref.py; fi

echo "== 数字总表核对 =="
if [ -f analysis/numbers.py ]; then "$PY" analysis/numbers.py | tail -3; fi

echo "== 分类命题复核（16 格计数）=="
if [ -f analysis/classify.py ]; then
  "$PY" analysis/classify.py | tail -4
else
  echo "（无 analysis/classify.py，跳过）"
fi

echo "== EPUB 结构校验 =="
"$PY" - <<'PY'
import sys, zipfile
from lxml import etree
try:
    z = zipfile.ZipFile('output/book.epub')
except FileNotFoundError:
    print('未找到 output/book.epub，先运行 scripts/build.sh'); sys.exit(0)
assert z.read('mimetype') == b'application/epub+zip', 'mimetype 错误'
bad = []
for n in z.namelist():
    if n.endswith(('.xhtml', '.opf', '.ncx', '.xml')):
        try:
            etree.fromstring(z.read(n))
        except Exception as e:
            bad.append((n, str(e)))
print('XML 解析错误：', bad or '无')
print('条目数：', len(z.namelist()))
PY
echo "== README 数字 = 实测 =="
"$PY" - <<'PY'
import glob, json, os, re
CJK = re.compile(r"[\u4e00-\u9fff]")
def strip(h):
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h, flags=re.S | re.I)
    return re.sub(r"<[^>]+>", "", h)
src = {os.path.basename(p): open(p, encoding="utf-8").read() for p in glob.glob("source/*.html")}
chs = sorted(f for f in src if re.fullmatch(r"ch\d+\.html", f))
body = sum(len(CJK.findall(strip(src[f]))) for f in chs)
parts = json.load(open("source/parts.json", encoding="utf-8"))
book = json.load(open("source/book.json", encoding="utf-8"))
figs = sum(t.count("<figure") or t.count("<img") for t in src.values())
rd = open("README.md", encoding="utf-8").read()
m = re.search(r"> \*\*版本\*\*：([0-9-]+)　·　([0-9]+) 章 / ([0-9]+) 部分 / ([0-9]+) 图.*?/ ([0-9,]+) 汉字", rd)
bad = []
if not m:
    bad.append("README 缺版本行（由 scripts/write_readme_numbers.py 写）")
else:
    got = (m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5).replace(",", "")))
    exp = (book.get("date", ""), len(chs), len(parts), figs, body)
    if got != exp:
        bad.append("README 版本行 %s ≠ 实测 %s" % (got, exp))
mp = re.search(r"> \*\*付印\*\*：印刷版 ([0-9?]+) 页 A4　·　电阅版 ([0-9?]+) 页 B5", rd)
if not mp:
    bad.append("README 缺付印行")
else:
    try:
        import pypdf
        for fn, said in (("output/book.pdf", mp.group(1)), ("output/book-ereader.pdf", mp.group(2))):
            if os.path.exists(fn) and str(len(pypdf.PdfReader(fn).pages)) != said:
                bad.append("README %s 页数 %s ≠ 实测 %s" % (fn, said, len(pypdf.PdfReader(fn).pages)))
    except FileNotFoundError:
        pass
if bad:
    print("FAIL"); [print("  -", b) for b in bad]; raise SystemExit(1)
print("  README 版本行／付印页数与实测一致")
PY

echo "校验完成。"

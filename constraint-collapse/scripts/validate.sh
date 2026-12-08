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
echo "校验完成。"

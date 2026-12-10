#!/usr/bin/env bash
# 打包：主文件 + 图件 + MANIFEST（论文体例；不依赖书仓的 build 链）
set -euo pipefail
cd "$(dirname "$0")"
SRC="外验_粗码与裂图之间的那一层"
OUT="release"
rm -rf "$OUT"; mkdir -p "$OUT"
[ -f "$SRC.pdf" ]  || { echo "缺 $SRC.pdf：先跑 python generate_publication_suite.py"; exit 1; }
cp "$SRC.pdf"  "$OUT/00-external-verification.pdf"
cp "$SRC.html" "$OUT/external-verification.html"
cp "$SRC.md"   "$OUT/external-verification.md"
cp README.md   "$OUT/README.md"
cp data/cases.csv "$OUT/cases.csv" 2>/dev/null || true
cp assets/figures/fig*.png "$OUT/" 2>/dev/null || true
{
  echo "外验：粗码与裂图之间的那一层 — release manifest"
  echo "生成时间: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo
  for f in "$OUT"/*; do [ -f "$f" ] && printf "%-52s %s\n" "$(basename "$f")" "$(du -h "$f" | cut -f1)"; done
} > "$OUT/MANIFEST.txt"
echo "release/ 已生成"; ls -1 "$OUT"

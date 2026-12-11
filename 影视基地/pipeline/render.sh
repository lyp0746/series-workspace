#!/usr/bin/env bash
# 用法：bash pipeline/render.sh [片目目录名] [wide|douyin|clips|sample|all]
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
cd "$HERE"
FILM="${1:-三种世家-秦到宋的一千五百年}"
WHAT="${2:-all}"
PY="${PYTHON:-python}"
TITLE=$(PYTHONIOENCODING=utf-8 "$PY" -c "import json;print(json.load(open('films/$FILM/film.json',encoding='utf-8'))['title'])" 2>/dev/null || echo "$FILM")
OUT="films/$FILM/out"; mkdir -p "$OUT"

"$PY" pipeline/use.py "$FILM"
"$PY" pipeline/check_shots.py "$FILM" || { echo "check 未过，停。"; exit 1; }

run() { npx remotion render src/index.tsx "$1" "$2" --concurrency=6; }
[ "$WHAT" = "wide" -o "$WHAT" = "all" ]   && run Wide   "$OUT/$TITLE-wide.mp4"
[ "$WHAT" = "douyin" -o "$WHAT" = "all" ] && run Douyin "$OUT/$TITLE-douyin.mp4"
[ "$WHAT" = "sample" -o "$WHAT" = "all" ] && run Sample30 "$OUT/$TITLE-sample30.mp4"
if [ "$WHAT" = "clips" -o "$WHAT" = "all" ]; then bash pipeline/cut_clips.sh "$FILM" "$TITLE"; fi
echo "完成：$OUT"
ls -lh "$OUT" | tail -8

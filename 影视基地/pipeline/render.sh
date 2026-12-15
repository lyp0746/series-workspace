#!/usr/bin/env bash
# 用法：bash pipeline/render.sh [片目目录名] [wide|sample|all]
# 只做横版 1920×1080；竖版不做（正片不硬裁）。
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
cd "$HERE"
FILM="${1:-三种世家-秦到宋的一千五百年}"
WHAT="${2:-all}"
PY="${PYTHON:-}"
if [ -z "$PY" ]; then
  for c in python python3 python.exe; do
    command -v "$c" >/dev/null 2>&1 && { PY="$c"; break; }
  done
fi
: "${PY:?找不到 python，请先 PYTHON=/path/to/python 指定}"
TITLE=$(PYTHONIOENCODING=utf-8 "$PY" -c "import json;print(json.load(open('films/$FILM/film.json',encoding='utf-8'))['title'])" 2>/dev/null || echo "$FILM")
OUT="films/$FILM/out"; mkdir -p "$OUT"

"$PY" pipeline/use.py "$FILM"
"$PY" pipeline/check_shots.py "$FILM" || { echo "check_shots 未过，停。"; exit 1; }
"$PY" pipeline/check_audio.py "$FILM" || { echo "check_audio 未过，停：配音/BGM 与内容不适配。"; exit 1; }

run() { npx remotion render src/index.tsx "$1" "$2" --concurrency=6; }
[ "$WHAT" = "wide" -o "$WHAT" = "all" ]   && run Wide   "$OUT/$TITLE-wide.mp4"
[ "$WHAT" = "sample" -o "$WHAT" = "all" ] && run Sample30 "$OUT/$TITLE-sample30.mp4"
echo "完成：$OUT"
ls -lh "$OUT" | tail -8
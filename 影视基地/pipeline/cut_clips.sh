#!/usr/bin/env bash
# 三段各 100 s（重编码切，保证首帧可播）
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
FILM="${1:-三种世家-秦到宋的一千五百年}"; TITLE="${2:-$FILM}"
SRC="$HERE/films/$FILM/out/$TITLE-douyin.mp4"
for i in 1 2 3; do
  S=$(( (i-1)*100 ))
  ffmpeg -y -ss $S -t 100 -i "$SRC" -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k \
    "$HERE/films/$FILM/out/$TITLE-douyin-$i.mp4" >/dev/null 2>&1
  echo "  $TITLE-douyin-$i.mp4 ($S–$((S+100))s)"
done

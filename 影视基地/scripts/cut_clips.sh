#!/usr/bin/env bash
# 竖屏 300 s 切三条各 100 s（重编码，避免关键帧错位）
set -euo pipefail
FF="${FF:-ffmpeg}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
for i in 1 2 3; do
  st=$(( (i-1)*100 ))
  "$FF" -v error -y -ss "$st" -t 100 -i "$HERE/out/douyin.mp4" \
    -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 128k \
    "$HERE/out/douyin-$i.mp4"
done
ls -la "$HERE/out"/douyin-*.mp4

#!/usr/bin/env bash
# 重建 BGM 床（可重渲：源曲 → 300 s 循环床 → −18 LUFS）
#
# 源曲：Kevin MacLeod, "Echoes of Time v2"（incompetech.com）
# 许可：CC BY 4.0 —— 片尾与 README 必须记作者，链接给 incompetech.com
# 实测：60–62 BPM（自相关），285.2 s，LRA 16.1 LU
#
# 为什么是这首：60–80 BPM、纯钢琴＋弦乐、全程无副歌推起；片长 300 s，
# 源曲 285 s，取头 26 s 与尾部 6 s 交叉淡入补足。
#
# 用法：bash scripts/build_bgm.sh   （需要带 libmp3lame 的 ffmpeg；本机在 D:\ffmpeg…）
set -euo pipefail
FF="${FF:-ffmpeg}"
SRC_URL="https://incompetech.com/music/royalty-free/mp3-royaltyfree/Echoes%20of%20Time%20v2.mp3"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$HERE/assets/bgm/bed-echoes-of-time-v2.mp3"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

curl -sL "$SRC_URL" -o "$TMP/src.mp3"

# 1) 285 s 正片 + 26 s 回头 → 6 s 交叠淡入，裁到 300.2 s
"$FF" -v error -y -i "$TMP/src.mp3" -i "$TMP/src.mp3" \
  -filter_complex "[0:a]atrim=0:285,asetpts=PTS-STARTPTS[a];[1:a]atrim=0:26,asetpts=PTS-STARTPTS[b];[a][b]acrossfade=d=6:c1=tri:c2=tri[o]" \
  -map "[o]" -t 300.2 -ar 44100 -ac 2 -c:a libmp3lame -b:a 128k "$TMP/bed_raw.mp3"

# 2) 归一：实测 −16.2 LUFS → 目标 −18.0（−1.3 dB），首尾淡入淡出
"$FF" -v error -y -i "$TMP/bed_raw.mp3" \
  -af "volume=-1.3dB,afade=t=in:st=0:d=0.8,afade=t=out:st=298.1:d=2.1" \
  -ar 44100 -ac 2 -c:a libmp3lame -b:a 128k "$OUT"

# 3) 验收：应为 I≈−18.0 LUFS / TPK≈−2.2 dBTP
"$FF" -hide_banner -nostats -i "$OUT" -af ebur128=peak=true -f null - 2>&1 \
  | grep -v " t:" | grep -E "I:|Peak:|LRA:" | tail -3

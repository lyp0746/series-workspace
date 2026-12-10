#!/usr/bin/env bash
# 重建 BGM 床（v3）：源曲 → 40 s 起循环 300.2 s → 慢速电平骑乘 → loudnorm → 局部抬升 + 限幅 → MP3
#
# 源曲：Kevin MacLeod, "Echoes of Time v2"（incompetech.com）｜CC BY 4.0
# 为什么是这首：60–62 BPM、纯钢琴与弦乐、无副歌推起（v2 已验）
# 为什么还要骑乘：源曲 LRA 15.9、前 10 s 只有 −26.6 LUFS；平台归一后开头"没声音"。
#   骑乘按 100 ms RMS 拉平到 −19 dB（上限 +14、下限 −8、3 s 平滑、1 dB/100 ms 限速），
#   之后 loudnorm 收口到 −13.8；成片 10 s 窗落在 −13.4…−15.3。
#
# 用法：FF=/path/to/ffmpeg bash scripts/build_bgm.sh
set -euo pipefail
FF="${FF:-ffmpeg}"
SRC_URL="https://incompetech.com/music/royalty-free/mp3-royaltyfree/Echoes%20of%20Time%20v2.mp3"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
FILM="${1:-三种世家-秦到宋的一千五百年}"
OUT="$HERE/films/$FILM/bgm/bed.mp3"
mkdir -p "$HERE/films/$FILM/bgm"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

curl -sL "$SRC_URL" -o "$TMP/src.mp3"

# 1) 40 s 起循环：245 s ＋ 61 s，6 s 等功率交叉淡入
"$FF" -v error -y -i "$TMP/src.mp3" -i "$TMP/src.mp3" -filter_complex \
  "[0:a]atrim=40:285,asetpts=PTS-STARTPTS[a];[1:a]atrim=40:101,asetpts=PTS-STARTPTS[b];[a][b]acrossfade=d=6:c1=tri:c2=tri[o]" \
  -map "[o]" -t 300.2 -ar 48000 -ac 2 "$TMP/loop.wav"

# 2) 慢速电平骑乘
"${PY:-python}" "$HERE/scripts/ride_bed.py" "$TMP/loop.wav" "$TMP/ride.wav"

# 3) loudnorm 两遍：先测，再收口
"$FF" -hide_banner -nostats -i "$TMP/ride.wav" \
  -af loudnorm=I=-13.8:TP=-1.2:LRA=8:print_format=json -f null - 2>&1 \
  | grep -E "input_i|input_tp|input_lra|input_thresh|target_offset" | tr -d '\t" ' > "$TMP/m.txt"

get() { grep "$1" "$TMP/m.txt" | cut -d: -f2 | tr -d ','; }
I=$(get input_i); TP=$(get input_tp); LRA=$(get input_lra); TH=$(get input_thresh); OFF=$(get target_offset)

"$FF" -v error -y -i "$TMP/ride.wav" -af \
  "loudnorm=I=-13.8:TP=-1.2:LRA=8:measured_I=$I:measured_TP=$TP:measured_LRA=$LRA:measured_thresh=$TH:offset=$OFF" \
  -ar 48000 -ac 2 "$TMP/norm.wav"

# 4) 227–243 s 局部 +2 dB，限幅 −1.2 dBFS 封顶；首尾淡入淡出
"$FF" -v error -y -i "$TMP/norm.wav" -af \
  "volume=volume='if(lt(t,227),1,if(lt(t,229),1+(1.2589-1)*(t-227)/2,if(lt(t,241),1.2589,if(lt(t,243),1.2589-(1.2589-1)*(t-241)/2,1))))':eval=frame,alimiter=limit=0.87:attack=5:release=50:level=0,afade=t=in:st=0:d=0.5,afade=t=out:st=299.2:d=0.9" \
  -ar 48000 -ac 2 "$TMP/final.wav"

"$FF" -v error -y -i "$TMP/final.wav" -c:a libmp3lame -b:a 256k "$OUT"

# 5) 验收：应为 I ≈ −13.7 / TP −1.2 dBFS
"$FF" -hide_banner -nostats -i "$OUT" -af ebur128=peak=true -f null - 2>&1 \
  | grep -v " t:" | grep -E "I:|Peak:" | tail -2

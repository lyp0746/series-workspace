#!/usr/bin/env bash
# 重建 BGM 床（v3）：源曲 → 40 s 起循环 → 慢速电平骑乘 → loudnorm → 局部抬升 + 限幅 → MP3
#
# 源曲：Eugenio Mininni, "Rest Now"（mixkit.co）｜Mixkit Stock Music Free License
#   免费商用、无需署名（本片仍署名）；器乐、无人声。
# 为什么是这首：300 s 单段够长、LRA 5.3（全程平，没有副歌推起）、无密集鼓点。
# 为什么还要骑乘：源曲首尾仍有淡入淡出与电平起伏；平台归一后开头容易被读成"没声音"。
#   骑乘按 100 ms RMS 拉平到 −19 dB（上限 +14、下限 −8、3 s 平滑、1 dB/100 ms 限速），
#   之后 loudnorm 收口到 −13.8；成片 10 s 窗落在 −13.4…−15.3。
#
# 长度：床只是"循环单元"，不必等于片长——mix.py 会按片长用 6 s 等功率交叉淡化续接。
#   默认 SEC=300.2；跨集复用同一首时把它放共享 assets/bgm/bed-v3.mp3，片目要换曲才写进片目 bgm/。
#
# 用法：bash pipeline/build_bgm.sh              # 重建共享床 assets/bgm/bed-v3.mp3
#       bash pipeline/build_bgm.sh <片目>       # 重建该片目的床 films/<片目>/bgm/bed-v3.mp3
#       SEC=900 bash pipeline/build_bgm.sh      # 要更长的单元（续接段数少、接缝少）
set -euo pipefail
FF="${FF:-ffmpeg}"
PY="${PY:-python}"
SRC_URL="${SRC_URL:-https://assets.mixkit.co/music/584/584.mp3}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
SEC="${SEC:-300.2}"
SEG_START=40
SEG_LEN=245
XF=6
if [ "$#" -gt 0 ] && [ -n "$1" ]; then
  OUT="$HERE/films/$1/bgm/bed-v3.mp3"
else
  OUT="$HERE/assets/bgm/bed-v3.mp3"
fi
mkdir -p "$(dirname "$OUT")"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

curl -sL "$SRC_URL" -o "$TMP/src.mp3"

# 1) 40 s 起循环：每段 245 s，段间 6 s 等功率交叉淡化，铺到 SEC
N=1
COVER=$SEG_LEN
while [ "$(awk "BEGIN{print ($COVER < $SEC - 0.05) ? 1 : 0}")" = "1" ]; do
  N=$((N + 1)); COVER=$((COVER + SEG_LEN - XF))
done
INS=(); FC=""; PREV=""
for ((i = 0; i < N; i++)); do
  INS+=(-i "$TMP/src.mp3")
  FC="$FC[${i}:a]atrim=${SEG_START}:$((SEG_START + SEG_LEN)),asetpts=PTS-STARTPTS[s${i}];"
  if [ "$i" -eq 0 ]; then PREV="s0"; else
    FC="$FC[${PREV}][s${i}]acrossfade=d=${XF}:c1=tri:c2=tri[x${i}];"; PREV="x${i}"
  fi
done
"$FF" -v error -y "${INS[@]}" -filter_complex "${FC%;}" -map "[${PREV}]" \
  -t "$SEC" -ar 48000 -ac 2 "$TMP/loop.wav"

# 2) 慢速电平骑乘
"$PY" "$HERE/pipeline/ride_bed.py" "$TMP/loop.wav" "$TMP/ride.wav"

# 3) loudnorm 两遍：先测，再收口
"$FF" -hide_banner -nostats -i "$TMP/ride.wav" \
  -af loudnorm=I=-13.8:TP=-1.2:LRA=8:print_format=json -f null - 2>&1 \
  | grep -E "input_i|input_tp|input_lra|input_thresh|target_offset" | tr -d '\t" ' > "$TMP/m.txt"

get() { grep "$1" "$TMP/m.txt" | cut -d: -f2 | tr -d ','; }
I=$(get input_i); TP=$(get input_tp); LRA=$(get input_lra); TH=$(get input_thresh); OFF=$(get target_offset)

"$FF" -v error -y -i "$TMP/ride.wav" -af \
  "loudnorm=I=-13.8:TP=-1.2:LRA=8:measured_I=$I:measured_TP=$TP:measured_LRA=$LRA:measured_thresh=$TH:offset=$OFF" \
  -ar 48000 -ac 2 "$TMP/norm.wav"

# 4) 单元内局部 +2 dB（按比例落在 75%–80% 处），限幅 −1.2 dBFS 封顶；首尾淡入淡出
LIFT_A=$(awk "BEGIN{printf \"%.1f\", $SEC * 0.756}")
LIFT_B=$(awk "BEGIN{printf \"%.1f\", $SEC * 0.763}")
LIFT_C=$(awk "BEGIN{printf \"%.1f\", $SEC * 0.803}")
LIFT_D=$(awk "BEGIN{printf \"%.1f\", $SEC * 0.810}")
FOUT=$(awk "BEGIN{printf \"%.1f\", $SEC - 1.0}")
"$FF" -v error -y -i "$TMP/norm.wav" -af \
  "volume=volume='if(lt(t,$LIFT_A),1,if(lt(t,$LIFT_B),1+(1.2589-1)*(t-$LIFT_A)/2,if(lt(t,$LIFT_C),1.2589,if(lt(t,$LIFT_D),1.2589-(1.2589-1)*(t-$LIFT_C)/2,1))))':eval=frame,alimiter=limit=0.87:attack=5:release=50:level=0,afade=t=in:st=0:d=0.5,afade=t=out:st=$FOUT:d=0.9" \
  -ar 48000 -ac 2 "$TMP/final.wav"

"$FF" -v error -y -i "$TMP/final.wav" -c:a libmp3lame -b:a 256k "$OUT"

# 5) 验收：应为 I ≈ −13.7 / TP −1.2 dBFS
"$FF" -hide_banner -nostats -i "$OUT" -af ebur128=peak=true -f null - 2>&1 \
  | grep -v " t:" | grep -E "I:|Peak:" | tail -2
echo "写出 $OUT（${SEC} s 单元，续接段数 ${N}）"
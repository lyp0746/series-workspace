# -*- coding: utf-8 -*-
"""慢速电平骑乘：把 BGM 床的 100 ms RMS 拉平到目标，再交给 loudnorm 收口。

用法：python scripts/ride_bed.py <in.wav> <out.wav>
"""
import wave, array, math, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else "loop.wav"
DST = sys.argv[2] if len(sys.argv) > 2 else "ride.wav"
TARGET_DB = -19.0      # 100 ms RMS 的目标（约等于 -14 LUFS 的体感基线）
MAX_UP, MAX_DN = 14.0, 8.0
SMOOTH = 30            # 3 s 平滑
RATE = 1.0             # 每 100 ms 最多变 1 dB

w = wave.open(SRC, 'rb')
nch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
assert sw == 2
raw = w.readframes(n)
w.close()
a = array.array('h'); a.frombytes(raw)

BLK = sr // 10                      # 100 ms
blocks = n // BLK
peak = max(1, max(abs(x) for x in a[::997]))
g = []
for b in range(blocks):
    s = 0
    off = b * BLK * nch
    seg = a[off:off + BLK * nch]
    for x in seg:
        s += x * x
    rms = math.sqrt(s / max(1, len(seg))) / 32768.0
    db = 20 * math.log10(max(rms, 1e-6))
    d = TARGET_DB - db
    g.append(max(-MAX_DN, min(MAX_UP, d)))
# 平滑 + 限速
for _ in range(3):
    sm = []
    for i in range(blocks):
        lo, hi = max(0, i - SMOOTH // 2), min(blocks, i + SMOOTH // 2)
        sm.append(sum(g[lo:hi]) / (hi - lo))
    g = sm
for i in range(1, blocks):
    g[i] = max(g[i - 1] - RATE, min(g[i - 1] + RATE, g[i]))
gain = [10 ** (x / 20.0) for x in g]

out = array.array('h', bytes(len(a) * 2))
for b in range(blocks):
    g0 = gain[b]
    g1 = gain[b + 1] if b + 1 < blocks else g0
    off = b * BLK * nch
    step = (g1 - g0) / BLK
    k = g0
    p2 = off
    for _f in range(BLK):
        for c in range(nch):
            v = int(a[p2 + c] * k)
            out[p2 + c] = 32767 if v > 32767 else (-32768 if v < -32768 else v)
        p2 += nch
        k += step

o = wave.open(DST, 'wb')
o.setnchannels(nch); o.setsampwidth(2); o.setframerate(sr)
o.writeframes(out.tobytes()); o.close()
print("blocks", blocks, "gain dB min/max", round(min(g), 1), round(max(g), 1))

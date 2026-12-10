import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import { T, FPS } from "./theme";

/**
 * 渲染器：shots.json → SVG。
 * 两级结构（docs/rhythm.md §13）：段（sec）／刀（sec/cuts）／动作（enter）／脉冲（2 帧）。
 * 一镜只让一个量动；灰条＝说不出；不写判决句。
 */

type El = {
  type: "title" | "text" | "band" | "axis" | "dot" | "grey" | "arrow";
  text?: string;
  at?: number;          // 秒，段内绝对
  dur?: number;         // 入场毫秒
  x?: number; y?: number; w?: number; h?: number;   // 1080×1920 规范坐标
  color?: keyof typeof T | string;
  size?: number;
  strikeAt?: number;    // 划掉线起笔（秒）
  fadeAt?: number;      // 划掉后淡出
  fadeTo?: number;      // 默认 0
  dimAt?: number;       // 退成描述（秒）
  dim?: number;         // 默认 0.2
  litAt?: number;       // 亮一格（秒）
  litFrom?: number;
  litTo?: number;
};

type Cap = { t: number; text: string };

export type Shot = {
  id: string; sec: number; beat: number;
  cuts?: number;
  title?: string; note?: string;
  elements: El[];
  caps?: Cap[];
  credits?: boolean;
  breathe?: "still" | "blank" | "silence" | null;
  interrupt?: {
    scales: number[]; hold_frames: number; last_hold: number;
    pulse: [number, number];
    jumps?: number[];    // 三档起跳时刻（秒）；缺省按 cuts 均分
    origin?: [number, number]; // 三档钉同一个 origin（规范坐标）
  };
};

const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
const easeIn = Easing.linear;

const clamp01 = (v: number) => (v < 0 ? 0 : v > 1 ? 1 : v);
const lerp = (a: number, b: number, p: number) => a + (b - a) * p;

const CJK = /[\u2E80-\u9FFF\u3000-\u303F\uFF00-\uFFEF]/;
const textW = (s: string, size: number) => {
  let w = 0;
  for (const ch of s) w += (CJK.test(ch) ? size : size * 0.56) + 1;
  return w;
};

/** 两个 theme 色之间的插值（不引第三方库；颜色仍只从 theme 取） */
const rgb = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const mix = (a: string, b: string, p: number) => {
  const x = rgb(a), y = rgb(b);
  return `rgb(${x.map((v, i) => Math.round(lerp(v, y[i], p))).join(",")})`;
};

/** 规范画布 1080×1920 → 目标画幅。竖版恒等；横版把 content 盒映射进中间一栏。 */
type Lay = { sx: number; sy: number; ox: number; oy: number; fs: number };
const getLayout = (W: number, H: number): Lay => {
  if (H >= W) return { sx: 1, sy: 1, ox: 0, oy: 0, fs: 1 };
  const bx0 = 440, bw = 1040, by0 = 90, bh = 890;   // 内容盒（规范 90..990 / 300..1600）
  const sx = bw / 900, sy = bh / 1300;
  return { sx, sy, ox: bx0 - 90 * sx, oy: by0 - 300 * sy, fs: 0.74 };
};

export const Scene: React.FC<{ shot: Shot; W: number; H: number; t0?: number }> = ({
  shot, W, H, t0 = 0,
}) => {
  const local = useCurrentFrame();
  const frame = local + Math.round(t0 * FPS);
  const t = frame / FPS;
  const L = getLayout(W, H);
  const X = (v = 0) => L.ox + v * L.sx;
  const Y = (v = 0) => L.oy + v * L.sy;
  const S = (v: number) => v * L.fs;

  // ── 打断式三档（全片只此一处：镜 05–07） ──────────────────────────
  const iv = shot.interrupt;
  const jumps = iv ? (iv.jumps ?? []) : [];
  let rank = 0;
  for (let k = 0; k < jumps.length; k++) if (t >= jumps[k] - 1e-6) rank = k;
  const zoom = iv ? iv.scales[Math.min(rank, iv.scales.length - 1)] : 1;
  let pulse = 1;
  for (const j of jumps) {
    const f = frame - Math.round(j * FPS);
    if (f >= 0 && f < (iv?.pulse?.[1] ?? 2)) pulse = Math.min(pulse, iv?.pulse?.[0] ?? 0.92);
  }
  const [ox, oy] = iv?.origin ?? [540, 960];

  // ── 呼吸：留白 ────────────────────────────────────────────────
  const gFade = shot.breathe === "blank" ? 1 - clamp01((t - (shot.sec - 1.1)) / 0.35) : 1;

  const ent = (el: El) => easeOut(clamp01((t - (el.at ?? 0)) / ((el.dur ?? T.enter) / 1000)));
  const dimF = (el: El) =>
    el.dimAt === undefined ? 1 : lerp(1, el.dim ?? 0.2, clamp01((t - el.dimAt) / 0.4));
  const opac = (el: El, skipDim = false) => {
    let o = ent(el);
    if (!skipDim && el.dimAt !== undefined) o *= dimF(el);
    if (el.fadeAt !== undefined) o *= lerp(1, el.fadeTo ?? 0, clamp01((t - el.fadeAt) / 0.25));
    return o * gFade;
  };

  const capList = shot.caps ?? [];
  let cap: Cap | undefined;
  for (const c of capList) if (t >= c.t) cap = c;

  const end = !!shot.credits;
  const footL = H >= W ? 90 : 440;
  const footB = H >= W ? 56 : 34;

  return (
    <AbsoluteFill style={{ background: T.paper, filter: `brightness(${pulse})` }}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute" }}>
        <g transform={`translate(${X(ox)} ${Y(oy)}) scale(${zoom}) translate(${-X(ox)} ${-Y(oy)})`}>
          {shot.elements.map((el, i) => {
            const o = opac(el);
            if (o <= 0.001) return null;
            const col = ((el.color && (T as any)[el.color]) as string) || el.color || T.ink;

            if (el.type === "title") {
              const x = X(el.x ?? 90), y = Y(el.y ?? 220) + (1 - ent(el)) * 10;
              const size = S(el.size ?? 84);
              const w = Math.min(textW(el.text ?? "", size), (990 - 90) * L.sx);
              return (
                <g key={i} opacity={o}>
                  <text x={x} y={y} fontFamily={T.fontSans} fontSize={size} fontWeight={700}
                    fill={col} letterSpacing={1.5}>{el.text}</text>
                  <line x1={x} y1={y + S(20)} x2={x + w} y2={y + S(20)}
                    stroke={T.gold} strokeWidth={S(3)} opacity={0.75} />
                </g>
              );
            }

            if (el.type === "text") {
              const x = X(el.x ?? 90), y = Y(el.y ?? 380) + (1 - ent(el)) * S(8);
              const size = S(el.size ?? 40);
              const strike = el.strikeAt !== undefined && t >= el.strikeAt;
              const sp = strike ? easeIn(clamp01((t - (el.strikeAt ?? 0)) / 0.28)) : 0;
              const w = textW(el.text ?? "", size) * 1.02;
              return (
                <g key={i} opacity={o}>
                  <text x={x} y={y} fontFamily={T.fontSerif} fontSize={size} fill={col}
                    letterSpacing={1}>{el.text}</text>
                  {strike && (
                    <line x1={x - S(4)} y1={y - size * 0.30} x2={x - S(4) + w * sp}
                      y2={y - size * 0.30 + S(7) * sp} stroke={T.ink}
                      strokeWidth={Math.max(2, size * 0.055)} strokeLinecap="round" opacity={0.8} />
                  )}
                </g>
              );
            }

            if (el.type === "band") {
              const x = X(el.x ?? 90), y = Y(el.y ?? 500);
              const h = S(el.h ?? 46);
              const wMax = (el.w ?? 600) * L.sx;
              const w = lerp(0, wMax, easeOut(clamp01((t - (el.at ?? 0)) / 0.7)));
              const base = el.litAt !== undefined
                ? lerp(el.litFrom ?? 0.35, el.litTo ?? 0.92, clamp01((t - el.litAt) / 0.35))
                : 0.85;
              const d = dimF(el);
              // 退回描述时：色块退回背景，标签转成正文色（仍可读）
              const lp = clamp01((1 - d) / 0.82);
              return (
                <g key={i} opacity={opac(el, true)}>
                  <rect x={x} y={y} width={w} height={h} fill={col} opacity={base * d} rx={S(2)} />
                  {w > S(40) && (
                    <text x={x + S(18)} y={y + h / 2 + S(10)} fontFamily={T.fontSerif}
                      fontSize={S(28)} fill={mix(T.paper, T.sub, lp)} letterSpacing={1}
                      opacity={clamp01((w - S(40)) / S(120)) * lerp(1, 0.9, lp)}>
                      {el.text}
                    </text>
                  )}
                </g>
              );
            }

            if (el.type === "axis") {
              const x = X(el.x ?? 90), y = Y(el.y ?? 1200);
              const p = easeOut(clamp01((t - (el.at ?? 0)) / ((el.dur ?? 900) / 1000)));
              const w = (el.w ?? 900) * L.sx * p;
              return (
                <g key={i} opacity={o}>
                  <line x1={x} y1={y} x2={x + w} y2={y} stroke={T.gold} strokeWidth={S(2.5)}
                    strokeLinecap="round" />
                  {[0, 0.25, 0.5, 0.75, 1].filter((q) => q <= p + 0.001).map((q, k) => (
                    <line key={k} x1={x + (el.w ?? 900) * L.sx * q} y1={y - S(9)}
                      x2={x + (el.w ?? 900) * L.sx * q} y2={y + S(9)}
                      stroke={T.gold} strokeWidth={S(2)} opacity={0.8} />
                  ))}
                </g>
              );
            }

            if (el.type === "dot") {
              const p = easeOut(clamp01((t - (el.at ?? 0)) / 0.3));
              return (
                <circle key={i} cx={X(el.x ?? 600)} cy={Y(el.y ?? 600)} r={S(11) * p}
                  fill={col} opacity={o} />
              );
            }

            if (el.type === "grey") {
              return (
                <rect key={i} x={X(el.x ?? 90)} y={Y(el.y ?? 1500)}
                  width={(el.w ?? 300) * L.sx} height={S(el.h ?? 18)} fill={T.grey} opacity={o} />
              );
            }

            if (el.type === "arrow") {
              return (
                <line key={i} x1={X(el.x ?? 200)} y1={Y(el.y ?? 900)}
                  x2={X((el.x ?? 200) + (el.w ?? 200))} y2={Y((el.y ?? 900) + (el.h ?? 0))}
                  stroke={col} strokeWidth={S(3)} opacity={o} />
              );
            }
            return null;
          })}
        </g>

        {/* 字幕：默片＋字幕；一行 ≥1.2 s，每行 ≤16 字 */}
        {cap && (
          <g opacity={clamp01((t - cap.t) / 0.25) * gFade}>
            <rect x={X(78)} y={Y(1560) - S(34)} width={S(4)} height={S(44)} fill={T.gold} opacity={0.8} />
            <text x={X(94)} y={Y(1560)} fontFamily={T.fontSans} fontSize={S(42)} fill={T.sub}
              letterSpacing={1}>{cap.text}</text>
          </g>
        )}
      </svg>

      {/* 页脚：快照日 + 出处（纪律 3；片尾放大成来源行） */}
      <div style={{
        position: "absolute", left: footL, bottom: footB, color: T.sub,
        fontFamily: T.fontSans, lineHeight: 1.5,
      }}>
        {end ? (
          <>
            <div style={{ fontSize: 30, color: T.sub }}>数据快照 2026-12-10</div>
            <div style={{ fontSize: 24, color: T.grey, marginTop: 6 }}>
              出处 ExternalVerification：§3 两分量｜§8 批判双方｜§15 结论
            </div>
          </>
        ) : (
          <div style={{ fontSize: 24 }}>隔验 · 快照 2026-12-10</div>
        )}
      </div>
    </AbsoluteFill>
  );
};

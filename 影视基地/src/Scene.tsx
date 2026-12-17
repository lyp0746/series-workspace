import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import { T, FPS } from "./theme";

/**
 * v2 渲染器：shots.json → SVG。
 * 结构：幕（act）／刀（beat）／动作（enter）／脉冲（2 帧）。
 * 常驻：12 列栅格、时间轴（−221→1279）、幕标、出处、字幕。
 * 一镜（刀）只让一个量动；灰＝说不出；不写判决句。
 */

type El = {
  k: "title" | "sub" | "text" | "band" | "grey" | "box" | "num" | "chart" | "arrow" | "grid";
  t?: string;
  x?: number; y?: number; w?: number; h?: number;   // 内容盒内归一坐标
  size?: number; c?: keyof typeof T | string;
  frm?: number;   // 条带从哪一段长起
  brk?: number;   // 条带在哪一段折断
  op?: number;    // 基础不透明度
  on?: boolean;   // 框：点亮
  focus?: number; // 剖面图：已亮到第几个
  x1?: number; y1?: number; x2?: number; y2?: number;
  side?: "l" | "r";   // grid：哪一侧亮
  note?: string;      // chart：灰条标注
  roll?: boolean;     // num：从 0 滚到值（只动正在被论证的那个数）
  grp?: { t: string; w: number; c?: keyof typeof T | string }[];  // band：并排多值，同时生长
};

export type Beat = {
  id: string; sec: number; src: string; year?: number;
  breathe?: "still" | "blank"; key?: boolean; caps: string[]; els: El[];
  interrupt?: {
    scales: number[]; jumps: number[]; hold_frames: number; last_hold: number;
    pulse: [number, number]; origin: [number, number];
  };
};
export type Act = { id: string; title: string; sec: number; beats: Beat[] };
export type Scholar = { name: string; book: string; yield: string; x: number; y: number };
export type ProfileRow = { label: string; core: number; cores?: number[]; family: "a" | "b" | "c" };
export type Meta = {
  title: string; snapshot: string; source: string;
  footer?: string;
  credit?: { paper: string; author: string; version: string; date: string };
  credit_sec?: number;  // 片头署名卡秒数（2.4–4.0）
  timeline: { from: number; to: number; marks: { year: number; label: string; at: string }[] };
  scholars?: Scholar[];
  profile?: { cols: string[]; rows: ProfileRow[]; gray_col?: number };
  playhead?: boolean;   // 时间轴游标：走到本刀讲的那一年
};

const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
const clamp01 = (v: number) => (v < 0 ? 0 : v > 1 ? 1 : v);
const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
const CJK = /[\u2E80-\u9FFF\u3000-\u303F\uFF00-\uFFEF]/;
const textW = (s: string, size: number) => {
  let w = 0;
  for (const ch of s) w += (CJK.test(ch) ? size : size * 0.56) + 1;
  return w;
};
const em = (s: string) => { let w = 0; for (const ch of s) w += ordOf(ch) > 0x2E7F ? 1 : 0.55; return w; };
const ordOf = (ch: string) => ch.codePointAt(0) ?? 0;
/** 收字：估宽超了就把字号按比例降下来（最低 0.62），绝不裁。 */
const fit = (text: string, size: number, avail: number) => {
  const need = em(text) * size + text.length;
  return need <= avail ? size : Math.max(size * 0.62, size * (avail / need));
};
const rgb = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const mix = (a: string, b: string, p: number) => {
  const x = rgb(a), y = rgb(b);
  return `rgb(${x.map((v, i) => Math.round(lerp(v, y[i], p))).join(",")})`;
};

/** 两套版式：横版主发，竖版重排（字号不按等比缩，否则竖版看不清）。 */
type Prof = {
  W: number; H: number; left: number; cw: number; fs: number; capFs: number; capLeft: number;
  tagY: number; titleY: number; subY: number; z0: number; z1: number;
  capY: number; lineY: number; srcY: number;
};
const prof = (W: number, H: number): Prof => {
  if (H < W) {
    return { W, H, left: 96, cw: W - 192, fs: 0.72, capFs: 50, capLeft: 96, tagY: 58, titleY: 152,
      subY: 218, z0: 250, z1: 720, capY: 812, lineY: 936, srcY: 1006 };
  }
  return { W, H, left: 96, cw: W - 192, fs: 1.00, capFs: 52, capLeft: 64, tagY: 152, titleY: 262,
    subY: 330, z0: 400, z1: 1180, capY: 1268, lineY: 1420, srcY: 1500 };
};

/** 片头署名卡：3 秒无旁白，只回答「这是谁的片子」。不占冷开场。 */
export const CreditCard: React.FC<{ meta: Meta; W: number; H: number; sec: number }> = ({
  meta, W, H, sec,
}) => {
  const P = prof(W, H);
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const S = (v: number) => v * P.fs;
  const X = (x = 0) => P.left + x * P.cw;
  const c = meta.credit!;
  const o = Math.min(clamp01(t / 0.5), 1 - clamp01((t - (sec - 0.45)) / 0.45));
  const cx = X(0);
  const cy = H * 0.42;
  const paperFs = fit(c.paper, S(64), P.cw - 20);
  return (
    <AbsoluteFill style={{ background: T.paper }}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} opacity={o}>
        <rect x={cx} y={cy - S(78)} width={S(52)} height={S(4)} fill={T.gold} />
        <text x={cx} y={cy} fontFamily={T.fontSerif} fontSize={paperFs} fill={T.ink}
          letterSpacing={1}>{c.paper}</text>
        <text x={cx} y={cy + S(62)} fontFamily={T.fontSans} fontSize={S(32)} fill={T.sub}
          letterSpacing={2}>{`${c.author}　·　${c.version}　·　${c.date}`}</text>
        <text x={cx} y={cy + S(112)} fontFamily={T.fontSans} fontSize={S(26)} fill={T.grey}
          letterSpacing={3}>{meta.title}</text>
      </svg>
    </AbsoluteFill>
  );
};

export const BeatView: React.FC<{
  beat: Beat; act: Act; meta: Meta; W: number; H: number;
  gStart: number;           // 本刀在全片的起始秒
  markDrop: Record<string, number>;  // 时间轴标记落下时刻（全片秒）
  prevYear?: number;        // 上一刀讲的那一年（游标从这里推进）
  t0?: number;
}> = ({ beat, act, meta, W, H, gStart, markDrop, prevYear, t0 = 0 }) => {
  const P = prof(W, H);
  const frame = useCurrentFrame() + Math.round(t0 * FPS);
  const t = frame / FPS;
  const X = (x = 0) => P.left + x * P.cw;
  const Wd = (w = 1) => w * P.cw;
  const Y = (y = 0) => P.z0 + y * (P.z1 - P.z0);
  const S = (v: number) => v * P.fs;
  const snap = (x: number) => Math.round(x * 12) / 12;   // 12 列栅格

  // ── 打断式三档（全片唯一） ─────────────────────────────
  const iv = beat.interrupt;
  let zoom = 1, pulse = 1;
  if (iv) {
    let rank = 0;
    for (let i = 0; i < iv.jumps.length; i++) if (t >= iv.jumps[i] - 1e-6) rank = i;
    zoom = iv.scales[Math.min(rank, iv.scales.length - 1)];
    for (const j of iv.jumps) {
      const f = frame - Math.round(j * FPS);
      if (f >= 0 && f < iv.pulse[1]) pulse = Math.min(pulse, iv.pulse[0]);
    }
  }
  const [ox, oy] = iv?.origin ?? [0.5, 0.5];

  const gFade = beat.breathe === "blank" ? 1 - clamp01((t - (beat.sec - 0.9)) / 0.35) : 1;
  const opac = (e: El, at = 0) => {
    const p = easeOut(clamp01((t - at) / (T.enter / 1000)));
    return p * gFade;
  };

  // 时间轴
  const { from, to } = meta.timeline;
  const tx = (year: number) => X(0) + ((year - from) / (to - from)) * P.cw;
  const dropped = meta.timeline.marks.filter(
    (m) => (markDrop[m.at] ?? Infinity) <= gStart + t
  );

  // 字幕（v4）：整刀一屏，多行堆叠；语音从刀首 +0.08 s 起，字幕与之同窗
  const capIn = 0.08;
  const capY0 = meta.profile ? P.capY - 28 : P.capY;   // 本片三行字幕上移 28px，旧片不动
  const capFsE = beat.key ? P.capFs * 1.24 : P.capFs;
  const capLh = capFsE * 1.28;
  // 字幕块必须停在时间轴区之上：行数多就整体上提，绝不压轴
  const tlTop = P.lineY - S(56);
  const capBot = capY0 + (beat.caps.length - 1) * capLh + capFsE * 0.12;
  const capY = capBot > tlTop - S(10) ? capY0 - (capBot - (tlTop - S(10))) : capY0;
  const capOn = t >= capIn;
  const keyWin = beat.key && t >= capIn && t < capIn + 2.4;
  const keyDim = keyWin ? 0.28 : 1;

  return (
    <AbsoluteFill style={{ background: T.paper, filter: `brightness(${pulse})` }}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
        {/* 幕标 */}
        <g opacity={clamp01(t / 0.3)}>
          <rect x={X(0)} y={P.tagY - S(11)} width={S(22)} height={S(3)} fill={T.gold} />
          <text x={X(0) + S(30)} y={P.tagY} fontFamily={T.fontSans} fontSize={S(26)}
            fill={T.sub} letterSpacing={3}>
            {`幕 ${act.id} · ${act.title}`}
          </text>
        </g>

        {/* 常驻时间轴 −221 → 1279 */}
        <g>
          <line x1={X(0)} y1={P.lineY} x2={X(1)} y2={P.lineY} stroke={T.line} strokeWidth={1.5} />
          {[from, to].map((yr) => (
            <g key={yr}>
              <line x1={tx(yr)} y1={P.lineY - S(6)} x2={tx(yr)} y2={P.lineY + S(6)}
                stroke={T.sub} strokeWidth={1.5} opacity={0.6} />
              <text x={tx(yr)} y={P.lineY + S(30)} fontFamily={T.fontSans} fontSize={S(20)}
                fill={T.sub} textAnchor={yr === from ? "start" : "end"} opacity={0.75}>
                {yr < 0 ? `−${-yr}` : `${yr}`}
              </text>
            </g>
          ))}
          {dropped.map((m) => (
            <g key={m.label}>
              <circle cx={tx(m.year)} cy={P.lineY} r={S(5)} fill={
                Math.abs((beat.year ?? 1e9) - m.year) < 0.5 ? T.gold : T.sub} />
            </g>
          ))}
          {beat.year !== undefined && (!meta.profile || (beat.year !== from && beat.year !== to)) && (
            <g>
              <line x1={tx(beat.year)} y1={P.lineY - S(46)} x2={tx(beat.year)} y2={P.lineY}
                stroke={T.gold} strokeWidth={1.5} />
              <text x={tx(beat.year)} y={P.lineY - S(52)} fontFamily={T.fontSans}
                fontSize={S(24)} fill={T.gold} textAnchor="middle">
                {beat.year < 0 ? `−${-beat.year}` : `${beat.year}`}
              </text>
            </g>
          )}
          {/* 游标：从上一刀那一年推进到本刀这一年，说的就是这一段的位移 */}
          {meta.playhead && beat.year !== undefined && (() => {
            const a = prevYear ?? beat.year!;
            const p = easeOut(clamp01(t / 0.9));
            const px = tx(lerp(a, beat.year!, p));
            return (
              <g opacity={clamp01(t / 0.25)}>
                <line x1={px} y1={P.lineY - S(10)} x2={px} y2={P.lineY + S(10)}
                  stroke={T.ink} strokeWidth={S(3)} />
                <circle cx={px} cy={P.lineY} r={S(5.5)} fill={T.ink} />
              </g>
            );
          })()}
        </g>

        {/* 内容 */}
        <g transform={`translate(${X(ox)} ${Y(oy)}) scale(${zoom}) translate(${-X(ox)} ${-Y(oy)})`}>
          {beat.els.map((e, i) => {
            const col = ((e.c && (T as any)[e.c]) as string) || T.ink;
            const o = opac(e, 0.05 + i * (T.stagger / 1000)) * keyDim;
            if (o <= 0.001) return null;

            if (e.k === "title") {
              const size = fit(e.t ?? "", S(e.size ?? 92), (1 - (e.x ?? 0)) * P.cw - 20);
              return (
                <text key={i} x={X(snap(e.x ?? 0))} y={Y(e.y ?? 0) + size * 0.8} opacity={o}
                  fontFamily={T.fontSans} fontSize={size} fontWeight={700} fill={T.ink}
                  letterSpacing={1}>
                  {e.t}
                </text>
              );
            }
            if (e.k === "sub") {
              const size = fit(e.t ?? "", S(e.size ?? 44), (1 - (e.x ?? 0)) * P.cw - 20);
              return (
                <text key={i} x={X(snap(e.x ?? 0))} y={Y(e.y ?? 0.13)} opacity={o}
                  fontFamily={T.fontSerif} fontSize={size} fill={(T as any)[e.c ?? "sub"]}
                  letterSpacing={1}>
                  {e.t}
                </text>
              );
            }
            if (e.k === "text") {
              const size = fit(e.t ?? "", S(e.size ?? 52), (1 - (e.x ?? 0)) * P.cw - 20);
              return (
                <text key={i} x={X(snap(e.x ?? 0))} y={Y(e.y ?? 0.4)} opacity={o}
                  fontFamily={T.fontSerif} fontSize={size} fill={col} letterSpacing={1}>
                  {e.t}
                </text>
              );
            }
            if (e.k === "num") {
              const size = fit(e.t ?? "", S(e.size ?? 140), (1 - (e.x ?? 0)) * P.cw - 20);
              let txt = e.t ?? "";
              if (e.roll && /^\d+(\.\d+)?$/.test(txt)) {
                // 滚值：只滚这个正在被论证的数，不做任何装饰
                const g = easeOut(clamp01((t - 0.12) / 0.75));
                const dec = txt.includes(".") ? txt.split(".")[1].length : 0;
                txt = (Number(txt) * g).toFixed(dec);
              }
              return (
                <text key={i} x={X(snap(e.x ?? 0))} y={Y(e.y ?? 0.3) + size * 0.75} opacity={o}
                  fontFamily={T.fontSans} fontSize={size} fontWeight={700} fill={col}
                  letterSpacing={2}>
                  {txt}
                </text>
              );
            }
            if (e.k === "band" && e.grp) {
              // 并排多值：同一时刻一起长出来，宽窄就是对比本身
              const x = X(snap(e.x ?? 0)), y = Y(e.y ?? 0.3);
              const h = S(56) * (e.h ?? 0.075) / 0.075;
              const span = Wd(e.w ?? 0.5);
              const tot = e.grp.reduce((s, q) => s + q.w, 0) || 1;
              let acc = 0;
              return (
                <g key={i} opacity={o}>
                  {e.grp.map((q, k) => {
                    const wMax = span * (q.w / tot);
                    const g = easeOut(clamp01((t - 0.1 - k * 0.08) / 0.7));
                    const w = lerp(wMax * (e.frm ?? 0.0), wMax, g);
                    const bx = x + span * (acc / tot);
                    acc += q.w;
                    const c2 = (q.c && (T as any)[q.c]) || col;
                    const fs2 = fit(q.t, S(26), wMax - S(22));
                    return (
                      <g key={k}>
                        <rect x={bx} y={y} width={Math.max(0, w)} height={h} fill={c2}
                          opacity={e.op ?? 0.9} />
                        <text x={bx + wMax / 2} y={y + h / 2 + fs2 * 0.38} fontFamily={T.fontSerif}
                          fontSize={fs2} fill={T.paper} textAnchor="middle"
                          opacity={clamp01(w / S(60))}>{q.t}</text>
                      </g>
                    );
                  })}
                </g>
              );
            }
            if (e.k === "band") {
              const x = X(snap(e.x ?? 0)), y = Y(e.y ?? 0.3);
              const h = S(56) * (e.h ?? 0.075) / 0.075;
              const wMax = Wd(e.w ?? 0.5);
              const g = easeOut(clamp01((t - 0.1) / 0.7));
              const w = lerp(wMax * (e.frm ?? 1), wMax, g);
              const base = e.op ?? 0.9;
              const brkP = e.brk !== undefined ? easeOut(clamp01((t - 0.55) / 0.35)) : 0;
              const gap = brkP * Wd(0.03);
              return (
                <g key={i} opacity={o}>
                  <rect x={x} y={y} width={Math.max(0, w - gap)} height={h} fill={col} opacity={base} />
                  <text x={x + S(18)} y={y + h / 2 + S(11)} fontFamily={T.fontSerif}
                    fontSize={S(30)} fill={mix(T.paper, T.sub, clamp01((0.72 - base) / 0.4))}
                    opacity={clamp01(w / S(120))}>
                    {e.t}
                  </text>
                  {e.brk !== undefined && brkP > 0 && (
                    <rect x={x + w * (e.brk ?? 0.5) - gap / 2} y={y - S(10)}
                      width={gap} height={h + S(20)} fill={T.paper} />
                  )}
                </g>
              );
            }
            if (e.k === "grey") {
              return (
                <rect key={i} x={X(snap(e.x ?? 0))} y={Y(e.y ?? 0.5)} width={Wd(e.w ?? 0.34)}
                  height={S(26) * (e.h ?? 0.022) / 0.022} fill={T.grey} opacity={o} />
              );
            }
            if (e.k === "box") {
              const x = X(snap(e.x ?? 0)), y = Y(e.y ?? 0.3);
              const w = Wd(e.w ?? 0.4), h = S(56) * (e.h ?? 0.14) / 0.075;
              return (
                <g key={i} opacity={o}>
                  <rect x={x} y={y} width={w} height={h} fill="none"
                    stroke={e.on ? T.ink : T.line} strokeWidth={e.on ? S(2.4) : S(1.4)} />
                  <text x={x + S(20)} y={y + h / 2 + S(10)} fontFamily={T.fontSerif}
                    fontSize={S(34)} fill={e.on ? T.ink : T.sub}>{e.t}</text>
                </g>
              );
            }
            if (e.k === "arrow") {
              return (
                <line key={i} x1={X(e.x1 ?? 0.1)} y1={Y(e.y1 ?? 0.3)} x2={X(e.x2 ?? 0.6)}
                  y2={Y(e.y2 ?? 0.3)} stroke={col} strokeWidth={S(2.5)} opacity={o} />
              );
            }
            if (e.k === "chart") {
              const pf = meta.profile;
              if (pf) {
                const x0 = X(e.x ?? 0.53), y0 = Y(e.y ?? 0.0);
                const w = Wd(e.w ?? 0.45), h = (e.h ?? 1.0) * (P.z1 - P.z0);
                const n = pf.rows.length, m = pf.cols.length;
                const cw = w / m, rh = h / n;
                const focus = Math.max(0, Math.min(n - 1, e.focus ?? 0));
                const gcol = pf.gray_col ?? m - 1;
                const top = y0 + S(30);
                const noteH = S(58);
                return (
                  <g key={i} opacity={o}>
                    {pf.cols.map((c, ci) => (
                      <text key={c} x={x0 + cw * (ci + 0.5)} y={y0 + S(18)}
                        fontFamily={T.fontSans} fontSize={S(17)} fill={T.sub}
                        textAnchor="middle">{c}</text>
                    ))}
                    {pf.rows.map((r, ri) => {
                      const on = ri === focus;
                      const cy = top + rh * (ri + 0.5);
                      return (
                        <g key={ri}>
                          <line x1={x0} y1={cy} x2={x0 + w} y2={cy}
                            stroke={T.line} strokeWidth={on ? 1.4 : 0.7} opacity={on ? 0.9 : 0.5} />
                          {on && (
                            <rect x={x0} y={cy - rh / 2} width={w} height={rh} fill={T.gold} opacity={0.12} />
                          )}
                          {(r.cores ?? [r.core]).map((cc) => (
                            <circle key={cc} cx={x0 + cw * (cc + 0.5)} cy={cy} r={S(on ? 6.5 : 3)}
                              fill={(T as any)[r.family]} opacity={on ? 1 : 0.55} />
                          ))}
                          {on && zoom === 1 && (
                            <text x={x0 - S(8)} y={cy + S(5)} fontFamily={T.fontSans}
                              fontSize={S(17)} fill={T.ink} textAnchor="end">
                              {`${ri + 1}　${r.label}`}
                            </text>
                          )}
                        </g>
                      );
                    })}
                    <rect x={x0 + cw * gcol + cw / 2 - S(3)} y={top}
                      width={S(6)} height={Math.max(0, h - S(30) - noteH)} fill={T.grey} opacity={0.55} />
                    <rect x={x0} y={y0 + h - noteH} width={w} height={noteH} fill={T.paper} opacity={0.94} />
                    {String(e.note ?? "").split("：").map((seg, k) => (
                      <text key={"pn" + k} x={x0 + S(6)} y={y0 + h - noteH + S(22) + k * S(22)}
                        fontFamily={T.fontSans} fontSize={S(15)} fill={T.sub}>
                        {seg + (k === 0 && String(e.note ?? "").includes("：") ? "：" : "")}
                      </text>
                    ))}
                  </g>
                );
              }
              const focus = e.focus ?? 0;
              const cz0 = Y(0.37), cz1 = Y(0.93);
              const cy = (v: number) => cz0 + v * (cz1 - cz0);
              const cols = [
                { x: 0.16, t: "甲 经学律学" },
                { x: 0.50, t: "乙 军事武人" },
                { x: 0.84, t: "丙 坞堡胥吏" },
              ];
              return (
                <g key={i} opacity={o}>
                  <line x1={X(0)} y1={cz1 + S(16)} x2={X(1)} y2={cz1 + S(16)}
                    stroke={T.line} strokeWidth={1.5} />
                  {["强", "中", "弱"].map((lab, k) => (
                    <g key={lab}>
                      <line x1={X(0)} y1={cy(0.14 + k * 0.32)} x2={X(1)} y2={cy(0.14 + k * 0.32)}
                        stroke={T.line} strokeWidth={1} opacity={0.7} />
                      <text x={X(0) - S(12)} y={cy(0.14 + k * 0.32) + S(8)} fontFamily={T.fontSans}
                        fontSize={S(20)} fill={T.sub} textAnchor="end">{lab}</text>
                    </g>
                  ))}
                  {cols.map((c) => (
                    <text key={c.t} x={X(c.x)} y={cz1 + S(48)} fontFamily={T.fontSans}
                      fontSize={S(22)} fill={T.sub} textAnchor="middle">{c.t}</text>
                  ))}
                  <text x={X(0)} y={cz0 - S(16)} fontFamily={T.fontSans} fontSize={S(18)}
                    fill={T.grey}>纵轴 C：能锚定因果的强弱，不是评价高低</text>
                  {/* v3：甲列右侧的竖灰条——把“分布不均”从口头解释变成画面标注 */}
                  <rect x={X(0.365)} y={cz0} width={S(7)} height={cz1 - cz0} fill={T.grey}
                    opacity={0.55 * easeOut(clamp01((t - 0.25) / 0.5))} />
                  {String(e.note ?? "").split("：").map((seg, k) => (
                    <text key={"n" + k} x={X(0.385)} y={cz1 - S(58) + k * S(26)}
                      fontFamily={T.fontSans} fontSize={S(18)} fill={T.sub}
                      opacity={easeOut(clamp01((t - 0.35 - k * 0.1) / 0.5))}>
                      {seg + (k === 0 && String(e.note ?? "").includes("：") ? "：" : "")}
                    </text>
                  ))}
                  {(meta.scholars ?? []).map((s, k) => {
                    if (k > focus) return null;
                    const on = k === focus;
                    const p = on ? easeOut(clamp01((t - 0.15) / 0.45)) : 1;
                    const left = s.x > 0.62;
                    const lx = X(s.x) + (left ? -S(18) : S(18));
                    return (
                      <g key={s.name} opacity={p}>
                        <circle cx={X(s.x)} cy={cy(s.y)} r={S(on ? 12 : 8)} fill={on ? T.gold : T.ink}
                          opacity={on ? 1 : 0.5} />
                        <text x={lx} y={cy(s.y) + S(7)} fontFamily={T.fontSans}
                          fontSize={S(on ? 28 : 21)} fill={on ? T.ink : T.sub}
                          textAnchor={left ? "end" : "start"}>
                          {on ? s.name + "　让出" + s.yield : s.name}
                        </text>
                      </g>
                    );
                  })}
                </g>
              );
            }
            if (e.k === "grid") {
              // 两张并排小网格：左＝三介质三行（暗），右＝两分量两列（亮）
              const y0 = Y(e.y ?? 0.30);
              const cellH = S(64), gap = S(12);
              const lit = e.side !== "l";
              const on = easeOut(clamp01((t - 1.0) / 0.45));   // 右网格何时点亮
              const leftX = X(0.02), leftW = Wd(0.24);
              const rightX = X(0.52), rightW = Wd(0.15), rightH = cellH * 1.6;
              const leftLabels = ["甲 经学律学", "乙 军事武人", "丙 坞堡胥吏"];
              const rightLabels = ["组织分离", "分布分离"];
              return (
                <g key={i} opacity={o}>
                  {leftLabels.map((lab, k) => (
                    <g key={lab}>
                      <rect x={leftX} y={y0 + k * (cellH + gap)} width={leftW} height={cellH}
                        fill="none" stroke={T.line} strokeWidth={S(1.6)} />
                      <text x={leftX + S(14)} y={y0 + k * (cellH + gap) + cellH / 2 + S(9)}
                        fontFamily={T.fontSerif} fontSize={S(26)} fill={T.sub}>{lab}</text>
                    </g>
                  ))}
                  <text x={leftX} y={y0 - S(14)} fontFamily={T.fontSans} fontSize={S(22)}
                    fill={T.sub}>介质：持有什么</text>
                  {rightLabels.map((lab, k) => (
                    <g key={lab}>
                      <rect x={rightX + k * (rightW + gap)} y={y0 + (cellH * 3 + gap * 2 - rightH) / 2}
                        width={rightW} height={rightH}
                        fill={k >= 0 && lit ? T.ink : "none"} fillOpacity={on}
                        stroke={T.ink} strokeWidth={S(1.6)} strokeOpacity={0.4 + 0.6 * on} />
                      <text x={rightX + k * (rightW + gap) + rightW / 2}
                        y={y0 + (cellH * 3 + gap * 2 - rightH) / 2 + rightH / 2 + S(8)}
                        fontFamily={T.fontSerif} fontSize={S(24)}
                        fill={mix(T.sub, T.paper, on)} textAnchor="middle">{lab}</text>
                    </g>
                  ))}
                  <text x={rightX} y={y0 - S(14)} fontFamily={T.fontSans} fontSize={S(22)}
                    fill={mix(T.sub, T.ink, on)}>档位：怎么验</text>
                </g>
              );
            }
            return null;
          })}
        </g>

        {/* 字幕（一次一行；槽长 = 刀长 / 行数） */}
        {capOn && (
          <g opacity={clamp01((t - capIn) / 0.15) * gFade}>
            <rect x={P.capLeft - S(16)} y={capY - S(34)} width={S(4)}
              height={S(44) + (beat.caps.length - 1) * capLh} fill={T.gold} />
            {beat.caps.map((line, k) => (
              <text key={k} x={P.capLeft} y={capY + k * capLh}
                fontFamily={T.fontSans}
                fontSize={capFsE} fontWeight={beat.key ? 700 : 400}
                fill={T.ink} letterSpacing={1}>{line}</text>
            ))}
          </g>
        )}

        {/* 出处（每一刀都有） */}
        <text x={X(1)} y={P.srcY} fontFamily={T.fontSans} fontSize={S(20)} fill={T.grey}
          textAnchor="end">{`出处：${beat.src}`}</text>
        <text x={X(0)} y={P.srcY} fontFamily={T.fontSans} fontSize={S(20)} fill={T.grey}>
          {`${meta.footer ?? (meta.source === "ExternalVerification" ? "隔验" : meta.source)} · 快照 ${meta.snapshot}`}
        </text>
      </svg>
    </AbsoluteFill>
  );
};
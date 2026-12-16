import React from "react";
import { AbsoluteFill, Audio, Composition, Series } from "remotion";
import { FILM, SHOTS } from "./current";
import { BeatView, CreditCard, type Act, type Beat, type Meta } from "./Scene";
import { FPS } from "./theme";
import bgm from "../assets/bgm/bed.mp3";

const META = (SHOTS as any).meta as Meta;
const ACTS = (SHOTS as any).acts as Act[];
const ALL: Beat[] = ACTS.flatMap((a) => a.beats);

// 片头署名卡：有 meta.credit 就放，秒数由 meta.credit_sec 定（2.4–4.0）
const CREDIT = META.credit ? (META.credit_sec ?? 3.0) : 0;

// 每刀在全片中的起始秒（时间轴标记按这个落）；片头卡占前 CREDIT 秒
const GSTART: Record<string, number> = {};
{
  let t = CREDIT;
  for (const a of ACTS) for (const b of a.beats) { GSTART[b.id] = t; t += b.sec; }
}
// 上一刀讲的那一年（游标从这里推进到本刀）
const PREV_YEAR: Record<string, number> = {};
{
  let y: number | undefined;
  for (const b of ALL) {
    if (y !== undefined) PREV_YEAR[b.id] = y;
    if (b.year !== undefined) y = b.year;
  }
}
const MARK_DROP: Record<string, number> = {};
for (const m of META.timeline.marks) MARK_DROP[m.at] = GSTART[m.at] ?? Infinity;

const total = Math.round(CREDIT * FPS) + ALL.reduce((s, b) => s + Math.round(b.sec * FPS), 0);

// ── 音频自动化（v3）──────────────────────────────────────────
// 呼吸处：−6 dB，前后各 0.25 s 斜坡，只压 1.2 s（不再整刀静音）
// 声断：全片只留一次，在 450 国史案折断那一刻，0.25 s
const DUCK = Math.pow(10, (((FILM as any).audio?.breath_db ?? -6) / 20));
const BREATH = ALL.filter((b) => b.breathe)
  .map((b) => {
    const s0 = GSTART[b.id];
    const mid = s0 + b.sec / 2;
    return { a: mid - 0.6, b: mid + 0.6 };
  });
const BREAK = (FILM as any).audio?.breakbeat ?? Object.keys(GSTART)[0];
const MUTE = { a: GSTART[BREAK] + 2.6, b: GSTART[BREAK] + 2.6 + ((FILM as any).audio?.mute_sec ?? 0.25) };
const ramp = (t: number, a: number, b: number) => Math.max(0, Math.min(1, (t - a) / (b - a)));
const AUTO = ((FILM as any).audio?.mode ?? "bgm-only") !== "master";
const bgmVol = (f: number) => {
  if (!AUTO) return 1;
  const t = f / FPS;
  let v = 1;
  for (const w of BREATH) {
    const down = ramp(t, w.a, w.a + 0.25);
    const up = 1 - ramp(t, w.b - 0.25, w.b);
    const k = Math.min(down, up);          // 0 = 未压，1 = 压住
    v = Math.min(v, 1 - (1 - DUCK) * k);
  }
  if (t >= MUTE.a && t < MUTE.b) v = 0;
  return v;
};
const fr = (s: number) => Math.round(s * FPS);

const Film: React.FC<{ W: number; H: number }> = ({ W, H }) => (
  <AbsoluteFill>
    <Audio src={bgm} volume={bgmVol} />
    <Series>
      {CREDIT > 0 && (
        <Series.Sequence durationInFrames={Math.round(CREDIT * FPS)} name="片头署名">
          <CreditCard meta={META} W={W} H={H} sec={CREDIT} />
        </Series.Sequence>
      )}
      {ACTS.map((a) => (
        <Series.Sequence key={a.id} durationInFrames={fr(a.sec)} name={`幕 ${a.id} ${a.title}`}>
          <Series>
            {a.beats.map((b) => (
              <Series.Sequence key={b.id} durationInFrames={fr(b.sec)} name={b.id}>
                <BeatView beat={b} act={a} meta={META} W={W} H={H}
                  gStart={GSTART[b.id]} markDrop={MARK_DROP} prevYear={PREV_YEAR[b.id]} />
              </Series.Sequence>
            ))}
          </Series>
        </Series.Sequence>
      ))}
    </Series>
  </AbsoluteFill>
);

/** 逐刀播放指定几刀（样片），GSTART 仍按全片算，时间轴标记不乱。 */
const Pick: React.FC<{ ids: string[]; W: number; H: number }> = ({ ids, W, H }) => (
  <AbsoluteFill>
    <Audio src={bgm} volume={bgmVol} />
    <Series>
      {ids.map((id) => {
        const act = ACTS.find((a) => a.beats.some((b) => b.id === id))!;
        const b = act.beats.find((x) => x.id === id)!;
        return (
          <Series.Sequence key={id} durationInFrames={fr(b.sec)} name={id}>
            <BeatView beat={b} act={act} meta={META} W={W} H={H}
              gStart={GSTART[id] - CREDIT} markDrop={MARK_DROP} prevYear={PREV_YEAR[id]} />
          </Series.Sequence>
        );
      })}
    </Series>
  </AbsoluteFill>
);

const SAMPLE = ((FILM as any).sample as string[]) ?? [ALL[0].id];
const sampleLen = SAMPLE.reduce((s, id) => s + fr(ALL.find((b) => b.id === id)!.sec), 0);

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Wide" component={Film} durationInFrames={total} fps={FPS}
      width={1920} height={1080} defaultProps={{ W: 1920, H: 1080 }} />
    <Composition id="Douyin" component={Film} durationInFrames={total} fps={FPS}
      width={1080} height={1920} defaultProps={{ W: 1080, H: 1920 }} />
    <Composition id="Sample30" component={Pick} durationInFrames={sampleLen} fps={FPS}
      width={1920} height={1080} defaultProps={{ ids: SAMPLE, W: 1920, H: 1080 }} />
    <Composition id="Sample30v" component={Pick} durationInFrames={sampleLen} fps={FPS}
      width={1080} height={1920} defaultProps={{ ids: SAMPLE, W: 1080, H: 1920 }} />
  </>
);
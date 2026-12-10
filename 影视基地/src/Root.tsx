import React from "react";
import { AbsoluteFill, Audio, Composition, Series } from "remotion";
import shots from "../shots/shots.json";
import { BeatView, type Act, type Beat, type Meta } from "./Scene";
import { FPS } from "./theme";
import bgm from "../assets/bgm/bed-echoes-of-time-v2.mp3";

const META = (shots as any).meta as Meta;
const ACTS = (shots as any).acts as Act[];
const ALL: Beat[] = ACTS.flatMap((a) => a.beats);

// 每刀在全片中的起始秒（时间轴标记按这个落）
const GSTART: Record<string, number> = {};
{
  let t = 0;
  for (const a of ACTS) for (const b of a.beats) { GSTART[b.id] = t; t += b.sec; }
}
const MARK_DROP: Record<string, number> = {};
for (const m of META.timeline.marks) MARK_DROP[m.at] = GSTART[m.at] ?? Infinity;

const total = ALL.reduce((s, b) => s + Math.round(b.sec * FPS), 0);
const fr = (s: number) => Math.round(s * FPS);

const Film: React.FC<{ W: number; H: number }> = ({ W, H }) => (
  <AbsoluteFill>
    <Audio src={bgm} />
    <Series>
      {ACTS.map((a) => (
        <Series.Sequence key={a.id} durationInFrames={fr(a.sec)} name={`幕 ${a.id} ${a.title}`}>
          <Series>
            {a.beats.map((b) => (
              <Series.Sequence key={b.id} durationInFrames={fr(b.sec)} name={b.id}>
                <BeatView beat={b} act={a} meta={META} W={W} H={H}
                  gStart={GSTART[b.id]} markDrop={MARK_DROP} />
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
    <Audio src={bgm} startFrom={0} />
    <Series>
      {ids.map((id) => {
        const act = ACTS.find((a) => a.beats.some((b) => b.id === id))!;
        const b = act.beats.find((x) => x.id === id)!;
        return (
          <Series.Sequence key={id} durationInFrames={fr(b.sec)} name={id}>
            <BeatView beat={b} act={act} meta={META} W={W} H={H}
              gStart={GSTART[id]} markDrop={MARK_DROP} />
          </Series.Sequence>
        );
      })}
    </Series>
  </AbsoluteFill>
);

const SAMPLE = ["1.1", "1.2", "1.3", "1.4", "1.5", "1.6", "2.1"];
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

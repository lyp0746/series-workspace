import React from "react";
import { Composition, Series } from "remotion";
import shots from "../shots/shots.json";
import { Scene, type Shot } from "./Scene";
import { FPS } from "./theme";

const SHOTS = shots as unknown as Shot[];
const total = Math.round(SHOTS.reduce((a, s) => a + s.sec, 0) * FPS);

const Film: React.FC<{ W: number; H: number }> = ({ W, H }) => (
  <Series>
    {SHOTS.map((s) => (
      <Series.Sequence key={s.id} durationInFrames={Math.round(s.sec * FPS)} name={`${s.id} ${s.title ?? ""}`}>
        <Scene shot={s} W={W} H={H} />
      </Series.Sequence>
    ))}
  </Series>
);

/** 12 秒验收样片：只取镜 02（三条带全在画面）与镜 04（只剩分布亮着）。不进正片。 */
const SAMPLE: { id: string; t0: number; dur: number }[] = [
  { id: "02", t0: 0, dur: 8.6 },
  { id: "04", t0: 6.3, dur: 3.4 },
];
const sampleLen = Math.round(SAMPLE.reduce((a, s) => a + s.dur, 0) * FPS);

const Sample: React.FC = () => (
  <Series>
    {SAMPLE.map((p) => {
      const shot = SHOTS.find((s) => s.id === p.id)!;
      return (
        <Series.Sequence key={p.id} durationInFrames={Math.round(p.dur * FPS)} name={`sample ${p.id}`}>
          <Scene shot={shot} W={1080} H={1920} t0={p.t0} />
        </Series.Sequence>
      );
    })}
  </Series>
);

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Douyin" component={Film} durationInFrames={total} fps={FPS}
      width={1080} height={1920} defaultProps={{ W: 1080, H: 1920 }} />
    <Composition id="Wide" component={Film} durationInFrames={total} fps={FPS}
      width={1920} height={1080} defaultProps={{ W: 1920, H: 1080 }} />
    <Composition id="Sample" component={Sample} durationInFrames={sampleLen} fps={FPS}
      width={1080} height={1920} />
  </>
);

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

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Douyin" component={Film} durationInFrames={total} fps={FPS}
      width={1080} height={1920} defaultProps={{ W: 1080, H: 1920 }} />
    <Composition id="Wide" component={Film} durationInFrames={total} fps={FPS}
      width={1920} height={1080} defaultProps={{ W: 1920, H: 1080 }} />
  </>
);

import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, Easing } from "remotion";
import { T, ms } from "./theme";

type El = {
  type: "title" | "text" | "band" | "axis" | "dot" | "grey" | "arrow";
  text?: string;
  at?: number;       // 秒
  x?: number; y?: number; w?: number; h?: number;
  color?: keyof typeof T | string;
  size?: number;
};

export type Shot = {
  id: string; sec: number; beat: number;
  title?: string; note?: string;
  elements: El[];
  breathe?: "still" | "blank" | "silence" | null;
  interrupt?: { scales: number[]; hold_frames: number; last_hold: number; pulse: [number, number] };
};

const easeOut = Easing.bezier(0.16, 1, 0.3, 1);

export const Scene: React.FC<{ shot: Shot; W: number; H: number }> = ({ shot, W, H }) => {
  const frame = useCurrentFrame();
  const t = frame / 30; // 秒

  return (
    <AbsoluteFill style={{ background: T.paper, fontFamily: T.fontSerif, color: T.ink }}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
        {shot.elements.map((el, i) => {
          const at = el.at ?? 0;
          const f = frame - at * 30;
          if (f < 0) return null;
          const op = interpolate(f, [0, ms(T.enter)], [0, 1], { extrapolateRight: "clamp", easing: easeOut });
          const rise = interpolate(f, [0, ms(T.enter)], [10, 0], { extrapolateRight: "clamp", easing: easeOut });
          const stagger = i * ms(T.stagger);
          const vis = f < stagger ? 0 : op;
          const col = (el.color && (T as any)[el.color]) || el.color || T.ink;

          if (el.type === "title")
            return (
              <text key={i} x={el.x ?? 90} y={(el.y ?? 220) + rise} opacity={vis}
                fontFamily={T.fontSans} fontSize={el.size ?? 84} fontWeight={700} fill={col}
                letterSpacing={2}>
                {el.text}
              </text>
            );

          if (el.type === "text")
            return (
              <text key={i} x={el.x ?? 90} y={(el.y ?? 380) + rise} opacity={vis}
                fontSize={el.size ?? 40} fill={col} letterSpacing={1}>
                {el.text}
              </text>
            );

          if (el.type === "band") {
            const w = interpolate(f, [0, ms(700)], [0, el.w ?? 600], { extrapolateRight: "clamp", easing: easeOut });
            return (
              <g key={i} opacity={vis}>
                <rect x={el.x ?? 90} y={el.y ?? 500} width={w} height={el.h ?? 46} fill={col} opacity={0.85} />
                <text x={(el.x ?? 90) + 16} y={(el.y ?? 500) + (el.h ?? 46) / 2 + 12} fontSize={28} fill="#fff">
                  {el.text}
                </text>
              </g>
            );
          }

          if (el.type === "axis")
            return (
              <g key={i} opacity={vis}>
                <line x1={el.x ?? 90} y1={el.y ?? 1200} x2={(el.x ?? 90) + (el.w ?? 900)} y2={el.y ?? 1200}
                  stroke={T.gold} strokeWidth={2} />
                {[0, 0.25, 0.5, 0.75, 1].map((p, k) => (
                  <line key={k} x1={(el.x ?? 90) + (el.w ?? 900) * p} y1={(el.y ?? 1200) - 8}
                    x2={(el.x ?? 90) + (el.w ?? 900) * p} y2={(el.y ?? 1200) + 8} stroke={T.gold} strokeWidth={2} />
                ))}
              </g>
            );

          if (el.type === "dot")
            return <circle key={i} cx={el.x ?? 600} cy={el.y ?? 600} r={interpolate(f, [0, ms(T.enter)], [0, 10], { extrapolateRight: "clamp" })} fill={col} opacity={vis} />;

          if (el.type === "grey")
            return <rect key={i} x={el.x ?? 90} y={el.y ?? 1500} width={el.w ?? 300} height={el.h ?? 18} fill={T.grey} opacity={vis} />;

          if (el.type === "arrow")
            return (
              <line key={i} x1={el.x ?? 200} y1={el.y ?? 900} x2={(el.x ?? 200) + (el.w ?? 200)} y2={(el.y ?? 900) + (el.h ?? 0)}
                stroke={col} strokeWidth={3} opacity={vis} markerEnd="none" />
            );

          return null;
        })}

        {/* 呼吸：静帧时压暗其余元素 */}
        {shot.breathe === "blank" && t > shot.sec - 1.2 && <rect x={0} y={0} width={W} height={H} fill={T.paper} opacity={0.92} />}
      </svg>

      {/* 页脚：快照日 + 出处（纪律 3） */}
      <div style={{
        position: "absolute", left: 90, bottom: 70, fontSize: 26, color: T.sub, fontFamily: T.fontSans,
      }}>
        隔验 · 数据快照 2026-12-10 · D:\0_Article\ExternalVerification
      </div>
    </AbsoluteFill>
  );
};

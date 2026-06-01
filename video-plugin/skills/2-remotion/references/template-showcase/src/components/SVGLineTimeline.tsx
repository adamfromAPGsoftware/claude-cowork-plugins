/**
 * SVGLineTimeline — Animated SVG line graph with milestone pops.
 * Based on AIF Academy MG-7 "Animated Line Graph":
 *   - Line draws on via stroke-dashoffset animation (left → right)
 *   - Milestones spring-pop in as line reaches them
 *   - Data points: circles with logo/label badges
 *   - Dark blue grid background
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS } from '../theme';
import { TechGridBackground } from './TechGridBackground';

// Total frames to draw the full line
const LINE_DRAW_DURATION = 120;
// Each milestone pops when line reaches it
const MILESTONES = [
  { x: 0.05, y: 0.72, label: '2020', sub: 'Pre-AI era', color: COLORS.gray },
  { x: 0.25, y: 0.55, label: 'GPT-3', sub: 'Mid 2021', color: '#10A37F' },
  { x: 0.48, y: 0.35, label: 'ChatGPT', sub: 'Nov 2022', color: '#10A37F' },
  { x: 0.68, y: 0.22, label: 'Claude', sub: '2023–24', color: '#D97757' },
  { x: 0.88, y: 0.08, label: 'Claude Code', sub: 'Right now', color: COLORS.green },
];

// Build smooth SVG path through milestones
function buildPath(milestones: typeof MILESTONES, w: number, h: number): string {
  const pts = milestones.map(m => ({ x: m.x * w, y: m.y * h }));
  if (pts.length < 2) return '';

  let d = `M ${pts[0].x},${pts[0].y}`;
  for (let i = 1; i < pts.length; i++) {
    const prev = pts[i - 1];
    const curr = pts[i];
    const cx1 = prev.x + (curr.x - prev.x) * 0.5;
    const cy1 = prev.y;
    const cx2 = prev.x + (curr.x - prev.x) * 0.5;
    const cy2 = curr.y;
    d += ` C ${cx1},${cy1} ${cx2},${cy2} ${curr.x},${curr.y}`;
  }
  return d;
}

// Approx path length based on milestones
function approxPathLength(milestones: typeof MILESTONES, w: number, h: number): number {
  let len = 0;
  for (let i = 1; i < milestones.length; i++) {
    const dx = (milestones[i].x - milestones[i - 1].x) * w;
    const dy = (milestones[i].y - milestones[i - 1].y) * h;
    len += Math.sqrt(dx * dx + dy * dy);
  }
  return len * 1.1; // slight overestimate for bezier curves
}

export const SVGLineTimeline: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const chartW = width * 0.82;
  const chartH = height * 0.6;
  const offsetX = width * 0.09;
  const offsetY = height * 0.22;

  const pathData = buildPath(MILESTONES, chartW, chartH);
  const totalLen = approxPathLength(MILESTONES, chartW, chartH);

  // Line draw progress (0→1 over LINE_DRAW_DURATION frames)
  const lineProgress = interpolate(frame, [0, LINE_DRAW_DURATION], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const strokeDashoffset = totalLen * (1 - lineProgress);

  return (
    <AbsoluteFill>
      <TechGridBackground />

      {/* Chart glow */}
      <div style={{
        position: 'absolute',
        left: offsetX + chartW * 0.7,
        top: offsetY + chartH * 0.05,
        width: 300, height: 200,
        borderRadius: '50%',
        background: `radial-gradient(ellipse, ${COLORS.green}20 0%, transparent 70%)`,
      }} />

      {/* Demo label */}
      <div style={{
        position: 'absolute', top: 40, left: 0, right: 0,
        textAlign: 'center',
        fontFamily: '"Arial", sans-serif', fontSize: 24, color: COLORS.gray,
        letterSpacing: 4, textTransform: 'uppercase',
      }}>
        Animated Line Graph / Timeline
      </div>

      {/* Chart title */}
      <div style={{
        position: 'absolute',
        top: offsetY - 50, left: offsetX,
        fontFamily: '"Arial Black", sans-serif',
        fontSize: 36, fontWeight: 900,
        color: COLORS.white, letterSpacing: 2,
        opacity: interpolate(frame, [0, 10], [0, 1], { extrapolateRight: 'clamp' }),
      }}>
        THE AI INFLECTION CURVE
      </div>

      {/* SVG Chart */}
      <svg
        style={{ position: 'absolute', left: offsetX, top: offsetY }}
        width={chartW}
        height={chartH}
        overflow="visible"
      >
        {/* Grid lines */}
        {[0.25, 0.5, 0.75, 1.0].map((t, i) => (
          <line key={i}
            x1={0} y1={chartH * t}
            x2={chartW} y2={chartH * t}
            stroke={COLORS.grayDim} strokeWidth={1} strokeOpacity={0.4}
            strokeDasharray="6 6"
          />
        ))}

        {/* Shadow/glow line (wider, dimmer) */}
        <path
          d={pathData}
          fill="none"
          stroke={COLORS.green}
          strokeWidth={8}
          strokeOpacity={0.15}
          strokeLinecap="round"
          strokeDasharray={`${totalLen} ${totalLen}`}
          strokeDashoffset={strokeDashoffset}
        />

        {/* Main line */}
        <path
          d={pathData}
          fill="none"
          stroke={COLORS.green}
          strokeWidth={4}
          strokeLinecap="round"
          strokeDasharray={`${totalLen} ${totalLen}`}
          strokeDashoffset={strokeDashoffset}
        />

        {/* Milestones */}
        {MILESTONES.map((m, i) => {
          // Milestone appears when line reaches its x position
          const lineReachFrame = LINE_DRAW_DURATION * m.x * 0.95;
          const milestoneSpring = spring({
            frame: frame - lineReachFrame,
            fps,
            config: { damping: 14, stiffness: 180 },
            durationInFrames: 15,
          });
          const dotScale = interpolate(milestoneSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
          const dotOpacity = interpolate(milestoneSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

          const cx = m.x * chartW;
          const cy = m.y * chartH;

          return (
            <g key={i} opacity={dotOpacity} transform={`translate(${cx},${cy})`}>
              {/* Glow ring */}
              <circle r={20} fill={m.color} fillOpacity={0.15} transform={`scale(${dotScale})`} />
              {/* Dot */}
              <circle r={10} fill={m.color} stroke={COLORS.bgNav} strokeWidth={3} transform={`scale(${dotScale})`} />

              {/* Label badge — centred on rect, connector line to dot */}
              {(() => {
                const BADGE_W = 240;
                const BADGE_H = 80;
                const GAP = 30;      // space between dot edge and badge edge
                const DOT_R = 10;

                // Horizontal: badges left of dot for right-side chart nodes
                const goLeft = i >= 2;
                const bx = goLeft ? -(DOT_R + GAP + BADGE_W) : (DOT_R + GAP);

                // Vertical: go below for dots near top of chart (y < 0.3),
                // above for everything else. "above" = negative y in SVG.
                const goBelow = m.y < 0.3;
                const by = goBelow ? (DOT_R + GAP) : -(DOT_R + GAP + BADGE_H);

                // Connector line: from dot edge to nearest badge edge
                const connX = goLeft ? -(DOT_R + GAP) : (DOT_R + GAP);
                const connY = goBelow ? (DOT_R + GAP) : -(DOT_R + GAP);
                const connX2 = goLeft ? -(DOT_R) : (DOT_R);
                const connY2 = 0;

                return (
                  <g opacity={dotScale}>
                    {/* Connector line */}
                    <line
                      x1={goLeft ? -(DOT_R + 2) : (DOT_R + 2)}
                      y1={0}
                      x2={goLeft ? -(DOT_R + GAP + BADGE_W / 2) : (DOT_R + GAP + BADGE_W / 2)}
                      y2={by + BADGE_H / 2}
                      stroke={m.color}
                      strokeWidth={1.5}
                      strokeOpacity={0.5}
                      strokeDasharray="4 3"
                    />

                    {/* Badge */}
                    <g transform={`translate(${bx}, ${by})`}>
                      <rect
                        x={0} y={0}
                        width={BADGE_W} height={BADGE_H}
                        rx={10}
                        fill={COLORS.bgNav}
                        stroke={m.color}
                        strokeWidth={1.5}
                      />
                      <text
                        x={BADGE_W / 2} y={30}
                        textAnchor="middle"
                        fill={m.color}
                        fontSize={26}
                        fontFamily='"Arial Black", sans-serif'
                        fontWeight={900}
                      >
                        {m.label}
                      </text>
                      <text
                        x={BADGE_W / 2} y={58}
                        textAnchor="middle"
                        fill={COLORS.gray}
                        fontSize={19}
                        fontFamily='"Arial", sans-serif'
                      >
                        {m.sub}
                      </text>
                    </g>
                  </g>
                );
              })()}
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

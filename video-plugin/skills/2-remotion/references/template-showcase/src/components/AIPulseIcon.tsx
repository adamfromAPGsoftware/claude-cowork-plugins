/**
 * AIPulseIcon — Pulsing circle with 2 orbital rings (sine-wave radius variation).
 * Techy AI/automation concept visual. Can sit beside the speaker or full-screen.
 * Use for: AI capabilities reveals, "here's what the AI does" moments, abstract tech concepts.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const ENTER_DURATION = 10;

type Props = {
  label?: string;
  subtext?: string;
  color?: string;
  size?: 'small' | 'medium' | 'large';
};

export const AIPulseIcon: React.FC<Props> = ({
  label = 'AI ACTIVE',
  subtext = 'Processing 1,247 data points',
  color = COLORS.green,
  size = 'large',
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const entranceSpring = spring({ frame, fps, config: { damping: 10, stiffness: 240 }, durationInFrames: ENTER_DURATION });
  const opacity = interpolate(entranceSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });
  const scale = interpolate(entranceSpring, [0, 1], [0.5, 1], { extrapolateRight: 'clamp' });

  const sizeMap = { small: 0.5, medium: 0.75, large: 1.0 };
  const sizeFactor = sizeMap[size];

  const coreR = s(80 * sizeFactor, height);
  const ring1R = s(130 * sizeFactor, height) + Math.sin(frame * 0.08) * s(8, height);
  const ring2R = s(190 * sizeFactor, height) + Math.sin(frame * 0.05 + 1) * s(12, height);

  const pulse1 = 0.5 + 0.5 * Math.sin(frame * 0.12);
  const pulse2 = 0.5 + 0.5 * Math.sin(frame * 0.07 + 1);

  const cx = width / 2;
  const cy = height * 0.42;

  const labelSpring = spring({ frame: frame - ENTER_DURATION, fps, config: { damping: 10, stiffness: 220 }, durationInFrames: 14 });
  const labelOpacity = interpolate(labelSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const labelY = interpolate(labelSpring, [0, 1], [20, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Orbiting dots on rings
  const dot1Angle = (frame * 0.04) % (Math.PI * 2);
  const dot2Angle = (frame * 0.025 + Math.PI) % (Math.PI * 2);

  return (
    <AbsoluteFill>
      <TechGridBackground />

      <div style={{ position: 'absolute', inset: 0, opacity, transform: `scale(${scale})`, transformOrigin: `${cx}px ${cy}px` }}>
        <svg style={{ position: 'absolute', top: 0, left: 0 }} width={width} height={height}>
          {/* Outer ring glow */}
          <circle cx={cx} cy={cy} r={ring2R} fill="none" stroke={color} strokeWidth={1.5} strokeOpacity={0.12 + pulse2 * 0.08} strokeDasharray="8 16" />
          <circle cx={cx} cy={cy} r={ring1R} fill="none" stroke={color} strokeWidth={2} strokeOpacity={0.2 + pulse1 * 0.12} strokeDasharray="4 8" />

          {/* Radial ambient glow */}
          <circle cx={cx} cy={cy} r={ring2R * 1.1} fill={color} fillOpacity={0.02 + pulse2 * 0.02} />

          {/* Core circle */}
          <circle cx={cx} cy={cy} r={coreR} fill={`${color}18`} stroke={color} strokeWidth={s(3, height)} filter={`drop-shadow(0 0 ${s(16, height)}px ${color}80)`} />

          {/* Inner pulse ring */}
          <circle cx={cx} cy={cy} r={coreR * (0.6 + pulse1 * 0.4)} fill={color} fillOpacity={0.06 + pulse1 * 0.06} />

          {/* Orbiting dot on ring 1 */}
          <circle cx={cx + Math.cos(dot1Angle) * ring1R} cy={cy + Math.sin(dot1Angle) * ring1R} r={s(8, height)} fill={color} fillOpacity={0.8} filter={`drop-shadow(0 0 ${s(8, height)}px ${color})`} />

          {/* Orbiting dot on ring 2 */}
          <circle cx={cx + Math.cos(dot2Angle) * ring2R} cy={cy + Math.sin(dot2Angle) * ring2R} r={s(6, height)} fill={color} fillOpacity={0.6} />

          {/* Center icon lines (AI "thinking" bars) */}
          {[-1, 0, 1].map((bar, i) => {
            const barH = coreR * 0.4 * (0.5 + 0.5 * Math.sin(frame * 0.15 + i * 1.2));
            return (
              <rect
                key={i}
                x={cx + (i - 1) * coreR * 0.35 - coreR * 0.06}
                y={cy - barH / 2}
                width={coreR * 0.12}
                height={barH}
                fill={color}
                fillOpacity={0.7}
                rx={coreR * 0.05}
              />
            );
          })}
        </svg>

        {/* Label below icon */}
        <div style={{
          position: 'absolute',
          top: cy + coreR + s(60, height),
          left: '50%',
          transform: `translateX(-50%) translateY(${labelY}px)`,
          opacity: labelOpacity,
          textAlign: 'center',
        }}>
          <div style={{
            fontFamily: FONTS.mono,
            fontSize: s(34, height),
            fontWeight: 700,
            color,
            letterSpacing: 6,
            textTransform: 'uppercase',
            textShadow: `0 0 20px ${color}60`,
          }}>
            {label}
          </div>
          {subtext && (
            <div style={{
              fontFamily: FONTS.mono,
              fontSize: s(22, height),
              color: COLORS.gray,
              marginTop: s(8, height),
              letterSpacing: 2,
            }}>
              {subtext}
            </div>
          )}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/**
 * ProgressRing — SVG circle progress ring drawing from 0 to target percentage.
 * Percentage text animates up to match. Optional label below.
 * Use for: completion rates, success percentages, capacity metrics.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const ENTER_DURATION = 8;
const FILL_DURATION = 50;

type Props = {
  percentage: number;   // 0–100
  label?: string;
  subtext?: string;
  color?: string;
};

export const ProgressRing: React.FC<Props> = ({
  percentage = 94,
  label = 'Client Satisfaction',
  subtext,
  color = COLORS.green,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const entranceSpring = spring({ frame, fps, config: { damping: 10, stiffness: 240 }, durationInFrames: ENTER_DURATION });
  const opacity = interpolate(entranceSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });
  const scale = interpolate(entranceSpring, [0, 1], [0.7, 1], { extrapolateRight: 'clamp' });

  const fillProgress = interpolate(frame - ENTER_DURATION, [0, FILL_DURATION], [0, percentage / 100], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: (t) => 1 - Math.pow(1 - t, 3),
  });

  const radius = s(180, height);
  const strokeWidth = s(18, height);
  const circumference = 2 * Math.PI * radius;
  const dashOffset = circumference * (1 - fillProgress);
  const currentPct = Math.round(fillProgress * 100);

  const glowPulse = (Math.sin(frame * 0.08) + 1) / 2;

  return (
    <AbsoluteFill>
      <TechGridBackground />

      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: `translate(-50%, -50%) scale(${scale})`,
        opacity,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: s(30, height),
      }}>
        {/* Ring SVG */}
        <div style={{ position: 'relative', width: s(460, height), height: s(460, height) }}>
          <svg
            width={s(460, height)}
            height={s(460, height)}
            style={{ transform: 'rotate(-90deg)' }}
            viewBox={`0 0 ${s(460, height)} ${s(460, height)}`}
          >
            {/* Background track */}
            <circle
              cx={s(230, height)}
              cy={s(230, height)}
              r={radius}
              fill="none"
              stroke={COLORS.grayDim}
              strokeWidth={strokeWidth}
            />
            {/* Progress arc */}
            <circle
              cx={s(230, height)}
              cy={s(230, height)}
              r={radius}
              fill="none"
              stroke={color}
              strokeWidth={strokeWidth}
              strokeLinecap="round"
              strokeDasharray={circumference}
              strokeDashoffset={dashOffset}
              filter={`drop-shadow(0 0 ${s(10, height)}px ${color}${Math.round((0.4 + glowPulse * 0.3) * 255).toString(16).padStart(2, '0')})`}
            />
          </svg>

          {/* Center text */}
          <div style={{
            position: 'absolute',
            top: '50%', left: '50%',
            transform: 'translate(-50%, -50%)',
            textAlign: 'center',
          }}>
            <div style={{
              fontFamily: FONTS.display,
              fontSize: s(90, height),
              fontWeight: 900,
              color,
              lineHeight: 1,
              textShadow: `0 0 30px ${color}40`,
            }}>
              {currentPct}%
            </div>
          </div>
        </div>

        {/* Label */}
        {label && (
          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(36, height),
            fontWeight: 600,
            color: COLORS.white,
            letterSpacing: 3,
            textTransform: 'uppercase',
            textAlign: 'center',
          }}>
            {label}
          </div>
        )}

        {subtext && (
          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(26, height),
            color: COLORS.gray,
            textAlign: 'center',
          }}>
            {subtext}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

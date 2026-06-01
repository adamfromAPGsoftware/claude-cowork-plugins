/**
 * CountdownTimer — Circular countdown ring depleting + large number. Urgency red pulse.
 * Use for: CTA urgency, offer deadlines, "limited time" moments, action prompts.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const ENTER_DURATION = 8;

type Props = {
  fromSeconds: number;  // countdown start (e.g. 10 for a 10-second countdown)
  label?: string;       // e.g. "LIMITED SPOTS REMAINING"
  urgencyColor?: string;
};

export const CountdownTimer: React.FC<Props> = ({
  fromSeconds = 10,
  label = 'BOOK YOUR SPOT NOW',
  urgencyColor = '#FF4444',
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const entranceSpring = spring({ frame, fps, config: { damping: 8, stiffness: 300 }, durationInFrames: ENTER_DURATION });
  const scale = interpolate(entranceSpring, [0, 1], [0.6, 1], { extrapolateRight: 'clamp' });
  const opacity = interpolate(entranceSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });

  // Count down from fromSeconds
  const elapsed = (frame - ENTER_DURATION) / fps;
  const remaining = Math.max(0, fromSeconds - elapsed);
  const displaySeconds = Math.ceil(remaining);
  const progress = remaining / fromSeconds; // 1 → 0

  const radius = s(160, height);
  const strokeWidth = s(16, height);
  const circumference = 2 * Math.PI * radius;
  const dashOffset = circumference * (1 - progress);

  // Urgent pulse when < 3 seconds
  const urgencyPulse = remaining < 3 ? 0.6 + 0.4 * Math.sin(frame * 0.6) : 0.5 + 0.5 * Math.sin(frame * 0.1);

  const labelSpring = spring({ frame: frame - ENTER_DURATION, fps, config: { damping: 10, stiffness: 220 }, durationInFrames: 14 });
  const labelOpacity = interpolate(labelSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill>
      <TechGridBackground />
      <div style={{ position: 'absolute', inset: 0, background: 'rgba(40,0,0,0.2)' }} />

      {/* Urgency glow */}
      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: 'translate(-50%, -50%)',
        width: s(700, height),
        height: s(700, height),
        borderRadius: '50%',
        background: `radial-gradient(ellipse, ${urgencyColor}${Math.round(urgencyPulse * 0.10 * 255).toString(16).padStart(2, '0')} 0%, transparent 70%)`,
        pointerEvents: 'none',
      }} />

      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: `translate(-50%, -50%) scale(${scale})`,
        opacity,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: s(32, height),
      }}>
        {/* Ring + number */}
        <div style={{ position: 'relative', width: s(400, height), height: s(400, height) }}>
          <svg
            width={s(400, height)}
            height={s(400, height)}
            style={{ transform: 'rotate(-90deg)' }}
            viewBox={`0 0 ${s(400, height)} ${s(400, height)}`}
          >
            <circle cx={s(200, height)} cy={s(200, height)} r={radius} fill="none" stroke={COLORS.grayDim} strokeWidth={strokeWidth} />
            <circle
              cx={s(200, height)} cy={s(200, height)} r={radius}
              fill="none"
              stroke={urgencyColor}
              strokeWidth={strokeWidth}
              strokeLinecap="round"
              strokeDasharray={circumference}
              strokeDashoffset={dashOffset}
              filter={`drop-shadow(0 0 ${s(8, height)}px ${urgencyColor}90)`}
            />
          </svg>
          <div style={{
            position: 'absolute',
            top: '50%', left: '50%',
            transform: 'translate(-50%, -50%)',
            textAlign: 'center',
          }}>
            <div style={{
              fontFamily: FONTS.display,
              fontSize: s(120, height),
              fontWeight: 900,
              color: urgencyColor,
              lineHeight: 1,
              textShadow: `0 0 40px ${urgencyColor}60`,
            }}>
              {displaySeconds}
            </div>
            <div style={{ fontFamily: FONTS.mono, fontSize: s(22, height), color: COLORS.gray, letterSpacing: 3 }}>
              SEC
            </div>
          </div>
        </div>

        {/* Label */}
        {label && (
          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(36, height),
            fontWeight: 900,
            color: COLORS.white,
            letterSpacing: 5,
            textTransform: 'uppercase',
            textAlign: 'center',
            opacity: labelOpacity,
          }}>
            {label}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

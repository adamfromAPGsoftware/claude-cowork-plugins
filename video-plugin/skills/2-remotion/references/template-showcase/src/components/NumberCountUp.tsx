/**
 * NumberCountUp — Single large counter animating from 0 to target value.
 * With prefix/suffix, unit label, and context text below.
 * Use for: revenue numbers, hours saved, ROI percentages, deal values.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const ENTER_DURATION = 8;
const COUNT_DURATION = 50;  // frames to count from 0 to target

type Props = {
  targetValue: number;
  prefix?: string;      // e.g. '$'
  suffix?: string;      // e.g. 'K', '%', '/mo'
  label?: string;       // e.g. 'Saved per month'
  context?: string;     // smaller context text below
  decimals?: number;
};

export const NumberCountUp: React.FC<Props> = ({
  targetValue = 50000,
  prefix = '$',
  suffix = '',
  label = 'Saved per month',
  context,
  decimals = 0,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const entranceSpring = spring({ frame, fps, config: { damping: 10, stiffness: 240 }, durationInFrames: ENTER_DURATION });
  const opacity = interpolate(entranceSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });
  const scale = interpolate(entranceSpring, [0, 1], [0.8, 1], { extrapolateRight: 'clamp' });

  // Eased count-up
  const countEase = interpolate(frame - ENTER_DURATION, [0, COUNT_DURATION], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: (t) => t < 0.8 ? t * 1.25 : 1 - Math.pow(1 - (t - 0.8) / 0.2, 3) * (1 - 0.8),
  });
  const currentValue = targetValue * countEase;

  const displayValue = decimals > 0
    ? currentValue.toFixed(decimals)
    : Math.floor(currentValue).toLocaleString();

  // Glow pulse synced to count completion
  const glowIntensity = countEase;
  const glowPulse = (Math.sin(frame * 0.1) + 1) / 2;

  return (
    <AbsoluteFill>
      <TechGridBackground />

      {/* Background radial glow */}
      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: 'translate(-50%, -50%)',
        width: s(1000, height),
        height: s(600, height),
        borderRadius: '50%',
        background: `radial-gradient(ellipse, ${COLORS.green}${Math.round((glowIntensity * 0.08 + glowPulse * 0.03) * 255).toString(16).padStart(2, '0')} 0%, transparent 70%)`,
        pointerEvents: 'none',
      }} />

      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: `translate(-50%, -50%) scale(${scale})`,
        opacity,
        textAlign: 'center',
      }}>
        {/* Main number */}
        <div style={{
          fontFamily: FONTS.display,
          fontSize: s(160, height),
          fontWeight: 900,
          color: COLORS.green,
          letterSpacing: -2,
          lineHeight: 1,
          textShadow: `0 0 60px ${COLORS.green}${Math.round(glowIntensity * 80).toString(16).padStart(2, '0')}`,
          display: 'flex',
          alignItems: 'baseline',
          justifyContent: 'center',
          gap: s(8, height),
        }}>
          {prefix && (
            <span style={{ fontSize: s(80, height), color: COLORS.white, opacity: 0.7 }}>{prefix}</span>
          )}
          <span>{displayValue}</span>
          {suffix && (
            <span style={{ fontSize: s(80, height), color: COLORS.white, opacity: 0.7 }}>{suffix}</span>
          )}
        </div>

        {/* Label */}
        {label && (
          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(36, height),
            color: COLORS.white,
            fontWeight: 600,
            letterSpacing: 4,
            textTransform: 'uppercase',
            marginTop: s(20, height),
            opacity: 0.85,
          }}>
            {label}
          </div>
        )}

        {/* Context */}
        {context && (
          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(26, height),
            color: COLORS.gray,
            marginTop: s(12, height),
            fontWeight: 400,
          }}>
            {context}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

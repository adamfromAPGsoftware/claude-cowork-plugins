/**
 * MetricCard — Single large metric + label + trend arrow (up/down). Spring pop-in.
 * Use for: KPIs, key stats, performance numbers, single data points that need emphasis.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const ENTER_DURATION = 8;

type Props = {
  value: string;
  label: string;
  trend?: 'up' | 'down' | 'neutral';
  trendLabel?: string;
  subtext?: string;
};

export const MetricCard: React.FC<Props> = ({
  value = '94%',
  label = 'Client retention rate',
  trend = 'up',
  trendLabel = '+12% vs last year',
  subtext,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const cardSpring = spring({ frame, fps, config: { damping: 8, stiffness: 300 }, durationInFrames: ENTER_DURATION });
  const cardScale = interpolate(cardSpring, [0, 1], [0.6, 1], { extrapolateRight: 'clamp' });
  const cardOpacity = interpolate(cardSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });

  const trendSpring = spring({ frame: frame - ENTER_DURATION, fps, config: { damping: 10, stiffness: 240 }, durationInFrames: 14 });
  const trendOpacity = interpolate(trendSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const trendY = interpolate(trendSpring, [0, 1], [20, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const glowPulse = (Math.sin(frame * 0.07) + 1) / 2;
  const trendColor = trend === 'up' ? COLORS.green : trend === 'down' ? '#FF4444' : COLORS.gray;
  const trendArrow = trend === 'up' ? '↑' : trend === 'down' ? '↓' : '→';

  return (
    <AbsoluteFill>
      <TechGridBackground />

      {/* Radial glow */}
      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: 'translate(-50%, -50%)',
        width: s(900, height),
        height: s(600, height),
        borderRadius: '50%',
        background: `radial-gradient(ellipse, ${trendColor}${Math.round((0.04 + glowPulse * 0.04) * 255).toString(16).padStart(2, '0')} 0%, transparent 70%)`,
        pointerEvents: 'none',
      }} />

      {/* Card */}
      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: `translate(-50%, -50%) scale(${cardScale})`,
        opacity: cardOpacity,
        textAlign: 'center',
        width: s(900, height),
        background: 'rgba(255,255,255,0.04)',
        border: `1px solid ${trendColor}30`,
        borderRadius: s(24, height),
        padding: `${s(60, height)}px ${s(80, height)}px`,
        backdropFilter: 'blur(20px)',
      }}>
        {/* Main value */}
        <div style={{
          fontFamily: FONTS.display,
          fontSize: s(140, height),
          fontWeight: 900,
          color: trendColor,
          letterSpacing: -2,
          lineHeight: 1,
          textShadow: `0 0 50px ${trendColor}40`,
        }}>
          {value}
        </div>

        {/* Label */}
        <div style={{
          fontFamily: FONTS.display,
          fontSize: s(34, height),
          color: COLORS.white,
          fontWeight: 600,
          marginTop: s(20, height),
          letterSpacing: 2,
          textTransform: 'uppercase',
          opacity: 0.85,
        }}>
          {label}
        </div>

        {/* Trend badge */}
        {trendLabel && (
          <div style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: s(8, height),
            marginTop: s(20, height),
            opacity: trendOpacity,
            transform: `translateY(${trendY}px)`,
            background: `${trendColor}18`,
            border: `1px solid ${trendColor}40`,
            borderRadius: s(100, height),
            padding: `${s(8, height)}px ${s(20, height)}px`,
          }}>
            <span style={{ fontFamily: FONTS.display, fontSize: s(28, height), color: trendColor, fontWeight: 700 }}>
              {trendArrow} {trendLabel}
            </span>
          </div>
        )}

        {/* Subtext */}
        {subtext && (
          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(24, height),
            color: COLORS.gray,
            marginTop: s(16, height),
            fontWeight: 400,
          }}>
            {subtext}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, useVideoConfig as useVC } from 'remotion';

/**
 * VSLStatBadge — Animated stat card for VSLs. Replaces simple Hera stat MGs.
 *
 * Dark card with green left-border, spring entrance from below.
 * Use for: "$5k–$10k/month", "< 2 hours", "$0 retainer", "18 months"
 *
 * Stack multiple badges by passing them in sequence via different <Sequence> timings.
 */

interface Props {
  value: string;                // e.g. "$5k–$10k/month", "< 2 hours"
  label: string;                // e.g. "Marketing agency retainer"
  strikethrough?: boolean;      // Red strikethrough on value (for "crossed out" costs)
  position?: 'bottom-left' | 'bottom-right' | 'bottom-center';
  accentColor?: string;
}

export const VSLStatBadge: React.FC<Props> = ({
  value,
  label,
  strikethrough = false,
  position = 'bottom-left',
  accentColor = '#72E032',
}) => {
  const frame = useCurrentFrame();
  const { fps, height, durationInFrames } = useVideoConfig();
  const scale = height / 2160;
  const s = (n: number) => Math.round(n * scale);

  const entrance = spring({
    frame,
    fps,
    config: { damping: 14, stiffness: 120 },
  });

  const translateY = (1 - entrance) * s(80);
  const opacity = entrance;

  const posStyle: React.CSSProperties =
    position === 'bottom-left'
      ? { left: s(120), bottom: s(220) }
      : position === 'bottom-right'
      ? { right: s(120), bottom: s(220) }
      : { left: '50%', transform: `translateX(-50%) translateY(${translateY}px)`, bottom: s(220) };

  return (
    <div
      style={{
        position: 'absolute',
        ...posStyle,
        ...(position !== 'bottom-center' ? { transform: `translateY(${translateY}px)` } : {}),
        opacity,
        display: 'flex',
        flexDirection: 'column',
        gap: s(12),
        background: 'rgba(10,10,10,0.92)',
        borderRadius: s(24),
        borderLeft: `${s(6)}px solid ${accentColor}`,
        padding: `${s(40)}px ${s(60)}px`,
        pointerEvents: 'none',
        zIndex: 55,
        minWidth: s(600),
      }}
    >
      <span
        style={{
          fontFamily: "'Inter', Arial, sans-serif",
          fontSize: s(96),
          fontWeight: 900,
          color: strikethrough ? '#FFFFFF' : accentColor,
          letterSpacing: '-0.03em',
          lineHeight: 1,
          textDecoration: strikethrough ? 'line-through' : 'none',
          textDecorationColor: '#EF4444',
          textDecorationThickness: s(6),
        }}
      >
        {value}
      </span>
      <span
        style={{
          fontFamily: "'Inter', Arial, sans-serif",
          fontSize: s(52),
          fontWeight: 500,
          color: 'rgba(255,255,255,0.8)',
          letterSpacing: '-0.01em',
          lineHeight: 1.2,
        }}
      >
        {label}
      </span>
    </div>
  );
};

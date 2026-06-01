import React from 'react';
import { useCurrentFrame, useVideoConfig, spring } from 'remotion';

/**
 * VSLBulletReveal — Staggered bullet list for VSLs.
 *
 * Items slide in from the left one by one with a spring entrance.
 * Use for: skills checklists, feature lists, proof points.
 * Replaces the skills-checklist Hera MG.
 *
 * Usage: wrap in <Sequence> for the desired timing window.
 */

interface BulletItem {
  text: string;
  checked?: boolean;            // If true, shows green ✓ prefix; default true
}

interface Props {
  items: BulletItem[];
  staggerFrames?: number;       // Frames between each item entrance
  position?: 'left' | 'right' | 'center';
  accentColor?: string;
  headerText?: string;          // Optional label above list
}

export const VSLBulletReveal: React.FC<Props> = ({
  items,
  staggerFrames = 12,
  position = 'left',
  accentColor = '#72E032',
  headerText,
}) => {
  const frame = useCurrentFrame();
  const { fps, height } = useVideoConfig();
  const scale = height / 2160;
  const s = (n: number) => Math.round(n * scale);

  const posStyle: React.CSSProperties =
    position === 'left'
      ? { left: s(120) }
      : position === 'right'
      ? { right: s(120) }
      : { left: '50%', transform: 'translateX(-50%)' };

  return (
    <div
      style={{
        position: 'absolute',
        top: '50%',
        transform: `${position === 'center' ? 'translateX(-50%) ' : ''}translateY(-50%)`,
        ...posStyle,
        display: 'flex',
        flexDirection: 'column',
        gap: s(24),
        pointerEvents: 'none',
        zIndex: 55,
        minWidth: s(900),
      }}
    >
      {headerText && (
        <span
          style={{
            fontFamily: "'Inter', Arial, sans-serif",
            fontSize: s(52),
            fontWeight: 700,
            color: 'rgba(255,255,255,0.7)',
            letterSpacing: '-0.01em',
            marginBottom: s(16),
          }}
        >
          {headerText}
        </span>
      )}

      {items.map((item, i) => {
        const itemFrame = frame - i * staggerFrames;
        const entrance = itemFrame >= 0
          ? spring({ frame: itemFrame, fps, config: { damping: 16, stiffness: 100 } })
          : 0;

        const translateX = (1 - entrance) * s(-60);
        const opacity = entrance;
        const checked = item.checked !== false;

        return (
          <div
            key={i}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: s(24),
              transform: `translateX(${translateX}px)`,
              opacity,
            }}
          >
            <span
              style={{
                fontFamily: "'Inter', Arial, sans-serif",
                fontSize: s(64),
                fontWeight: 900,
                color: accentColor,
                lineHeight: 1,
                minWidth: s(60),
              }}
            >
              {checked ? '✓' : '•'}
            </span>
            <span
              style={{
                fontFamily: "'Inter', Arial, sans-serif",
                fontSize: s(64),
                fontWeight: 700,
                color: '#FFFFFF',
                letterSpacing: '-0.02em',
                lineHeight: 1.1,
                textShadow: `0 ${s(4)}px ${s(20)}px rgba(0,0,0,0.9)`,
              }}
            >
              {item.text}
            </span>
          </div>
        );
      })}
    </div>
  );
};

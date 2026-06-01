/**
 * ComparisonTable — 2-column table: "OLD WAY" (red ✗) vs "AI-FIRST" (green ✓).
 * Rows reveal staggered. Header columns pop in first.
 * Use for: feature comparisons, old vs new process, competitive differentiation.
 *
 * Supports backgroundImageSrc for visual context.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill, Img } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const HEADER_ENTER = 8;
const ROW_STAGGER = 6;
const ROWS_START = 22;

type Row = { label: string; left: string; right: string };

type Props = {
  leftHeader?: string;
  rightHeader?: string;
  rows: Row[];
  backgroundImageSrc?: string;
};

export const ComparisonTable: React.FC<Props> = ({
  leftHeader = 'OLD WAY',
  rightHeader = 'AI-FIRST',
  rows = [
    { label: 'Time to complete', left: '3+ hours', right: '15 minutes' },
    { label: 'Error rate', left: 'High', right: 'Near zero' },
    { label: 'Scales with team', left: 'No', right: 'Yes, automatically' },
    { label: 'Monthly cost', left: '$3,000 labour', right: '$200 tools' },
  ],
  backgroundImageSrc,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const headerSpring = spring({ frame, fps, config: { damping: 10, stiffness: 240 }, durationInFrames: HEADER_ENTER });
  const headerOpacity = interpolate(headerSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });
  const headerY = interpolate(headerSpring, [0, 1], [30, 0], { extrapolateRight: 'clamp' });

  const colW = s(480, height);
  const labelW = s(400, height);

  return (
    <AbsoluteFill>
      {backgroundImageSrc ? (
        <>
          <Img
            src={backgroundImageSrc}
            style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover' }}
          />
          <div style={{ position: 'absolute', inset: 0, background: 'rgba(0,0,0,0.62)' }} />
        </>
      ) : (
        <TechGridBackground />
      )}

      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: 'translate(-50%, -50%)',
        width: s(1400, height),
      }}>
        {/* Column headers */}
        <div style={{
          display: 'flex',
          gap: s(8, height),
          marginBottom: s(16, height),
          opacity: headerOpacity,
          transform: `translateY(${headerY}px)`,
        }}>
          <div style={{ width: labelW }} />
          <div style={{
            width: colW,
            textAlign: 'center',
            fontFamily: FONTS.display,
            fontSize: s(32, height),
            fontWeight: 800,
            color: '#FF4444',
            letterSpacing: 4,
            textTransform: 'uppercase',
            padding: `${s(14, height)}px 0`,
            background: 'rgba(200,20,20,0.15)',
            border: '1px solid rgba(200,20,20,0.3)',
            borderRadius: s(8, height),
          }}>
            ✗ {leftHeader}
          </div>
          <div style={{
            width: colW,
            textAlign: 'center',
            fontFamily: FONTS.display,
            fontSize: s(32, height),
            fontWeight: 800,
            color: COLORS.green,
            letterSpacing: 4,
            textTransform: 'uppercase',
            padding: `${s(14, height)}px 0`,
            background: 'rgba(114,224,50,0.1)',
            border: `1px solid ${COLORS.green}40`,
            borderRadius: s(8, height),
          }}>
            ✓ {rightHeader}
          </div>
        </div>

        {/* Rows */}
        {rows.map((row, i) => {
          const delay = ROWS_START + i * ROW_STAGGER;
          const rowSpring = spring({
            frame: frame - delay,
            fps,
            config: { damping: 10, stiffness: 220 },
            durationInFrames: 8,
          });
          const rowOpacity = interpolate(rowSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
          const rowX = interpolate(rowSpring, [0, 1], [-20, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

          return (
            <div key={i} style={{
              display: 'flex',
              alignItems: 'center',
              gap: s(8, height),
              marginBottom: s(10, height),
              opacity: rowOpacity,
              transform: `translateX(${rowX}px)`,
            }}>
              {/* Label */}
              <div style={{
                width: labelW,
                fontFamily: FONTS.display,
                fontSize: s(30, height),
                color: COLORS.gray,
                fontWeight: 500,
                padding: `${s(16, height)}px ${s(16, height)}px`,
              }}>
                {row.label}
              </div>

              {/* Left cell */}
              <div style={{
                width: colW,
                textAlign: 'center',
                fontFamily: FONTS.display,
                fontSize: s(30, height),
                color: 'rgba(255,180,180,0.9)',
                fontWeight: 600,
                padding: `${s(16, height)}px ${s(16, height)}px`,
                background: i % 2 === 0 ? 'rgba(200,20,20,0.08)' : 'transparent',
                border: '1px solid rgba(200,20,20,0.12)',
                borderRadius: s(6, height),
              }}>
                {row.left}
              </div>

              {/* Right cell */}
              <div style={{
                width: colW,
                textAlign: 'center',
                fontFamily: FONTS.display,
                fontSize: s(30, height),
                color: COLORS.green,
                fontWeight: 600,
                padding: `${s(16, height)}px ${s(16, height)}px`,
                background: i % 2 === 0 ? `rgba(114,224,50,0.08)` : 'transparent',
                border: `1px solid ${COLORS.green}22`,
                borderRadius: s(6, height),
              }}>
                {row.right}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

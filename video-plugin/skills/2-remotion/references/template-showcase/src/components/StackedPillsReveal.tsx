/**
 * StackedPillsReveal — Vertical stack of labeled pill badges building upward.
 * Each pill springs in from the bottom, staggered. Color-coded categories.
 * Use for: deliverables, service components, ingredients, what's included lists.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const ITEM_STAGGER = 6;
const ENTER_DURATION = 7;
const HEADER_DURATION = 8;

type Pill = { label: string; color?: string };

type Props = {
  header?: string;
  pills: Pill[];
};

export const StackedPillsReveal: React.FC<Props> = ({
  header = 'WHAT\'S INCLUDED',
  pills = [
    { label: 'AI Strategy Session', color: COLORS.green },
    { label: 'Process Automation Build', color: COLORS.green },
    { label: 'CRM Integration', color: COLORS.purple },
    { label: 'Staff Training', color: COLORS.purple },
    { label: '30-Day Support', color: COLORS.green },
  ],
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const headerSpring = spring({ frame, fps, config: { damping: 10, stiffness: 240 }, durationInFrames: HEADER_DURATION });
  const headerOpacity = interpolate(headerSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });
  const headerY = interpolate(headerSpring, [0, 1], [30, 0], { extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill>
      <TechGridBackground />

      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: 'translate(-50%, -50%)',
        width: s(1200, height),
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: s(16, height),
      }}>
        {header && (
          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(38, height),
            fontWeight: 900,
            color: COLORS.green,
            letterSpacing: 6,
            textTransform: 'uppercase',
            marginBottom: s(12, height),
            opacity: headerOpacity,
            transform: `translateY(${headerY}px)`,
          }}>
            {header}
          </div>
        )}

        {pills.map((pill, i) => {
          const delay = HEADER_DURATION + i * ITEM_STAGGER;
          const pillSpring = spring({
            frame: frame - delay,
            fps,
            config: { damping: 8, stiffness: 320 },
            durationInFrames: ENTER_DURATION,
          });
          const pillScale = interpolate(pillSpring, [0, 1], [0.7, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
          const pillOpacity = interpolate(pillSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
          const pillY = interpolate(pillSpring, [0, 1], [30, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

          const c = pill.color || COLORS.green;

          return (
            <div key={i} style={{
              transform: `scale(${pillScale}) translateY(${pillY}px)`,
              opacity: pillOpacity,
              background: `${c}15`,
              border: `1.5px solid ${c}50`,
              borderRadius: s(100, height),
              padding: `${s(16, height)}px ${s(48, height)}px`,
              display: 'flex',
              alignItems: 'center',
              gap: s(16, height),
              boxShadow: `0 0 ${s(20, height)}px ${c}15`,
              minWidth: s(600, height),
              justifyContent: 'center',
            }}>
              {/* Color dot */}
              <div style={{
                width: s(12, height),
                height: s(12, height),
                borderRadius: '50%',
                background: c,
                boxShadow: `0 0 ${s(8, height)}px ${c}`,
              }} />
              <div style={{
                fontFamily: FONTS.display,
                fontSize: s(34, height),
                fontWeight: 700,
                color: COLORS.white,
                letterSpacing: 2,
              }}>
                {pill.label}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

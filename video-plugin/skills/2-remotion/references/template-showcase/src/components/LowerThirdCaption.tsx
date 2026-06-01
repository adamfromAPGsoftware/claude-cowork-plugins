/**
 * LowerThirdCaption — Broadcast-style lower third with green slide-in bar + name/role.
 * Bar slides in from left, text fades up. Used for speaker introductions and credits.
 * Use for: speaker intro at video start, guest name reveals, credential callouts.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS, FONTS, s } from '../theme';

const BAR_DURATION = 8;
const TEXT_DELAY = 10;

type Props = {
  name: string;
  role?: string;
  tag?: string;          // small badge, e.g. "TOP RATED PLUS"
};

export const LowerThirdCaption: React.FC<Props> = ({
  name = '{YOUR_NAME}',
  role = 'AI Systems Consultant — {YOUR_COMPANY}',
  tag,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  // Bar slides in from left
  const barSpring = spring({ frame, fps, config: { damping: 10, stiffness: 280 }, durationInFrames: BAR_DURATION });
  const barW = interpolate(barSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });

  // Text springs up
  const textSpring = spring({ frame: frame - TEXT_DELAY, fps, config: { damping: 10, stiffness: 240 }, durationInFrames: 16 });
  const textOpacity = interpolate(textSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const textY = interpolate(textSpring, [0, 1], [16, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const tagSpring = spring({ frame: frame - TEXT_DELAY - 8, fps, config: { damping: 8, stiffness: 320 }, durationInFrames: 12 });
  const tagScale = interpolate(tagSpring, [0, 1], [0.5, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const tagOpacity = interpolate(tagSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const containerW = s(900, height);
  const barH = s(6, height);

  return (
    <AbsoluteFill>
      <div style={{
        position: 'absolute',
        bottom: s(120, height),
        left: s(80, height),
      }}>
        {/* Green bar (draws left-to-right) */}
        <div style={{
          width: containerW * barW,
          height: barH,
          background: COLORS.green,
          marginBottom: s(12, height),
          boxShadow: `0 0 ${s(16, height)}px ${COLORS.green}60`,
        }} />

        {/* Text block */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: s(24, height),
          opacity: textOpacity,
          transform: `translateY(${textY}px)`,
        }}>
          {/* Dark backing */}
          <div style={{
            background: 'rgba(0,0,0,0.75)',
            padding: `${s(16, height)}px ${s(28, height)}px`,
            backdropFilter: 'blur(12px)',
          }}>
            <div style={{
              fontFamily: FONTS.display,
              fontSize: s(42, height),
              fontWeight: 800,
              color: COLORS.white,
              letterSpacing: 1,
            }}>
              {name}
            </div>
            {role && (
              <div style={{
                fontFamily: FONTS.display,
                fontSize: s(26, height),
                color: COLORS.green,
                fontWeight: 500,
                marginTop: s(4, height),
                letterSpacing: 1,
              }}>
                {role}
              </div>
            )}
          </div>

          {/* Tag badge */}
          {tag && (
            <div style={{
              transform: `scale(${tagScale})`,
              opacity: tagOpacity,
              background: COLORS.green,
              color: COLORS.bg,
              fontFamily: FONTS.display,
              fontSize: s(20, height),
              fontWeight: 900,
              letterSpacing: 2,
              textTransform: 'uppercase',
              padding: `${s(8, height)}px ${s(18, height)}px`,
              borderRadius: s(4, height),
            }}>
              {tag}
            </div>
          )}
        </div>
      </div>
    </AbsoluteFill>
  );
};

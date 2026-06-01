/**
 * CinematicReveal — Letterbox bars slide in from top+bottom revealing center content.
 * Then text fades in. Creates a cinematic "statement" moment.
 * Use for: dramatic opening of a section, climactic reveal, powerful quote moments.
 *
 * Supports backgroundImageSrc: reveals an AI-generated scene through the letterbox.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill, Img } from 'remotion';
import { COLORS, FONTS, s } from '../theme';

const BAR_DURATION = 10;
const TEXT_DELAY = 11;

type Props = {
  text?: string;
  subtext?: string;
  backgroundImageSrc?: string;
  barColor?: string;
};

export const CinematicReveal: React.FC<Props> = ({
  text = 'EVERYTHING CHANGES\nWHEN YOU GO AI-FIRST.',
  subtext,
  backgroundImageSrc,
  barColor = COLORS.bg,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const barSpring = spring({ frame, fps, config: { damping: 12, stiffness: 220 }, durationInFrames: BAR_DURATION });
  // Bars slide from edges toward letterbox position (15% height each)
  const barH = height * 0.15;
  const topBarY = interpolate(barSpring, [0, 1], [-barH, 0], { extrapolateRight: 'clamp' });
  const bottomBarY = interpolate(barSpring, [0, 1], [height, height - barH], { extrapolateRight: 'clamp' });

  const textOpacity = interpolate(frame - TEXT_DELAY, [0, 16], [0, 1], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
  });
  const textScale = interpolate(frame - TEXT_DELAY, [0, 20], [0.95, 1.0], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
  });

  const subtextOpacity = interpolate(frame - TEXT_DELAY - 10, [0, 12], [0, 1], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      {/* Background */}
      {backgroundImageSrc ? (
        <Img
          src={backgroundImageSrc}
          style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover' }}
        />
      ) : (
        <div style={{ position: 'absolute', inset: 0, background: COLORS.bg }} />
      )}

      {/* Dark scrim over image */}
      {backgroundImageSrc && (
        <div style={{ position: 'absolute', inset: 0, background: 'rgba(0,0,0,0.35)' }} />
      )}

      {/* Letterbox bar — top */}
      <div style={{
        position: 'absolute',
        top: topBarY,
        left: 0,
        width: '100%',
        height: barH,
        background: barColor,
      }} />

      {/* Letterbox bar — bottom */}
      <div style={{
        position: 'absolute',
        top: bottomBarY,
        left: 0,
        width: '100%',
        height: barH,
        background: barColor,
      }} />

      {/* Center text */}
      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: `translate(-50%, -50%) scale(${textScale})`,
        opacity: textOpacity,
        textAlign: 'center',
        maxWidth: s(1300, height),
      }}>
        {text.split('\n').map((line, i) => (
          <div key={i} style={{
            fontFamily: FONTS.display,
            fontSize: s(80, height),
            fontWeight: 900,
            color: COLORS.white,
            letterSpacing: 4,
            textTransform: 'uppercase',
            textShadow: '0 4px 30px rgba(0,0,0,0.6)',
            lineHeight: 1.2,
          }}>
            {line}
          </div>
        ))}

        {subtext && (
          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(30, height),
            color: COLORS.green,
            marginTop: s(24, height),
            opacity: subtextOpacity,
            letterSpacing: 6,
            textTransform: 'uppercase',
          }}>
            {subtext}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

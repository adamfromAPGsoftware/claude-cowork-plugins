/**
 * ProofQuote — Testimonial/social proof card with large speech marks, quote text,
 * attribution name and result badge. Spring slide-up entrance.
 * Use for: client results, testimonials, trust-building moments.
 *
 * Supports backgroundImageSrc for emotional resonance (happy client face, etc.)
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill, Img } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const ENTER_DURATION = 11;

type Props = {
  quote: string;
  name: string;
  result?: string;               // e.g. "Saved 12 hours/week"
  backgroundImageSrc?: string;
};

export const ProofQuote: React.FC<Props> = ({
  quote = 'We went from 3 days of manual work to 20 minutes. Completely changed how we operate.',
  name = 'Sarah K., Operations Manager',
  result = 'Saved 16 hrs/week',
  backgroundImageSrc,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const cardSpring = spring({
    frame,
    fps,
    config: { damping: 10, stiffness: 220 },
    durationInFrames: ENTER_DURATION,
  });
  const cardOpacity = interpolate(cardSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });
  const cardY = interpolate(cardSpring, [0, 1], [60, 0], { extrapolateRight: 'clamp' });

  const badgeSpring = spring({
    frame: frame - 14,
    fps,
    config: { damping: 8, stiffness: 300 },
    durationInFrames: 8,
  });
  const badgeScale = interpolate(badgeSpring, [0, 1], [0.6, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill>
      {backgroundImageSrc ? (
        <>
          <Img
            src={backgroundImageSrc}
            style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover' }}
          />
          <div style={{ position: 'absolute', inset: 0, background: 'rgba(0,0,0,0.55)' }} />
        </>
      ) : (
        <TechGridBackground />
      )}

      {/* Card */}
      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: `translate(-50%, -50%) translateY(${cardY}px)`,
        opacity: cardOpacity,
        width: s(1200, height),
        background: 'rgba(255,255,255,0.06)',
        border: `1px solid rgba(255,255,255,0.12)`,
        borderRadius: s(20, height),
        padding: `${s(60, height)}px ${s(80, height)}px`,
        backdropFilter: 'blur(20px)',
        boxShadow: `0 30px 80px rgba(0,0,0,0.5), 0 0 0 1px rgba(114,224,50,0.15)`,
      }}>
        {/* Quote mark */}
        <div style={{
          fontFamily: FONTS.display,
          fontSize: s(120, height),
          color: COLORS.green,
          lineHeight: 1,
          marginBottom: s(-30, height),
          opacity: 0.7,
        }}>
          "
        </div>

        {/* Quote text */}
        <div style={{
          fontFamily: FONTS.display,
          fontSize: s(44, height),
          fontWeight: 500,
          color: COLORS.white,
          lineHeight: 1.5,
          marginBottom: s(40, height),
          fontStyle: 'italic',
        }}>
          {quote}
        </div>

        {/* Attribution row */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: s(24, height),
        }}>
          {/* Green accent bar */}
          <div style={{
            width: s(4, height),
            height: s(50, height),
            background: COLORS.green,
            borderRadius: 2,
          }} />

          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(30, height),
            color: COLORS.green,
            fontWeight: 600,
          }}>
            {name}
          </div>

          {/* Result badge */}
          {result && (
            <div style={{
              marginLeft: 'auto',
              transform: `scale(${badgeScale})`,
              background: COLORS.green,
              color: COLORS.bg,
              fontFamily: FONTS.display,
              fontSize: s(26, height),
              fontWeight: 800,
              letterSpacing: 1,
              padding: `${s(10, height)}px ${s(24, height)}px`,
              borderRadius: s(100, height),
              textTransform: 'uppercase',
              whiteSpace: 'nowrap',
            }}>
              {result}
            </div>
          )}
        </div>
      </div>
    </AbsoluteFill>
  );
};

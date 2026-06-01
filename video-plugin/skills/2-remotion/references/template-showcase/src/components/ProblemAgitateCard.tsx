/**
 * ProblemAgitateCard — Dark red-tinted card with problem headline + 2-3 agitate bullet lines.
 * Items stagger in one-by-one. Creates emotional tension before solution reveal.
 * Use for: problem sections, pain state amplification, objections.
 *
 * Supports backgroundImageSrc: AI-generated frustrated/chaotic image behind card.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill, Img } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const ENTER_DURATION = 10;
const ITEM_STAGGER = 6;

type Props = {
  headline: string;
  items: string[];
  backgroundImageSrc?: string;
};

export const ProblemAgitateCard: React.FC<Props> = ({
  headline = 'SOUND FAMILIAR?',
  items = [
    'Spending entire days on tasks AI could do in minutes',
    'Losing clients to competitors who move faster',
    'Working harder but the needle barely moves',
  ],
  backgroundImageSrc,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const headlineSpring = spring({
    frame,
    fps,
    config: { damping: 10, stiffness: 240 },
    durationInFrames: ENTER_DURATION,
  });
  const headlineOpacity = interpolate(headlineSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });
  const headlineY = interpolate(headlineSpring, [0, 1], [40, 0], { extrapolateRight: 'clamp' });

  // Flicker effect on the red glow (anxiety/urgency)
  const flicker = 0.5 + 0.5 * Math.sin(frame * 0.3 + Math.sin(frame * 0.7) * 2);

  return (
    <AbsoluteFill>
      {backgroundImageSrc ? (
        <>
          <Img
            src={backgroundImageSrc}
            style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', filter: 'grayscale(40%)' }}
          />
          <div style={{ position: 'absolute', inset: 0, background: 'rgba(80,0,0,0.65)' }} />
        </>
      ) : (
        <>
          <TechGridBackground />
          <div style={{ position: 'absolute', inset: 0, background: 'rgba(60,0,0,0.35)' }} />
        </>
      )}

      {/* Red ambient glow */}
      <div style={{
        position: 'absolute',
        top: '40%', left: '50%',
        transform: 'translate(-50%, -50%)',
        width: s(1200, height),
        height: s(500, height),
        borderRadius: '50%',
        background: `radial-gradient(ellipse, rgba(220,40,40,${0.06 + flicker * 0.06}) 0%, transparent 70%)`,
        pointerEvents: 'none',
      }} />

      {/* Card */}
      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: 'translate(-50%, -50%)',
        width: s(1300, height),
        background: 'rgba(40,0,0,0.55)',
        border: '1px solid rgba(220,40,40,0.25)',
        borderLeft: `4px solid rgba(220,40,40,0.8)`,
        borderRadius: s(16, height),
        padding: `${s(50, height)}px ${s(70, height)}px`,
        backdropFilter: 'blur(16px)',
      }}>
        {/* Headline */}
        <div style={{
          fontFamily: FONTS.display,
          fontSize: s(56, height),
          fontWeight: 900,
          color: '#FF4444',
          letterSpacing: 4,
          textTransform: 'uppercase',
          marginBottom: s(36, height),
          opacity: headlineOpacity,
          transform: `translateY(${headlineY}px)`,
          textShadow: '0 2px 20px rgba(220,40,40,0.4)',
        }}>
          {headline}
        </div>

        {/* Agitate items */}
        {items.map((item, i) => {
          const itemSpring = spring({
            frame: frame - ENTER_DURATION - i * ITEM_STAGGER,
            fps,
            config: { damping: 10, stiffness: 220 },
            durationInFrames: ENTER_DURATION,
          });
          const itemOpacity = interpolate(itemSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
          const itemX = interpolate(itemSpring, [0, 1], [-30, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

          return (
            <div key={i} style={{
              display: 'flex',
              alignItems: 'flex-start',
              gap: s(20, height),
              marginBottom: s(24, height),
              opacity: itemOpacity,
              transform: `translateX(${itemX}px)`,
            }}>
              <div style={{
                flexShrink: 0,
                width: s(28, height),
                height: s(28, height),
                borderRadius: '50%',
                background: 'rgba(220,40,40,0.8)',
                marginTop: s(6, height),
              }} />
              <div style={{
                fontFamily: FONTS.display,
                fontSize: s(36, height),
                color: 'rgba(255,220,220,0.9)',
                lineHeight: 1.45,
                fontWeight: 400,
              }}>
                {item}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

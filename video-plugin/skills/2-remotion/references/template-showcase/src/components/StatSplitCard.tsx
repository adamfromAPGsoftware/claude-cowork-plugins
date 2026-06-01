/**
 * StatSplitCard — 2-3 large stats side-by-side with big green values + labels.
 * Each stat springs in with stagger. Green accent values, white labels.
 * Use for: proof stats, before/after numbers, key metrics overview.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const ENTER_DURATION = 9;
const STAGGER = 5;

type Stat = { value: string; label: string; subtext?: string };

type Props = {
  stats: Stat[];
  header?: string;
};

export const StatSplitCard: React.FC<Props> = ({
  stats = [
    { value: '< 2 HRS', label: 'Time to launch', subtext: 'vs 3 days before' },
    { value: '$0', label: 'Extra staff cost', subtext: 'AI handles it' },
    { value: '100%', label: 'Client retention', subtext: 'since AI-first' },
  ],
  header,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const headerSpring = spring({ frame, fps, config: { damping: 10, stiffness: 240 }, durationInFrames: ENTER_DURATION });
  const headerOpacity = interpolate(headerSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });
  const headerY = interpolate(headerSpring, [0, 1], [30, 0], { extrapolateRight: 'clamp' });

  const glowPulse = (Math.sin(frame * 0.07) + 1) / 2;

  return (
    <AbsoluteFill>
      <TechGridBackground />

      <div style={{ position: 'absolute', inset: 0, background: `radial-gradient(ellipse at center, ${COLORS.green}${Math.round((0.03 + glowPulse * 0.03) * 255).toString(16).padStart(2, '0')} 0%, transparent 60%)`, pointerEvents: 'none' }} />

      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: 'translate(-50%, -50%)',
        width: s(1500, height),
        textAlign: 'center',
      }}>
        {header && (
          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(38, height),
            fontWeight: 900,
            color: COLORS.green,
            letterSpacing: 6,
            textTransform: 'uppercase',
            marginBottom: s(48, height),
            opacity: headerOpacity,
            transform: `translateY(${headerY}px)`,
          }}>
            {header}
          </div>
        )}

        <div style={{
          display: 'flex',
          justifyContent: 'center',
          gap: s(60, height),
        }}>
          {stats.map((stat, i) => {
            const delay = (header ? ENTER_DURATION : 0) + i * STAGGER;
            const statSpring = spring({
              frame: frame - delay,
              fps,
              config: { damping: 8, stiffness: 280 },
              durationInFrames: ENTER_DURATION,
            });
            const statScale = interpolate(statSpring, [0, 1], [0.5, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
            const statOpacity = interpolate(statSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

            return (
              <div key={i} style={{
                flex: 1,
                maxWidth: s(400, height),
                transform: `scale(${statScale})`,
                opacity: statOpacity,
                padding: `${s(40, height)}px ${s(30, height)}px`,
                background: 'rgba(255,255,255,0.04)',
                border: `1px solid ${COLORS.green}25`,
                borderTop: `3px solid ${COLORS.green}`,
                borderRadius: s(16, height),
              }}>
                <div style={{
                  fontFamily: FONTS.display,
                  fontSize: s(80, height),
                  fontWeight: 900,
                  color: COLORS.green,
                  letterSpacing: -1,
                  textShadow: `0 0 40px ${COLORS.green}30`,
                  lineHeight: 1,
                }}>
                  {stat.value}
                </div>
                <div style={{
                  fontFamily: FONTS.display,
                  fontSize: s(28, height),
                  color: COLORS.white,
                  fontWeight: 600,
                  marginTop: s(12, height),
                  textTransform: 'uppercase',
                  letterSpacing: 3,
                }}>
                  {stat.label}
                </div>
                {stat.subtext && (
                  <div style={{
                    fontFamily: FONTS.display,
                    fontSize: s(22, height),
                    color: COLORS.gray,
                    marginTop: s(8, height),
                    fontWeight: 400,
                  }}>
                    {stat.subtext}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/**
 * ToolLogoGrid — 4-6 tool logo images in a grid, stagger-spring each in with glow pulse.
 * Images are passed as staticFile() paths. Rounded card per logo.
 * Use for: tech stack reveals, tool integrations, "works with" moments.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill, Img } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const ENTER_DURATION = 7;
const STAGGER = 5;
const HEADER_ENTER = 8;

type LogoItem = { src: string; label: string };

type Props = {
  header?: string;
  logos: LogoItem[];
};

export const ToolLogoGrid: React.FC<Props> = ({
  header = 'POWERED BY AI',
  logos = [
    { src: '', label: 'Claude' },
    { src: '', label: 'n8n' },
    { src: '', label: 'Meta' },
    { src: '', label: 'Notion' },
  ],
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const headerSpring = spring({ frame, fps, config: { damping: 10, stiffness: 240 }, durationInFrames: HEADER_ENTER });
  const headerOpacity = interpolate(headerSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });
  const headerY = interpolate(headerSpring, [0, 1], [30, 0], { extrapolateRight: 'clamp' });

  const glowPulse = (Math.sin(frame * 0.06) + 1) / 2;

  const cols = logos.length <= 3 ? logos.length : Math.ceil(logos.length / 2);

  return (
    <AbsoluteFill>
      <TechGridBackground />

      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: 'translate(-50%, -50%)',
        width: s(1400, height),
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
          display: 'grid',
          gridTemplateColumns: `repeat(${cols}, 1fr)`,
          gap: s(28, height),
        }}>
          {logos.map((logo, i) => {
            const delay = HEADER_ENTER + i * STAGGER;
            const logoSpring = spring({
              frame: frame - delay,
              fps,
              config: { damping: 8, stiffness: 300 },
              durationInFrames: ENTER_DURATION,
            });
            const logoScale = interpolate(logoSpring, [0, 1], [0.5, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
            const logoOpacity = interpolate(logoSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
            const logoGlow = interpolate(logoSpring, [0.7, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

            return (
              <div key={i} style={{
                transform: `scale(${logoScale})`,
                opacity: logoOpacity,
                background: 'rgba(255,255,255,0.05)',
                border: `1px solid ${COLORS.green}${Math.round((logoGlow * 0.3) * 255).toString(16).padStart(2, '0')}`,
                borderRadius: s(16, height),
                padding: `${s(32, height)}px ${s(28, height)}px`,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: s(16, height),
                boxShadow: `0 0 ${s(30, height)}px ${COLORS.green}${Math.round((logoGlow * 0.08 + glowPulse * 0.04) * 255).toString(16).padStart(2, '0')}`,
              }}>
                {/* Logo image or placeholder circle */}
                {logo.src ? (
                  <Img
                    src={logo.src}
                    style={{
                      width: s(80, height),
                      height: s(80, height),
                      objectFit: 'contain',
                    }}
                  />
                ) : (
                  <div style={{
                    width: s(80, height),
                    height: s(80, height),
                    borderRadius: '50%',
                    background: `${COLORS.green}20`,
                    border: `2px solid ${COLORS.green}40`,
                  }} />
                )}
                <div style={{
                  fontFamily: FONTS.display,
                  fontSize: s(26, height),
                  color: COLORS.white,
                  fontWeight: 600,
                  letterSpacing: 2,
                  textTransform: 'uppercase',
                }}>
                  {logo.label}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

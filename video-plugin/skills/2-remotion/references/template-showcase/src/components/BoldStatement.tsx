/**
 * BoldStatement — Single massive ALL-CAPS statement with spring slide-up entrance.
 * One word/phrase highlighted in {YOUR_COMPANY} green. Dark bg or AI-generated background image.
 * Use for: hook reveals, pivotal moments, transformation statements.
 *
 * Supports backgroundImageSrc: pass a Gemini-generated image path to render it behind
 * the text with a dark scrim — adds emotional resonance from human expression/scene.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill, Img } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const ENTER_DURATION = 10;
const STAGGER = 5;

type Props = {
  line1: string;
  line2?: string;
  highlightWord?: string;        // word to color in COLORS.green
  backgroundImageSrc?: string;   // optional AI-generated image as bg
};

export const BoldStatement: React.FC<Props> = ({
  line1 = 'WHAT CHANGED',
  line2 = 'IS AI.',
  highlightWord,
  backgroundImageSrc,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const line1Spring = spring({
    frame,
    fps,
    config: { damping: 10, stiffness: 260 },
    durationInFrames: ENTER_DURATION,
  });
  const line1Opacity = interpolate(line1Spring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });
  const line1Y = interpolate(line1Spring, [0, 1], [50, 0], { extrapolateRight: 'clamp' });

  const line2Spring = spring({
    frame: frame - STAGGER,
    fps,
    config: { damping: 10, stiffness: 260 },
    durationInFrames: ENTER_DURATION,
  });
  const line2Opacity = interpolate(line2Spring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const line2Y = interpolate(line2Spring, [0, 1], [50, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const glowPulse = (Math.sin(frame * 0.07) + 1) / 2;

  const renderLine = (text: string, opacity: number, translateY: number) => {
    if (!highlightWord || !text.toUpperCase().includes(highlightWord.toUpperCase())) {
      return (
        <div style={{
          fontFamily: FONTS.display,
          fontSize: s(110, height),
          fontWeight: 900,
          color: COLORS.white,
          letterSpacing: 5,
          textTransform: 'uppercase',
          opacity,
          transform: `translateY(${translateY}px)`,
          textShadow: backgroundImageSrc ? '0 4px 40px rgba(0,0,0,0.9)' : '0 4px 30px rgba(0,0,0,0.4)',
        }}>
          {text}
        </div>
      );
    }
    // Split on highlight word — case-insensitive
    const regex = new RegExp(`(${highlightWord})`, 'gi');
    const parts = text.split(regex);
    return (
      <div style={{
        fontFamily: FONTS.display,
        fontSize: s(110, height),
        fontWeight: 900,
        letterSpacing: 5,
        textTransform: 'uppercase',
        opacity,
        transform: `translateY(${translateY}px)`,
        textShadow: backgroundImageSrc ? '0 4px 40px rgba(0,0,0,0.9)' : '0 4px 30px rgba(0,0,0,0.4)',
      }}>
        {parts.map((part, i) =>
          part.toUpperCase() === highlightWord.toUpperCase() ? (
            <span key={i} style={{ color: COLORS.green }}>{part}</span>
          ) : (
            <span key={i} style={{ color: COLORS.white }}>{part}</span>
          )
        )}
      </div>
    );
  };

  return (
    <AbsoluteFill>
      {backgroundImageSrc ? (
        <>
          <Img
            src={backgroundImageSrc}
            style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover' }}
          />
          <div style={{ position: 'absolute', inset: 0, background: 'rgba(0,0,0,0.52)' }} />
        </>
      ) : (
        <TechGridBackground />
      )}

      {/* Center glow pulse */}
      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: 'translate(-50%, -50%)',
        width: s(1400, height),
        height: s(400, height),
        borderRadius: '50%',
        background: `radial-gradient(ellipse, ${COLORS.green}${Math.round((0.04 + glowPulse * 0.05) * 255).toString(16).padStart(2, '0')} 0%, transparent 70%)`,
        pointerEvents: 'none',
      }} />

      {/* Text block */}
      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: 'translate(-50%, -50%)',
        textAlign: 'center',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: s(8, height),
      }}>
        {renderLine(line1, line1Opacity, line1Y)}
        {line2 && renderLine(line2, line2Opacity, line2Y)}
      </div>
    </AbsoluteFill>
  );
};

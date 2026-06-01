/**
 * BeforeAfterSplit — Left/right diagonal split showing BEFORE (desaturated/red tint)
 * vs AFTER (green tint) states. Labels reveal with spring entrance.
 * Use for: transformation reveals, before/after comparisons, old vs new way.
 *
 * Supports backgroundImageSrc: AI-generated image shows through each half.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill, Img } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const ENTER_DURATION = 12;
const DIVIDER_ANGLE = 8; // degrees for diagonal divider

type Props = {
  beforeLabel?: string;
  afterLabel?: string;
  beforeSubtext?: string;
  afterSubtext?: string;
  backgroundImageSrc?: string;
};

export const BeforeAfterSplit: React.FC<Props> = ({
  beforeLabel = 'BEFORE',
  afterLabel = 'AFTER',
  beforeSubtext = '3 days manual work',
  afterSubtext = '20 minutes automated',
  backgroundImageSrc,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const leftSpring = spring({
    frame,
    fps,
    config: { damping: 10, stiffness: 200 },
    durationInFrames: ENTER_DURATION,
  });
  const leftX = interpolate(leftSpring, [0, 1], [-120, 0], { extrapolateRight: 'clamp' });
  const leftOpacity = interpolate(leftSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });

  const rightSpring = spring({
    frame: frame - 8,
    fps,
    config: { damping: 10, stiffness: 200 },
    durationInFrames: ENTER_DURATION,
  });
  const rightX = interpolate(rightSpring, [0, 1], [120, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const rightOpacity = interpolate(rightSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Diagonal divider draw-on
  const dividerSpring = spring({
    frame: frame - 12,
    fps,
    config: { damping: 10, stiffness: 300 },
    durationInFrames: 9,
  });
  const dividerH = interpolate(dividerSpring, [0, 1], [0, height], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      {/* Left half — BEFORE (red tint + desaturate) */}
      <div style={{
        position: 'absolute',
        top: 0, left: 0,
        width: '50%', height: '100%',
        opacity: leftOpacity,
        transform: `translateX(${leftX}px)`,
        overflow: 'hidden',
      }}>
        {backgroundImageSrc ? (
          <>
            <Img
              src={backgroundImageSrc}
              style={{ position: 'absolute', inset: 0, width: '200%', height: '100%', objectFit: 'cover', filter: 'grayscale(80%) contrast(110%)' }}
            />
            <div style={{ position: 'absolute', inset: 0, background: 'rgba(180,20,20,0.30)' }} />
          </>
        ) : (
          <div style={{ position: 'absolute', inset: 0, background: `linear-gradient(135deg, ${COLORS.bg} 0%, #1a0808 100%)` }} />
        )}
        <div style={{ position: 'absolute', inset: 0, background: 'rgba(0,0,0,0.25)' }} />

        {/* BEFORE label */}
        <div style={{
          position: 'absolute',
          top: '50%', left: '50%',
          transform: 'translate(-50%, -50%)',
          textAlign: 'center',
        }}>
          <div style={{ fontFamily: FONTS.display, fontSize: s(72, height), fontWeight: 900, color: '#FF4444', letterSpacing: 8, textTransform: 'uppercase', textShadow: '0 4px 20px rgba(0,0,0,0.8)' }}>
            {beforeLabel}
          </div>
          {beforeSubtext && (
            <div style={{ fontFamily: FONTS.display, fontSize: s(32, height), color: 'rgba(255,255,255,0.7)', marginTop: s(16, height), fontWeight: 400 }}>
              {beforeSubtext}
            </div>
          )}
        </div>
      </div>

      {/* Right half — AFTER (green tint) */}
      <div style={{
        position: 'absolute',
        top: 0, right: 0,
        width: '50%', height: '100%',
        opacity: rightOpacity,
        transform: `translateX(${rightX}px)`,
        overflow: 'hidden',
      }}>
        {backgroundImageSrc ? (
          <>
            <Img
              src={backgroundImageSrc}
              style={{ position: 'absolute', top: 0, right: 0, width: '200%', height: '100%', objectFit: 'cover', objectPosition: 'right' }}
            />
            <div style={{ position: 'absolute', inset: 0, background: 'rgba(10,60,10,0.40)' }} />
          </>
        ) : (
          <div style={{ position: 'absolute', inset: 0, background: `linear-gradient(135deg, #081a04 0%, ${COLORS.bgNav} 100%)` }} />
        )}
        <div style={{ position: 'absolute', inset: 0, background: 'rgba(0,0,0,0.15)' }} />

        {/* AFTER label */}
        <div style={{
          position: 'absolute',
          top: '50%', left: '50%',
          transform: 'translate(-50%, -50%)',
          textAlign: 'center',
        }}>
          <div style={{ fontFamily: FONTS.display, fontSize: s(72, height), fontWeight: 900, color: COLORS.green, letterSpacing: 8, textTransform: 'uppercase', textShadow: `0 4px 20px rgba(0,0,0,0.8), 0 0 40px ${COLORS.green}40` }}>
            {afterLabel}
          </div>
          {afterSubtext && (
            <div style={{ fontFamily: FONTS.display, fontSize: s(32, height), color: 'rgba(255,255,255,0.85)', marginTop: s(16, height), fontWeight: 400 }}>
              {afterSubtext}
            </div>
          )}
        </div>
      </div>

      {/* Diagonal divider line */}
      <svg
        style={{ position: 'absolute', top: 0, left: 0, pointerEvents: 'none' }}
        width={width}
        height={height}
        overflow="visible"
      >
        <line
          x1={width / 2 - Math.tan((DIVIDER_ANGLE * Math.PI) / 180) * (height / 2)}
          y1={0}
          x2={width / 2 + Math.tan((DIVIDER_ANGLE * Math.PI) / 180) * (height / 2)}
          y2={dividerH}
          stroke={COLORS.green}
          strokeWidth={s(4, height)}
          strokeOpacity={0.8}
        />
      </svg>
    </AbsoluteFill>
  );
};

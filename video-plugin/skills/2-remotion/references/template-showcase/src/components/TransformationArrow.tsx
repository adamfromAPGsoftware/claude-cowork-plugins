/**
 * TransformationArrow — "OLD WAY → NEW WAY" visual with animated SVG arrow.
 * Left label (red) and right label (green) reveal, then the connecting arrow draws in.
 * Use for: workflow transition reveals, process improvements, before/after summaries.
 *
 * Supports backgroundImageSrc for visual context behind the transformation.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill, Img } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const ENTER_DURATION = 9;
const ARROW_START = 11;
const ARROW_DURATION = 10;

type Props = {
  leftLabel?: string;
  leftSubtext?: string;
  rightLabel?: string;
  rightSubtext?: string;
  backgroundImageSrc?: string;
};

export const TransformationArrow: React.FC<Props> = ({
  leftLabel = 'OLD WAY',
  leftSubtext = '3 hours/day manually',
  rightLabel = 'NEW WAY',
  rightSubtext = '15 min automated',
  backgroundImageSrc,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const leftSpring = spring({ frame, fps, config: { damping: 10, stiffness: 220 }, durationInFrames: ENTER_DURATION });
  const leftOpacity = interpolate(leftSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });
  const leftX = interpolate(leftSpring, [0, 1], [-60, 0], { extrapolateRight: 'clamp' });

  const rightSpring = spring({ frame: frame - 10, fps, config: { damping: 10, stiffness: 220 }, durationInFrames: ENTER_DURATION });
  const rightOpacity = interpolate(rightSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const rightX = interpolate(rightSpring, [0, 1], [60, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Arrow draws in
  const arrowProgress = interpolate(frame - ARROW_START, [0, ARROW_DURATION], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const arrowY = height / 2;
  const arrowX1 = width * 0.36;
  const arrowX2 = width * 0.64;
  const arrowLen = arrowX2 - arrowX1;
  const arrowCurrentX2 = arrowX1 + arrowLen * arrowProgress;

  // Arrowhead scale
  const arrowHeadScale = interpolate(arrowProgress, [0.85, 1.0], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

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

      {/* Left label — OLD WAY */}
      <div style={{
        position: 'absolute',
        top: '50%',
        left: s(200, height),
        transform: `translateY(-50%) translateX(${leftX}px)`,
        opacity: leftOpacity,
        textAlign: 'center',
        maxWidth: s(500, height),
      }}>
        <div style={{ fontFamily: FONTS.display, fontSize: s(56, height), fontWeight: 900, color: '#FF4444', letterSpacing: 5, textTransform: 'uppercase', textShadow: '0 2px 20px rgba(0,0,0,0.6)' }}>
          {leftLabel}
        </div>
        {leftSubtext && (
          <div style={{ fontFamily: FONTS.display, fontSize: s(28, height), color: 'rgba(255,180,180,0.8)', marginTop: s(12, height), fontWeight: 400 }}>
            {leftSubtext}
          </div>
        )}
      </div>

      {/* Right label — NEW WAY */}
      <div style={{
        position: 'absolute',
        top: '50%',
        right: s(200, height),
        transform: `translateY(-50%) translateX(${rightX}px)`,
        opacity: rightOpacity,
        textAlign: 'center',
        maxWidth: s(500, height),
      }}>
        <div style={{ fontFamily: FONTS.display, fontSize: s(56, height), fontWeight: 900, color: COLORS.green, letterSpacing: 5, textTransform: 'uppercase', textShadow: `0 2px 20px rgba(0,0,0,0.6), 0 0 40px ${COLORS.green}40` }}>
          {rightLabel}
        </div>
        {rightSubtext && (
          <div style={{ fontFamily: FONTS.display, fontSize: s(28, height), color: 'rgba(180,255,140,0.85)', marginTop: s(12, height), fontWeight: 400 }}>
            {rightSubtext}
          </div>
        )}
      </div>

      {/* Animated arrow SVG */}
      <svg
        style={{ position: 'absolute', top: 0, left: 0, pointerEvents: 'none' }}
        width={width}
        height={height}
        overflow="visible"
      >
        <defs>
          <linearGradient id="arrowGrad" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#FF4444" />
            <stop offset="50%" stopColor={COLORS.white} />
            <stop offset="100%" stopColor={COLORS.green} />
          </linearGradient>
        </defs>

        {/* Arrow shaft */}
        <line
          x1={arrowX1}
          y1={arrowY}
          x2={arrowCurrentX2}
          y2={arrowY}
          stroke="url(#arrowGrad)"
          strokeWidth={s(6, height)}
          strokeLinecap="round"
        />

        {/* Arrowhead */}
        <g
          transform={`translate(${arrowX2}, ${arrowY}) scale(${arrowHeadScale})`}
          style={{ transformOrigin: '0 0' }}
        >
          <polygon
            points={`0,0 ${-s(28, height)},${-s(18, height)} ${-s(28, height)},${s(18, height)}`}
            fill={COLORS.green}
          />
        </g>

        {/* Glow on shaft */}
        <line
          x1={arrowX1}
          y1={arrowY}
          x2={arrowCurrentX2}
          y2={arrowY}
          stroke={COLORS.green}
          strokeWidth={s(20, height)}
          strokeOpacity={0.08}
          strokeLinecap="round"
        />
      </svg>
    </AbsoluteFill>
  );
};

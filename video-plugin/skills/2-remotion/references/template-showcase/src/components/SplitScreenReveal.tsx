/**
 * SplitScreenReveal — Diagonal wipe (angled line sweeping right) revealing new state.
 * Left side stays, right side is the "reveal". Good for before→after with visual content.
 * Use for: visual transitions, product demos, "here's what I built" reveals.
 *
 * Both sides can have backgroundImageSrc for rich visual content.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill, Img } from 'remotion';
import { COLORS, FONTS, s } from '../theme';

const WIPE_DURATION = 14;

type Props = {
  leftSrc?: string;
  rightSrc?: string;
  leftLabel?: string;
  rightLabel?: string;
  accentColor?: string;
};

export const SplitScreenReveal: React.FC<Props> = ({
  leftSrc,
  rightSrc,
  leftLabel,
  rightLabel,
  accentColor = COLORS.green,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const wipeSpring = spring({ frame, fps, config: { damping: 10, stiffness: 220 }, durationInFrames: WIPE_DURATION });
  const wipeProgress = interpolate(wipeSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });

  // Diagonal wipe: x position of leading edge
  const ANGLE_OFFSET = height * 0.15; // how far right the diagonal skews
  const wipeX = wipeProgress * (width + ANGLE_OFFSET);

  // Label entrance
  const leftLabelOpacity = interpolate(frame, [8, 22], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const rightLabelOpacity = interpolate(wipeProgress, [0.5, 0.9], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      {/* Left side — full frame base */}
      <div style={{ position: 'absolute', inset: 0 }}>
        {leftSrc ? (
          <Img src={leftSrc} style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'grayscale(60%)' }} />
        ) : (
          <div style={{ width: '100%', height: '100%', background: COLORS.bg }} />
        )}
        <div style={{ position: 'absolute', inset: 0, background: 'rgba(0,0,0,0.3)' }} />
      </div>

      {/* Right side — clips in from the wipe */}
      <div style={{
        position: 'absolute',
        inset: 0,
        clipPath: `polygon(${wipeX - ANGLE_OFFSET}px 0%, ${wipeX}px 0%, ${wipeX}px 100%, ${wipeX - ANGLE_OFFSET}px 100%)`,
      }}>
        {rightSrc ? (
          <Img src={rightSrc} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
        ) : (
          <div style={{ width: '100%', height: '100%', background: COLORS.bgNav }} />
        )}
      </div>

      {/* SVG diagonal line at wipe leading edge */}
      <svg style={{ position: 'absolute', top: 0, left: 0, pointerEvents: 'none' }} width={width} height={height} overflow="visible">
        <line
          x1={wipeX - ANGLE_OFFSET}
          y1={0}
          x2={wipeX}
          y2={height}
          stroke={accentColor}
          strokeWidth={s(5, height)}
          opacity={wipeProgress < 1 ? 1 : 0}
        />
        <line
          x1={wipeX - ANGLE_OFFSET}
          y1={0}
          x2={wipeX}
          y2={height}
          stroke={accentColor}
          strokeWidth={s(20, height)}
          strokeOpacity={0.08}
          opacity={wipeProgress < 1 ? 1 : 0}
        />
      </svg>

      {/* Left label */}
      {leftLabel && (
        <div style={{
          position: 'absolute',
          bottom: s(80, height),
          left: s(60, height),
          opacity: leftLabelOpacity,
          fontFamily: FONTS.display,
          fontSize: s(36, height),
          fontWeight: 700,
          color: 'rgba(255,255,255,0.7)',
          letterSpacing: 4,
          textTransform: 'uppercase',
          textShadow: '0 2px 10px rgba(0,0,0,0.8)',
        }}>
          {leftLabel}
        </div>
      )}

      {/* Right label */}
      {rightLabel && (
        <div style={{
          position: 'absolute',
          bottom: s(80, height),
          right: s(60, height),
          opacity: rightLabelOpacity,
          fontFamily: FONTS.display,
          fontSize: s(36, height),
          fontWeight: 700,
          color: accentColor,
          letterSpacing: 4,
          textTransform: 'uppercase',
          textShadow: `0 2px 10px rgba(0,0,0,0.8), 0 0 20px ${accentColor}40`,
        }}>
          {rightLabel}
        </div>
      )}
    </AbsoluteFill>
  );
};

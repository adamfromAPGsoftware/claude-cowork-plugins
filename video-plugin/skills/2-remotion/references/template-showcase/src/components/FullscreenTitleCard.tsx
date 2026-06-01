/**
 * FullscreenTitleCard — Premium fullscreen title card with gradient text + animated underline.
 * Based on AIF Academy MG-3 "Fullscreen Title Card":
 *   - Dark navy + tech grid background
 *   - Two-line title: line 1 white, line 2 gradient
 *   - Animated underline "drawn" left→right via SVG stroke-dashoffset (~20 frames)
 *   - Subtle particle dots around the title
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const TITLE_LINE1 = 'BECOMING AI-FIRST';
const TITLE_LINE2 = 'IS NOT OPTIONAL.';

const UNDERLINE_START = 18;
const UNDERLINE_DURATION = 24;

export const FullscreenTitleCard: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width } = useVideoConfig();

  // Title entrance
  const titleSpring = spring({
    frame,
    fps,
    config: { damping: 20, stiffness: 120 },
    durationInFrames: 20,
  });
  const titleOpacity = interpolate(titleSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });
  const titleY = interpolate(titleSpring, [0, 1], [40, 0], { extrapolateRight: 'clamp' });

  // Line 2 entrance (slightly delayed)
  const line2Spring = spring({
    frame: frame - 8,
    fps,
    config: { damping: 20, stiffness: 120 },
    durationInFrames: 20,
  });
  const line2Opacity = interpolate(line2Spring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const line2Y = interpolate(line2Spring, [0, 1], [40, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Underline draw-on
  const underlineWidth = width * 0.55;
  const underlineProgress = interpolate(
    frame - UNDERLINE_START,
    [0, UNDERLINE_DURATION],
    [0, 1],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );
  const dashOffset = underlineWidth * (1 - underlineProgress);

  // Ambient glow pulse
  const glowPulse = (Math.sin(frame * 0.06) + 1) / 2;

  return (
    <AbsoluteFill>
      <TechGridBackground />

      {/* Center glow */}
      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: 'translate(-50%, -50%)',
        width: 1200, height: 500,
        borderRadius: '50%',
        background: `radial-gradient(ellipse, ${COLORS.green}${Math.round((0.05 + glowPulse * 0.05) * 255).toString(16).padStart(2, '0')} 0%, transparent 70%)`,
        pointerEvents: 'none',
      }} />

      {/* Title block */}
      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: 'translate(-50%, -50%)',
        textAlign: 'center',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: 8,
      }}>
        {/* Line 1 — white */}
        <div style={{
          fontFamily: '"Arial Black", "Helvetica Neue", sans-serif',
          fontSize: 96,
          fontWeight: 900,
          color: COLORS.white,
          letterSpacing: 4,
          textTransform: 'uppercase',
          opacity: titleOpacity,
          transform: `translateY(${titleY}px)`,
          textShadow: '0 4px 30px rgba(0,0,0,0.5)',
        }}>
          {TITLE_LINE1}
        </div>

        {/* Line 2 — gradient */}
        <div style={{
          fontFamily: '"Arial Black", "Helvetica Neue", sans-serif',
          fontSize: 96,
          fontWeight: 900,
          letterSpacing: 4,
          textTransform: 'uppercase',
          opacity: line2Opacity,
          transform: `translateY(${line2Y}px)`,
          background: `linear-gradient(90deg, ${COLORS.green} 0%, #a8f040 50%, ${COLORS.white} 100%)`,
          WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent',
          backgroundClip: 'text',
        }}>
          {TITLE_LINE2}
        </div>

        {/* Animated underline */}
        <svg
          width={underlineWidth}
          height={12}
          style={{ marginTop: 12 }}
          overflow="visible"
        >
          <defs>
            <linearGradient id="underlineGrad" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor={COLORS.green} />
              <stop offset="100%" stopColor="#a8f040" />
            </linearGradient>
          </defs>
          {/* Glow line */}
          <line
            x1={0} y1={6}
            x2={underlineWidth} y2={6}
            stroke={COLORS.green}
            strokeWidth={8}
            strokeOpacity={0.3}
            strokeLinecap="round"
            strokeDasharray={`${underlineWidth} ${underlineWidth}`}
            strokeDashoffset={dashOffset}
          />
          {/* Main line */}
          <line
            x1={0} y1={6}
            x2={underlineWidth} y2={6}
            stroke="url(#underlineGrad)"
            strokeWidth={3}
            strokeLinecap="round"
            strokeDasharray={`${underlineWidth} ${underlineWidth}`}
            strokeDashoffset={dashOffset}
          />
        </svg>

        {/* Tagline */}
        <div style={{
          fontFamily: '"Arial", sans-serif',
          fontSize: 28,
          color: COLORS.gray,
          letterSpacing: 6,
          textTransform: 'uppercase',
          marginTop: 20,
          opacity: interpolate(frame - 24, [0, 12], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }),
        }}>
          Every company will go through this transformation
        </div>
      </div>
    </AbsoluteFill>
  );
};

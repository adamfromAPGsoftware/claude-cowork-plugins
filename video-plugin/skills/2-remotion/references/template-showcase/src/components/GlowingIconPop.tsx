/**
 * GlowingIconPop — Glowing icon that springs onto screen over the presenter.
 * Based on AIF Academy MG-1 analysis:
 *   - White flat icon with strong outer glow (drop-shadow filter)
 *   - Spring pop: scale 0→1.1→1.0 (~15 frames), spring {stiffness:200, damping:15}
 *   - White flash ring on entry (radial expand + fade)
 *   - Centered on presenter chest/torso area
 *   - Hold ~1.5-2s, fade exit ~5 frames
 *
 * Demo: 5 different icons cycling through with hold periods.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill, Sequence } from 'remotion';
import { COLORS } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const ICONS = [
  { emoji: '⚡', label: 'AI SOLUTIONS' },
  { emoji: '🚀', label: 'SCALE FAST' },
  { emoji: '🔗', label: 'AUTOMATE' },
  { emoji: '💰', label: '$30,000' },
  { emoji: '🎯', label: 'RESULTS' },
];

const ICON_DURATION = 60;  // frames per icon (2s at 30fps)
const HOLD_DURATION = 45;  // frames to hold before fade

interface IconProps {
  emoji: string;
  label: string;
}

const Icon: React.FC<IconProps> = ({ emoji, label }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Spring pop entrance
  const popSpring = spring({
    frame,
    fps,
    config: { stiffness: 200, damping: 15, mass: 0.8 },
    durationInFrames: 18,
  });
  const scale = interpolate(popSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });

  // Exit fade
  const exitOpacity = interpolate(
    frame,
    [HOLD_DURATION, HOLD_DURATION + 8],
    [1, 0],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  // Flash ring: expands outward and fades (first 12 frames)
  const flashProgress = interpolate(frame, [0, 12], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const ringScale = interpolate(flashProgress, [0, 1], [0.5, 2.5]);
  const ringOpacity = interpolate(flashProgress, [0, 0.3, 1], [0.8, 0.4, 0]);

  // Glow intensity: full at entrance, steady during hold
  const glowIntensity = interpolate(frame, [0, 8, HOLD_DURATION], [0, 60, 40], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <>
      {/* Icon — positioned over chest area (55% down), centred horizontally */}
      <div
        style={{
          position: 'absolute',
          top: '70%',
          left: '50%',
          transform: `translateX(-50%) translateY(-50%) scale(${scale})`,
          opacity: exitOpacity,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        {/* Flash ring — centred on the emoji using translate(-50%,-50%) */}
        <div style={{
          position: 'absolute',
          width: 200,
          height: 200,
          borderRadius: '50%',
          border: '3px solid white',
          top: '50%',
          left: '50%',
          transform: `translate(-50%, -50%) scale(${ringScale})`,
          opacity: ringOpacity,
          pointerEvents: 'none',
        }} />

        {/* Icon */}
        <div style={{
          fontSize: 140,
          lineHeight: 1,
          filter: `drop-shadow(0 0 ${glowIntensity}px rgba(255,255,255,0.9)) drop-shadow(0 0 ${glowIntensity * 0.5}px rgba(255,255,255,0.6))`,
        }}>
          {emoji}
        </div>
      </div>

      {/* Label — pinned to bottom of frame, separate from the icon */}
      <div style={{
        position: 'absolute',
        bottom: '10%',
        left: 0,
        right: 0,
        display: 'flex',
        justifyContent: 'center',
        opacity: exitOpacity * interpolate(frame, [6, 14], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }),
      }}>
        <span style={{
          fontFamily: '"Arial Black", Impact, sans-serif',
          fontSize: 88,
          fontWeight: 900,
          color: COLORS.white,
          textTransform: 'uppercase',
          letterSpacing: 4,
          textShadow: `0 0 30px ${COLORS.green}80, 0 2px 10px rgba(0,0,0,0.8)`,
        }}>
          {label}
        </span>
      </div>
    </>
  );
};

export const GlowingIconPop: React.FC = () => {
  return (
    <AbsoluteFill>
      <TechGridBackground />

      {/* Presenter placeholder — shoulders visible, head at ~30% from top */}
      <div style={{
        position: 'absolute',
        bottom: 0, left: '50%',
        transform: 'translateX(-50%)',
        width: '44%', height: '82%',
        background: 'linear-gradient(180deg, #1e1530 0%, #0a0810 100%)',
        borderRadius: '38% 38% 0 0',
        opacity: 0.75,
      }} />
      {/* Head */}
      <div style={{
        position: 'absolute',
        top: '18%', left: '50%',
        transform: 'translateX(-50%)',
        width: 170, height: 210,
        borderRadius: '50% 50% 45% 45%',
        background: 'linear-gradient(160deg, #c8a882 0%, #b8946a 100%)',
      }} />

      {/* Demo label */}
      <div style={{
        position: 'absolute', top: 40, left: 0, right: 0,
        textAlign: 'center',
        fontFamily: '"Arial", sans-serif', fontSize: 24, color: COLORS.gray,
        letterSpacing: 4, textTransform: 'uppercase',
      }}>
        Glowing Icon Pop-up
      </div>

      {ICONS.map((icon, i) => (
        <Sequence
          key={i}
          from={i * ICON_DURATION}
          durationInFrames={ICON_DURATION}
          name={`icon-${i}-${icon.label}`}
          premountFor={4}
        >
          <Icon emoji={icon.emoji} label={icon.label} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

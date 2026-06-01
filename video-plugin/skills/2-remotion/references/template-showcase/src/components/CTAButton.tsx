/**
 * CTAButton — Gradient CTA button with spring pop and living pulse.
 * Based on AIF Academy MG-8 "CTA Button":
 *   - Large pill-shaped button with gradient
 *   - Spring pop: scale 0.8→1.0, spring {stiffness:300, damping:20}
 *   - Subtle Math.sin() pulse while held (keeps it "alive")
 *   - Right-facing chevron in circle on right side
 *   - Context text above and below
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS } from '../theme';
import { TechGridBackground } from './TechGridBackground';

export const CTAButton: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Entrance spring
  const entranceSpring = spring({
    frame,
    fps,
    config: { stiffness: 300, damping: 20 },
    durationInFrames: 18,
  });

  const baseScale = interpolate(entranceSpring, [0, 1], [0.7, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const opacity = interpolate(entranceSpring, [0, 1], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // Living pulse (after entrance, ~30 frames in)
  const postEntrance = Math.max(0, frame - 20);
  const pulse = Math.sin(postEntrance * 0.08) * 0.018;
  const finalScale = baseScale + (frame > 20 ? pulse : 0);

  // Glow pulse
  const glowIntensity = 30 + Math.sin(frame * 0.1) * 12;

  // Context text fade
  const textOpacity = interpolate(entranceSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Price pop (separate spring, slightly delayed)
  const priceSpring = spring({
    frame: frame - 8,
    fps,
    config: { stiffness: 250, damping: 18 },
    durationInFrames: 18,
  });
  const priceScale = interpolate(priceSpring, [0, 1], [0.5, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill>
      <TechGridBackground />

      {/* Demo label */}
      <div style={{
        position: 'absolute', top: 40, left: 0, right: 0,
        textAlign: 'center',
        fontFamily: '"Arial", sans-serif', fontSize: 24, color: COLORS.gray,
        letterSpacing: 4, textTransform: 'uppercase',
      }}>
        CTA Button — Spring Pop + Living Pulse
      </div>

      {/* Value props above */}
      <div style={{
        position: 'absolute',
        top: '22%', left: 0, right: 0,
        textAlign: 'center',
        opacity: textOpacity,
      }}>
        <div style={{
          fontFamily: '"Arial Black", sans-serif',
          fontSize: 52, fontWeight: 900,
          color: COLORS.white,
          textTransform: 'uppercase',
          letterSpacing: 2,
        }}>
          BUSINESSES ARE PAYING
        </div>
        <div style={{
          fontFamily: '"Arial Black", sans-serif',
          fontSize: 88, fontWeight: 900,
          color: COLORS.green,
          transform: `scale(${priceScale})`,
          display: 'inline-block',
          textShadow: `0 0 40px ${COLORS.green}60`,
          letterSpacing: 2,
          lineHeight: 1.1,
        }}>
          $5K – $30K+
        </div>
        <div style={{
          fontFamily: '"Arial", sans-serif',
          fontSize: 28, color: COLORS.gray,
          marginTop: 8,
        }}>
          for these solutions — and they can't find enough people
        </div>
      </div>

      {/* CTA Button */}
      <div style={{
        position: 'absolute',
        top: '60%', left: '50%',
        transform: `translateX(-50%) translateY(-50%) scale(${finalScale})`,
        opacity,
      }}>
        {/* Button glow */}
        <div style={{
          position: 'absolute',
          inset: -20,
          borderRadius: 80,
          background: `radial-gradient(ellipse, ${COLORS.green}${Math.round(glowIntensity * 1.5).toString(16).padStart(2, '0')} 0%, transparent 70%)`,
          pointerEvents: 'none',
        }} />

        {/* Button itself */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: 24,
          padding: '28px 48px 28px 56px',
          background: `linear-gradient(135deg, ${COLORS.green} 0%, #3aA010 100%)`,
          borderRadius: 70,
          boxShadow: `0 12px 50px ${COLORS.green}50, 0 4px 20px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.2)`,
          whiteSpace: 'nowrap',
        }}>
          <span style={{
            fontFamily: '"Arial Black", sans-serif',
            fontSize: 42,
            fontWeight: 900,
            color: COLORS.white,
            letterSpacing: 3,
            textTransform: 'uppercase',
          }}>
            BOOK YOUR CALL
          </span>

          {/* Chevron in circle */}
          <div style={{
            width: 60, height: 60,
            borderRadius: '50%',
            background: 'rgba(255,255,255,0.25)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontSize: 28,
          }}>
            →
          </div>
        </div>
      </div>

      {/* Sub-text below button */}
      <div style={{
        position: 'absolute',
        top: '74%', left: 0, right: 0,
        textAlign: 'center',
        fontFamily: '"Arial", sans-serif',
        fontSize: 22, color: COLORS.gray,
        opacity: interpolate(frame, [25, 35], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }),
      }}>
        Limited spots available — strategy call is free
      </div>
    </AbsoluteFill>
  );
};

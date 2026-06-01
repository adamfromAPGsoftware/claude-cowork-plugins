/**
 * IconPopoverBubble — Expanded icon pop with label + one-line descriptor below.
 * Spring pop with outer glow. Positioned to FACE_LAYOUT.safeSide.
 * Use for: tool/brand mentions with context, AI model callouts, platform integrations.
 *
 * Note: For simple icon-only pops, use GlowingIconPop. This adds descriptor context.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill, Img } from 'remotion';
import { COLORS, FONTS, s } from '../theme';

const ENTER_DURATION = 7;
const FLASH_DURATION = 6;

type Props = {
  label: string;
  descriptor?: string;
  imageSrc?: string;
  position?: 'left' | 'right';
};

export const IconPopoverBubble: React.FC<Props> = ({
  label = 'Claude',
  descriptor = 'AI model powering automation',
  imageSrc,
  position = 'right',
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const popSpring = spring({ frame, fps, config: { damping: 12, stiffness: 200 }, durationInFrames: ENTER_DURATION });
  const popScale = interpolate(popSpring, [0, 1], [0, 1.05], { extrapolateRight: 'clamp' });
  // Settle back from 1.05 to 1.0
  const settleSpring = spring({ frame: frame - ENTER_DURATION, fps, config: { damping: 9, stiffness: 280 }, durationInFrames: 8 });
  const finalScale = popScale * interpolate(settleSpring, [0, 1], [1.05, 1.0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) / 1.05;

  const opacity = interpolate(popSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });

  // Flash ring fades out
  const flashOpacity = interpolate(frame, [0, FLASH_DURATION], [0.5, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const glowPulse = (Math.sin(frame * 0.08) + 1) / 2;

  const posX = position === 'right'
    ? { right: s(100, height) }
    : { left: s(100, height) };

  return (
    <AbsoluteFill>
      <div style={{
        position: 'absolute',
        bottom: s(200, height),
        ...posX,
        transform: `scale(${finalScale})`,
        opacity,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: s(12, height),
      }}>
        {/* Flash ring */}
        <div style={{
          position: 'absolute',
          top: '50%', left: '50%',
          transform: 'translate(-50%, -50%)',
          width: s(140, height),
          height: s(140, height),
          borderRadius: '50%',
          border: `3px solid ${COLORS.white}`,
          opacity: flashOpacity,
          pointerEvents: 'none',
        }} />

        {/* Glow halo */}
        <div style={{
          position: 'absolute',
          top: s(-20, height), left: s(-20, height),
          width: s(160, height),
          height: s(160, height),
          borderRadius: '50%',
          background: `radial-gradient(ellipse, ${COLORS.green}${Math.round((0.15 + glowPulse * 0.1) * 255).toString(16).padStart(2, '0')} 0%, transparent 70%)`,
          pointerEvents: 'none',
        }} />

        {/* Icon circle */}
        <div style={{
          width: s(120, height),
          height: s(120, height),
          borderRadius: '50%',
          background: 'rgba(0,0,0,0.85)',
          border: `2px solid ${COLORS.green}60`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          backdropFilter: 'blur(16px)',
          boxShadow: `0 0 ${s(30, height)}px ${COLORS.green}${Math.round((0.2 + glowPulse * 0.15) * 255).toString(16).padStart(2, '0')}`,
          overflow: 'hidden',
        }}>
          {imageSrc ? (
            <Img src={imageSrc} style={{ width: s(72, height), height: s(72, height), objectFit: 'contain' }} />
          ) : (
            <div style={{ fontFamily: FONTS.display, fontSize: s(48, height), fontWeight: 900, color: COLORS.green }}>
              {label.slice(0, 1).toUpperCase()}
            </div>
          )}
        </div>

        {/* Label */}
        <div style={{
          fontFamily: FONTS.display,
          fontSize: s(30, height),
          fontWeight: 800,
          color: COLORS.white,
          textShadow: '0 2px 10px rgba(0,0,0,0.8)',
          letterSpacing: 1,
          textTransform: 'uppercase',
        }}>
          {label}
        </div>

        {/* Descriptor */}
        {descriptor && (
          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(22, height),
            color: COLORS.gray,
            textAlign: 'center',
            maxWidth: s(240, height),
            lineHeight: 1.3,
          }}>
            {descriptor}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

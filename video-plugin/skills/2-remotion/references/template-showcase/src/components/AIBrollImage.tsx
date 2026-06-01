/**
 * AIBrollImage — Full-screen AI-generated B-roll image with Ken Burns zoom + fade in/out.
 * Use for conceptual/emotional moments: pain states, transformation, metaphors.
 * Image is generated via `scripts/generate-broll-image.py` before render.
 *
 * Usage in overlays.ts:
 *   { startSec: 14.2, durationSec: 3.0, component: 'AIBrollImage',
 *     props: { imageSrc: staticFile('broll/bottleneck.png'), caption: 'THE OLD WAY' } }
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, interpolate, AbsoluteFill, Img } from 'remotion';
import { COLORS, FONTS, s } from '../theme';

const FADE_FRAMES = 12;         // 0.4s fade in / fade out at 30fps

type Props = {
  imageSrc?: string;            // leave empty in showcase to render placeholder gradient
  caption?: string;             // optional ALL-CAPS label at bottom-center
  durationInFrames?: number;    // if not provided, uses full sequence duration
};

export const AIBrollImage: React.FC<Props> = ({
  imageSrc = '',
  caption = 'AI GENERATED B-ROLL',
  durationInFrames = 90,
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  // Fade in
  const fadeIn = interpolate(frame, [0, FADE_FRAMES], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // Fade out
  const fadeOut = interpolate(
    frame,
    [durationInFrames - FADE_FRAMES, durationInFrames],
    [1, 0],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  const opacity = Math.min(fadeIn, fadeOut);

  // Multi-beat zoom: slow drift + two oscillating layers at different rates/phases.
  // Creates a prominent breathe-in / breathe-out feel rather than a single linear crawl.
  // Base drift: 1.0 → 1.04 over full duration (slow push-in)
  const baseDrift = interpolate(frame, [0, durationInFrames], [1.0, 1.04], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  // Slow pulse: ±3% over ~3s cycle
  const slowPulse = Math.sin((frame / 90) * Math.PI * 2) * 0.03;
  // Fast pulse: ±1.5% over ~1.2s cycle — offsets the slow one for organic feel
  const fastPulse = Math.sin((frame / 36) * Math.PI * 2 + 1.2) * 0.015;
  const kenBurns = baseDrift + slowPulse + fastPulse;

  // Caption entrance (springs in from bottom after fade-in settles)
  const captionOpacity = interpolate(frame, [FADE_FRAMES, FADE_FRAMES + 8], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const captionY = interpolate(frame, [FADE_FRAMES, FADE_FRAMES + 12], [20, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{ opacity, overflow: 'hidden' }}>
      {/* AI-generated image fills frame — placeholder gradient when no src provided */}
      {imageSrc ? (
        <Img
          src={imageSrc}
          style={{
            position: 'absolute',
            inset: 0,
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            transform: `scale(${kenBurns})`,
            transformOrigin: 'center center',
          }}
        />
      ) : (
        <div style={{
          position: 'absolute',
          inset: 0,
          background: `linear-gradient(135deg, #0d1a0d 0%, #1a2e0a 30%, #0a1a1a 60%, #0d0d1a 100%)`,
          transform: `scale(${kenBurns})`,
          transformOrigin: 'center center',
        }}>
          {/* Showcase placeholder text */}
          <div style={{
            position: 'absolute',
            top: '50%', left: '50%',
            transform: 'translate(-50%, -50%)',
            textAlign: 'center',
            opacity: 0.3,
          }}>
            <div style={{ fontFamily: FONTS.display, fontSize: s(32, height), color: COLORS.green, letterSpacing: 6, textTransform: 'uppercase' }}>
              AI GENERATED IMAGE
            </div>
            <div style={{ fontFamily: FONTS.mono, fontSize: s(22, height), color: COLORS.gray, marginTop: s(12, height) }}>
              scripts/generate-broll-image.py
            </div>
          </div>
        </div>
      )}

      {/* Subtle dark vignette to add cinematic depth */}
      <div style={{
        position: 'absolute',
        inset: 0,
        background: 'radial-gradient(ellipse at center, transparent 40%, rgba(0,0,0,0.35) 100%)',
        pointerEvents: 'none',
      }} />

      {/* Bottom gradient scrim — always present so captions are legible */}
      <div style={{
        position: 'absolute',
        bottom: 0,
        left: 0,
        right: 0,
        height: s(220, height),
        background: 'linear-gradient(to top, rgba(0,0,0,0.65) 0%, transparent 100%)',
        pointerEvents: 'none',
      }} />

      {/* Optional caption */}
      {caption && (
        <div style={{
          position: 'absolute',
          bottom: s(60, height),
          left: 0,
          right: 0,
          display: 'flex',
          justifyContent: 'center',
          opacity: captionOpacity,
          transform: `translateY(${captionY}px)`,
        }}>
          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(42, height),
            fontWeight: 900,
            color: COLORS.white,
            letterSpacing: 6,
            textTransform: 'uppercase',
            textShadow: '0 2px 20px rgba(0,0,0,0.8)',
            padding: `${s(10, height)}px ${s(24, height)}px`,
            borderBottom: `3px solid ${COLORS.green}`,
          }}>
            {caption}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

/**
 * BRollFrame — Floating video/image frame with animated context label.
 * Use case: embed a B-roll clip or screen recording mid-VSL with context overlay.
 *   - Rounded frame springs in from slight scale
 *   - "NOW WATCH THIS" label slides up above the frame
 *   - Bottom bar with caption slides up on entry
 *   - Corner accent lines (like a viewfinder/camera frame)
 *   - Glow halo behind frame
 *
 * USAGE:
 *   - Replace VIDEO_SRC with a path from /public/ for a real video clip
 *   - Replace THUMB_SRC with an image if you want a static frame instead
 *   - Set USE_VIDEO = true to render <Video>, false to render <Img>
 */
import React from 'react';
import {
  useCurrentFrame, useVideoConfig, spring, interpolate,
  AbsoluteFill, Video, Img,
} from 'remotion';
import { COLORS } from '../theme';
import { TechGridBackground } from './TechGridBackground';

// ── Swap these for real assets from /public/ ─────────────────────────────────
const VIDEO_SRC: string | null = null;   // e.g. '/broll/screen-recording.mp4'
const THUMB_SRC: string | null = null;   // fallback image if no video
const USE_VIDEO = false;                 // set true to render <Video>
const FRAME_LABEL = 'NOW WATCH THIS';
const CAPTION = 'Entire client onboarding — automated in 4 minutes';
// ─────────────────────────────────────────────────────────────────────────────

const FRAME_W = 960;
const FRAME_H = 540;
const CORNER = 40; // corner accent line length

export const BRollFrame: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  // Frame entrance
  const entranceSpring = spring({
    frame,
    fps,
    config: { stiffness: 160, damping: 20, mass: 0.8 },
    durationInFrames: 22,
  });
  const scale = interpolate(entranceSpring, [0, 1], [0.88, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const opacity = interpolate(entranceSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Label slides up from below
  const labelY = interpolate(entranceSpring, [0, 1], [20, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Caption bar slides up (delayed)
  const captionSpring = spring({
    frame: frame - 10,
    fps,
    config: { stiffness: 200, damping: 22 },
    durationInFrames: 18,
  });
  const captionY = interpolate(captionSpring, [0, 1], [40, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const captionOpacity = interpolate(captionSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Subtle glow pulse
  const glowPulse = (Math.sin(frame * 0.07) + 1) / 2;

  const frameLeft = (width - FRAME_W) / 2;
  const frameTop = (height - FRAME_H) / 2 - 20;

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
        B-Roll Frame Embed
      </div>

      {/* Glow halo */}
      <div style={{
        position: 'absolute',
        left: frameLeft - 60,
        top: frameTop - 60,
        width: FRAME_W + 120,
        height: FRAME_H + 120,
        borderRadius: 40,
        background: `radial-gradient(ellipse, ${COLORS.green}${Math.round((0.08 + glowPulse * 0.06) * 255).toString(16).padStart(2, '0')} 0%, transparent 70%)`,
        pointerEvents: 'none',
        transform: `scale(${scale})`,
        opacity,
      }} />

      {/* "NOW WATCH THIS" label above frame */}
      <div style={{
        position: 'absolute',
        left: 0, right: 0,
        top: frameTop - 68,
        textAlign: 'center',
        opacity,
        transform: `translateY(${labelY}px)`,
      }}>
        <span style={{
          fontFamily: '"Arial Black", sans-serif',
          fontSize: 32, fontWeight: 900,
          color: COLORS.green,
          letterSpacing: 6, textTransform: 'uppercase',
          textShadow: `0 0 20px ${COLORS.green}60`,
        }}>
          {FRAME_LABEL}
        </span>
      </div>

      {/* Video/image frame */}
      <div style={{
        position: 'absolute',
        left: frameLeft,
        top: frameTop,
        width: FRAME_W,
        height: FRAME_H,
        borderRadius: 16,
        overflow: 'hidden',
        transform: `scale(${scale})`,
        transformOrigin: 'center center',
        opacity,
        border: `2px solid ${COLORS.green}50`,
        boxShadow: `0 30px 80px rgba(0,0,0,0.7), 0 0 0 1px rgba(255,255,255,0.05)`,
      }}>
        {USE_VIDEO && VIDEO_SRC ? (
          <Video src={VIDEO_SRC} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
        ) : THUMB_SRC ? (
          <Img src={THUMB_SRC} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
        ) : (
          // Placeholder
          <div style={{
            width: '100%', height: '100%',
            background: 'linear-gradient(135deg, #0f1a2e 0%, #0a0f1a 100%)',
            display: 'flex', flexDirection: 'column',
            alignItems: 'center', justifyContent: 'center', gap: 16,
          }}>
            <div style={{ fontSize: 72 }}>🎬</div>
            <div style={{
              fontFamily: '"Arial", sans-serif', fontSize: 20,
              color: COLORS.gray, letterSpacing: 2, textAlign: 'center',
            }}>
              SET VIDEO_SRC or THUMB_SRC<br />to embed real media
            </div>
          </div>
        )}

        {/* Caption bar at bottom of frame */}
        <div style={{
          position: 'absolute',
          bottom: 0, left: 0, right: 0,
          padding: '18px 28px',
          background: 'linear-gradient(0deg, rgba(0,0,0,0.85) 0%, transparent 100%)',
          transform: `translateY(${captionY}px)`,
          opacity: captionOpacity,
        }}>
          <span style={{
            fontFamily: '"Arial", sans-serif',
            fontSize: 22, color: COLORS.white,
            letterSpacing: 0.5,
          }}>
            {CAPTION}
          </span>
        </div>
      </div>

      {/* Corner accent lines — viewfinder feel */}
      {[
        { left: frameLeft - 2,             top: frameTop - 2,             borderTop: true, borderLeft: true },
        { left: frameLeft + FRAME_W - CORNER + 2, top: frameTop - 2,    borderTop: true, borderRight: true },
        { left: frameLeft - 2,             top: frameTop + FRAME_H - CORNER + 2, borderBottom: true, borderLeft: true },
        { left: frameLeft + FRAME_W - CORNER + 2, top: frameTop + FRAME_H - CORNER + 2, borderBottom: true, borderRight: true },
      ].map((pos, i) => (
        <div key={i} style={{
          position: 'absolute',
          left: pos.left, top: pos.top,
          width: CORNER, height: CORNER,
          borderTop:    pos.borderTop    ? `3px solid ${COLORS.green}` : 'none',
          borderBottom: pos.borderBottom ? `3px solid ${COLORS.green}` : 'none',
          borderLeft:   pos.borderLeft   ? `3px solid ${COLORS.green}` : 'none',
          borderRight:  pos.borderRight  ? `3px solid ${COLORS.green}` : 'none',
          opacity,
          transform: `scale(${scale})`,
          transformOrigin: i < 2 ? 'top left' : 'bottom left',
        }} />
      ))}
    </AbsoluteFill>
  );
};

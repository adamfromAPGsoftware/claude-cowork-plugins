/**
 * PhotoSnapshotFlash — Polaroid-style photo reveals with camera flash.
 * Use case: quick montage of real photos (client results, screenshots, proof)
 *   - White flash burst on each photo entry (simulates camera click)
 *   - Polaroid frame with slight random rotation
 *   - Photos stack with spring pop-in, staggered
 *   - Caption label below each polaroid
 *
 * USAGE: Replace PHOTOS[].src with real image paths from /public/
 *   e.g. src: '/photos/client-dashboard.jpg'
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill, Img, Sequence } from 'remotion';
import { COLORS } from '../theme';
import { TechGridBackground } from './TechGridBackground';

// ── Swap these src values for real images from /public/ ──────────────────────
const PHOTOS = [
  { src: null, label: 'CLIENT DASHBOARD', color: '#4D5CFA', rotation: -4 },
  { src: null, label: 'AUTOMATION LIVE',  color: '#9F4FF8', rotation:  2 },
  { src: null, label: '$28K RESULT',       color: COLORS.green, rotation: -2 },
];
// ─────────────────────────────────────────────────────────────────────────────

const PHOTO_W = 340;
const PHOTO_H = 280;
const POLAROID_PADDING = 18;
const CAPTION_H = 52;
const STAGGER = 28; // frames between each photo

interface PolaroidProps {
  src: string | null;
  label: string;
  color: string;
  rotation: number;
  index: number;
}

const Polaroid: React.FC<PolaroidProps> = ({ src, label, color, rotation, index }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const popSpring = spring({
    frame,
    fps,
    config: { stiffness: 220, damping: 16, mass: 0.7 },
    durationInFrames: 18,
  });

  const scale = interpolate(popSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // White flash: bright burst in first 8 frames then fades
  const flashOpacity = interpolate(frame, [0, 3, 10], [0.9, 0.9, 0], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
  });

  return (
    <div style={{
      transform: `scale(${scale}) rotate(${rotation}deg)`,
      transformOrigin: 'center bottom',
      position: 'relative',
    }}>
      {/* Polaroid frame */}
      <div style={{
        width: PHOTO_W + POLAROID_PADDING * 2,
        background: '#ffffff',
        borderRadius: 4,
        padding: `${POLAROID_PADDING}px ${POLAROID_PADDING}px 0`,
        boxShadow: '0 20px 60px rgba(0,0,0,0.6), 0 4px 16px rgba(0,0,0,0.4)',
      }}>
        {/* Photo area */}
        <div style={{
          width: PHOTO_W,
          height: PHOTO_H,
          background: src ? 'transparent' : `linear-gradient(135deg, ${color}40 0%, ${color}20 100%)`,
          border: src ? 'none' : `2px dashed ${color}60`,
          borderRadius: 2,
          overflow: 'hidden',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          position: 'relative',
        }}>
          {src ? (
            <Img src={src} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
          ) : (
            // Placeholder — replace src prop with a real image path
            <div style={{ textAlign: 'center', padding: 20 }}>
              <div style={{ fontSize: 48 }}>🖼️</div>
              <div style={{
                fontFamily: '"Arial", sans-serif', fontSize: 14,
                color: color, marginTop: 8, letterSpacing: 1,
              }}>
                REPLACE WITH IMAGE
              </div>
            </div>
          )}

          {/* Flash overlay */}
          <div style={{
            position: 'absolute', inset: 0,
            backgroundColor: '#ffffff',
            opacity: flashOpacity,
            pointerEvents: 'none',
          }} />
        </div>

        {/* Polaroid caption strip */}
        <div style={{
          height: CAPTION_H + POLAROID_PADDING,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          paddingBottom: POLAROID_PADDING / 2,
        }}>
          <span style={{
            fontFamily: '"Arial Black", sans-serif',
            fontSize: 16, fontWeight: 900,
            color: '#111111',
            letterSpacing: 2,
            textTransform: 'uppercase',
          }}>
            {label}
          </span>
        </div>
      </div>

      {/* Ambient glow behind the polaroid */}
      <div style={{
        position: 'absolute',
        inset: -30,
        borderRadius: '50%',
        background: `radial-gradient(ellipse, ${color}25 0%, transparent 70%)`,
        zIndex: -1,
        pointerEvents: 'none',
      }} />
    </div>
  );
};

export const PhotoSnapshotFlash: React.FC = () => {
  const { width, height } = useVideoConfig();

  // Space photos across the horizontal centre
  const totalW = PHOTOS.length * (PHOTO_W + POLAROID_PADDING * 2) + (PHOTOS.length - 1) * 40;
  const startX = (width - totalW) / 2;
  const centerY = height * 0.5;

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
        Photo Snapshot Flash
      </div>

      {/* "PROOF" heading */}
      <div style={{
        position: 'absolute',
        top: '14%', left: 0, right: 0,
        textAlign: 'center',
        fontFamily: '"Arial Black", sans-serif',
        fontSize: 56, fontWeight: 900,
        color: COLORS.white, letterSpacing: 4, textTransform: 'uppercase',
      }}>
        REAL RESULTS
      </div>

      {PHOTOS.map((photo, i) => {
        const photoX = startX + i * (PHOTO_W + POLAROID_PADDING * 2 + 40);
        return (
          <Sequence
            key={i}
            from={i * STAGGER}
            durationInFrames={999}
            name={`photo-${i}`}
          >
            <div style={{
              position: 'absolute',
              left: photoX,
              top: centerY - (PHOTO_H + POLAROID_PADDING * 2 + CAPTION_H) / 2,
            }}>
              <Polaroid {...photo} index={i} />
            </div>
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};

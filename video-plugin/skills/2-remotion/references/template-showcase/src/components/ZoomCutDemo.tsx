/**
 * ZoomCutDemo — Word-synced zoom cut pattern.
 * Based on AIF Academy analysis:
 *   - Scale 1.0 → 1.1 over 4-6 frames on emphasis word
 *   - spring({ stiffness: 150, damping: 20, mass: 0.5 })
 *   - Hold at 1.1 until next hard cut
 *   - Frequency: 8-12 per minute
 *
 * Demo: cycles through 5 zoom moments with simulated talking head background.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS } from '../theme';
import { TechGridBackground } from './TechGridBackground';

// Zoom cut points: { frame, scale, label }
const ZOOM_CUTS = [
  { frame: 0,  scale: 1.0, label: '' },
  { frame: 30, scale: 1.1, label: 'NOT OPTIONAL' },
  { frame: 68, scale: 1.0, label: '' },
  { frame: 90, scale: 1.1, label: '$30,000' },
  { frame: 128, scale: 1.0, label: '' },
  { frame: 148, scale: 1.12, label: 'YOU\'RE EARLY' },
  { frame: 188, scale: 1.0, label: '' },
  { frame: 210, scale: 1.1, label: 'CHANGES EVERYTHING' },
  { frame: 248, scale: 1.0, label: '' },
];

// Zoom transition duration (frames)
const ZOOM_DURATION = 5;

interface TalkingHeadProps {
  scale: number;
}

const TalkingHead: React.FC<TalkingHeadProps> = ({ scale }) => (
  <div style={{
    position: 'absolute',
    inset: 0,
    transform: `scale(${scale})`,
    transformOrigin: 'center center',
    transition: 'none',
  }}>
    {/* Simulated room background */}
    <div style={{
      position: 'absolute', inset: 0,
      background: 'linear-gradient(135deg, #0d0d1a 0%, #1a1a2e 40%, #0d0d1a 100%)',
    }} />

    {/* Vertical slat wall (matching AIF presenter background) */}
    {Array.from({ length: 18 }, (_, i) => (
      <div key={i} style={{
        position: 'absolute',
        top: 0, bottom: 0,
        left: `${(i / 18) * 100}%`,
        width: '4%',
        background: 'rgba(60,40,20,0.4)',
        borderLeft: '1px solid rgba(80,55,30,0.3)',
      }} />
    ))}

    {/* Presenter silhouette */}
    <div style={{
      position: 'absolute',
      bottom: 0,
      left: '50%',
      transform: 'translateX(-50%)',
      width: '38%',
      height: '85%',
      background: 'linear-gradient(180deg, #2a2030 0%, #1a1228 60%, #0a0810 100%)',
      borderRadius: '48% 48% 0 0',
    }} />

    {/* Head */}
    <div style={{
      position: 'absolute',
      bottom: '55%',
      left: '50%',
      transform: 'translateX(-50%)',
      width: 160,
      height: 190,
      borderRadius: '50% 50% 45% 45%',
      background: 'linear-gradient(160deg, #c8a882 0%, #b8946a 100%)',
    }} />

    {/* Rim light */}
    <div style={{
      position: 'absolute', inset: 0,
      background: 'radial-gradient(ellipse at 75% 30%, rgba(120,100,200,0.08) 0%, transparent 60%)',
    }} />
  </div>
);

export const ZoomCutDemo: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Find current zoom level by scanning backward
  let baseScale = 1.0;
  let currentLabel = '';
  for (let i = ZOOM_CUTS.length - 1; i >= 0; i--) {
    if (frame >= ZOOM_CUTS[i].frame) {
      baseScale = ZOOM_CUTS[i].scale;
      currentLabel = ZOOM_CUTS[i].label;
      break;
    }
  }

  // Find the most recent zoom cut start frame for spring animation
  let zoomStartFrame = 0;
  for (let i = ZOOM_CUTS.length - 1; i >= 0; i--) {
    if (frame >= ZOOM_CUTS[i].frame) {
      zoomStartFrame = ZOOM_CUTS[i].frame;
      break;
    }
  }

  // Previous scale (before this cut)
  let prevScale = 1.0;
  for (let i = ZOOM_CUTS.length - 1; i >= 0; i--) {
    if (ZOOM_CUTS[i].frame < zoomStartFrame) {
      prevScale = ZOOM_CUTS[i].scale;
      break;
    }
  }

  const zoomSpring = spring({
    frame: frame - zoomStartFrame,
    fps,
    config: { stiffness: 150, damping: 20, mass: 0.5 },
    durationInFrames: ZOOM_DURATION,
  });

  const currentScale = interpolate(zoomSpring, [0, 1], [prevScale, baseScale], {
    extrapolateRight: 'clamp',
  });

  // Caption opacity — fades in with zoom
  const captionOpacity = currentLabel
    ? interpolate(frame - zoomStartFrame, [0, 6], [0, 1], { extrapolateRight: 'clamp' })
    : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: '#000', overflow: 'hidden' }}>
      <TalkingHead scale={currentScale} />

      {/* Scale indicator */}
      <div style={{
        position: 'absolute', top: 40, right: 60,
        fontFamily: 'monospace', fontSize: 22, color: COLORS.green,
        opacity: 0.8,
      }}>
        scale: {currentScale.toFixed(3)}
      </div>

      {/* Demo label */}
      <div style={{
        position: 'absolute', top: 40, left: 60,
        fontFamily: '"Arial", sans-serif', fontSize: 24, color: COLORS.gray,
        letterSpacing: 4, textTransform: 'uppercase',
      }}>
        Word-Synced Zoom Cut
      </div>

      {/* Caption overlay */}
      {currentLabel && (
        <div style={{
          position: 'absolute',
          bottom: '12%',
          left: 0, right: 0,
          display: 'flex',
          justifyContent: 'center',
          opacity: captionOpacity,
        }}>
          <span style={{
            fontFamily: '"Arial Black", Impact, sans-serif',
            fontSize: 88,
            fontWeight: 900,
            color: COLORS.white,
            textShadow: '0 0 30px rgba(0,0,0,0.9), 0 2px 4px rgba(0,0,0,0.8)',
            letterSpacing: 2,
            textTransform: 'uppercase',
          }}>
            {currentLabel}
          </span>
        </div>
      )}

      {/* Zoom flash — brief white flash on zoom-in cuts */}
      {(() => {
        const flashFrame = frame - zoomStartFrame;
        if (baseScale > prevScale && flashFrame < 4) {
          const flashOpacity = interpolate(flashFrame, [0, 1, 4], [0.15, 0.05, 0]);
          return (
            <div style={{
              position: 'absolute', inset: 0,
              backgroundColor: '#ffffff',
              opacity: flashOpacity,
              pointerEvents: 'none',
            }} />
          );
        }
        return null;
      })()}
    </AbsoluteFill>
  );
};

/**
 * GlitchTransition — Digital glitch effect transition.
 * Based on AIF Academy analysis at [10:03]:
 *   - Full-frame effect, 10-15 frames
 *   - RGB channel split (red/blue offset)
 *   - Block displacement (random horizontal strips shift left/right)
 *   - Scanline overlay
 *   - Snaps clean at end
 *
 * Demo: shows "before" scene → glitch → "after" scene.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, interpolate, AbsoluteFill, Sequence } from 'remotion';
import { COLORS } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const GLITCH_START = 60;   // frame where glitch begins
const GLITCH_DURATION = 14; // frames of glitch
const GLITCH_END = GLITCH_START + GLITCH_DURATION;

// Pseudo-random but deterministic based on seed
function seededRandom(seed: number): number {
  const x = Math.sin(seed + 1) * 10000;
  return x - Math.floor(x);
}

interface GlitchLayerProps {
  intensity: number;
  frameOffset: number;
}

const GlitchLayer: React.FC<GlitchLayerProps> = ({ intensity, frameOffset }) => {
  const { width, height } = useVideoConfig();

  const numStrips = 12;
  const stripH = height / numStrips;

  return (
    <div style={{ position: 'absolute', inset: 0, overflow: 'hidden', pointerEvents: 'none' }}>
      {/* RGB split: red channel offset left */}
      <div style={{
        position: 'absolute', inset: 0,
        mixBlendMode: 'screen',
        transform: `translateX(${-intensity * 22}px)`,
        opacity: 0.5,
        background: 'radial-gradient(ellipse at 40% 50%, rgba(255,40,40,0.4) 0%, transparent 60%)',
      }} />

      {/* RGB split: blue channel offset right */}
      <div style={{
        position: 'absolute', inset: 0,
        mixBlendMode: 'screen',
        transform: `translateX(${intensity * 18}px)`,
        opacity: 0.5,
        background: 'radial-gradient(ellipse at 60% 50%, rgba(40,40,255,0.4) 0%, transparent 60%)',
      }} />

      {/* Block displacement strips */}
      {Array.from({ length: numStrips }, (_, i) => {
        const shift = (seededRandom(i * 7 + frameOffset) - 0.5) * 2 * intensity * 80;
        const opacity = seededRandom(i * 13 + frameOffset) > 0.4 ? 1 : 0;
        return (
          <div key={i} style={{
            position: 'absolute',
            top: i * stripH,
            left: 0, right: 0,
            height: stripH,
            transform: `translateX(${shift}px)`,
            opacity,
            overflow: 'hidden',
          }}>
            {/* Each strip shows a slice of a displaced version */}
            <div style={{
              position: 'absolute',
              top: -(i * stripH),
              left: 0, right: 0,
              height,
              background: i % 3 === 0
                ? `rgba(${Math.round(seededRandom(i) * 50)}, ${Math.round(seededRandom(i + 1) * 30)}, ${Math.round(seededRandom(i + 2) * 80)}, 0.3)`
                : 'transparent',
            }} />
          </div>
        );
      })}

      {/* Scanlines */}
      <div style={{
        position: 'absolute', inset: 0,
        backgroundImage: 'repeating-linear-gradient(0deg, transparent, transparent 3px, rgba(0,0,0,0.3) 3px, rgba(0,0,0,0.3) 4px)',
        opacity: intensity * 0.8,
      }} />

      {/* White flash at peak */}
      {intensity > 0.8 && (
        <div style={{
          position: 'absolute', inset: 0,
          backgroundColor: '#ffffff',
          opacity: (intensity - 0.8) * 0.6,
        }} />
      )}
    </div>
  );
};

const BeforeScene: React.FC = () => (
  <AbsoluteFill>
    <TechGridBackground />
    <div style={{
      position: 'absolute',
      top: '50%', left: '50%',
      transform: 'translate(-50%,-50%)',
      textAlign: 'center',
    }}>
      <div style={{
        fontFamily: '"Arial Black", sans-serif',
        fontSize: 72, fontWeight: 900,
        color: COLORS.white, textTransform: 'uppercase', letterSpacing: 4,
      }}>
        THE OLD WAY
      </div>
      <div style={{
        fontFamily: '"Arial", sans-serif',
        fontSize: 32, color: COLORS.gray, marginTop: 16,
      }}>
        5 tools · fragile workflows · endless maintenance
      </div>
    </div>
  </AbsoluteFill>
);

const AfterScene: React.FC = () => (
  <AbsoluteFill>
    <TechGridBackground />
    <div style={{
      position: 'absolute',
      top: '50%', left: '50%',
      transform: 'translate(-50%,-50%)',
      textAlign: 'center',
    }}>
      <div style={{
        fontFamily: '"Arial Black", sans-serif',
        fontSize: 72, fontWeight: 900,
        color: COLORS.green, textTransform: 'uppercase', letterSpacing: 4,
        textShadow: `0 0 40px ${COLORS.green}80`,
      }}>
        THE NEW WAY
      </div>
      <div style={{
        fontFamily: '"Arial", sans-serif',
        fontSize: 32, color: COLORS.gray, marginTop: 16,
      }}>
        One command · Claude Code · ships in hours
      </div>
    </div>
  </AbsoluteFill>
);

export const GlitchTransition: React.FC = () => {
  const frame = useCurrentFrame();

  const isGlitching = frame >= GLITCH_START && frame < GLITCH_END;

  // Glitch intensity curve: ramps up, peaks, snaps off
  const glitchIntensity = isGlitching
    ? interpolate(
        frame - GLITCH_START,
        [0, 3, 8, 12, GLITCH_DURATION],
        [0, 0.9, 1.0, 0.6, 0],
        { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
      )
    : 0;

  const showAfter = frame >= GLITCH_END;

  return (
    <AbsoluteFill>
      {/* Demo label */}
      <div style={{
        position: 'absolute', top: 40, left: 0, right: 0, zIndex: 10,
        textAlign: 'center',
        fontFamily: '"Arial", sans-serif', fontSize: 24, color: COLORS.gray,
        letterSpacing: 4, textTransform: 'uppercase',
        opacity: isGlitching ? 0 : 1,
      }}>
        Glitch Transition — {showAfter ? 'After →' : 'Before →'}
      </div>

      {/* Scenes */}
      {!showAfter ? <BeforeScene /> : <AfterScene />}

      {/* Glitch overlay */}
      {isGlitching && (
        <GlitchLayer
          intensity={glitchIntensity}
          frameOffset={frame}
        />
      )}
    </AbsoluteFill>
  );
};

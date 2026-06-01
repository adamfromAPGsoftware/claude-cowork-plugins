/**
 * ChaoticText — Words start scattered/rotated across the frame, then converge
 * to ordered center text. Chaos → clarity visual metaphor.
 * Use for: "everything was messy before" moments, AI transformation reveals,
 * information overload → clarity narratives.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const CHAOS_HOLD = 20;
const CONVERGE_DURATION = 30;

type Props = {
  words: string[];
  finalLine?: string;   // assembled text shown at the end
};

export const ChaoticText: React.FC<Props> = ({
  words = ['MANUAL', 'SLOW', 'EXPENSIVE', 'BROKEN', 'MESSY', 'STRESSFUL', 'OUTDATED'],
  finalLine = 'NOW IT JUST WORKS.',
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  // Convergence spring — pulls each word toward center
  const convergeSpring = spring({
    frame: frame - CHAOS_HOLD,
    fps,
    config: { damping: 20, stiffness: 80 },
    durationInFrames: CONVERGE_DURATION,
  });
  const convergeProgress = interpolate(convergeSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Final line entrance
  const finalSpring = spring({
    frame: frame - CHAOS_HOLD - CONVERGE_DURATION,
    fps,
    config: { damping: 10, stiffness: 260 },
    durationInFrames: 10,
  });
  const finalOpacity = interpolate(finalSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const finalScale = interpolate(finalSpring, [0, 1], [0.8, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Chaotic word opacity fades out as convergence happens
  const wordOpacity = interpolate(convergeProgress, [0.7, 1], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Pre-compute stable scatter positions (seeded by index)
  const scatterPositions = words.map((_, i) => {
    const angle = (i / words.length) * Math.PI * 2 + 0.5;
    const radius = 0.25 + (i % 3) * 0.08;
    return {
      x: 0.5 + Math.cos(angle) * radius,
      y: 0.5 + Math.sin(angle) * radius * 0.6,
      rotation: (i % 7 - 3) * 15,
      opacity: 0.4 + (i % 3) * 0.2,
    };
  });

  return (
    <AbsoluteFill>
      <TechGridBackground />

      {/* Scattered words */}
      {words.map((word, i) => {
        const pos = scatterPositions[i];
        const currentX = interpolate(convergeProgress, [0, 1], [pos.x * width - width / 2, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
        const currentY = interpolate(convergeProgress, [0, 1], [pos.y * height - height / 2, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
        const currentRot = interpolate(convergeProgress, [0, 1], [pos.rotation, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
        const currentOpacity = pos.opacity * wordOpacity;
        const fontSize = s(36 + (i % 4) * 10, height);

        return (
          <div key={i} style={{
            position: 'absolute',
            top: '50%', left: '50%',
            transform: `translate(calc(-50% + ${currentX}px), calc(-50% + ${currentY}px)) rotate(${currentRot}deg)`,
            opacity: currentOpacity,
            fontFamily: FONTS.display,
            fontSize,
            fontWeight: 800,
            color: i % 3 === 0 ? '#FF4444' : i % 3 === 1 ? COLORS.gray : 'rgba(255,255,255,0.5)',
            letterSpacing: 3,
            textTransform: 'uppercase',
            whiteSpace: 'nowrap',
            textShadow: '0 2px 10px rgba(0,0,0,0.5)',
          }}>
            {word}
          </div>
        );
      })}

      {/* Final ordered line */}
      {finalOpacity > 0 && (
        <div style={{
          position: 'absolute',
          top: '50%', left: '50%',
          transform: `translate(-50%, -50%) scale(${finalScale})`,
          opacity: finalOpacity,
          textAlign: 'center',
        }}>
          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(90, height),
            fontWeight: 900,
            color: COLORS.green,
            letterSpacing: 5,
            textTransform: 'uppercase',
            textShadow: `0 0 50px ${COLORS.green}50, 0 4px 30px rgba(0,0,0,0.5)`,
          }}>
            {finalLine}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

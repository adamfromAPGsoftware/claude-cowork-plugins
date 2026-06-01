/**
 * SequentialPillBuild — Staggered gradient pills sliding in from left.
 * Based on AIF Academy MG-2 "Agenda List Pills":
 *   - Rounded rectangle pills with purple-to-blue gradient
 *   - Each pill slides from left with spring overshoot, staggered 15 frames apart
 *   - White ALL CAPS text inside
 *   - variant uses green gradient instead of purple
 *
 * Demo: builds a 4-item "what you'll get" list.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill, Sequence } from 'remotion';
import { COLORS } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const STAGGER = 18;  // frames between each pill entrance

const ITEMS = [
  { icon: '⚡', text: 'AI-FIRST FRAMEWORK' },
  { icon: '🔗', text: 'AUTOMATION WORKFLOWS' },
  { icon: '💰', text: '$5K–$30K PROJECTS' },
  { icon: '🚀', text: 'CLIENT RESULTS FAST' },
];

// green gradient variant
const PILL_GRADIENT = `linear-gradient(135deg, ${COLORS.green} 0%, #3da818 100%)`;

interface PillProps {
  icon: string;
  text: string;
  index: number;
}

const Pill: React.FC<PillProps> = ({ icon, text, index }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const delay = index * STAGGER;

  const slideSpring = spring({
    frame: frame - delay,
    fps,
    config: { damping: 14, stiffness: 120, mass: 1.0 },
    durationInFrames: 25,
  });

  const translateX = interpolate(slideSpring, [0, 1], [-500, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const opacity = interpolate(
    frame - delay,
    [0, 6],
    [0, 1],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  return (
    <div
      style={{
        transform: `translateX(${translateX}px)`,
        opacity,
      }}
    >
      <div
        style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: 20,
          padding: '20px 40px',
          background: PILL_GRADIENT,
          borderRadius: 60,
          boxShadow: `0 8px 40px ${COLORS.green}40, 0 2px 8px rgba(0,0,0,0.4)`,
        }}
      >
        <span style={{ fontSize: 36 }}>{icon}</span>
        <span style={{
          fontFamily: '"Arial Black", "Helvetica Neue", sans-serif',
          fontSize: 32,
          fontWeight: 900,
          color: COLORS.white,
          letterSpacing: 3,
          textTransform: 'uppercase',
          whiteSpace: 'nowrap',
        }}>
          {text}
        </span>
      </div>
    </div>
  );
};

export const SequentialPillBuild: React.FC = () => {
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
        Sequential Pill Build
      </div>

      {/* Pills container */}
      <div style={{
        position: 'absolute',
        top: '38%',
        left: '10%',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'flex-start',
        gap: 18,
      }}>
        {ITEMS.map((item, i) => (
          <Pill key={i} icon={item.icon} text={item.text} index={i} />
        ))}
      </div>

      {/* Title that fades in first */}
      <Sequence from={0} durationInFrames={999} name="title">
        {(() => {
          const TitleComp = () => {
            const frame = useCurrentFrame();
            const { fps } = useVideoConfig();
            const opacity = interpolate(frame, [0, 10], [0, 1], { extrapolateRight: 'clamp' });
            return (
              <div style={{
                position: 'absolute',
                top: '24%',
                left: '10%',
                opacity,
                fontFamily: '"Arial Black", sans-serif',
                fontSize: 52,
                fontWeight: 900,
                color: COLORS.white,
                letterSpacing: 2,
                textTransform: 'uppercase',
              }}>
                WHAT YOU GET:
              </div>
            );
          };
          return <TitleComp />;
        })()}
      </Sequence>
    </AbsoluteFill>
  );
};

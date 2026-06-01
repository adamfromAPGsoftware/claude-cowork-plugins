/**
 * GlassmorphismCard — 2×2 glassmorphism grid of feature cards.
 * Based on AIF Academy MG-5 "Glassmorphism Quad-Pill Layout":
 *   - backdrop-filter: blur(12px)
 *   - rgba(255,255,255,0.08) background
 *   - 1px rgba(255,255,255,0.2) border
 *   - Each card springs in with staggered scale+opacity entrance
 *   - White icon + ALL CAPS label
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const STAGGER = 10;

const CARDS = [
  { icon: '🎯', label: 'LEAD GENERATION', sub: 'Automated outbound' },
  { icon: '📝', label: 'CONTENT CREATION', sub: 'AI-first workflows' },
  { icon: '🤝', label: 'CLIENT DELIVERY', sub: 'Done-for-you systems' },
  { icon: '⚙️', label: 'OPERATIONS', sub: '80% automated' },
];

interface CardProps {
  icon: string;
  label: string;
  sub: string;
  delay: number;
}

const Card: React.FC<CardProps> = ({ icon, label, sub, delay }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const entrance = spring({
    frame: frame - delay,
    fps,
    config: { damping: 16, stiffness: 130, mass: 0.9 },
    durationInFrames: 20,
  });

  const scale = interpolate(entrance, [0, 1], [0.7, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const opacity = interpolate(entrance, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const translateY = interpolate(entrance, [0, 1], [30, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <div
      style={{
        transform: `scale(${scale}) translateY(${translateY}px)`,
        opacity,
        width: 380,
        height: 200,
        backdropFilter: 'blur(12px)',
        WebkitBackdropFilter: 'blur(12px)',
        background: COLORS.glassBg,
        border: `1px solid ${COLORS.glassBorder}`,
        borderRadius: 24,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'flex-start',
        justifyContent: 'center',
        padding: '30px 36px',
        gap: 10,
        boxShadow: `0 8px 32px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.1)`,
      }}
    >
      <span style={{ fontSize: 48 }}>{icon}</span>
      <div style={{
        fontFamily: '"Arial Black", sans-serif',
        fontSize: 24,
        fontWeight: 900,
        color: COLORS.white,
        letterSpacing: 2,
        textTransform: 'uppercase',
      }}>
        {label}
      </div>
      <div style={{
        fontFamily: '"Arial", sans-serif',
        fontSize: 18,
        color: COLORS.gray,
        letterSpacing: 1,
      }}>
        {sub}
      </div>
    </div>
  );
};

export const GlassmorphismCard: React.FC = () => {
  return (
    <AbsoluteFill>
      <TechGridBackground />

      {/* Glow behind grid */}
      <div style={{
        position: 'absolute',
        top: '40%', left: '50%',
        transform: 'translate(-50%,-50%)',
        width: 900, height: 600,
        borderRadius: '50%',
        background: `radial-gradient(ellipse, ${COLORS.green}15 0%, transparent 70%)`,
        pointerEvents: 'none',
      }} />

      {/* Demo label */}
      <div style={{
        position: 'absolute', top: 40, left: 0, right: 0,
        textAlign: 'center',
        fontFamily: '"Arial", sans-serif', fontSize: 24, color: COLORS.gray,
        letterSpacing: 4, textTransform: 'uppercase',
      }}>
        Glassmorphism 2×2 Grid
      </div>

      {/* 2×2 Grid */}
      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: 'translate(-50%, -46%)',
        display: 'grid',
        gridTemplateColumns: '1fr 1fr',
        gap: 24,
      }}>
        {CARDS.map((card, i) => (
          <Card key={i} {...card} delay={i * STAGGER + 5} />
        ))}
      </div>
    </AbsoluteFill>
  );
};

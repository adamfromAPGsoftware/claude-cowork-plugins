/**
 * WhoIsThisFor — "Selection box" style animated list.
 * Based on AIF Academy MG-6:
 *   - Dark navy grid background
 *   - Large gradient title at top
 *   - List items appear one by one in text-selection-style boxes
 *   - Corner handles on the box (like a Figma selection)
 *   - Typewriter-style text reveal inside each box
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill, Sequence } from 'remotion';
import { COLORS } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const ITEMS = [
  { text: 'Developers who want to build 10× faster', icon: '💻' },
  { text: 'Agency owners scaling AI delivery', icon: '🏢' },
  { text: 'Non-technical founders with business ideas', icon: '💡' },
  { text: 'Consultants adding AI to their services', icon: '🎯' },
];

const ITEM_STAGGER = 20;

interface SelectionItemProps {
  text: string;
  icon: string;
  delay: number;
}

const SelectionItem: React.FC<SelectionItemProps> = ({ text, icon, delay }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enterSpring = spring({
    frame: frame - delay,
    fps,
    config: { damping: 16, stiffness: 140 },
    durationInFrames: 18,
  });

  const opacity = interpolate(enterSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const y = interpolate(enterSpring, [0, 1], [20, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Typewriter for text
  const typeStart = delay + 8;
  const charsToShow = Math.max(0, Math.floor((frame - typeStart) / 1.5));
  const displayText = text.slice(0, charsToShow);

  const HANDLE = 8; // corner handle size

  return (
    <div
      style={{
        opacity,
        transform: `translateY(${y}px)`,
        position: 'relative',
        margin: '10px 0',
        padding: '18px 28px',
        display: 'flex',
        alignItems: 'center',
        gap: 20,
        border: `1.5px solid rgba(255,255,255,0.3)`,
        borderRadius: 4,
      }}
    >
      {/* Corner handles (Figma-style selection) */}
      {[
        { top: -HANDLE / 2, left: -HANDLE / 2 },
        { top: -HANDLE / 2, right: -HANDLE / 2 },
        { bottom: -HANDLE / 2, left: -HANDLE / 2 },
        { bottom: -HANDLE / 2, right: -HANDLE / 2 },
      ].map((pos, i) => (
        <div key={i} style={{
          position: 'absolute',
          width: HANDLE, height: HANDLE,
          borderRadius: 2,
          backgroundColor: COLORS.green,
          ...pos,
        }} />
      ))}

      <span style={{ fontSize: 32, flexShrink: 0 }}>{icon}</span>
      <span style={{
        fontFamily: '"Arial", sans-serif',
        fontSize: 30,
        color: COLORS.white,
        letterSpacing: 0.5,
        minWidth: 600,
      }}>
        {displayText}
        {charsToShow < text.length && (
          <span style={{
            opacity: (Math.sin(frame * 0.4) + 1) / 2,
            color: COLORS.green,
          }}>|</span>
        )}
      </span>
    </div>
  );
};

export const WhoIsThisFor: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const titleSpring = spring({ frame, fps, config: { damping: 20, stiffness: 120 }, durationInFrames: 18 });
  const titleOpacity = interpolate(titleSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });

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
        "Who Is This For?" List
      </div>

      {/* Title */}
      <div style={{
        position: 'absolute',
        top: '14%', left: '50%',
        transform: 'translateX(-50%)',
        opacity: titleOpacity,
        textAlign: 'center',
        whiteSpace: 'nowrap',
      }}>
        <span style={{
          fontFamily: '"Arial Black", sans-serif',
          fontSize: 72,
          fontWeight: 900,
          textTransform: 'uppercase',
          letterSpacing: 4,
          background: `linear-gradient(90deg, ${COLORS.green} 0%, #a8f040 60%, ${COLORS.white} 100%)`,
          WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent',
          backgroundClip: 'text',
        }}>
          WHO IS THIS FOR?
        </span>
      </div>

      {/* Items */}
      <div style={{
        position: 'absolute',
        top: '32%',
        left: '50%',
        transform: 'translateX(-50%)',
        display: 'flex',
        flexDirection: 'column',
      }}>
        {ITEMS.map((item, i) => (
          <SelectionItem
            key={i}
            text={item.text}
            icon={item.icon}
            delay={8 + i * ITEM_STAGGER}
          />
        ))}
      </div>
    </AbsoluteFill>
  );
};

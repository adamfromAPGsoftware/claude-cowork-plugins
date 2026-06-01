/**
 * CaptionStyle — High-impact VSL caption component.
 * Based on AIF Academy analysis: ALL CAPS, Black/Heavy font, center-bottom,
 * 1-3 words per group, 2-3 frame pop-in (scale 0.95→1.0 + opacity 0→1), hard cut exit.
 *
 * Demo: cycles through 6 caption groups over the composition duration.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill, Sequence } from 'remotion';
import { COLORS } from '../theme';
import { TechGridBackground } from './TechGridBackground';

// Duration each phrase is held (frames)
const PHRASE_DURATION = 28;

const PHRASES = [
  { text: 'AI SOLUTIONS.', accent: false },
  { text: 'BUSINESSES PAY', accent: false },
  { text: '$30,000', accent: true },
  { text: 'FOR THIS.', accent: false },
  { text: 'YOU COULD BE', accent: false },
  { text: 'THAT PERSON.', accent: true },
];

interface PhraseProps {
  text: string;
  accent: boolean;
}

const Phrase: React.FC<PhraseProps> = ({ text, accent }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const entrance = spring({
    frame,
    fps,
    config: { damping: 30, stiffness: 400, mass: 0.6 },
    durationInFrames: 4,
  });

  const scale = interpolate(entrance, [0, 1], [0.92, 1], { extrapolateRight: 'clamp' });
  const opacity = interpolate(entrance, [0, 1], [0, 1], { extrapolateRight: 'clamp' });

  return (
    <div
      style={{
        position: 'absolute',
        bottom: '12%',
        left: 0,
        right: 0,
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        opacity,
        transform: `scale(${scale})`,
      }}
    >
      <span
        style={{
          fontFamily: '"Arial Black", "Helvetica Neue", Impact, sans-serif',
          fontSize: 96,
          fontWeight: 900,
          color: accent ? COLORS.green : COLORS.white,
          letterSpacing: 2,
          textTransform: 'uppercase',
          textShadow: accent
            ? `0 0 40px ${COLORS.green}80`
            : '0 2px 20px rgba(0,0,0,0.8)',
          whiteSpace: 'nowrap',
        }}
      >
        {text}
      </span>
    </div>
  );
};

export const CaptionStyle: React.FC = () => {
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
        Caption Style — Word-synced pop-in
      </div>

      {/* Presenter silhouette placeholder */}
      <div style={{
        position: 'absolute',
        bottom: '25%',
        left: '50%',
        transform: 'translateX(-50%)',
        width: 280,
        height: 380,
        borderRadius: '50% 50% 0 0',
        background: 'linear-gradient(180deg, #1a1a2e 0%, #0a0a10 100%)',
        opacity: 0.6,
      }} />

      {PHRASES.map((phrase, i) => (
        <Sequence
          key={i}
          from={i * PHRASE_DURATION}
          durationInFrames={PHRASE_DURATION}
          name={`caption-${i}`}
          premountFor={4}
        >
          <Phrase text={phrase.text} accent={phrase.accent} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

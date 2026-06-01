import React from 'react';
import { useCurrentFrame, useVideoConfig, interpolate, Easing } from 'remotion';

/**
 * VSLPhrasePopup — Face-aware emphasis text for VSLs.
 *
 * Positioned in the safe zone (opposite side from the speaker's face).
 * Words stagger in one-by-one with a scale+opacity pop, then the group
 * fades out cleanly. No more hard cuts.
 *
 * Replaces EmphasisText.tsx.
 *
 * Usage: wrap in <Sequence from={cue.from} durationInFrames={cue.durationInFrames}>
 */

interface Props {
  text: string;
  highlightWords: string[];
  position: 'left' | 'right';  // safe side — derived from face_layout
  accentColor?: string;
  fontSize?: number;            // px at 2160p baseline
}

const STAGGER_FRAMES = 4;       // frames between each word appearing
const POP_FRAMES = 8;           // frames for word scale+opacity in
const FADE_OUT_FRAMES = 6;      // frames for exit fade

export const VSLPhrasePopup: React.FC<Props> = ({
  text,
  highlightWords,
  position,
  accentColor = '#72E032',
  fontSize = 130,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames, height } = useVideoConfig();
  const scale = height / 2160;
  const s = (n: number) => Math.round(n * scale);

  const words = text.toUpperCase().split(' ');
  const lastWordAppears = (words.length - 1) * STAGGER_FRAMES;

  // Group-level fade-out in the final FADE_OUT_FRAMES of the sequence
  const groupOpacity = interpolate(
    frame,
    [durationInFrames - FADE_OUT_FRAMES, durationInFrames],
    [1, 0],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic) }
  );

  // Safe zone: 3% from edge, 42% of width
  const sideStyle: React.CSSProperties = position === 'left'
    ? { left: s(80), textAlign: 'left' }
    : { right: s(80), textAlign: 'right' };

  return (
    <div
      style={{
        position: 'absolute',
        top: '50%',
        transform: 'translateY(-50%)',
        ...sideStyle,
        width: s(1600),
        opacity: groupOpacity,
        display: 'flex',
        flexWrap: 'wrap',
        gap: `${s(12)}px ${s(20)}px`,
        alignContent: 'center',
        zIndex: 60,
        pointerEvents: 'none',
      }}
    >
      {words.map((word, i) => {
        const wordFrame = frame - i * STAGGER_FRAMES;
        const visible = wordFrame >= 0;

        const popProgress = visible
          ? interpolate(wordFrame, [0, POP_FRAMES], [0, 1], {
              extrapolateRight: 'clamp',
              easing: Easing.out(Easing.cubic),
            })
          : 0;

        const wordScale = interpolate(popProgress, [0, 1], [0.75, 1]);
        const wordOpacity = popProgress;

        const clean = word.replace(/[^A-Z0-9]/g, '');
        const isHighlight = highlightWords.map(h => h.toUpperCase().replace(/[^A-Z0-9]/g, '')).includes(clean);

        return (
          <span
            key={i}
            style={{
              fontFamily: "'Inter', 'Arial Black', Arial, sans-serif",
              fontSize: s(fontSize),
              fontWeight: 900,
              color: isHighlight ? accentColor : '#FFFFFF',
              textShadow: `0 ${s(6)}px ${s(30)}px rgba(0,0,0,0.95)`,
              letterSpacing: '-0.03em',
              lineHeight: 1.05,
              display: 'inline-block',
              transform: `scale(${wordScale})`,
              transformOrigin: position === 'left' ? 'left center' : 'right center',
              opacity: wordOpacity,
            }}
          >
            {word}
          </span>
        );
      })}
    </div>
  );
};

/**
 * ParagraphReveal — Multi-line text revealing word-by-word in reading order.
 * Each word fades up from below. Creates a "reading along" pace effect.
 * Use for: policy statements, value propositions, "here's what we do" explanations.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const WORDS_PER_SECOND = 3;   // reveal pace
const HEADER_DELAY = 0;
const TEXT_START = 18;

type Props = {
  header?: string;
  text: string;
  highlightPhrases?: string[];  // phrases to color green
};

export const ParagraphReveal: React.FC<Props> = ({
  header,
  text = 'We build AI systems that eliminate the manual work stealing your team\'s time — so you can focus on the work that actually grows your business.',
  highlightPhrases = [],
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const headerSpring = spring({ frame, fps, config: { damping: 10, stiffness: 240 }, durationInFrames: 16 });
  const headerOpacity = interpolate(headerSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });
  const headerY = interpolate(headerSpring, [0, 1], [30, 0], { extrapolateRight: 'clamp' });

  const words = text.split(' ');
  const framesPerWord = fps / WORDS_PER_SECOND;

  // Determine if a word is in a highlight phrase
  const isHighlighted = (wordIndex: number): boolean => {
    if (highlightPhrases.length === 0) return false;
    const contextWords = words.slice(Math.max(0, wordIndex - 3), wordIndex + 4).join(' ');
    return highlightPhrases.some(phrase => contextWords.includes(phrase));
  };

  return (
    <AbsoluteFill>
      <TechGridBackground />

      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: 'translate(-50%, -50%)',
        width: s(1300, height),
        textAlign: 'center',
      }}>
        {header && (
          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(40, height),
            fontWeight: 900,
            color: COLORS.green,
            letterSpacing: 6,
            textTransform: 'uppercase',
            marginBottom: s(40, height),
            opacity: headerOpacity,
            transform: `translateY(${headerY}px)`,
          }}>
            {header}
          </div>
        )}

        {/* Word-by-word paragraph */}
        <div style={{
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'center',
          gap: `${s(10, height)}px ${s(14, height)}px`,
          lineHeight: 1.6,
        }}>
          {words.map((word, i) => {
            const wordStart = TEXT_START + i * framesPerWord;
            const wordSpring = spring({
              frame: frame - wordStart,
              fps,
              config: { damping: 22, stiffness: 140 },
              durationInFrames: 10,
            });
            const wordOpacity = interpolate(wordSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
            const wordY = interpolate(wordSpring, [0, 1], [12, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
            const highlighted = isHighlighted(i);

            return (
              <span key={i} style={{
                fontFamily: FONTS.display,
                fontSize: s(44, height),
                fontWeight: highlighted ? 700 : 400,
                color: highlighted ? COLORS.green : COLORS.white,
                opacity: wordOpacity,
                transform: `translateY(${wordY}px)`,
                display: 'inline-block',
              }}>
                {word}
              </span>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

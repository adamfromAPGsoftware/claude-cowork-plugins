/**
 * SpeechBubble — Chat bubble with animated typewriter text. Simulates audience thought
 * or client objection. Spring entrance, then character-by-character text reveal.
 * Use for: objection handling, audience thoughts, "you might be thinking" moments.
 *
 * TRANSPARENT OVERLAY — renders on top of the speaker video, no background.
 * Do NOT add to fullScreenRanges in Root.tsx — let the video play through.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS, FONTS, s } from '../theme';

const ENTER_DURATION = 7;
const TYPE_START = 16;
const CHARS_PER_FRAME = 1.5;  // characters revealed per frame

type Props = {
  text: string;
  attribution?: string;     // e.g. "— Every agency owner"
  position?: 'left' | 'center' | 'right';
  bubbleColor?: string;
};

export const SpeechBubble: React.FC<Props> = ({
  text = '"But AI can\'t replace the strategic thinking my team does..."',
  attribution = '— Every agency owner',
  position = 'center',
  bubbleColor,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const bubbleSpring = spring({ frame, fps, config: { damping: 9, stiffness: 280 }, durationInFrames: ENTER_DURATION });
  const bubbleScale = interpolate(bubbleSpring, [0, 1], [0.7, 1], { extrapolateRight: 'clamp' });
  const bubbleOpacity = interpolate(bubbleSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });

  // Typewriter
  const visibleChars = Math.min(
    text.length,
    Math.round(Math.max(0, frame - TYPE_START) * CHARS_PER_FRAME)
  );
  const visibleText = text.slice(0, visibleChars);

  // Cursor blink
  const showCursor = visibleChars < text.length || Math.sin(frame * 0.4) > 0;

  const attrSpring = spring({ frame: frame - TYPE_START - text.length / CHARS_PER_FRAME, fps, config: { damping: 22, stiffness: 120 }, durationInFrames: 14 });
  const attrOpacity = interpolate(attrSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const bgC = bubbleColor || COLORS.grayDim;
  const bubbleMaxW = s(1100, height);
  const leftPos = position === 'left' ? s(100, height) : position === 'right' ? undefined : '50%';
  const rightPos = position === 'right' ? s(100, height) : undefined;
  const transformX = position === 'center' ? 'translateX(-50%)' : undefined;

  return (
    <AbsoluteFill>
      {/* No background — video plays through beneath this overlay */}

      <div style={{
        position: 'absolute',
        top: '50%',
        left: leftPos,
        right: rightPos,
        transform: `translateY(-50%) scale(${bubbleScale}) ${transformX || ''}`,
        opacity: bubbleOpacity,
        maxWidth: bubbleMaxW,
      }}>
        {/* Bubble body */}
        <div style={{
          background: bgC,
          border: `1px solid rgba(255,255,255,0.12)`,
          borderRadius: `${s(20, height)}px ${s(20, height)}px ${s(20, height)}px ${s(4, height)}px`,
          padding: `${s(40, height)}px ${s(50, height)}px`,
          boxShadow: '0 20px 80px rgba(0,0,0,0.7), 0 4px 20px rgba(0,0,0,0.5)',
          backdropFilter: 'blur(20px)',
        }}>
          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(44, height),
            color: COLORS.white,
            fontWeight: 400,
            fontStyle: 'italic',
            lineHeight: 1.5,
          }}>
            {visibleText}
            {showCursor && visibleChars < text.length && (
              <span style={{ color: COLORS.green, fontStyle: 'normal' }}>|</span>
            )}
          </div>
        </div>

        {/* Tail */}
        <div style={{
          width: 0,
          height: 0,
          borderLeft: `${s(16, height)}px solid transparent`,
          borderRight: `${s(16, height)}px solid transparent`,
          borderTop: `${s(20, height)}px solid ${bgC}`,
          marginLeft: s(30, height),
        }} />

        {/* Attribution */}
        {attribution && (
          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(28, height),
            color: COLORS.gray,
            marginTop: s(12, height),
            marginLeft: s(4, height),
            opacity: attrOpacity,
            fontStyle: 'italic',
          }}>
            {attribution}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

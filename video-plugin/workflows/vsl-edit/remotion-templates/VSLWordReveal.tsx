import React from 'react';
import { useCurrentFrame, useVideoConfig, interpolate, Easing } from 'remotion';

/**
 * VSLWordReveal — Word-by-word kinetic subtitle system for VSLs.
 *
 * Words pop in individually as the speaker says them (driven by word-level
 * DeepGram timestamps). Active word highlights in accent colour; spoken words
 * stay white/dimmed; upcoming words are invisible.
 *
 * Replaces DynamicSubtitles (hard-cut phrase blocks) with smooth per-word
 * animation that follows speech cadence precisely.
 *
 * Data source: transcript/caption-pages.json generated from DeepGram transcript.
 */

export interface CaptionWord {
  text: string;
  startMs: number;
  endMs: number;
}

export interface CaptionPage {
  fromMs: number;
  toMs: number;
  words: CaptionWord[];
}

interface Props {
  pages: CaptionPage[];
  accentColor?: string;
  fontSize?: number;            // px at design baseline (2160px height)
  bottomOffset?: number;        // px from bottom at design baseline
}

const POP_FRAMES = 5;           // frames for word snap-in
const FADE_OUT_FRAMES = 6;      // frames for page fade-out

export const VSLWordReveal: React.FC<Props> = ({
  pages,
  accentColor = '#72E032',
  fontSize = 90,
  bottomOffset = 180,
}) => {
  const frame = useCurrentFrame();
  const { fps, height } = useVideoConfig();
  const scale = height / 2160;
  const s = (n: number) => Math.round(n * scale);

  const nowMs = (frame / fps) * 1000;

  // Find active page
  const pageIdx = pages.findIndex(p => nowMs >= p.fromMs && nowMs < p.toMs);
  const activePage = pageIdx >= 0 ? pages[pageIdx] : null;

  // Also check if we just finished a page (fade-out window: up to FADE_OUT_FRAMES after page end)
  const prevPage = pageIdx < 0 && pages.length > 0
    ? pages.findLast(p => nowMs >= p.toMs && (nowMs - p.toMs) < (FADE_OUT_FRAMES / fps * 1000))
    : null;

  const displayPage = activePage ?? prevPage;
  if (!displayPage) return null;

  // Page-level fade-out opacity (fades after page ends)
  const pageEndMs = displayPage.toMs;
  const msSincePageEnd = Math.max(0, nowMs - pageEndMs);
  const pageOpacity = msSincePageEnd > 0
    ? interpolate(msSincePageEnd, [0, FADE_OUT_FRAMES / fps * 1000], [1, 0], {
        extrapolateRight: 'clamp',
        easing: Easing.in(Easing.cubic),
      })
    : 1;

  return (
    <div
      style={{
        position: 'absolute',
        bottom: s(bottomOffset),
        left: 0,
        right: 0,
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'center',
        alignItems: 'baseline',
        gap: `0 ${s(20)}px`,
        padding: `0 ${s(240)}px`,
        opacity: pageOpacity,
        pointerEvents: 'none',
        zIndex: 50,
      }}
    >
      {displayPage.words.map((word, i) => {
        const isActive = nowMs >= word.startMs && nowMs < word.endMs;
        const isSpoken = nowMs >= word.endMs;
        const msSinceStart = Math.max(0, nowMs - word.startMs);

        // Word not yet said — invisible
        if (!isSpoken && !isActive && nowMs < word.startMs) {
          return null;
        }

        // Pop-in progress: 0→1 over POP_FRAMES from word.startMs
        const popProgress = interpolate(
          msSinceStart,
          [0, (POP_FRAMES / fps) * 1000],
          [0, 1],
          { extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) }
        );

        const wordScale = interpolate(popProgress, [0, 1], [0.7, 1]);
        const wordOpacity = isSpoken ? 0.75 : popProgress;
        const color = isActive ? accentColor : '#FFFFFF';

        return (
          <span
            key={i}
            style={{
              fontFamily: "'Inter', 'Arial Black', Arial, sans-serif",
              fontSize: s(fontSize),
              fontWeight: 900,
              color,
              textShadow: `0 ${s(4)}px ${s(20)}px rgba(0,0,0,0.9)`,
              letterSpacing: '-0.02em',
              lineHeight: 1.15,
              textTransform: 'uppercase',
              display: 'inline-block',
              transform: `scale(${wordScale})`,
              transformOrigin: 'bottom center',
              opacity: wordOpacity,
              transition: 'none',
            }}
          >
            {word.text}
          </span>
        );
      })}
    </div>
  );
};

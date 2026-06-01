/**
 * WarningBanner — Full-width red alert strip with bold warning text sliding in from left.
 * Optional sub-text fades in after. Creates urgency/objection moments.
 * Use for: risk callouts, hard truths, objection handling, "if you don't act" moments.
 *
 * TRANSPARENT OVERLAY — the stripe slides over the speaker video, rest of frame stays visible.
 * Do NOT add to fullScreenRanges in Root.tsx — let the video play through.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS, FONTS, s } from '../theme';

const SLIDE_DURATION = 8;

type Props = {
  headline: string;
  subtext?: string;
};

export const WarningBanner: React.FC<Props> = ({
  headline = 'EVERY MONTH YOU WAIT COSTS YOU MORE.',
  subtext = "Your competitors aren't waiting. They're already automating.",
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const slideSpring = spring({
    frame,
    fps,
    config: { damping: 10, stiffness: 240 },
    durationInFrames: SLIDE_DURATION,
  });
  const slideX = interpolate(slideSpring, [0, 1], [-width, 0], { extrapolateRight: 'clamp' });

  const subtextOpacity = interpolate(frame - SLIDE_DURATION - 6, [0, 12], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // Pulse urgency on the red stripe
  const redPulse = 0.85 + 0.15 * Math.sin(frame * 0.25);

  return (
    <AbsoluteFill>
      {/* No background — video plays through, only the stripe overlays */}

      {/* Warning stripe — slides in from left */}
      <div style={{
        position: 'absolute',
        top: '50%',
        transform: `translateY(-50%) translateX(${slideX}px)`,
        width: '100%',
        background: `rgba(${Math.round(redPulse * 200)},20,20,0.92)`,
        borderTop: '3px solid rgba(255,60,60,0.6)',
        borderBottom: '3px solid rgba(255,60,60,0.6)',
        padding: `${s(36, height)}px ${s(80, height)}px`,
        boxShadow: '0 0 60px rgba(200,20,20,0.4)',
      }}>
        <div style={{
          fontFamily: FONTS.display,
          fontSize: s(58, height),
          fontWeight: 900,
          color: COLORS.white,
          letterSpacing: 3,
          textTransform: 'uppercase',
          textShadow: '0 2px 10px rgba(0,0,0,0.5)',
        }}>
          ⚠ {headline}
        </div>
      </div>

      {/* Sub-text below banner */}
      {subtext && (
        <div style={{
          position: 'absolute',
          bottom: s(120, height),
          left: 0,
          right: 0,
          textAlign: 'center',
          opacity: subtextOpacity,
        }}>
          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(32, height),
            color: 'rgba(255,200,200,0.85)',
            fontStyle: 'italic',
            fontWeight: 400,
          }}>
            {subtext}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

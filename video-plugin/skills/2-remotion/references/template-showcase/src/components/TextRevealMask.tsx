/**
 * TextRevealMask — Text hidden by a colored block that wipes left-to-right to reveal.
 * Clean, bold, direct-response reveal. Great for dramatic statement moments.
 * Use for: thesis reveals, key claim statements, "here's the truth" moments.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, interpolate, AbsoluteFill } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const WIPE_START = 8;
const WIPE_DURATION = 22;

type Props = {
  line1: string;
  line2?: string;
  accentColor?: string;
  wipeColor?: string;
};

export const TextRevealMask: React.FC<Props> = ({
  line1 = 'THE OLD WAY IS DEAD.',
  line2,
  accentColor = COLORS.green,
  wipeColor = COLORS.green,
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  // Wipe position for line 1
  const wipe1 = interpolate(frame - WIPE_START, [0, WIPE_DURATION], [0, 100], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
    easing: (t) => 1 - Math.pow(1 - t, 2),
  });

  // Line 2 wipes slightly after
  const wipe2 = interpolate(frame - WIPE_START - 10, [0, WIPE_DURATION], [0, 100], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
    easing: (t) => 1 - Math.pow(1 - t, 2),
  });

  const fontSize = s(90, height);

  const renderMaskedLine = (text: string, wipePercent: number) => {
    return (
      <div style={{
        position: 'relative',
        display: 'inline-block',
        overflow: 'hidden',
      }}>
        {/* Base text (green accent version) */}
        <div style={{
          fontFamily: FONTS.display,
          fontSize,
          fontWeight: 900,
          color: accentColor,
          letterSpacing: 4,
          textTransform: 'uppercase',
          whiteSpace: 'nowrap',
        }}>
          {text}
        </div>

        {/* Mask overlay — slides left to reveal */}
        <div style={{
          position: 'absolute',
          top: 0,
          left: `${wipePercent}%`,
          right: 0,
          height: '100%',
          background: COLORS.bg,
        }} />

        {/* Wipe leading edge flash */}
        <div style={{
          position: 'absolute',
          top: 0,
          left: `${wipePercent - 2}%`,
          width: s(6, height),
          height: '100%',
          background: wipeColor,
          opacity: wipePercent > 0 && wipePercent < 100 ? 0.9 : 0,
          boxShadow: `0 0 ${s(20, height)}px ${wipeColor}`,
        }} />
      </div>
    );
  };

  return (
    <AbsoluteFill>
      <TechGridBackground />

      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: 'translate(-50%, -50%)',
        textAlign: 'center',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: s(12, height),
      }}>
        {renderMaskedLine(line1, wipe1)}
        {line2 && renderMaskedLine(line2, wipe2)}
      </div>
    </AbsoluteFill>
  );
};

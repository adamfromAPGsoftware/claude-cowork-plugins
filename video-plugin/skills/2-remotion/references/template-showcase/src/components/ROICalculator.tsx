/**
 * ROICalculator — "INPUT → MULTIPLIED OUTPUT" visual.
 * Left value (input/cost), animated arrow, right value (return) appearing larger.
 * Use for: ROI reveals, value calculations, investment vs return.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const ENTER_DURATION = 9;
const ARROW_START = 20;
const ARROW_DURATION = 18;
const RIGHT_DELAY = 38;

type Props = {
  inputValue: string;
  inputLabel?: string;
  outputValue: string;
  outputLabel?: string;
  multiplierLabel?: string; // e.g. '10x ROI'
};

export const ROICalculator: React.FC<Props> = ({
  inputValue = '$5K',
  inputLabel = 'Monthly investment',
  outputValue = '$50K+',
  outputLabel = 'Revenue generated',
  multiplierLabel = '10x ROI',
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const leftSpring = spring({ frame, fps, config: { damping: 10, stiffness: 220 }, durationInFrames: ENTER_DURATION });
  const leftOpacity = interpolate(leftSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });
  const leftY = interpolate(leftSpring, [0, 1], [40, 0], { extrapolateRight: 'clamp' });

  const arrowProgress = interpolate(frame - ARROW_START, [0, ARROW_DURATION], [0, 1], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
  });

  const rightSpring = spring({ frame: frame - RIGHT_DELAY, fps, config: { damping: 8, stiffness: 320 }, durationInFrames: 18 });
  const rightScale = interpolate(rightSpring, [0, 1], [0.5, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const rightOpacity = interpolate(rightSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const arrowX1 = width * 0.38;
  const arrowX2 = width * 0.62;
  const arrowY = height * 0.5 - s(20, height);
  const arrowLen = arrowX2 - arrowX1;
  const arrowCurrentX = arrowX1 + arrowLen * arrowProgress;
  const arrowHeadScale = interpolate(arrowProgress, [0.8, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const glowPulse = (Math.sin(frame * 0.08) + 1) / 2;

  return (
    <AbsoluteFill>
      <TechGridBackground />

      {/* Center glow */}
      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: 'translate(-50%, -50%)',
        width: s(1200, height),
        height: s(500, height),
        borderRadius: '50%',
        background: `radial-gradient(ellipse, ${COLORS.green}${Math.round((0.03 + glowPulse * 0.04) * 255).toString(16).padStart(2, '0')} 0%, transparent 70%)`,
        pointerEvents: 'none',
      }} />

      {/* Left — input */}
      <div style={{
        position: 'absolute',
        top: '50%',
        left: s(150, height),
        transform: `translateY(-50%) translateY(${leftY}px)`,
        opacity: leftOpacity,
        textAlign: 'center',
        maxWidth: s(450, height),
      }}>
        <div style={{
          fontFamily: FONTS.display,
          fontSize: s(90, height),
          fontWeight: 900,
          color: COLORS.white,
          textShadow: '0 2px 20px rgba(0,0,0,0.4)',
        }}>
          {inputValue}
        </div>
        {inputLabel && (
          <div style={{ fontFamily: FONTS.display, fontSize: s(26, height), color: COLORS.gray, marginTop: s(12, height), textTransform: 'uppercase', letterSpacing: 3 }}>
            {inputLabel}
          </div>
        )}
      </div>

      {/* Right — output */}
      <div style={{
        position: 'absolute',
        top: '50%',
        right: s(150, height),
        transform: `translateY(-50%) scale(${rightScale})`,
        opacity: rightOpacity,
        textAlign: 'center',
        maxWidth: s(550, height),
      }}>
        <div style={{
          fontFamily: FONTS.display,
          fontSize: s(130, height),
          fontWeight: 900,
          color: COLORS.green,
          textShadow: `0 0 60px ${COLORS.green}50, 0 2px 20px rgba(0,0,0,0.4)`,
        }}>
          {outputValue}
        </div>
        {outputLabel && (
          <div style={{ fontFamily: FONTS.display, fontSize: s(26, height), color: 'rgba(180,255,140,0.8)', marginTop: s(12, height), textTransform: 'uppercase', letterSpacing: 3 }}>
            {outputLabel}
          </div>
        )}
      </div>

      {/* Arrow */}
      <svg style={{ position: 'absolute', top: 0, left: 0, pointerEvents: 'none' }} width={width} height={height} overflow="visible">
        <defs>
          <linearGradient id="roiArrow" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="rgba(255,255,255,0.5)" />
            <stop offset="100%" stopColor={COLORS.green} />
          </linearGradient>
        </defs>
        <line x1={arrowX1} y1={arrowY} x2={arrowCurrentX} y2={arrowY} stroke="url(#roiArrow)" strokeWidth={s(5, height)} strokeLinecap="round" />
        <line x1={arrowX1} y1={arrowY} x2={arrowCurrentX} y2={arrowY} stroke={COLORS.green} strokeWidth={s(16, height)} strokeOpacity={0.07} strokeLinecap="round" />
        <g transform={`translate(${arrowX2}, ${arrowY}) scale(${arrowHeadScale})`}>
          <polygon points={`0,0 ${-s(24, height)},${-s(16, height)} ${-s(24, height)},${s(16, height)}`} fill={COLORS.green} />
        </g>
      </svg>

      {/* Multiplier badge in center */}
      {multiplierLabel && arrowProgress > 0.3 && (
        <div style={{
          position: 'absolute',
          top: height * 0.5 + s(60, height),
          left: '50%',
          transform: 'translateX(-50%)',
          opacity: interpolate(arrowProgress, [0.3, 0.7], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }),
          fontFamily: FONTS.display,
          fontSize: s(28, height),
          fontWeight: 800,
          color: COLORS.green,
          letterSpacing: 4,
          textTransform: 'uppercase',
          background: `rgba(114,224,50,0.12)`,
          border: `1px solid ${COLORS.green}40`,
          borderRadius: s(100, height),
          padding: `${s(8, height)}px ${s(24, height)}px`,
        }}>
          {multiplierLabel}
        </div>
      )}
    </AbsoluteFill>
  );
};

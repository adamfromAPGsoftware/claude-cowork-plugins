/**
 * ChecklistReveal — Items build one-by-one with green animated checkmark per item.
 * Each checkmark draws via SVG stroke-dashoffset after the item text appears.
 * Use for: feature lists, proof points, deliverables, step confirmations.
 *
 * Supports backgroundImageSrc for emotional context behind the checklist.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill, Img } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const ITEM_STAGGER = 5;
const ENTER_DURATION = 7;
const CHECK_DELAY = 8;  // frames after item before checkmark draws
const CHECK_DURATION = 6;

type Props = {
  header?: string;
  items: string[];
  backgroundImageSrc?: string;
};

export const ChecklistReveal: React.FC<Props> = ({
  header = 'WHAT YOU GET:',
  items = [
    'Full competitor intelligence report',
    'Ad copy for 5 angles — ready to launch',
    'Campaign setup + targeting spec',
    'Weekly performance review + iteration',
  ],
  backgroundImageSrc,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const headerSpring = spring({ frame, fps, config: { damping: 10, stiffness: 240 }, durationInFrames: ENTER_DURATION });
  const headerOpacity = interpolate(headerSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });
  const headerY = interpolate(headerSpring, [0, 1], [30, 0], { extrapolateRight: 'clamp' });

  const CHECK_PATH_LEN = 30; // approximate SVG checkmark path length

  return (
    <AbsoluteFill>
      {backgroundImageSrc ? (
        <>
          <Img
            src={backgroundImageSrc}
            style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover' }}
          />
          <div style={{ position: 'absolute', inset: 0, background: 'rgba(0,0,0,0.55)' }} />
        </>
      ) : (
        <TechGridBackground />
      )}

      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: 'translate(-50%, -50%)',
        width: s(1300, height),
      }}>
        {/* Header */}
        {header && (
          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(40, height),
            fontWeight: 900,
            color: COLORS.green,
            letterSpacing: 6,
            textTransform: 'uppercase',
            marginBottom: s(36, height),
            opacity: headerOpacity,
            transform: `translateY(${headerY}px)`,
          }}>
            {header}
          </div>
        )}

        {/* Items */}
        {items.map((item, i) => {
          const itemDelay = ENTER_DURATION + i * ITEM_STAGGER;
          const itemSpring = spring({
            frame: frame - itemDelay,
            fps,
            config: { damping: 10, stiffness: 220 },
            durationInFrames: ENTER_DURATION,
          });
          const itemOpacity = interpolate(itemSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
          const itemX = interpolate(itemSpring, [0, 1], [-30, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

          // Checkmark draws in after item appears
          const checkDelay = itemDelay + CHECK_DELAY;
          const checkProgress = interpolate(frame - checkDelay, [0, CHECK_DURATION], [0, 1], {
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
          });
          const dashOffset = CHECK_PATH_LEN * (1 - checkProgress);

          const circleScale = spring({
            frame: frame - checkDelay,
            fps,
            config: { damping: 12, stiffness: 200 },
            durationInFrames: 10,
          });
          const circleS = interpolate(circleScale, [0, 1], [0.3, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

          return (
            <div key={i} style={{
              display: 'flex',
              alignItems: 'center',
              gap: s(24, height),
              marginBottom: s(28, height),
              opacity: itemOpacity,
              transform: `translateX(${itemX}px)`,
            }}>
              {/* Checkmark circle */}
              <div style={{
                flexShrink: 0,
                width: s(52, height),
                height: s(52, height),
                borderRadius: '50%',
                background: `rgba(114,224,50,0.12)`,
                border: `2px solid ${COLORS.green}`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                transform: `scale(${circleS})`,
              }}>
                <svg width={s(28, height)} height={s(28, height)} viewBox="0 0 28 22" fill="none">
                  <polyline
                    points="2,12 10,20 26,2"
                    stroke={COLORS.green}
                    strokeWidth={3.5}
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeDasharray={CHECK_PATH_LEN}
                    strokeDashoffset={dashOffset}
                  />
                </svg>
              </div>

              {/* Item text */}
              <div style={{
                fontFamily: FONTS.display,
                fontSize: s(38, height),
                color: COLORS.white,
                fontWeight: 500,
                lineHeight: 1.4,
              }}>
                {item}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

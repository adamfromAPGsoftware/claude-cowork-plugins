/**
 * TimelineStep — Numbered steps (01, 02, 03…) revealing in sequence with connecting line.
 * Each step has a number badge, title, and optional description. Connecting SVG line draws.
 * Use for: process walkthroughs, onboarding steps, "how it works" sequences.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS, FONTS, s } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const ITEM_STAGGER = 9;
const ENTER_DURATION = 8;

type Step = { title: string; description?: string };

type Props = {
  header?: string;
  steps: Step[];
  orientation?: 'vertical' | 'horizontal';
};

export const TimelineStep: React.FC<Props> = ({
  header = 'HOW IT WORKS',
  steps = [
    { title: 'Discovery Call', description: 'Map your current process & identify bottlenecks' },
    { title: 'Build & Automate', description: 'AI agents handle the repetitive work' },
    { title: 'Train & Hand Off', description: 'Your team runs it in 15 min/day' },
  ],
  orientation = 'vertical',
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const headerSpring = spring({ frame, fps, config: { damping: 10, stiffness: 240 }, durationInFrames: ENTER_DURATION });
  const headerOpacity = interpolate(headerSpring, [0, 1], [0, 1], { extrapolateRight: 'clamp' });
  const headerY = interpolate(headerSpring, [0, 1], [30, 0], { extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill>
      <TechGridBackground />

      <div style={{
        position: 'absolute',
        top: '50%', left: '50%',
        transform: 'translate(-50%, -50%)',
        width: s(1300, height),
      }}>
        {header && (
          <div style={{
            fontFamily: FONTS.display,
            fontSize: s(40, height),
            fontWeight: 900,
            color: COLORS.green,
            letterSpacing: 6,
            textTransform: 'uppercase',
            marginBottom: s(48, height),
            opacity: headerOpacity,
            transform: `translateY(${headerY}px)`,
          }}>
            {header}
          </div>
        )}

        <div style={{ position: 'relative' }}>
          {steps.map((step, i) => {
            const delay = ENTER_DURATION + i * ITEM_STAGGER;
            const stepSpring = spring({
              frame: frame - delay,
              fps,
              config: { damping: 10, stiffness: 220 },
              durationInFrames: ENTER_DURATION,
            });
            const opacity = interpolate(stepSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
            const translateX = interpolate(stepSpring, [0, 1], [-40, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

            const numberScale = spring({
              frame: frame - delay,
              fps,
              config: { damping: 12, stiffness: 200 },
              durationInFrames: 6,
            });
            const numS = interpolate(numberScale, [0, 1], [0.3, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

            return (
              <div key={i} style={{
                display: 'flex',
                alignItems: 'flex-start',
                gap: s(32, height),
                marginBottom: s(36, height),
                opacity,
                transform: `translateX(${translateX}px)`,
              }}>
                {/* Number badge + vertical line */}
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', flexShrink: 0 }}>
                  <div style={{
                    width: s(64, height),
                    height: s(64, height),
                    borderRadius: '50%',
                    background: COLORS.green,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontFamily: FONTS.display,
                    fontSize: s(26, height),
                    fontWeight: 900,
                    color: COLORS.bg,
                    transform: `scale(${numS})`,
                    boxShadow: `0 0 20px ${COLORS.green}50`,
                  }}>
                    {String(i + 1).padStart(2, '0')}
                  </div>
                  {/* Vertical connector — shown for all but last item */}
                  {i < steps.length - 1 && (
                    <div style={{
                      width: 2,
                      height: s(36, height),
                      background: `linear-gradient(to bottom, ${COLORS.green}80, transparent)`,
                      marginTop: s(4, height),
                    }} />
                  )}
                </div>

                {/* Content */}
                <div style={{ paddingTop: s(10, height) }}>
                  <div style={{
                    fontFamily: FONTS.display,
                    fontSize: s(40, height),
                    fontWeight: 700,
                    color: COLORS.white,
                    letterSpacing: 1,
                    marginBottom: s(8, height),
                  }}>
                    {step.title}
                  </div>
                  {step.description && (
                    <div style={{
                      fontFamily: FONTS.display,
                      fontSize: s(28, height),
                      color: COLORS.gray,
                      fontWeight: 400,
                      lineHeight: 1.4,
                    }}>
                      {step.description}
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

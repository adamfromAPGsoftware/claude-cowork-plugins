/**
 * ScreenshotCallout — Screenshot or process image with animated callout annotations.
 * Use case: show a real tool/dashboard/process screenshot and highlight key areas.
 *   - Screenshot slides in (subtle scale + fade)
 *   - Callout circles pulse onto highlighted spots (spring pop-in, staggered)
 *   - Label badges slide in from each callout with connector lines
 *   - Works with any image aspect ratio (defaults to 16:9 crop)
 *
 * USAGE: Replace SCREENSHOT_SRC with a path from /public/
 *   e.g. '/screenshots/n8n-workflow.png'
 */
import React from 'react';
import {
  useCurrentFrame, useVideoConfig, spring, interpolate,
  AbsoluteFill, Img, Sequence,
} from 'remotion';
import { COLORS } from '../theme';
import { TechGridBackground } from './TechGridBackground';

// ── Swap for a real screenshot ────────────────────────────────────────────────
const SCREENSHOT_SRC: string | null = null;  // e.g. '/screenshots/dashboard.png'

// Callout positions as % of image dimensions, with label
const CALLOUTS = [
  { x: 0.22, y: 0.35, label: 'TRIGGERS HERE',    color: COLORS.green,  side: 'left'  as const },
  { x: 0.55, y: 0.55, label: '4-MIN RUNTIME',     color: '#9F4FF8',     side: 'right' as const },
  { x: 0.78, y: 0.28, label: 'AUTO-SENDS EMAIL',  color: '#D97757',     side: 'right' as const },
];
// ─────────────────────────────────────────────────────────────────────────────

const IMG_W = 1280;
const IMG_H = 720;
const CALLOUT_STAGGER = 22;

interface CalloutDotProps {
  x: number;
  y: number;
  label: string;
  color: string;
  side: 'left' | 'right';
}

const CalloutDot: React.FC<CalloutDotProps> = ({ x, y, label, color, side }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const dotSpring = spring({
    frame,
    fps,
    config: { stiffness: 240, damping: 14, mass: 0.6 },
    durationInFrames: 16,
  });
  const dotScale = interpolate(dotSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const labelSpring = spring({
    frame: frame - 6,
    fps,
    config: { stiffness: 180, damping: 18 },
    durationInFrames: 16,
  });
  const labelOpacity = interpolate(labelSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const labelX = interpolate(labelSpring, [0, 1], [side === 'right' ? -20 : 20, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Pulse ring
  const pulseScale = interpolate(frame % 40, [0, 30, 40], [1, 2.2, 1]);
  const pulseOpacity = interpolate(frame % 40, [0, 20, 40], [0.6, 0, 0]);

  const cx = x * IMG_W;
  const cy = y * IMG_H;
  const BADGE_OFFSET = 28;
  const BADGE_W = 220;
  const badgeX = side === 'right' ? cx + BADGE_OFFSET : cx - BADGE_OFFSET - BADGE_W;

  return (
    <g>
      {/* Pulse ring */}
      <circle
        cx={cx} cy={cy} r={16}
        fill={color}
        opacity={pulseOpacity * dotScale}
        transform={`scale(${pulseScale})`}
        style={{ transformOrigin: `${cx}px ${cy}px` }}
      />

      {/* Dot */}
      <circle
        cx={cx} cy={cy} r={10}
        fill={color}
        stroke="#0a0a14"
        strokeWidth={3}
        opacity={dotScale}
        transform={`scale(${dotScale})`}
        style={{ transformOrigin: `${cx}px ${cy}px` }}
      />

      {/* Connector line */}
      <line
        x1={side === 'right' ? cx + 11 : cx - 11}
        y1={cy}
        x2={side === 'right' ? cx + BADGE_OFFSET : cx - BADGE_OFFSET}
        y2={cy}
        stroke={color}
        strokeWidth={1.5}
        strokeDasharray="4 3"
        opacity={labelOpacity}
      />

      {/* Label badge */}
      <g
        opacity={labelOpacity}
        transform={`translate(${labelX}, 0)`}
      >
        <rect
          x={badgeX} y={cy - 18}
          width={BADGE_W} height={36}
          rx={6}
          fill="#0a0a14"
          stroke={color}
          strokeWidth={1.5}
        />
        <text
          x={badgeX + BADGE_W / 2} y={cy + 6}
          textAnchor="middle"
          fill={color}
          fontSize={18}
          fontFamily='"Arial Black", sans-serif'
          fontWeight={900}
          letterSpacing={1}
        >
          {label}
        </text>
      </g>
    </g>
  );
};

export const ScreenshotCallout: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  // Screenshot entrance
  const screenSpring = spring({
    frame,
    fps,
    config: { stiffness: 140, damping: 22 },
    durationInFrames: 22,
  });
  const screenScale = interpolate(screenSpring, [0, 1], [0.94, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const screenOpacity = interpolate(screenSpring, [0, 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const imgLeft = (width - IMG_W) / 2;
  const imgTop = (height - IMG_H) / 2;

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
        Screenshot Callout
      </div>

      {/* Screenshot frame */}
      <div style={{
        position: 'absolute',
        left: imgLeft,
        top: imgTop,
        width: IMG_W,
        height: IMG_H,
        borderRadius: 12,
        overflow: 'hidden',
        transform: `scale(${screenScale})`,
        transformOrigin: 'center center',
        opacity: screenOpacity,
        border: `1.5px solid rgba(255,255,255,0.12)`,
        boxShadow: '0 30px 80px rgba(0,0,0,0.7)',
      }}>
        {SCREENSHOT_SRC ? (
          <Img src={SCREENSHOT_SRC} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
        ) : (
          // Placeholder grid — replace with real screenshot
          <div style={{
            width: '100%', height: '100%',
            background: 'linear-gradient(135deg, #0d1520 0%, #0a0f1a 100%)',
            display: 'grid',
            gridTemplateColumns: '240px 1fr',
          }}>
            {/* Sidebar */}
            <div style={{
              borderRight: '1px solid rgba(255,255,255,0.08)',
              padding: 20,
              display: 'flex', flexDirection: 'column', gap: 12,
            }}>
              {['Dashboard', 'Workflows', 'Triggers', 'Logs', 'Settings'].map((item, i) => (
                <div key={i} style={{
                  padding: '10px 14px',
                  borderRadius: 6,
                  background: i === 2 ? `${COLORS.green}20` : 'transparent',
                  border: i === 2 ? `1px solid ${COLORS.green}40` : '1px solid transparent',
                  fontFamily: '"Arial", sans-serif', fontSize: 15,
                  color: i === 2 ? COLORS.green : COLORS.gray,
                }}>
                  {item}
                </div>
              ))}
            </div>
            {/* Main area */}
            <div style={{ padding: 24, display: 'flex', flexDirection: 'column', gap: 16 }}>
              <div style={{
                fontFamily: '"Arial Black", sans-serif', fontSize: 22,
                color: COLORS.white, letterSpacing: 1,
              }}>
                Client Onboarding Workflow
              </div>
              {[1, 2, 3].map(i => (
                <div key={i} style={{
                  height: 48, borderRadius: 8,
                  background: 'rgba(255,255,255,0.04)',
                  border: '1px solid rgba(255,255,255,0.08)',
                }} />
              ))}
              <div style={{
                position: 'absolute',
                bottom: 16, right: 16,
                fontFamily: '"Arial", sans-serif', fontSize: 13,
                color: COLORS.gray, letterSpacing: 1,
              }}>
                SET SCREENSHOT_SRC to embed real image
              </div>
            </div>
          </div>
        )}
      </div>

      {/* SVG callout layer — sits on top of the screenshot */}
      <svg
        style={{ position: 'absolute', left: imgLeft, top: imgTop, overflow: 'visible' }}
        width={IMG_W}
        height={IMG_H}
      >
        {CALLOUTS.map((callout, i) => (
          <Sequence
            key={i}
            from={18 + i * CALLOUT_STAGGER}
            durationInFrames={999}
            name={`callout-${i}`}
          >
            <CalloutDot {...callout} />
          </Sequence>
        ))}
      </svg>
    </AbsoluteFill>
  );
};

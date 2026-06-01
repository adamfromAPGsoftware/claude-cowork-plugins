/**
 * FlowchartAnimation — Sequential flowchart with drawn SVG arrows.
 * Based on AIF Academy MG-4 "Animated Flowchart":
 *   - Dark navy grid background
 *   - Icon nodes in rounded squares, spring pop-in
 *   - Connecting arrows drawn via stroke-dashoffset ("hand-drawn" feel)
 *   - Text labels fade in beside each node after it appears
 *   - Full build takes ~5 seconds
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';
import { COLORS } from '../theme';
import { TechGridBackground } from './TechGridBackground';

const STAGGER = 22;    // frames between each node appearance
const ARROW_DURATION = 18; // frames to draw each arrow

const NODES = [
  { icon: '🔍', label: 'SCRAPE LEADS', sub: 'Apollo / Hunter', color: '#4D5CFA' },
  { icon: '🔬', label: 'ENRICH DATA', sub: 'Perplexity AI', color: '#9F4FF8' },
  { icon: '✍️', label: 'WRITE COPY', sub: 'Claude Code', color: '#D97757' },
  { icon: '📧', label: 'SEND EMAILS', sub: 'Instantly.ai', color: COLORS.green },
  { icon: '📈', label: 'BOOK CALLS', sub: 'Auto follow-up', color: '#FFB800' },
];

// Layout constants
const NODE_W = 280;
const NODE_H = 160;
const GAP = 70;        // horizontal gap between nodes
const TOTAL_W = NODES.length * NODE_W + (NODES.length - 1) * GAP;

export const FlowchartAnimation: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  // Centre the whole row horizontally and vertically
  const startX = (width - TOTAL_W) / 2;
  const centerY = height / 2;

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
        Animated Flowchart
      </div>

      {/* SVG arrows — drawn between right edge of node i and left edge of node i+1 */}
      <svg style={{ position: 'absolute', inset: 0 }} width={width} height={height}>
        {NODES.slice(0, -1).map((node, i) => {
          // Arrow from right edge of node i to left edge of node i+1
          const ax1 = startX + i * (NODE_W + GAP) + NODE_W;
          const ax2 = startX + (i + 1) * (NODE_W + GAP);
          const arrowLen = ax2 - ax1;        // == GAP
          const ay = centerY;
          const HEAD = 14;

          const arrowStart = (i + 1) * STAGGER + 4;
          const arrowProgress = interpolate(
            frame - arrowStart,
            [0, ARROW_DURATION],
            [0, 1],
            { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
          );
          const dashOffset = arrowLen * (1 - arrowProgress);
          const headOpacity = interpolate(arrowProgress, [0.85, 1], [0, 1], {
            extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
          });

          return (
            <g key={i}>
              <line
                x1={ax1} y1={ay} x2={ax2} y2={ay}
                stroke={COLORS.green} strokeWidth={3} strokeLinecap="round"
                strokeDasharray={`${arrowLen} ${arrowLen}`}
                strokeDashoffset={dashOffset}
                opacity={0.9}
              />
              <polygon
                points={`${ax2 - HEAD},${ay - 8} ${ax2 + 2},${ay} ${ax2 - HEAD},${ay + 8}`}
                fill={COLORS.green}
                opacity={headOpacity}
              />
            </g>
          );
        })}
      </svg>

      {/* Nodes */}
      {NODES.map((node, i) => {
        const nodeX = startX + i * (NODE_W + GAP);
        const nodeStart = i * STAGGER;

        const nodeSpring = spring({
          frame: frame - nodeStart,
          fps,
          config: { damping: 14, stiffness: 180 },
          durationInFrames: 18,
        });
        const scale = interpolate(nodeSpring, [0, 1], [0, 1], {
          extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
        });
        const opacity = interpolate(nodeSpring, [0, 1], [0, 1], {
          extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
        });
        const subOpacity = interpolate(frame - nodeStart, [12, 22], [0, 1], {
          extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
        });

        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: nodeX,
              top: centerY - NODE_H / 2,
              width: NODE_W,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              transform: `scale(${scale})`,
              transformOrigin: 'center center',
              opacity,
            }}
          >
            {/* Node box */}
            <div style={{
              width: NODE_W,
              height: NODE_H,
              borderRadius: 24,
              background: `linear-gradient(135deg, ${node.color}28 0%, ${node.color}10 100%)`,
              border: `2px solid ${node.color}70`,
              boxShadow: `0 0 40px ${node.color}35, inset 0 1px 0 rgba(255,255,255,0.08)`,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              gap: 10,
            }}>
              <span style={{ fontSize: 52 }}>{node.icon}</span>
              <span style={{
                fontFamily: '"Arial Black", sans-serif',
                fontSize: 22, fontWeight: 900,
                color: COLORS.white,
                textTransform: 'uppercase',
                letterSpacing: 1,
                textAlign: 'center',
                lineHeight: 1.2,
                padding: '0 12px',
              }}>
                {node.label}
              </span>
            </div>

            {/* Sub-label */}
            <div style={{
              marginTop: 14,
              fontFamily: '"Arial", sans-serif',
              fontSize: 18, color: COLORS.gray,
              opacity: subOpacity,
              textAlign: 'center',
            }}>
              {node.sub}
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

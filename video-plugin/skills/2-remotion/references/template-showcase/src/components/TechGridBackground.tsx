/**
 * TechGridBackground — animated dark grid with pulsing scan line.
 * Used as backdrop for fullscreen MG cards.
 * Based on AIF Academy MG-3 "Fullscreen Title Card" dark navy grid style.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig, interpolate, AbsoluteFill } from 'remotion';
import { COLORS } from '../theme';

const GRID_SIZE = 60;        // pixels between grid lines at 1080p
const LINE_OPACITY = 0.12;   // base grid line opacity
const DOT_OPACITY = 0.25;    // intersection dot opacity
const SCAN_SPEED = 1.2;      // scan line speed (fraction of height per second)

export const TechGridBackground: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const cols = Math.ceil(width / GRID_SIZE) + 1;
  const rows = Math.ceil(height / GRID_SIZE) + 1;

  // Scan line: sweeps top→bottom at SCAN_SPEED, then stays off-screen for an equal gap.
  // Half as many passes as a continuous loop, same visual speed per sweep.
  const sweepFrames = fps / SCAN_SPEED;           // frames for one active sweep
  const frameInCycle = frame % (sweepFrames * 2); // 0…2×sweepFrames cycle
  const scanActive = frameInCycle < sweepFrames;
  const scanY = scanActive ? frameInCycle / sweepFrames : -0.1;
  const scanPosition = scanY * height;

  // Pulse: slow sine wave modulating the grid glow
  const pulse = (Math.sin((frame / fps) * Math.PI * 0.5) + 1) / 2;
  const glowOpacity = 0.03 + pulse * 0.04;

  return (
    <AbsoluteFill style={{ backgroundColor: COLORS.bgNav, overflow: 'hidden' }}>
      <svg
        width={width}
        height={height}
        style={{ position: 'absolute', top: 0, left: 0 }}
      >
        <defs>
          {/* Radial vignette to focus center */}
          <radialGradient id="vignette" cx="50%" cy="50%" r="70%">
            <stop offset="0%" stopColor="transparent" />
            <stop offset="100%" stopColor={COLORS.bgNav} />
          </radialGradient>

          {/* Scan line gradient */}
          <linearGradient id="scanGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={COLORS.green} stopOpacity="0" />
            <stop offset="40%" stopColor={COLORS.green} stopOpacity="0.15" />
            <stop offset="50%" stopColor={COLORS.green} stopOpacity="0.4" />
            <stop offset="60%" stopColor={COLORS.green} stopOpacity="0.15" />
            <stop offset="100%" stopColor={COLORS.green} stopOpacity="0" />
          </linearGradient>
        </defs>

        {/* Vertical grid lines */}
        {Array.from({ length: cols }, (_, i) => (
          <line
            key={`v${i}`}
            x1={i * GRID_SIZE}
            y1={0}
            x2={i * GRID_SIZE}
            y2={height}
            stroke={COLORS.green}
            strokeWidth={1}
            strokeOpacity={LINE_OPACITY + glowOpacity}
          />
        ))}

        {/* Horizontal grid lines */}
        {Array.from({ length: rows }, (_, i) => (
          <line
            key={`h${i}`}
            x1={0}
            y1={i * GRID_SIZE}
            x2={width}
            y2={i * GRID_SIZE}
            stroke={COLORS.green}
            strokeWidth={1}
            strokeOpacity={LINE_OPACITY + glowOpacity}
          />
        ))}

        {/* Intersection dots */}
        {Array.from({ length: cols }, (_, ci) =>
          Array.from({ length: rows }, (_, ri) => (
            <circle
              key={`d${ci}-${ri}`}
              cx={ci * GRID_SIZE}
              cy={ri * GRID_SIZE}
              r={1.5}
              fill={COLORS.green}
              fillOpacity={DOT_OPACITY + pulse * 0.1}
            />
          ))
        )}

        {/* Moving scan line */}
        <rect
          x={0}
          y={scanPosition - 40}
          width={width}
          height={80}
          fill="url(#scanGrad)"
        />

        {/* Vignette overlay */}
        <rect
          x={0}
          y={0}
          width={width}
          height={height}
          fill="url(#vignette)"
        />
      </svg>
    </AbsoluteFill>
  );
};

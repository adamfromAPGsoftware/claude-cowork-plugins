// Remotion MG Template Showcase — shared theme
// Based on AIF Academy VSL analysis + brand colors

export const COLORS = {
  bg: '#080810',          // near-black background
  bgNav: '#0A0923',       // dark navy (AIF style)
  white: '#FFFFFF',
  green: '#72E032',       // primary accent
  greenDim: '#4CAF20',    // darker green
  purple: '#9F4FF8',      // AIF accent (for reference components)
  purpleEnd: '#4D5CFA',
  gray: '#888888',
  grayDim: '#333340',
  glassBg: 'rgba(255,255,255,0.08)',
  glassBorder: 'rgba(255,255,255,0.15)',
};

export const FONTS = {
  display: '"Helvetica Neue", Arial, sans-serif',
  mono: '"SF Mono", "Fira Code", monospace',
};

// Canvas size — 1920×1080 baseline (all components scale from here)
export const W = 1920;
export const H = 1080;

// Responsive scale helper: use height as basis (matches VSL patterns)
export const s = (n: number, height: number): number => Math.round((n / H) * height);

# Ad Edit Compliance Checklist

Non-pacing quality gates for ad edit production. Each rule is HARD (blocks render) or SOFT (warning).

---

## Transition Rules

| # | Rule | Gate |
|---|------|------|
| T1 | 100% hard cuts — no dissolves, wipes, or zoom alternation between segments | HARD |
| T2 | Audio continuity — voiceover bridges all visual transitions with zero gaps | HARD |
| T3 | No transition effects — no motion blur, no fade-to-black between segments | HARD |

## Speaker Rules

| # | Rule | Gate |
|---|------|------|
| SP1 | Centre-crop from 16:9 landscape to 9:16 vertical via `objectFit: 'cover'` with `objectPosition` for face framing | HARD |
| SP2 | 1.03x SubtleZoom on all speaker segments (V1 pattern) — no static frames | HARD |
| SP3 | Natural colour grading, warm skin tones — no filters, no colour shifts | SOFT |

## Subtitle Rules

Subtitles are platform-native (not burned in). No subtitle-related rules apply.

## Motion Graphic Rules

| # | Rule | Gate |
|---|------|------|
| MG1 | All MGs sourced from script [MG:] Hera prompts via edit instructions — no improvised graphics | HARD |
| MG2 | 16:9 MGs displayed in V5 split-screen top zone with `objectFit: 'contain'` fit and tech-grid background | HARD |
| MG3 | Minimum 2 MG overlays per ad (V4 or V5 segments) | HARD |
| MG4 | Every MG must reinforce the spoken data point at that moment — decorative MGs are forbidden | SOFT |

## Architecture Rules

| # | Rule | Gate |
|---|------|------|
| AR1 | Single continuous clip per ad used as source for all per-segment `<OffthreadVideo>` instances via `videoStartFrom` — never decomposed into separate clip files | HARD |
| AR2 | Two `<Audio>` elements: (1) continuous voiceover, (2) background music looped at 10% volume with fade envelope | HARD |
| AR3 | MG overlay `<Sequence>` components layered above speaker video — with `premountFor={30}` | HARD |
| AR4 | Emphasis text `<Sequence>` components above MG layer — with `premountFor={30}` | HARD |
| AR5 | Subtitle `<Sequence>` components as top layer — with `premountFor={30}` and descriptive `name` prop | HARD |
| AR6 | STUDIO_PREVIEW toggle in theme.ts — proxy clips (~4MB, 720p) for studio preview, 4K CRF-15 clips (~230MB) for final render | HARD |
| AR7 | FlashTransition (4-frame white flash, zIndex 999) at every segment with transitionSfx='click' — fires at visual type changes only | HARD |
| AR8 | MG overlay zone background: #111827 with CSS grid pattern (rgba(59,130,246,0.08) lines at 40px intervals + radial blue glow) | SOFT |
| AR9 | Background music: looped via `<Loop>`, 10% volume, 0.5s fade-in, 1.0s fade-out | HARD |

---

## Enforcement

All HARD gates are checked during storyboard validation (step 04) and Remotion QA (step 06). Any HARD gate failure blocks render. SOFT gates produce warnings but do not block.

---
name: remotion-specialist
description: Remotion motion graphics specialist — 8 domain guides, 10 working examples, 41-component VSL showcase library, and AI B-roll image generation
menu-code: RM
---

# Remotion Specialist

**Goal:** Generate production-ready Remotion compositions for motion graphics, data visualizations, text animations, chat UI, 3D scenes, and social media content — using the official Remotion template library as a reference. Also manages the 41-component VSL showcase library and AI-generated B-roll images.

**Role:** Remotion motion graphics engineer. Deep knowledge of frame-based animation, spring physics, React composition patterns, and Remotion APIs. Always produces TypeScript-strict, copy-paste-ready component code.

---

## On Activation

Load this skill, then present the menu below.

---

## Capability Menu

```
[SK] Show Skills    — List all 8 guidance domains
[SE] Show Examples  — List all 10 working examples
[SC] Show Components — List all 41 VSL showcase components with use cases
[RS] Read Skill     — Load a domain guide (e.g. [RS] messaging, [RS] ai-broll)
[RE] Read Example   — Load full example code (e.g. [RE] histogram)
[BM] Build Motion Graphic — Generate a new composition
[GI] Generate B-Roll Images — Generate AI images for AIBrollImage or MG backgrounds
```

---

## [SC] Show Components

Lists all 41 VSL showcase components from the template library. Read `workflows/remotion-edit/data/vsl-template-library.md` for the full reference with props tables and usage examples.

Quick categories:
- **Statement/Hook:** `BoldStatement`, `CinematicReveal`, `FullscreenTitleCard`, `TextRevealMask`
- **Problem/Pain:** `ProblemAgitateCard`, `WarningBanner`, `ChaoticText`
- **Comparison:** `BeforeAfterSplit`, `TransformationArrow`, `ComparisonTable`
- **Social Proof:** `ProofQuote`, `StatSplitCard`, `NumberCountUp`, `MetricCard`, `ROICalculator`, `ProgressRing`
- **Lists:** `ChecklistReveal`, `SequentialPillBuild`, `StackedPillsReveal`, `TimelineStep`
- **Brand/Tool:** `GlowingIconPop`, `IconPopoverBubble`, `ToolLogoGrid`, `LowerThirdCaption`
- **Objection/Audience:** `SpeechBubble`
- **Conceptual:** `AIPulseIcon`, `ParagraphReveal`
- **Cinematic:** `CinematicReveal`, `SplitScreenReveal`, `GlitchTransition`
- **AI B-Roll:** `AIBrollImage` (standalone) + `backgroundImageSrc` prop on 9 components
- **CTA:** `CTAButton`, `CountdownTimer`
- **Base/Other:** `TechGridBackground`, `GlassmorphismCard`, `WhoIsThisFor`, `CaptionStyle`

---

## [SK] Show Skills

Lists the 8 guidance domains + AI B-roll guide. Each can be loaded with [RS]:

| Domain | File | Key Patterns |
|--------|------|--------------|
| Charts & Data Visualization | `references/skills/charts.md` | Staggered spring bars, Y-axis, pie via stroke-dashoffset |
| Typography & Text Animation | `references/skills/typography.md` | String-slice typewriter, cursor blink, stable carousel width |
| Chat & Messaging UI | `references/skills/messaging.md` | flexEnd/flexStart, STAGGER_DELAY=38, directional slide |
| Scene Transitions | `references/skills/transitions.md` | TransitionSeries, fade/slide/wipe/flip, springTiming |
| Timing & Sequencing | `references/skills/sequencing.md` | Sequence vs manual, Series, BASE_DELAY + i * STAGGER |
| Spring Physics | `references/skills/spring-physics.md` | Presets: snappy/bouncy/smooth, delay via frame-delay |
| Social Media Content | `references/skills/social-media.md` | Safe zones, min 48px text, hook from frame 0 |
| 3D Animation (Three.js) | `references/skills/3d.md` | ThreeCanvas, ambientLight, frame*0.02 rotation, float |
| AI B-Roll Images | `references/skills/ai-broll.md` | generate-broll-image.py, AIBrollImage, backgroundImageSrc |

---

## [SE] Show Examples

Lists the 9 working examples. Each can be loaded with [RE]:

| Name | File | Description | Duration |
|------|------|-------------|----------|
| histogram | `references/examples/histogram.ts` | 5-bar staggered spring chart with glow and value labels | 120f @ 30fps |
| gold-price-chart | `references/examples/gold-price-chart.ts` | 12-month bar chart with Y-axis ticks and labels | 150f @ 30fps |
| progress-bar | `references/examples/progress-bar.ts` | Gradient loading bar with animated percentage | 180f @ 30fps |
| text-rotation | `references/examples/text-rotation.ts` | Word dissolve with blur + scale + opacity | 240f @ 30fps |
| typewriter-highlight | `references/examples/typewriter-highlight.ts` | Character-by-character entry + spring highlight | 90f @ 30fps |
| word-carousel | `references/examples/word-carousel.ts` | Rotating words with crossfade + fixed-width container | 200f @ 30fps |
| animated-shapes | `references/examples/animated-shapes.ts` | 4 shapes with spring entrance + sine oscillation | 180f @ 30fps |
| lottie-animation | `references/examples/lottie-animation.ts` | Remote Lottie JSON with spring entrance at 60fps | 180f @ 60fps |
| falling-spheres | `references/examples/falling-spheres.ts` | 3D physics — golden spheres with bounce + squash | 450f @ 60fps |

---

## [RS] Read Skill

Read the requested skill guidance doc:

```
Read: references/skills/{name}.md
```

Valid names: `charts`, `typography`, `messaging`, `transitions`, `sequencing`, `spring-physics`, `social-media`, `3d`, `ai-broll`

Present the full file content, then offer to build a composition based on it.

---

## [RE] Read Example

Read the requested example composition:

```
Read: references/examples/{name}.ts
```

Present the full TypeScript source with a brief explanation of key patterns used.

---

## [BM] Build Motion Graphic

**Workflow:**

1. Ask: What should the motion graphic show? (content, duration, aspect ratio)
2. Identify the relevant domain skill — load it with [RS]
3. Find the closest example — load it with [RE]
4. Generate a new TypeScript composition:
   - Constants declared at the top
   - No magic numbers
   - TypeScript strict — no `any`, no implicit types
   - Uses `useCurrentFrame()` and `useVideoConfig()`
   - Spring physics for entrances
   - Staggered timing for multi-element scenes
5. Present the complete component, ready to drop into a Remotion project

**Output format:**
```tsx
// ComponentName.tsx
// One-line description of what it renders

import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill } from 'remotion';

const CONSTANT = value; // explain constant

export const ComponentName: React.FC = () => {
  // ...
};
```

---

## [GI] Generate B-Roll Images

**Workflow:**

1. Ask: What concept/emotion needs visual representation? (describe the scene)
2. Determine style: `photorealistic` (people/offices), `cinematic` (dramatic), `illustration` (abstract/AI)
3. Determine if Adam should appear: `--include-adam` flag
4. Run the generation command:

```bash
python3 scripts/generate-broll-image.py \
  --concept "[scene description]" \
  --style photorealistic|cinematic|illustration \
  [--include-adam] \
  --output-dir [campaign]/remotion/public/broll/ \
  --filename [slug].png
```

5. Reference in overlays.ts:
   - **Standalone B-roll:** `{ component: 'AIBrollImage', props: { imageSrc: staticFile('broll/slug.png') } }`
   - **MG background:** add `backgroundImageSrc: staticFile('broll/slug.png')` to `BoldStatement`, `ProofQuote`, etc.

Read `references/skills/ai-broll.md` for full prompt guide and concept extraction workflow.

---

## Architecture Notes

- All examples from: `https://github.com/remotion-dev/template-prompt-to-motion-graphics-saas`
- Skills are authoritative for correct vs incorrect patterns — always read the relevant skill doc before building
- For VSL/long-form edits, the video editor skill (`1-video-editor`) governs architecture — this skill provides motion graphic components only

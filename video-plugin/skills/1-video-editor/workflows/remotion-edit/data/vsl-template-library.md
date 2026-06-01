# VSL Showcase Component Library

All components live in `skills/2-remotion/references/template-showcase/src/components/` and are copied to `src/components/showcase/` during Remotion Edit scaffold (Step 02).

Reference when storyboarding. Every MG cue must name a component from this table.

---

## Full-Screen vs Overlay Components

Two rendering modes — critical distinction for how you wire them in Root.tsx:

| Mode | How to use | Components |
|------|-----------|-----------|
| **Full-screen** | Add to `fullScreenRanges` — suppresses speaker video for that range | BoldStatement, ProofQuote, BeforeAfterSplit, ProblemAgitateCard, TransformationArrow, ChecklistReveal, ComparisonTable, NumberCountUp, ROICalculator, MetricCard, StatSplitCard, ProgressRing, ToolLogoGrid, AIPulseIcon, ParagraphReveal, TimelineStep, StackedPillsReveal, ChaoticText, CinematicReveal, TextRevealMask, CountdownTimer, SplitScreenReveal, AIBrollImage, FullscreenTitleCard, GlassmorphismCard, CTAButton, WhoIsThisFor, SequentialPillBuild |
| **Overlay** | Do NOT add to `fullScreenRanges` — renders on top of speaker video | **SpeechBubble**, **WarningBanner**, **LowerThirdCaption**, **IconPopoverBubble**, **GlowingIconPop**, CaptionStyle |

**Overlay components** have transparent backgrounds — the talking head video continues playing behind them. Only the UI element itself (stripe, bubble, lower-third bar) is visible. Do not wrap them in a `fullScreenRanges` entry or the video will be suppressed.

---

## Quick Selection Guide

| VSL Moment | Recommended Component |
|-----------|----------------------|
| Hook / opening statement | `BoldStatement`, `CinematicReveal`, `FullscreenTitleCard` |
| Problem reveal | `ProblemAgitateCard`, `WarningBanner`, `AIBrollImage` (pain state) |
| Agitate / amplify pain | `ChaoticText`, `BeforeAfterSplit`, `AIBrollImage` |
| Solution intro | `TransformationArrow`, `BoldStatement`, `AIBrollImage` |
| Feature list / what's included | `ChecklistReveal`, `SequentialPillBuild`, `StackedPillsReveal` |
| Social proof / testimonial | `ProofQuote`, `StatSplitCard`, `NumberCountUp` |
| Data / stats | `StatSplitCard`, `MetricCard`, `ROICalculator`, `ProgressRing`, `NumberCountUp` |
| Old vs new comparison | `ComparisonTable`, `BeforeAfterSplit`, `TransformationArrow` |
| Process / how it works | `TimelineStep`, `AIPulseIcon`, `SequentialPillBuild` |
| Tool/tech reveal | `ToolLogoGrid`, `GlowingIconPop`, `IconPopoverBubble` |
| Speaker credentials | `LowerThirdCaption`, `GlassmorphismCard`, `FullscreenTitleCard` |
| Objection handling | `SpeechBubble`, `WarningBanner`, `BoldStatement` |
| CTA | `CTAButton`, `CountdownTimer`, `StatSplitCard` |
| Scene transition | `GlitchTransition`, `SplitScreenReveal`, `CinematicReveal` |
| AI concept | `AIPulseIcon`, `AIBrollImage`, `ToolLogoGrid` |
| B-roll (visual) | `AIBrollImage` (generated), `BRollFrame` (video clip) |

---

## AI B-Roll Images (`AIBrollImage` + `generate-broll-image.py`)

AI-generated images add emotional resonance for conceptual/human moments.

**Two modes:**
1. **Standalone B-roll** — `AIBrollImage` component, full-screen, 2-3s
2. **MG background** — `backgroundImageSrc` prop on supported text components

**Generate images before render:**
```bash
python3 scripts/generate-broll-image.py \
  --concept "person overwhelmed by paperwork, stressed, chaotic desk" \
  --style photorealistic \
  --output-dir remotion/public/broll/ \
  --filename bottleneck.png
```

Styles: `photorealistic` (default), `cinematic`, `illustration`
Add `--include-adam` to feature Adam in the scene.

See `skills/2-remotion/references/skills/ai-broll.md` for full prompt guide.

**Components supporting `backgroundImageSrc`:**
`BoldStatement`, `ProofQuote`, `ProblemAgitateCard`, `ChecklistReveal`, `TransformationArrow`, `ComparisonTable`, `FullscreenTitleCard`, `CinematicReveal`, `BeforeAfterSplit`

---

## Component Reference

### AIBrollImage
**File:** `AIBrollImage.tsx` | **Category:** Visual / AI B-roll
**Use for:** Standalone conceptual/emotional B-roll. Full-screen AI image, Ken Burns zoom.

| Prop | Type | Description |
|------|------|-------------|
| `imageSrc` | string | `staticFile('broll/filename.png')` |
| `caption` | string? | Optional ALL-CAPS label at bottom |
| `durationInFrames` | number? | Default 90 (3s @ 30fps) |

```ts
{ component: 'AIBrollImage', props: { imageSrc: staticFile('broll/pain.png'), caption: 'THE OLD WAY' } }
```

---

### BoldStatement
**File:** `BoldStatement.tsx` | **Category:** Statement
**Use for:** Pivotal claims, hooks, transformation moments. Single massive ALL-CAPS text.

| Prop | Type | Description |
|------|------|-------------|
| `line1` | string | First line |
| `line2` | string? | Second line |
| `highlightWord` | string? | Word to color green |
| `backgroundImageSrc` | string? | AI image as background |

---

### ProofQuote
**File:** `ProofQuote.tsx` | **Category:** Social proof
**Use for:** Testimonials, client results, trust moments.

| Prop | Type | Description |
|------|------|-------------|
| `quote` | string | Quote text |
| `name` | string | Attribution (name, role) |
| `result` | string? | Result badge (e.g. "Saved 12 hrs/week") |
| `backgroundImageSrc` | string? | AI image as background |

---

### BeforeAfterSplit
**File:** `BeforeAfterSplit.tsx` | **Category:** Comparison
**Use for:** Visual before/after, old vs new states, transformation reveals.

| Prop | Type | Description |
|------|------|-------------|
| `beforeLabel` | string? | Default: "BEFORE" |
| `afterLabel` | string? | Default: "AFTER" |
| `beforeSubtext` | string? | Red side subtext |
| `afterSubtext` | string? | Green side subtext |
| `backgroundImageSrc` | string? | Image shown through both halves |

---

### ProblemAgitateCard
**File:** `ProblemAgitateCard.tsx` | **Category:** Problem/Pain
**Use for:** Amplifying pain. Red-tinted card with headline + agitate bullets.

| Prop | Type | Description |
|------|------|-------------|
| `headline` | string | e.g. "SOUND FAMILIAR?" |
| `items` | string[] | 2-3 agitate bullet lines |
| `backgroundImageSrc` | string? | AI image (e.g. frustrated person) |

---

### TransformationArrow
**File:** `TransformationArrow.tsx` | **Category:** Comparison
**Use for:** Old way → new way with animated SVG arrow.

| Prop | Type | Description |
|------|------|-------------|
| `leftLabel` | string? | Default: "OLD WAY" |
| `rightLabel` | string? | Default: "NEW WAY" |
| `leftSubtext` | string? | Left description |
| `rightSubtext` | string? | Right description |
| `backgroundImageSrc` | string? | AI image context |

---

### ChecklistReveal
**File:** `ChecklistReveal.tsx` | **Category:** List / Proof
**Use for:** Feature lists, deliverables, what's included. Animated checkmarks.

| Prop | Type | Description |
|------|------|-------------|
| `header` | string? | Default: "WHAT YOU GET:" |
| `items` | string[] | Checklist items |
| `backgroundImageSrc` | string? | AI image behind |

---

### WarningBanner
**File:** `WarningBanner.tsx` | **Category:** Urgency
**Use for:** Risk statements, "if you don't act" moments. Red alert stripe.

| Prop | Type | Description |
|------|------|-------------|
| `headline` | string | Warning text (uppercase) |
| `subtext` | string? | Smaller context below |

---

### TimelineStep
**File:** `TimelineStep.tsx` | **Category:** Process
**Use for:** How it works, onboarding steps, sequenced deliverables.

| Prop | Type | Description |
|------|------|-------------|
| `header` | string? | Section header |
| `steps` | `{title, description?}[]` | Step definitions |

---

### ComparisonTable
**File:** `ComparisonTable.tsx` | **Category:** Comparison
**Use for:** Feature comparison, old vs AI-first, competitive differentiation.

| Prop | Type | Description |
|------|------|-------------|
| `leftHeader` | string? | Default: "OLD WAY" |
| `rightHeader` | string? | Default: "AI-FIRST" |
| `rows` | `{label, left, right}[]` | Table rows |
| `backgroundImageSrc` | string? | AI image |

---

### NumberCountUp
**File:** `NumberCountUp.tsx` | **Category:** Data / Proof
**Use for:** Revenue numbers, hours saved, ROI. Animated counter.

| Prop | Type | Description |
|------|------|-------------|
| `targetValue` | number | End value |
| `prefix` | string? | e.g. '$' |
| `suffix` | string? | e.g. 'K', '%', '/mo' |
| `label` | string? | Context label |
| `decimals` | number? | Decimal places |

---

### ROICalculator
**File:** `ROICalculator.tsx` | **Category:** Data / Proof
**Use for:** Investment vs return visualisation. Animated arrow between values.

| Prop | Type | Description |
|------|------|-------------|
| `inputValue` | string | e.g. '$5K' |
| `inputLabel` | string? | e.g. 'Monthly investment' |
| `outputValue` | string | e.g. '$50K+' |
| `outputLabel` | string? | e.g. 'Revenue generated' |
| `multiplierLabel` | string? | e.g. '10x ROI' |

---

### MetricCard
**File:** `MetricCard.tsx` | **Category:** Data
**Use for:** Single KPI emphasis. Large value + trend arrow.

| Prop | Type | Description |
|------|------|-------------|
| `value` | string | e.g. '94%' |
| `label` | string | e.g. 'Client retention' |
| `trend` | 'up'\|'down'\|'neutral'? | Trend direction |
| `trendLabel` | string? | e.g. '+12% vs last year' |

---

### StatSplitCard
**File:** `StatSplitCard.tsx` | **Category:** Data / Proof
**Use for:** 2-3 stats side-by-side. green values, white labels.

| Prop | Type | Description |
|------|------|-------------|
| `stats` | `{value, label, subtext?}[]` | 2-3 stats |
| `header` | string? | Optional section header |

---

### ProgressRing
**File:** `ProgressRing.tsx` | **Category:** Data
**Use for:** Completion rates, success %, capacity. SVG circle fills to percentage.

| Prop | Type | Description |
|------|------|-------------|
| `percentage` | number | 0-100 |
| `label` | string? | e.g. 'Client Satisfaction' |
| `subtext` | string? | Context text |
| `color` | string? | Default: green |

---

### ToolLogoGrid
**File:** `ToolLogoGrid.tsx` | **Category:** Brand / Tool
**Use for:** Tech stack, integrations, "powered by" reveals. Logo grid with glow.

| Prop | Type | Description |
|------|------|-------------|
| `header` | string? | e.g. 'POWERED BY AI' |
| `logos` | `{src, label}[]` | Logo images + names. Use `staticFile()` for src |

---

### LowerThirdCaption
**File:** `LowerThirdCaption.tsx` | **Category:** Credential
**Use for:** Speaker intro, guest name, credential callout. Broadcast lower-third style.

| Prop | Type | Description |
|------|------|-------------|
| `name` | string | Person name |
| `role` | string? | Role/company |
| `tag` | string? | Optional badge e.g. 'TOP RATED PLUS' |

---

### SpeechBubble
**File:** `SpeechBubble.tsx` | **Category:** Objection / Audience
**Use for:** Objection handling, audience thought simulation, "you might be thinking" moments.

| Prop | Type | Description |
|------|------|-------------|
| `text` | string | Bubble text (types in) |
| `attribution` | string? | e.g. '— Every agency owner' |
| `position` | 'left'\|'center'\|'right'? | Bubble position |

---

### IconPopoverBubble
**File:** `IconPopoverBubble.tsx` | **Category:** Brand / Tool
**Use for:** Tool/brand callout with name + descriptor. Positioned to safe side.

| Prop | Type | Description |
|------|------|-------------|
| `label` | string | Tool name |
| `descriptor` | string? | One-line description |
| `imageSrc` | string? | Logo image |
| `position` | 'left'\|'right'? | Default: 'right' |

---

### CinematicReveal
**File:** `CinematicReveal.tsx` | **Category:** Cinematic / Transition
**Use for:** Dramatic letterbox reveals, section openers, powerful statement moments.

| Prop | Type | Description |
|------|------|-------------|
| `text` | string? | Text (supports `\n` for line breaks) |
| `subtext` | string? | Smaller text below |
| `backgroundImageSrc` | string? | AI image revealed through letterbox |

---

### TextRevealMask
**File:** `TextRevealMask.tsx` | **Category:** Text Animation
**Use for:** Bold claim reveals, "here's the truth" moments. Wipe reveals colored text.

| Prop | Type | Description |
|------|------|-------------|
| `line1` | string | First line |
| `line2` | string? | Second line |
| `accentColor` | string? | Revealed text color (default: green) |

---

### CountdownTimer
**File:** `CountdownTimer.tsx` | **Category:** Urgency / CTA
**Use for:** Offer urgency, "book now" pressure. Depleting ring + countdown.

| Prop | Type | Description |
|------|------|-------------|
| `fromSeconds` | number | Countdown start (e.g. 10) |
| `label` | string? | e.g. 'BOOK YOUR SPOT NOW' |

---

### SplitScreenReveal
**File:** `SplitScreenReveal.tsx` | **Category:** Transition / Comparison
**Use for:** Diagonal wipe revealing new visual state. Before/after with images.

| Prop | Type | Description |
|------|------|-------------|
| `leftSrc` | string? | Left side image (staticFile) |
| `rightSrc` | string? | Right side image revealed by wipe |
| `leftLabel` | string? | Left label text |
| `rightLabel` | string? | Right label text |

---

### ChaoticText
**File:** `ChaoticText.tsx` | **Category:** Conceptual / Metaphor
**Use for:** "Everything was messy" moments. Words scatter then converge to ordered message.

| Prop | Type | Description |
|------|------|-------------|
| `words` | string[] | Scattered chaos words |
| `finalLine` | string? | Ordered final message |

---

### StackedPillsReveal
**File:** `StackedPillsReveal.tsx` | **Category:** List
**Use for:** Deliverables, service components, what's included. Pills build upward.

| Prop | Type | Description |
|------|------|-------------|
| `header` | string? | Section header |
| `pills` | `{label, color?}[]` | Pill items |

---

### ParagraphReveal
**File:** `ParagraphReveal.tsx` | **Category:** Text
**Use for:** Value prop statements, explanatory text, word-by-word reveal.

| Prop | Type | Description |
|------|------|-------------|
| `header` | string? | Section header |
| `text` | string | Full paragraph text |
| `highlightPhrases` | string[]? | Phrases to color green |

---

### AIPulseIcon
**File:** `AIPulseIcon.tsx` | **Category:** Conceptual / AI
**Use for:** AI capabilities reveal, automation concept, "the AI is working" moments.

| Prop | Type | Description |
|------|------|-------------|
| `label` | string? | e.g. 'AI ACTIVE' |
| `subtext` | string? | Small status text |
| `color` | string? | Default: green |
| `size` | 'small'\|'medium'\|'large'? | Default: large |

---

### SequentialPillBuild
**File:** `SequentialPillBuild.tsx` | **Category:** List
**Use for:** Agenda, feature previews, staggered slide-in pill list.

| Prop | Type | Description |
|------|------|-------------|
| `header` | string? | e.g. 'IN THIS VIDEO:' |
| `items` | `{label, icon?}[]` | Pill items with optional emoji |
| `accentColor` | string? | Default: green |

---

### GlassmorphismCard
**File:** `GlassmorphismCard.tsx` | **Category:** Feature / Credential
**Use for:** 2×2 feature grid, glassmorphism panels, capability overview cards.

---

### FullscreenTitleCard
**File:** `FullscreenTitleCard.tsx` | **Category:** Section Header
**Use for:** Section openers, bold statements with animated underline, chapter titles.

| Prop | Type | Description |
|------|------|-------------|
| `backgroundImageSrc` | string? | AI image as background |

---

### GlowingIconPop
**File:** `GlowingIconPop.tsx` | **Category:** Brand / Tool
**Use for:** Brand/tool icon pops — simpler than IconPopoverBubble, icon only with glow ring.
Position to `FACE_LAYOUT.safeSide`.

---

### CaptionStyle
**File:** `CaptionStyle.tsx` | **Category:** Caption
**Use for:** ALL-CAPS key statement captions (2-3 word spring pop-in). AIF Academy style.

---

### CTAButton
**File:** `CTAButton.tsx` | **Category:** CTA
**Use for:** Final CTA with animated button, pulse glow, spring entrance.

---

### GlitchTransition
**File:** `GlitchTransition.tsx` | **Category:** Transition
**Use for:** RGB channel split glitch effect between scenes.

---

### WhoIsThisFor
**File:** `WhoIsThisFor.tsx` | **Category:** Qualification
**Use for:** Audience qualification list with typewriter reveal.

---

### TechGridBackground
**File:** `TechGridBackground.tsx` | **Category:** Background
**Use for:** Base layer animated grid — used behind other MGs automatically.
Not used as a standalone cue.

---

### ZoomCutDemo
**File:** `ZoomCutDemo.tsx` | **Category:** Reference
**Use for:** Reference for zoom-cut timing implementation. Not used as MG.

---

## Density Check

After storyboarding, verify:
- Minimum 4 MG cues per minute (total cues ÷ runtime in minutes ≥ 4.0)
- No 8-second window with zero overlay cues
- First 60 seconds: overlay every 3-4 seconds
- Image B-roll counts toward density (each `AIBrollImage` = 1 visual event)

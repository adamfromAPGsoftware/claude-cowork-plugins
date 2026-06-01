# AI B-Roll Image Generation

**Skill:** `[GI] Generate B-Roll Images`

Generates contextually relevant images using Gemini (Nano Banana Pro) via `scripts/generate-broll-image.py`. Images are used in two ways in Remotion VSL compositions:

1. **Standalone B-roll** — full-screen via `AIBrollImage` component (2-3s, Ken Burns zoom)
2. **MG background** — AI image behind text via `backgroundImageSrc` prop on supported components

---

## When to Use Image B-Roll vs Text MGs

| Moment Type | Use Image B-Roll | Use Text MG |
|-------------|-----------------|-------------|
| Concept is abstract but visual (chaos, stress, overwhelm) | ✓ Image | |
| Emotion drives the moment (relief, excitement, despair) | ✓ Image | |
| Metaphor ("drowning in paperwork", "light at end of tunnel") | ✓ Image | |
| Before/after human state | ✓ Image | |
| Quantitative data (stats, percentages, numbers) | | ✓ Text MG |
| Sequential steps or lists | | ✓ Text MG |
| Brand/tool reveal | | ✓ Text MG (GlowingIconPop) |
| Social proof testimonial | Use image as BG for ProofQuote | Both |

**Rule of thumb:** If you can *feel* the moment more than *understand* it, use image B-roll.

---

## Concept Extraction from Transcript

When storyboarding a VSL, scan each section for "show don't tell" moments:

1. **Pain state moments** — speaker describes a problem ("you're spending 3 days on something AI can do in 10 minutes")
   → Generate: frustrated person at computer, chaotic desk, person looking stressed

2. **Transformation moments** — speaker reveals the solution/outcome
   → Generate: calm productive workspace, person smiling at clean dashboard, team collaborating efficiently

3. **Conceptual metaphors** — abstract comparisons ("like having 10 assistants that never sleep")
   → Generate: AI robots working in parallel, person relaxed while systems run automatically

4. **Credibility moments** — results, client work, achievements
   → Generate: (with Adam) confident presentation, success-state imagery

5. **Emotional peaks** — moments where the emotional register is highest
   → These are your best candidates for AI-generated backgrounds behind text MGs

---

## Prompt Engineering Guide

### Structure: `[style prefix] + [scene description] + [technical constraints]`

The script injects style prefixes automatically — your `--concept` is the scene description.

### Best practices

**Be specific about emotional state:**
```
# Weak
"person at work"

# Strong
"person overwhelmed and stressed at a cluttered desk covered in sticky notes, coffee cups, and scattered papers, late at night, harsh overhead lighting, exhausted expression"
```

**Use cinematic language:**
```
"close-up of hands typing frantically on a keyboard while a pile of printed reports stacks up in the background, shallow depth of field, documentary style"
```

**For metaphors, commit to the visual:**
```
"multiple robotic arms working simultaneously on different computer screens in a clean modern office, each screen showing a different AI task, timelapse feel, green ambient lighting"
```

**With Adam (`--include-adam`):**
```
"confident professional standing in front of a large screen showing AI dashboard analytics, arms crossed, slight smile, clean modern office, dramatic lighting from screen glow"
```

### Style selection guide

| Style | Best for |
|-------|----------|
| `photorealistic` | People, offices, real-world scenes, emotional moments |
| `cinematic` | Dramatic reveals, transformation moments, before/after |
| `illustration` | Abstract concepts, AI/tech metaphors, future-state visuals |

---

## Component Usage

### Standalone B-roll (`AIBrollImage`)

Full-screen, replaces speaker for 2-3 seconds:

```typescript
// In overlays.ts
{ startSec: 14.2, durationSec: 3.0, component: 'AIBrollImage',
  props: { imageSrc: staticFile('broll/bottleneck.png'), caption: 'THE OLD WAY' } }

{ startSec: 38.0, durationSec: 2.5, component: 'AIBrollImage',
  props: { imageSrc: staticFile('broll/transformation.png') } }
```

**Props:**
| Prop | Type | Description |
|------|------|-------------|
| `imageSrc` | string | `staticFile('broll/filename.png')` |
| `caption` | string? | Optional ALL-CAPS label at bottom |
| `durationInFrames` | number? | Default: 90 (3s at 30fps) |

### MG background (`backgroundImageSrc`)

Supported components: `BoldStatement`, `ProofQuote`, `ProblemAgitateCard`, `ChecklistReveal`, `TransformationArrow`, `ComparisonTable`, `FullscreenTitleCard`, `CinematicReveal`, `BeforeAfterSplit`

```typescript
// In overlays.ts — BoldStatement with AI image background
{ startSec: 22.5, durationSec: 4.0, component: 'BoldStatement',
  props: {
    line1: 'WHAT CHANGED',
    line2: 'IS AI.',
    highlightWord: 'AI',
    backgroundImageSrc: staticFile('broll/transformation-bg.png'),
  } }

// ProofQuote with happy-client background
{ startSec: 55.0, durationSec: 5.0, component: 'ProofQuote',
  props: {
    quote: "We cut manual work by 80%. It's unreal.",
    name: 'James T., Agency Director',
    result: '40 hrs/month saved',
    backgroundImageSrc: staticFile('broll/happy-office.png'),
  } }
```

---

## Workflow: Transcript → Images → Remotion

```
1. Storyboard VSL — identify image B-roll moments
2. For each moment:
   a. Write concept description
   b. Run generate-broll-image.py
   c. Review output, regenerate if needed
3. Copy PNGs to remotion/public/broll/
4. Reference via staticFile('broll/filename.png') in overlays.ts
5. Component map includes AIBrollImage — no extra Root.tsx changes needed
```

### Batch generation example

```bash
# Pain state moment
python3 scripts/generate-broll-image.py \
  --concept "agency owner stressed at a chaotic desk, late at night, multiple monitors showing overflowing tasks" \
  --style photorealistic \
  --output-dir clients/acme/video/vsl/remotion/public/broll/ \
  --filename pain-state.png

# Transformation moment with Adam
python3 scripts/generate-broll-image.py \
  --concept "confident consultant presenting AI results on a large screen, clean boardroom, impressed audience" \
  --style photorealistic \
  --include-adam \
  --output-dir clients/acme/video/vsl/remotion/public/broll/ \
  --filename adam-presenting.png

# AI concept illustration
python3 scripts/generate-broll-image.py \
  --concept "AI agents represented as glowing nodes in a network, automating tasks shown as flowing data" \
  --style illustration \
  --output-dir clients/acme/video/vsl/remotion/public/broll/ \
  --filename ai-network.png

# Cinematic background for BoldStatement MG
python3 scripts/generate-broll-image.py \
  --concept "single spotlight beam in a dark room illuminating an empty desk, dramatic shadows" \
  --style cinematic \
  --output-dir clients/acme/video/vsl/remotion/public/broll/ \
  --filename cinematic-spotlight.png
```

---

## Reference Photo Path

Adam's reference photos: `/_bmad/ccs/data/reference-photos/`
- `adam-hero-front.jpg` — front-facing (always loaded first)
- `adam-3quarter-left.jpg`, `adam-3quarter-right.jpg`
- `adam-smiling.jpg`, `adam-talking.jpg`

Always include `--include-adam` when the scene should feature Adam specifically.
Omit for generic people, abstract concepts, or environments.

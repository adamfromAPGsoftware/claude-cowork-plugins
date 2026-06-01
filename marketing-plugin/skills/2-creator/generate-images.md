---
name: generate-images
description: Generate scroll-stopping Meta ad images via Higgsfield MCP (Nano Banana / Soul models) using natural-language creative-director briefs
menu-code: GI
---

# Generate Images

Produce Meta ad images for angles using **Nano Banana** or **Soul** models via Higgsfield MCP `generate_image`.

## Core Philosophy

**Nano Banana is a *thinking* model — brief it like a creative director, not a search engine.**

Three non-negotiable principles:

1. **Narrative paragraphs beat keyword lists.** Google's official guide says it plainly: *"Describe the scene, don't list keywords."* A good prompt reads like a short director's brief — 1–2 natural paragraphs plus a few targeted constraint lines. Tag-soup (`4k, masterpiece, trending, ultra-detailed`) is obsolete and actively hurts output quality.

2. **Inspiration = energy reference, never a blueprint.** The model will copy inspiration wholesale if you let it. Use inspiration ONLY for entry point, emotional register, and compositional style. Everything else — subject, text, brand elements — comes from OUR brief.

3. **Edit, don't re-roll.** If a generation is 70%+ right, feed it back with a targeted edit ("same composition, larger headline, deep navy background") instead of starting over. The model is SOTA at conversational editing and this is massively cheaper and more consistent than rerolling.

## The 3-Second Rule — Designed Into Every Prompt

Every Meta image ad must work across three scroll windows. Build each prompt to hit all three:

| Window | User action | What the prompt must deliver |
|--------|-------------|------------------------------|
| **0.0–0.5s** | Visual recognition | Bold contrast vs Meta's white/blue UI chrome. Single dominant shape or focal anchor. |
| **0.5–1.5s** | Pattern interrupt | Unexpected element, visual tension, curiosity gap — something the feed doesn't already contain. |
| **1.5–3.0s** | Value prop lands | Short anchor text OR instant message legibility. A stranger should grasp what we sell in 1 second. |

If the prompt doesn't consciously target all three windows, it's incomplete.

## Path Resolution

Resolve `{creative_path}` using SKILL.md path resolution rules:
- **Campaign mode:** `data/campaigns/{campaign_id}/creatives/{batch_id}/`
- **Standalone mode:** `data/creatives/standalone/{batch_id}/`

## Process

1. **Load creative data** — Read `marketing-plugin/data/campaigns/{active_campaign_id}/creative.json`. Find the current batch (most recent) or ask the user which batch to use.

1b. **Check creative_brief** — Read `marketing-plugin/data/campaigns/{active_campaign_id}/campaign.json`. If `creatives.creative_brief` exists, display the production target before angle selection:

```
Creative Brief (from Campaign Strategy — ${daily_budget}/day, {budget_tier} tier):
  Prescribed images: {total_prescribed_images} ({prescribed_angles} angles × {images_per_angle}, {primary_aspect} Feed)
  Generated so far:  {count of existing 3:4 images across all angles in current batch}
  Remaining:         {total_prescribed_images - generated_count}
  Format split:      {format_split}
  Refresh cadence:   every {refresh_cadence_days} days
```

If `creative_brief` is absent (campaign pre-dates this update), skip this step silently — do not block.

2. **Select angles** — Show the user the angles in the batch. Ask: *"Generate images for all angles, or select specific ones? (default: all)"*

3. **Load references** — Read before writing any prompt:
   - `marketing-plugin/references/image-prompt-templates.md` — 8 narrative templates
   - `context/brand/brand-voice.md` — hex palette, ICP language, proof points

4. **For each selected angle**, build the prompt using the 5-step construction below, run the Concept Review Gate, get user approval, then generate.

---

## Prompt Construction — 5 Steps

### Step 1 — Message-first brief

Write one sentence before touching inspiration:

> *"What must this image communicate in 1 second to someone scrolling past?"*

This is the creative brief. Every element in the final prompt must serve this sentence. Write it down.

### Step 2 — Template selection

Pick the template from `image-prompt-templates.md` that best fits the angle:

| Angle type | Template |
|------------|----------|
| Cost comparison, before/after numbers | Before-After or Data/Stats |
| Bold claim, guarantee, speed stat | Bold Graphic |
| Trust, testimonial, results | Social Proof |
| Problem hook, pain point | Pain Point |
| Founder / real person energy | UGC Style |
| Product / dashboard / tool showcase | Product Hero |
| "Imagine your life with this" | Lifestyle |

**Batch diversity matters.** Meta's Andromeda algorithm treats creative as the primary targeting signal — don't run a batch where every angle uses the same template. Mix composition styles across the batch so the algorithm gets signal variety.

### Step 3 — Compositional extraction from inspiration (3 questions only)

Look at the inspiration image(s). Answer these three questions. These are the ONLY things that transfer from the inspiration:

1. **Entry point** — Where does the eye hit first? *(e.g., "large centred number", "face mid-frame", "bold left-aligned headline")*
2. **Emotional register** — What feeling does the layout create? *(e.g., "calm authority", "urgent contrast", "curiosity gap", "warm nostalgia")*
3. **Composition style** — What structural grid does it use? *(e.g., "centred hierarchy", "asymmetric left-aligned", "card-in-frame", "single-statement minimal", "split comparison")*

These three answers become a single guidance line in Step 5. **Nothing else from the inspiration transfers.**

### Step 4 — Aspect ratio selection

Pick based on placement, not habit:

| Placement | Aspect | When to use |
|-----------|--------|-------------|
| **Feed (primary)** | **4:5** (1080×1350) | **Default for cold traffic.** Outperforms 1:1 by ~15% CTR in Feed placements. Start here. |
| **Feed (safe universal)** | **1:1** (1080×1080) | Use when unsure — works on every placement without masking. Preferred if composition is symmetric. |
| Stories / Reels | 9:16 | Full-bleed immersive only. Reserve top ~14% and bottom ~14% as UI safe zones. |
| Right-column / in-stream | 1.91:1 | Landscape placements. Less common. Script generates at 16:9 then crops. |

**Never generate at 3:4.** Meta's maximum portrait ratio for mobile News Feed is 4:5. Anything taller (including 3:4) will be masked/cropped with a grey bar on mobile feed and will trigger a warning in Ads Manager. 3:4 is not a valid Meta ad format.

Default to **4:5** unless the angle explicitly targets Stories/Reels. When in doubt, use **1:1** — it never gets masked.

### Step 5 — Write the prompt as a natural-language director's brief

**Do NOT use labelled blocks (`SUBJECT:`, `COMPOSITION:`, etc.).** Write a short paragraph that weaves the SCALD elements together naturally (Subject, Context, Aesthetics, Layout, Directive), followed by a few targeted constraint lines.

**Skeleton:**

```
[One tight paragraph — 3 to 5 sentences — describing who or what is in the frame,
what they're doing, where they are, the mood and photographic style, and the feeling
the image should evoke. Written as prose, not a form.]

Camera and lighting: [shot type, lens, lighting direction, depth of field].

Colour palette: [specific hex codes from brand-guidelines.md — always anchor on
#1B2A4A deep navy or #3B82F6 electric blue unless the angle explicitly calls for
a different base. Name 2–3 colours max.]

Text rendering: [EITHER the exact quoted string in double quotes with font style,
weight, colour, and position — OR the explicit reservation line:
"No rendered text in the image — clean negative space reserved in the [top third /
centre / bottom third] for a post-production headline overlay added in Meta Ads Manager."]

Reference images: Image A is the logo — reproduce the exact gear mark at [top-left /
top-right / bottom-left / bottom-right], unchanged, no effects. Image B is an inspiration
reference — use it ONLY for [entry point / emotional register / composition style from Step 3]
and do NOT copy its specific elements, text, or layout.

Eye path: [first visual hit → second → third].

Aspect ratio: [4:5 | 1:1 | 9:16 | 1.91:1]. Professional commercial advertising quality.
```

**Worked example** (Data/Stats angle, 4:5, no rendered text):

```
A confident Australian business owner in her early 40s stands at a tidy kitchen
workbench beside her laptop, arms loosely folded, the faintest smile of quiet
relief on her face. The scene feels like a Tuesday morning after the work got
done itself — calm, grounded, real. Morning light falls from a window out of
frame, warm but not golden-hour cliché. Single focal point on her face, clean
background, nothing fighting for attention.

Camera and lighting: medium-close shot on 50mm at f/2.0, soft directional key
light from camera-left, subtle fill, shallow depth of field so the background
falls gently out of focus.

Colour palette: deep navy #1B2A4A in the background wall tones, warm neutral
skin tones, a single electric blue #3B82F6 accent on her laptop screen glow.

Text rendering: no rendered text in the image — clean negative space reserved
in the top third for a post-production headline overlay added in Meta Ads Manager.

Reference images: Image A is the logo — reproduce the exact gear mark in
the bottom-right corner, unchanged, no effects. Image B is an inspiration
reference — use it ONLY for calm-authority emotional register and single-subject
compositional hierarchy, and do NOT copy its specific elements, text, or layout.

Eye path: her face and eyes first → the laptop screen glow → the reserved headline
zone above.

Aspect ratio: 4:5. Professional commercial advertising quality.
```

---

## Text Rendering Rules

Nano Banana is SOTA at text rendering — but only when you prompt it correctly.

**When to render text in the image:**
- The value prop IS a number or short stat ("25 HRS", "$117K", "312 DAYS")
- A comparison only works visually (strike-through price next to new price)
- A badge or tag ≤8 characters ("WINNING", "OWNED", "LIVE")

**When NOT to render text:**
- The message needs a full sentence or phrase → reserve space, add in Ads Manager
- Any headline longer than 8 characters → same

**How to prompt rendered text:**
- Put the exact string in **double quotes**
- Describe the font in plain English: *bold condensed sans-serif*, *heavy geometric*, *ultra-thin modern serif*, *hand-lettered brush*
- Specify weight, colour (hex), and position: *"the anchor text "25 HRS" in a heavy geometric sans-serif, pure white #FFFFFF, centred in the top third, occupying roughly 25% of the frame width"*
- Max 8 characters per rendered element
- Never ask for multiple text elements unless each is ≤8 chars and the layout genuinely has space

**How to prompt no-text (reserving space):**
- Always use the explicit positive reservation line. Do NOT say "no text" alone — the model needs to know the space is *reserved*, not empty:
  > `No rendered text in the image — clean negative space reserved in the [top third / centre / bottom third] for a post-production headline overlay added in Meta Ads Manager.`

---

## Reference Image Role Labelling

This is the #1 fix for inspiration-copy failures. Pass reference images via Higgsfield MCP's `reference_images` array. Label them by role in the prompt so the model disambiguates.

**In the prompt, always name them explicitly:**
- `Image A` = logo reference → *"reproduce the exact gear mark, unchanged, no effects"*
- `Image B` = inspiration reference → *"use ONLY for [energy/composition/colour temperature] — do not copy elements, text, or layout"*

If there's no inspiration for an angle, omit it from the `reference_images` array and omit the Image B clause from the prompt.

---

## Positive Constraints Only

Nano Banana is a thinking model — negative lists (`no cars, no text, no clutter, no competitors`) confuse it. Describe the desired state **positively**:

| Instead of... | Write... |
|---------------|----------|
| "no clutter" | "single focal point, generous negative space" |
| "no competitors" | *(don't mention competitors at all)* |
| "no text" | *(use the explicit reservation line above)* |
| "no fake lighting" | "soft natural daylight from camera-left" |
| "not too busy" | "three elements maximum, strong hierarchy" |

---

## Iterative Refinement — Edit, Don't Re-roll

If a generated image is 70%+ right, **do not regenerate from scratch.** Build a targeted edit prompt and pass the previous output as an additional reference image in the `reference_images` array.

**Iterative refinement call:**
```
Call Higgsfield MCP → generate_image
  model: nano-banana
  prompt: Using the previous generation as the base (Image C), keep the exact composition,
          subject, and lighting. Change ONLY the background to deep navy #1B2A4A and
          enlarge the anchor text "25 HRS" by roughly 30%. Everything else stays.
  reference_images: [
    {plugin_root}/data/reference-images/apg-logo-dark.png,
    {inspiration_ad.local_path},
    {creative_path}/{angle_id}-4x5.png
  ]
  aspect_ratio: 4:5
  output: save to {creative_path}/{angle_id}-4x5-v2.png
```

Higgsfield MCP handles edit-mode generation when the previous output is passed as a reference image. Rerolling burns budget and consistency — edit whenever possible.

---

## Concept Review Gate

Before generating, verify the prompt passes all 10 checks:

1. **3-second test** — Does 0–0.5s have a bold visual anchor that contrasts with Meta's white/blue UI chrome?
2. **Message clarity** — Would a stranger understand what we sell in 1 second?
3. **Narrative format** — Is the prompt written as natural-language prose, not labelled blocks or keyword lists?
4. **Text decision is explicit** — Exact quoted string + font direction, OR the positive reservation line?
5. **Reference roles labelled** — Are Image A (logo) and Image B (inspiration) called out by role with their constraints?
6. **Composition is original** — Does the prompt describe OUR layout, with inspiration referenced only for energy?
7. **Colour palette anchored** — At least one hex code from `brand-guidelines.md` explicit in the prompt?
8. **Placement-appropriate aspect** — 4:5 for Feed, 9:16 for Stories/Reels, matching the angle's target placement?
9. **Positive constraints only** — No "no X, no Y, no Z" lists anywhere in the prompt?
10. **No filler** — Does every sentence serve the one-sentence brief from Step 1? Prompt stays under ~300 words?

**Present the reviewed prompt to the user before generating. Wait for approval or refinement.**

---

## Generating the Image

```
Call Higgsfield MCP → generate_image
  model: nano-banana  (or soul for lifestyle/character angles)
  prompt: {approved prompt from review gate}
  reference_images: [
    {plugin_root}/data/reference-images/apg-logo-dark.png,   (always include as Image A)
    {inspiration_ad.local_path}                               (include as Image B if available)
  ]
  aspect_ratio: 4:5  (or 1:1, 9:16, 1.91:1 per Step 4)
  output: save to {creative_path}/{angle_id}-4x5.png
```

**Model selection:**
- `nano-banana` — default for all ad image generation (Nano Banana Pro). Strong at text rendering, composition, brand reference.
- `soul` — for lifestyle and character-first angles where cinematic quality matters more than text accuracy.

**Iterative refinement** — Pass the previous output as an additional reference image and describe only what to change. Higgsfield MCP handles edit-mode generation. Same iterative refinement workflow as above — don't re-roll if 70%+ right.

---

## Post-Generation Vision Gate

After generation, evaluate each image:

1. **Message at 1 second** — Does it communicate the angle's message without context?
2. **Text fidelity** — Does any rendered text match the exact quoted string from the prompt? (If garbled, re-edit with the text element enlarged or repositioned.)
3. **Thumb-test** — Shrunk to 120px wide, is the message still readable? If not, the focal anchor is too small.
4. **Originality** — Does it look like an original ad, not a copy of the inspiration?
5. **Logo accuracy** — Is the gear mark (Image A) reproduced cleanly, not merged with other elements?
6. **Colour fidelity** — Do the brand hex codes come through accurately, not approximate?
7. **No AI artifacts** — No extra fingers, garbled letters, melted edges, distorted objects?
8. **Platform contrast** — Does it pop against a white/blue Feed background, not blend in?

**If any check fails:** diagnose the issue, build a targeted *edit* prompt (don't re-roll), and regenerate using the iterative refinement workflow above. Never accept images with garbled text or obvious inspiration-copy artefacts.

---

## Update creative.json

After generation, update the angle in `data/campaigns/{active_campaign_id}/creative.json`:

```json
{
  "images": [
    {
      "format": "4:5",
      "path": "{creative_path}/{angle_id}-4x5.png",
      "prompt": "{brief summary of prompt — not full text}",
      "template": "{template name used}"
    }
  ],
  "status": "images_generated"
}
```

Update `meta.last_generation` and `meta.total_creatives`.

---

## Report

```
Image Generation Complete — Batch: {batch_id}

| Angle | Aspect | Template | Vision Check | Status |
|-------|--------|----------|--------------|--------|
| {name} | 4:5 | {template} | ✓ message clear, text clean | images_generated |
| ...    |

Total images generated: {count}
Output directory: {creative_path}/

Next: Run [GV] to generate videos, or [PC] to package for upload.
```

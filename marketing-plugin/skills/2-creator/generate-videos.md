---
name: generate-videos
description: Generate AI UGC ad videos — any type (product, lifestyle, testimonial, before/after) — via Higgsfield MCP (Nano Banana, Kling 3.0, Veo 3.1, Seedance 2.0), with Hyperframes end screen and background music via fal-ai MCP. Supports start-frame image-to-video pipeline.
menu-code: GV
---

# Generate Videos

Produce AI UGC ad videos for angles using Higgsfield MCP (actor/image and video generation) and fal-ai MCP (background music). No ElevenLabs account required.

Supports two generation paths:
- **UGC Pipeline** (DEFAULT): Question-based intake → actor gen → optional product placement → Veo i2v → end screen → music
- **Scene Prompt Pipeline**: For non-UGC content (animated graphics, cinematic B-roll, extended multi-scene). Kept for backwards compatibility.

## Path Resolution

Video assets live in a **separate `ai-ugc/` directory**, not in `creatives/`. This keeps AI-generated UGC video ad assets (actor images, raw clips, end screens, music) cleanly separated from image ad creatives and any real filmed footage.

Resolve `{video_path}` as:
- **Campaign mode:** `data/campaigns/{campaign_id}/ai-ugc/{batch_id}/`
- **Standalone mode:** `data/ai-ugc/standalone/{batch_id}/`

Each angle gets its own subdirectory within the batch:
```
ai-ugc/{batch_id}/
├── {angle_id}/
│   ├── actor-1.png ... actor-4.png    (actor variants — Nano Banana)
│   ├── scenes.json                     (dialogue planning artifact — 2-scene structure)
│   ├── ugc-raw.mp4                     (raw UGC clip — Veo 3.1 via Higgsfield)
│   ├── caption-pages.json              (caption timing — generated from scenes.json dialogue)
│   ├── finisher-props.json             (Hyperframes render props)
│   ├── ugc-final.mp4                   (DELIVERED: captions + full black overlay last 1.5s)
│   └── music.wav                       (background music — ACE-Step, for [PC] packaging)
├── {angle_id}/
│   └── ...
```

**Do not store video assets in `creatives/{batch_id}/`.** That directory is for image ad creatives only ([GI] output). `ai-ugc/` is for all AI-generated UGC video ad pipeline output.

---

## Process

### Step 1: Load Data

Read `marketing-plugin/data/campaigns/{active_campaign_id}/creative.json` (campaign mode) or `marketing-plugin/data/creative-data.json` (standalone). Filter batches by campaign ID if active. Find the current batch or ask the user.

**Check creative_brief** — Read `marketing-plugin/data/campaigns/{active_campaign_id}/campaign.json`. If `creatives.creative_brief` exists, display video production target:

```
Creative Brief (${daily_budget}/day, {budget_tier}):
  Prescribed videos: {total_prescribed_videos} ({prescribed_angles} angles × {videos_per_angle})
  Generated so far:  {count of existing 9:16 videos in current batch}
  Remaining:         {remaining}
```

---

### Step 2: Build Per-Angle Actor & Environment Plan

Each angle should have its **own actor and environment** to avoid visual fatigue and match the angle's emotional register. Different angles resonate with different demographics — a cost-comparison angle might land better with a stressed business owner at a messy desk than with the same polished founder used in a credibility angle.

#### 2a: Load Script Files

Script files live at: `marketing-plugin/data/campaigns/{campaign_id}/scripts/{batch_id}/{angle_id}-gs-*.md`

Read all available script files. For each script, extract:
- `ai_video_spec.veo_dialogue` — **Preferred dialogue source for Veo generation.** Pre-trimmed to ≤40 words for 16s clips. If present, use this instead of the Teleprompter section.
- `ai_video_spec.speaker` — `founder` or `other`. Determines actor generation path in Step 5.
- `ai_video_spec.music_prompt`, `actor_demographic`, `environment` — supporting fields.

If `veo_dialogue` is absent, fall back to extracting from the Teleprompter section (existing behaviour).

#### 2b: Propose Actor/Environment Matrix

For each angle, propose the best-fit actor and environment based on:

| Factor | How it influences casting |
|--------|--------------------------|
| **Emotional register** | Anxious/frustrated → relatable everyday person. Confident/authoritative → polished founder type. |
| **Pain point** | Cost pain → office/desk setting (where invoices arrive). Control pain → living room or kitchen (personal space, "my business"). Speed pain → busy/in-motion environment. |
| **Target ICP segment** | Home services owner → casual, outdoor-adjacent. B2B founder → clean office. In-house marketer → open-plan office or co-working. |
| **Framework** | PAS → start in a pain environment, shift to relief. AIDA → aspirational setting. Social Proof → credible, professional. |

**Present the full matrix to the user for approval before generating:**

```
Actor & Environment Plan:

| # | Angle | Speaker | Actor | Environment | Why |
|---|-------|---------|-------|-------------|-----|
| 1 | {name} | founder | Founder (reference photos) | {environment} | {1-line rationale} |
| 2 | {name} | other   | {actor description} | {environment} | {1-line rationale} |
| ...

Approve all? Or adjust specific rows.
```

**Speaker classification logic:**
- **`founder`** — Dialogue is first-person from the company ("I built...", "I'm going to...", "I've done it..."), or the angle represents the company directly making claims or guarantees. The founder's identity and credibility is the message.
- **`other`** — Dialogue describes a customer's pain from their perspective ("Your agency is spending your money...") without the company claiming ownership. Relatability over authority.

**Rules:**
- The `speaker` value for each angle comes from `ai_video_spec.speaker` in the script frontmatter — check that first and only override if missing
- Founder angles always use reference photos (Step 5 founder path) — no demographic description needed in this column
- Actor descriptions for `other` angles must be detailed enough for consistent regeneration: age, gender, build, hair, facial hair, skin tone, clothing, accessories
- At least 3 distinct environments across the batch regardless of speaker split
- Environments must include lighting direction, colour temperature, and 3 fixed anchors (for Veo continuity)
- The "at least 2 distinct actors" rule is automatically satisfied whenever at least one angle is `founder` and at least one is `other`

Wait for user approval before proceeding to Step 3.

---

### Step 3: UGC Setup — Fill Remaining Gaps

After the actor/environment matrix is approved, check each angle for any missing fields. Ask only what isn't already known.

For each angle, confirm:
- **UGC type**: lifestyle / product demo / testimonial / before-after
- **Dialogue**: pull from script Teleprompter section, or ask user to paste
- **Product** (if applicable): name + image path
- **Music**: use `ai_video_spec.music_prompt` from script if present, otherwise ask

```
Per-Angle Setup — Gaps to Fill:

| # | Angle | UGC Type | Dialogue | Product | Music | Status |
|---|-------|----------|----------|---------|-------|--------|
| 1 | {name} | {type} | from script | none | from spec | ready |
| 2 | {name} | ? | from script | none | ? | needs input |
```

**Music direction suggestion** — based on the music vibe, suggest an ACE-Step tag prompt and confirm:

| Vibe | Suggested prompt |
|------|-----------------|
| Calm/focused | `acoustic ambient, soft piano, gentle strings, calm, focused, 85 BPM, [instrumental]` |
| Energetic/confident | `upbeat electronic pop, synth, driving drums, energetic, 120 BPM, [instrumental]` |
| Anxious → relieved | `cinematic ambient, building tension, hopeful resolution, strings, 95 BPM, [instrumental]` |
| Professional/authority | `corporate instrumental, clean piano, minimal percussion, confident, 100 BPM, [instrumental]` |
| Lifestyle/wellness | `indie folk, acoustic guitar, warm, nostalgic, uplifting, 90 BPM, [instrumental]` |

Wait for confirmation before proceeding.

---

### Step 4: Determine Pipeline

Based on UGC type and whether a product image is available:

| Scenario | Pipeline |
|----------|----------|
| No product | Actor gen → Actor as start frame → Veo i2v → End screen → Music |
| Product + image provided | Actor gen → Product grid → Product placement (4K) → Veo i2v → End screen → Music |
| Product + no image | Actor gen → Veo text-to-video (product described in prompt) → End screen → Music |

Display the selected pipeline to the user before executing.

### Higgsfield UGC Presets (Optional)

For angles that match one of Higgsfield's 9 curated presets, you can use the preset instead of building the full custom prompt:
- `ugc` — standard talking head UGC style
- `unboxing` — product reveal style
- `product-review` — review-style testimonial
- `hyper-motion` — high-energy kinetic style
- `tv-spot` — polished broadcast style
- `wild-card` — unexpected/pattern interrupt
- `talking-head` — lip-synced talking head (for Seedance model)
- `product-showcase` — product in environment
- `cinematic` — Cinema Studio mode

If using a preset, select it in Step 4 and pass it as `ugc_preset: {preset}` to the Higgsfield generate_video call instead of writing a full custom prompt.

---

### Step 5: Actor Generation — Nano Banana (Per-Angle)

Generate actor images **per angle** using the approved actor/environment matrix from Step 2b. Each angle gets its own generation call. The path taken depends on `speaker`.

**Model:** Nano Banana via Higgsfield MCP `generate_image`

---

#### Founder Path (`speaker = founder`)

Use the centralised founder reference photos to preserve identity. Higgsfield will generate the founder in the specified environment — same mechanism used by the Instagram carousel pipeline.

**Reference photos dir:** `{project_root}/context/brand/founder-photos/`
*(Contains 5 identity JPGs: hero-front, 3quarter-left, 3quarter-right, smiling, talking. Do NOT point at `_bmad/ccs/data/reference-photos/` — that directory contains extra files that pollute the context.)*

**Clothing per ad style — select before writing prompt:**

| Ad style / emotional register | Clothing direction |
|-------------------------------|-------------------|
| Authority / guarantee / trust | Clean black crew-neck tee or fitted black crewneck sweatshirt — no logos, no graphics. Signals quiet confidence, not trying too hard. |
| Speed / urgency / FOMO | Black crew-neck tee — casual founder energy, "I built this at my desk" authenticity. |
| Demo / social proof / credibility | Black crew-neck as seen in reference photos — authentic match to real identity. Don't dress him up beyond what he actually wears. |
| Cost / value comparison | Smart casual — quality black or charcoal crew-neck. Clean. No tie, no jacket. The point is you don't need a suit to replace an agency. |

The founder wears black crew-neck tops in all reference photos. Keep clothing in that family — clean, intentional, founder-coded. Do not introduce polo shirts, button-ups, or formal wear unless the angle explicitly calls for elevated authority and you have a clear reason.

**TARGET AESTHETIC: Raw iPhone realism, NOT studio polish.**
The goal is a photo that looks like someone just grabbed their phone and shot it in their actual environment — overhead room lights, real background clutter, slightly uneven exposure, imperfect framing. Think: plumber standing in his kitchen with an invoice on the laptop behind him, pendant light above, fridge magnets visible, dirty work shirt. That is authentic. What to avoid: soft bokeh backgrounds, perfectly positioned key lights, clean minimal environments, beauty-filter smoothness — these all read as AI/stock photography and kill trust.

**Prompt template:**
```
Create a UGC selfie ad image of the person from the reference photos. Preserve their exact facial features, bone structure, hair colour and style, skin tone, and any distinguishing features precisely — do not idealise or average.

SUBJECT: The person from the reference photos, exact identity preserved.
CLOTHING: {clothing direction for this angle — e.g. "black crew-neck t-shirt, worn-in, not fresh out of the packet"}
COMPOSITION: Waist-up portrait. Phone selfie held at arm's length, slight upward angle. 9:16 vertical frame. Slightly imperfect framing — not centred like a studio shot.
ACTION: Looking directly into the camera lens. Natural, unposed expression. The kind of look someone gives when they're about to say something real.
LOCATION: {angle_environment — real room with life in it: overhead pendant or ceiling light, visible background objects (fridge, shelves, bench, papers), slightly uneven ambient light. Include 3 specific fixed anchors for Veo continuity.}
CAMERA: iPhone front camera. No portrait mode — background is NOT blurred. Everything roughly in focus. Slightly overexposed from overhead light. Slight digital noise. No depth-of-field separation. Looks like it was taken in 10 seconds, not set up.
STYLE: Raw iPhone photo. Looks like a real person just took it. Visible pores, natural skin, no retouching, no beauty filter. Background clutter is fine — preferred. Uneven lighting is fine — preferred. This should NOT look like a professional photographer was involved in any way.
CONSTRAINTS: No text overlays. No additional people in frame. No blurred backgrounds. No studio lighting. Maintain precise identity of the person from the reference photos throughout.
```

```
Call Higgsfield MCP → generate_image
  model: nano-banana
  prompt: {prompt from template above, fully expanded with angle-specific clothing and environment}
  reference_images: [
    {project_root}/context/brand/founder-photos/hero-front.jpg,
    {project_root}/context/brand/founder-photos/3quarter-left.jpg,
    {project_root}/context/brand/founder-photos/smiling.jpg
  ]
  aspect_ratio: 9:16
  resolution: 2K
  count: 4
  output: save to {video_path}/{angle_id}/actor-{N}.png
```

**Prompting rules for founder angles (Nano Banana best practices):**
- **Raw over polished — always** — The #1 failure mode is generating studio-quality images. If a variant looks like it was professionally lit or has a blurred background, discard it. The target is: someone grabbed their phone and shot it in their actual house.
- **Scene description, not keywords** — Nano Banana responds to structured natural-language scenes. Always use the SUBJECT / COMPOSITION / ACTION / LOCATION / CAMERA / STYLE / CONSTRAINTS format above.
- **Lead with identity preservation** — State "preserve exact facial features... precisely" before anything else. The model anchors identity from the first instruction in the prompt.
- **Do NOT describe the actor's appearance** — the reference photos define identity; describing appearance overrides the reference signal with conflicting instructions.
- **LOCATION must have real-world clutter** — overhead pendant light or ceiling light (not a key light), visible background objects (fridge, bench, papers, shelves), slightly uneven exposure. Minimal/clean backgrounds produce studio-looking results.
- **NO shallow depth of field** — do not write "shallow DOF", "softly blurred background", "bokeh", or any language that implies portrait mode. iPhone front camera with no portrait mode means the background is in focus.
- **NO cinematic camera language** — do not write "24-28mm equivalent", "f/1.4", "key light from camera-left". These signal professional photography to the model and produce polished results.
- **Never use "photorealistic" or "realistic" as style labels** — describe the actual scene instead ("visible pores", "no beauty filter", "overhead light causing slight overexposure on forehead").
- **Semantic negatives work** — "No blurred backgrounds. No studio lighting. No text overlays. No additional people." — include all of these.
- **Each founder angle must have a distinct environment** so the start frames look different even though the person is the same.
- **Generate all founder angles before asking the user to pick** — present together so identity consistency across angles can be compared at once.
- **If identity drifts** across variants: the reference photos are the fix — do not adjust the identity description in the prompt, just regenerate.

---

#### Other Path (`speaker = other`)

Generate a fictional actor from a text description. No reference photos.

**TARGET AESTHETIC: Same as founder path — raw iPhone, not studio. See guidance above.**

**Prompt template:**
```
iPhone selfie, no portrait mode, background in focus. {angle_actor_description}. {angle_environment — real room with overhead light and visible background objects}. Natural skin, visible pores, no retouching. Slightly uneven lighting from overhead or ambient source. Background clutter visible and in focus — fridge, shelves, bench, papers. No blurred background. No studio lighting. No beauty filter. Looks like a real person took this in 10 seconds.
```

```
Call Higgsfield MCP → generate_image
  model: nano-banana
  prompt: {prompt from template above, fully expanded with angle-specific actor description and environment}
  aspect_ratio: 9:16
  resolution: 2K
  count: 4
  output: save to {video_path}/{angle_id}/actor-{N}.png
```

**Prompting rules (Nano Banana best practices):**
- Lead with `iPhone selfie, no portrait mode, background in focus` — this is the single most important phrase. It forces the model away from the blurred-background studio aesthetic.
- Describe the scene as a creative director would: subject → action → location → style
- **"Too clean" kills authenticity** — if the output looks polished, the prompt is wrong. Add more clutter, imperfect light, and explicit "no studio" negatives.
- **Never write "shallow DOF", "bokeh", "softly blurred", or any cinematic camera language** — these produce stock-photo results.
- Never use "photorealistic" as a style label — describe a real observed scene instead

---

This generates 4 variants (`actor-1.png` through `actor-4.png`) per angle. **Present all variants grouped by angle and let the user pick one per angle before proceeding.**

**If multiple `other` angles share the same actor** (from the Step 2b matrix), generate once and reuse — but still use different environments. The actor image includes the environment, so even a shared actor persona produces distinct start frames when the setting differs.

The selected image per angle is used as either the start frame (no product) or the base for product placement.

---

### Step 6 (Product Only): Generate 3×3 Product Grid — Nano Banana

**Only run if UGC type is "product demo" AND a product image was provided.**

The product grid generates 9 different angles of the product. This dramatically improves realism when placing the product in the actor's hand — the model can pick the best angle for the context.

```
Call Higgsfield MCP → generate_image
  model: nano-banana
  prompt: create a 3x3 grid of different angles of this product, clean white background, studio lighting, sharp focus
  reference_images: [{path_to_product_image}]
  aspect_ratio: 16:9
  resolution: 2K
  count: 1
  output: save to {video_path}/{angle_id}/product-grid.png
```

---

### Step 7 (Product Only): Product Placement — Nano Banana (image-to-image)

**Only run if product grid was generated in Step 6.**

References: actor image (selected in Step 5) + product grid (Step 6). Each reference image has ONE job — do not use more than 2.

**CRITICAL:** Generate at 4K — this image becomes the Veo start frame. Higher quality input = better video output.

**Prompt:**
```
place the {product_name} in the influencer's hand. Match the lighting of the product to the environment. The product label should be clearly visible and facing the camera.
```

```
Call Higgsfield MCP → generate_image
  model: nano-banana
  prompt: place the {product_name} in the influencer's hand. Match the lighting of the product to the environment. The product label should be clearly visible and facing the camera.
  reference_images: [
    {video_path}/{angle_id}/actor-{N}.png,
    {video_path}/{angle_id}/product-grid.png
  ]
  aspect_ratio: 9:16
  resolution: 4K
  count: 4
  output: save to {video_path}/{angle_id}/placement-{N}.png
```

Generate 4 variants and present to user — select the most realistic one with best lighting match. The selected image is the Veo start frame.

---

### Step 8: Generate UGC Video — Veo 3.1 via Higgsfield MCP

**Model:** `veo3` via Higgsfield MCP `generate_video_from_image`

**Start frame:** product-in-hand image (Step 7), OR selected actor image (Step 5 if no product)

#### Dialogue Source Resolution (run before word gate)

**Check `ai_video_spec.veo_dialogue` in the script frontmatter first.**

- If `veo_dialogue` is present → use it as the dialogue source. It is pre-trimmed to ≤40 words for a 16s clip. Skip to `duration: 16` automatically — no further trimming needed.
- If `veo_dialogue` is absent → fall back to Teleprompter extraction and run the word gate below.

> **Why scripts have `veo_dialogue`:** Full ad scripts contain 60-100+ words of dialogue designed for real on-camera filming (interleaved with motion graphics). Passing the full Teleprompter to Veo causes cutoff — the clip ends before the dialogue finishes. `veo_dialogue` is the pre-trimmed Veo-safe version. Never modify the Teleprompter section to fit Veo — it's the source of truth for real filming.

#### Dialogue Word Gate (run only when `veo_dialogue` is absent)

Veo 3.1 speaks at ~2.0-2.5 WPS — significantly slower than human speech (3.5-4.0 WPS). At the slower end (2.0 WPS), 20 words needs 10 seconds — it WILL get cut off in an 8s clip. Google Flow warns: "speech is less likely to be generated if the dialogue doesn't fit in an 8-second clip."

**The 7.5-second rule:** Dialogue must finish by 7.5 seconds. The last 0.5s is a buffer to prevent mid-word cutoff.

| Duration | Target Words | Hard Max | Words/Clip | Cost (Lite) | Use When |
|----------|-------------|----------|------------|-------------|----------|
| 8s       | **15 words** | 18 words | 15 | ~$0.40 | Short hook or single punchy beat |
| 16s      | **30 words** | 36 words | 15 per clip | ~$0.80 | Hook + body beat + CTA |

**Target** = reliable delivery at 2.0 WPS. **Hard max** = acceptable at 2.5 WPS but risks rushed delivery.

**Sentence structure for lip-sync accuracy:** Keep individual sentences to 4-7 words. Short sentences sync significantly better than long ones. Break dialogue into 2-3 punchy sentences rather than one run-on.

```
# BAD — one long sentence, 18 words:
I used to spend hours every week just doing admin work like invoices follow-ups and chasing payments.

# GOOD — three short sentences, 18 words:
I used to spend hours on admin. Invoices. Follow-ups. Chasing payments. Then I found a better way.
```

**Decision logic:**
1. Count words in the Teleprompter dialogue (excluding action descriptors)
2. ≤15 words → `duration: 8`
3. 16–30 words → `duration: 16`
4. >30 words → trim to 30 words (cut the least essential beat), use `duration: 16`
5. Never embed >36 words of dialogue — Veo will rush or cut off the speech

#### Veo Prompt Construction Rules (MUST FOLLOW)

**Image-to-video key rule:** Prompt for MOTION ONLY. The start frame already defines the character, setting, and lighting — re-describing them creates conflicting instructions and degrades output quality.

**Structure (100–150 words optimal):**
```
[Shot type + camera direction] [Subject action — what they do physically] [Dialogue with colon syntax] [Setting anchors — 3 specific fixed elements] [Audio direction]
```

**Dialogue syntax — CRITICAL:**
```
# BAD — model renders text on screen or ignores dialogue:
A woman says "I was scared to try it but this is actually really nice"

# GOOD — colon syntax, no quotation marks:
The subject says: I was scared to try it but this is actually really nice.
```

**Voice realism + pacing — ALWAYS include in every prompt:**
Veo has no API voice parameters — all voice control is prompt-driven. Include a voice descriptor with pacing instruction before the dialogue. This prevents robotic/rushed speech, random accents, and mid-clip cutoff.

```
# Voice descriptor pattern (insert before "The subject says:"):
In a voice that is clear and natural, with a {tone} tone and a neutral American accent, clearly enunciating at a calm unhurried pace, the subject says: ...

# Examples of tone descriptors: friendly, confident, warm, relaxed, enthusiastic, conversational
# For Australian-targeted ads, use "neutral American accent" (Veo handles American best; Australian produces inconsistent results)
# "clearly enunciating" prevents mumbling. "calm unhurried pace" prevents rushing.
```

**Refer to character as:** "the subject", "the woman", "she" — NOT by name.

**Duration:** 4s, 6s, 8s, or 16s. Use word gate above to pick. For 16s, Higgsfield handles Veo chaining internally — pass `duration: 16` and the full dialogue prompt. No manual 2-clip construction needed.

**16s dialogue length check — CRITICAL:**
When generating 16s videos, the dialogue MUST be >20 words. If ≤20 words, use `duration: 8` instead.

#### High-Engagement UGC Actions (use in ALL scene construction)

Research shows UGC with physical movement gets 4x higher CTR than static talking heads. Every scene MUST include at least one physical action. Never generate a static talking head.

**Scene 1 actions (hook — grab attention):**
- Walks toward camera holding product, stops at waist-up framing
- Picks up phone as if about to record, looks into lens
- Turns from looking at laptop/monitor to face camera
- Enters frame from side, settling into position mid-stride
- Stands up from chair/desk, faces camera

**Scene 2 actions (body — deliver value with movement):**
- Walks to kitchen counter, leans against it casually
- Steps outside / moves to different room (scene change)
- Picks up product and holds it toward camera
- Gestures with hands while explaining (open palm, pointing)
- Leans forward for emphasis on key claim, then relaxes back
- Nods slowly while maintaining eye contact (conviction)

**Scene transition patterns (clip 1 → clip 2):**
| Clip 1 Scene | Clip 2 Scene | Why It Works |
|---|---|---|
| Home office at desk | Kitchen with coffee | Everyday movement, relatable |
| Living room couch | Standing by window | Energy shift, natural light change |
| Workshop/garage | Walking outside | Activity → reflection |
| Seated at desk | Standing, product in hand | Authority → demonstration |
| Phone-selfie style indoor | Walking outdoor path | Most authentic UGC pattern |

**Rules:**
- Clip 2 MUST have a different environment than clip 1
- Both clips must have visible physical movement (not just talking)
- Start mid-action in clip 1 — never "hey guys" or static standing
- Micro-expressions: tie specific expressions to specific dialogue words (e.g., "slight eyebrow raise on 'everything'")

---

#### 8s Videos — Single Prompt (no scene change)

**UGC product demo prompt template:**
```
Single shot, waist-up, subject and product fully visible throughout. The subject {action from action bank above}. In a voice that is clear and natural, with a {friendly|confident|warm} tone and a neutral American accent, clearly enunciating at a calm unhurried pace, the subject says: {exact dialogue — target 15 words, max 18}. Setting: {specific room with 3 fixed anchors}. Camera: static or gentle handheld sway. Ambient audio: {room sounds}. Generate audio. No subtitles, no text on screen.
```

**Non-product testimonial prompt template:**
```
Single shot, waist-up. The subject {action from action bank above}. In a voice that is clear and natural, with a {friendly|confident|warm} tone and a neutral American accent, clearly enunciating at a calm unhurried pace, the subject says: {exact dialogue — target 15 words, max 18}. Setting: {specific environment with 3 fixed anchors}. Camera: static, slight handheld sway for authenticity. Ambient audio: {environment sounds}. Generate audio. No subtitles, no text on screen.
```

```
Call Higgsfield MCP → generate_video_from_image
  model: veo3
  image_url: {start_frame_path}
  prompt: {motion-only Veo prompt from template above}
  aspect_ratio: 9:16
  duration: 8
  output: save downloaded video to {video_path}/{angle_id}/ugc-raw.mp4
```

---

#### 16s Videos — Scenes File (dialogue planning artifact)

For 16s videos, construct a **scenes JSON file** to organise the dialogue and action plan per scene. This is a planning artifact — Higgsfield handles the actual 16s generation as a single call (Veo chaining is internal). The scenes.json structure ensures the prompt contains a complete 2-scene arc.

**Source scenes from `ai_video_spec`:** If the script frontmatter has `veo_scene_1` and `veo_scene_2`, use those directly. If not, construct two distinct scenes from the environment field — vary the room/location and the physical action.

Write scenes JSON to `{angle_dir}/scenes.json` (planning artifact only):
```json
{
  "preamble": "Waist-up framing. In a voice that is clear and natural, with a {tone} tone and a neutral American accent, clearly enunciating at a calm unhurried pace. No subtitles, no text on screen.",
  "scenes": [
    "The subject {scene_1_action}. The subject says: {dialogue_first_half — target 15 words, max 18}. Setting: {scene_1_environment with 3 anchors}. Camera: {camera_direction}. Ambient audio: {scene_1_ambient}. Generate audio.",
    "The subject {scene_2_action}. The subject says: {dialogue_second_half — target 15 words, max 18}. Setting: {scene_2_environment with 3 DIFFERENT anchors}. Camera: {camera_direction}. Ambient audio: {scene_2_ambient}. Generate audio."
  ]
}
```

Combine both scenes into a single full prompt for the Higgsfield call. Higgsfield handles Veo 3.1 chaining internally for 16s — no manual 2-clip construction needed.

```
Call Higgsfield MCP → generate_video_from_image
  model: veo3
  image_url: {start_frame_path}
  prompt: {full 16s dialogue prompt — combined scene 1 and scene 2 content, including preamble, both actions, full dialogue arc, both environments with anchors, audio direction}
  aspect_ratio: 9:16
  duration: 16
  output: save downloaded video to {video_path}/{angle_id}/ugc-raw.mp4
```

**Estimated cost:** Veo 3.1 via Higgsfield, 8s = ~$0.40 | 16s = ~$0.80

---

### Step 9: Generate Shared End Screen (Once Per Batch)

The Hyperframes overlay is baked directly into `ugc-final.mp4` — there is no separate end screen file to generate or concatenate. The overlay runs automatically after the user confirms the raw videos in Step 12.

#### 9a: Load Overlay Inputs

Read from config and campaign data:
- **Logo (light):** `data/reference-images/apg-logo-light.png` — always use the light variant (white logo on black background)
- **CTA text:** `campaign.json` → `creatives.landing_page_copy.cta_primary`
- **Accent colour:** `config.yaml` → `brand.colors.accent` (default: `#3B82F6`)
- **Highlight colour:** `config.yaml` → `brand.colors.highlight` (default: `#7DFF00`)

#### 9b: Hyperframes Overlay — deferred until Step 12 confirmation

The Hyperframes `UGCFinisher` HTML composition overlays the **last 1.5 seconds** of each `ugc-raw.mp4` with:
- Full black background fading in over the video
- logo (light) springing in from scale 0.7 → 1
- Green accent divider line
- CTA pill sliding up into position

This step runs automatically once the user confirms the raw videos are acceptable in Step 12. See Step 12b for the full render process.

**Estimated cost:** Free (local Hyperframes render)

---

### Step 10: Generate Background Music — ACE-Step via fal-ai MCP

**ACE-Step prompting rules:**
- Tag order: `Genre/Era → Mood/Emotion → Instruments → Tempo BPM → [instrumental]`
- Always include `[instrumental]` — no vocals competing with voiceover
- Generate 45s then trim to 30s to avoid hard-ending artifact at exact duration boundary
- Avoid conflicting style combinations

```
Call fal-ai MCP → mcp__fal-ai__generate_music
  prompt: {confirmed_music_prompt}
  duration: 45
  output: save downloaded WAV to {video_path}/{angle_id}/music.wav
```

**Estimated cost:** ACE-Step, 45s = ~$0.009 (essentially free)

---

### Step 11: Update creative-data.json

Add to the angle's `videos` array:

```json
{
  "format": "9:16",
  "path": "{video_path}/{angle_id}/ugc-raw.mp4",
  "end_screen_path": "{video_path}/endscreen.mp4",
  "music_path": "{video_path}/{angle_id}/music.wav",
  "actor_image_path": "{video_path}/{angle_id}/actor-{N}.png",
  "start_frame_path": "{video_path}/{angle_id}/placement.png or actor image",
  "prompt": "{Veo motion-only prompt used}",
  "duration": "{8|16}",
  "model": "veo3",
  "ugc_type": "{lifestyle|product|testimonial|before-after}",
  "speaker": "{founder|other}",
  "actor_demographic": "{actor_description — or 'Founder (reference photos)' for founder angles}",
  "music_prompt": "{ACE-Step tag string}",
  "has_product": true,
  "status": "videos_generated"
}
```

Set angle `status` to `"videos_generated"`.

---

### Step 12: Post-Generation Validation + Hyperframes Overlay

#### 12a: Review raw videos

Open each `ugc-raw.mp4` for the user and check:

1. Actor consistent from still image to video?
2. Dialogue lip-sync natural (mouth movements match words)?
3. Product position and lighting consistent throughout?
4. Background motion present (environment feels alive, not frozen)?
5. Camera movement natural for UGC style?
6. First 3 seconds grab attention?

**DO NOT auto-regenerate.** Each generation costs ~$0.55. Report any issues with specific notes on which step to re-run and what to change. User decides.

Present the review summary and ask: **"Confirm to run Hyperframes overlay on all accepted angles, or flag any for regeneration first."**

#### 12b: Hyperframes Overlay (runs automatically on confirmation)

Once the user confirms, run the [LO] Logo Overlay process on all accepted angles. This is the **default post-confirmation step** — do not skip it or wait for the user to invoke [LO] separately.

For each confirmed angle:

**Generate caption pages from scenes.json dialogue** (no transcription API needed — use the known script):

```python
# Distribute dialogue timing evenly across each scene's duration
# Scene 1: 0s → ~7.5s, Scene 2: ~8.5s → 15s
# Group into 3–4 word caption pages, 400ms minimum display
# Write to {angle_dir}/caption-pages.json
```

**Write finisher-props.json:**
```json
{
  "videoSrc": "ugc-raw.mp4",
  "logoSrc": "logo-light.png",
  "ctaText": "{cta_primary}",
  "captionPages": [ ...from caption-pages.json... ],
  "overlayStartFrame": {totalFrames - 45},
  "totalDurationFrames": {totalFrames},
  "accentColor": "{brand.colors.accent}",
  "highlightColor": "{brand.colors.highlight}"
}
```

- 8s video → totalFrames = 240, overlayStartFrame = 195
- 16s video → totalFrames = 480, overlayStartFrame = 435

**Render:**
```bash
npx hyperframes render hyperframes/ugc-overlay/ugc-finisher.html \
  --props {angle_dir}/finisher-props.json \
  --output {angle_dir}/ugc-final.mp4
```

Hyperframes template: `marketing-plugin/hyperframes/ugc-overlay/ugc-finisher.html`

Update creative.json: set `final_video_path`, `captions_applied: true`, `overlay_applied: true`, `status: "overlay_complete"` for each rendered angle.

---

### Step 13: Report

```
Video Generation Complete — Batch: {batch_id}

| Angle | UGC Type | Actor | Duration | Raw Video | Final Video |
|-------|---------|-------|----------|-----------|-------------|
| {name} | {type} | {demographic} | {8|16}s | ugc-raw.mp4 | ugc-final.mp4 |

Assets per angle:
  Actor variants:    {video_path}/{angle_id}/actor-1.png ... -4.png
  [Product grid:     {video_path}/{angle_id}/product-grid.png]
  Raw UGC video:     {video_path}/{angle_id}/ugc-raw.mp4
  Caption pages:     {video_path}/{angle_id}/caption-pages.json
  Final video:       {video_path}/{angle_id}/ugc-final.mp4  ← ready for upload
  Background music:  {video_path}/{angle_id}/music.wav      ← for [PC] packaging

Estimated cost:
  Per-angle:
    Actor gen (4 images, 2K):      ~$0.08
    Product grid (optional):       ~$0.03
    Placement (4 images, 4K):      ~$0.18
    UGC video (Veo 3.1, 8s):      ~$0.40
    UGC video (Veo 3.1, 16s):     ~$0.80  (if dialogue requires 16s)
    Background music (45s):        ~$0.009
    Hyperframes overlay:           free
    Total (8s):                    ~$0.69/angle
    Total (16s):                   ~$1.09/angle

Next step:
  → [PC] Package Creatives — compile ugc-final.mp4 + music.wav + image ads for Meta upload
```

---

## Scene Prompt Pipeline (Non-UGC Content)

For animated graphics, cinematic B-roll, or extended multi-scene content — use the original 6-layer prompt approach.

### When to use this pipeline

- **Animated graphics** (using Veo 3.1 image-to-video): existing hero shots → animated motion
- **Cinematic B-roll**: environment-only shots, product lifestyle shots without a speaking actor
- **Multi-scene sequences** (>8s, needs Veo chaining): brand awareness, documentary style

### Model selection for non-UGC

| Format | Model | Higgsfield call |
|--------|-------|-----------------|
| Animated graphics | Veo 3.1 | `generate_video_from_image`, model: veo3 |
| Cinematic B-roll | Veo 3.1 | `generate_video_from_image`, model: veo3 |
| Premium kinetic | Kling 3.0 | `generate_video_from_image`, model: kling3 |
| Talking-head lip-sync | Seedance 2.0 | `generate_video_from_image`, model: seedance |
| Text-to-video (no start frame) | Veo 3.1 | `generate_video`, model: veo3 |

### Motion patterns (from `video-prompt-templates.md`)

| Hook Type | Pattern |
|-----------|---------|
| Curiosity | Slow Reveal |
| Urgency | Quick Cuts |
| Pain Point | Static-to-Motion |
| Testimonial | Slow Zoom |
| Before-After | Split Wipe |
| Product Demo | Orbit |
| Brand/Awareness | Drift |

### 6-Layer Prompt Structure

Load `marketing-plugin/references/video-prompt-templates.md` for the full Multi-Scene UGC template and all motion patterns before constructing any prompt.

```
STYLE: [Camera/lens, film stock/grade, imperfection cues — 2-3 from Realism Boosters]

ENVIRONMENT: [Per-scene: specific setting, lighting direction/quality/colour temp, materials, 
time of day. SCREEN CONTENT: abstract visuals only — no readable text on any screen]

CHARACTER: [Full character anchor from brand-guidelines.md, verbatim, ONCE only]

ACTION & DIALOGUE:
Scene 1: [Physical action + object interaction + exact dialogue + accent/delivery + micro-expression + background motion]
Scene 2: [New environment, different action...]
Scene 3: [Final moment + CTA delivery...]

CAMERA:
Scene 1: [Framing + movement + DoF + transition to next]
Scene 2: [...]
Scene 3: [...]

AUDIO & STYLE:
[Voice specs per scene + ambient sounds per scene + music direction + mood]
```

**Quality gates for 6-layer prompts:**
- 17-point checklist in original generate-videos (legacy) applies
- Character anchor ONCE, verbatim — any change produces different person
- No readable text on screens
- Every scene has background motion + physical movement
- 300-500 word prompt length
- Explicitly specify transition types between all scene pairs

For non-UGC content using a start frame:
```
Call Higgsfield MCP → generate_video_from_image
  model: veo3  (or kling3 for premium kinetic)
  image_url: {start_frame_path}
  prompt: {full 6-layer prompt}
  aspect_ratio: 9:16
  duration: 8
  output: save downloaded video to {video_path}/{angle_id}/ugc-raw.mp4
```

For text-to-video (no start frame):
```
Call Higgsfield MCP → generate_video
  model: veo3
  prompt: {full prompt}
  aspect_ratio: 9:16
  duration: 8
  output: save to {video_path}/{angle_id}/ugc-raw.mp4
```

---

## Error Handling

- Veo 3.1 i2v via Higgsfield takes 60-180s per clip.
- ACE-Step music typically 20-60s.
- If generation fails: log error, mark angle with `"status": "failed"`, report to user with notes on what to adjust.
- If actor image doesn't look right: adjust the prompt (lighting, environment specificity) or regenerate Step 5 — don't proceed to Step 7 with a bad start frame.
- If product placement looks unrealistic: ensure product grid was generated in Step 6, not just a single product angle.
- If Veo dialogue is wrong or silent: check dialogue uses colon syntax (not quotes), audio flag is ON, dialogue is 1-2 sentences max.

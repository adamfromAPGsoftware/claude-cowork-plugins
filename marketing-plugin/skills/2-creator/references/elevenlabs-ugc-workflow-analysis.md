# ElevenLabs UGC Ad Workflow Analysis

**Source:** "How to Make Viral AI UGC Ads in 2026 (Full Workflow)" — ElevenLabs YouTube channel  
**Video ID:** `_H01wcSCEko` | **Published:** Jan 15, 2026 | **Views:** 89.9K | **Length:** 8:22  
**Relevance:** Documents the full UGC AI ad pipeline. All tools in this workflow are available in our existing stack — no ElevenLabs subscription required.

---

## Our Stack vs ElevenLabs

| ElevenLabs Tool | Our Equivalent | Where |
|-----------------|---------------|-------|
| Nano Banana Pro (image gen) | Nano Banana Pro via OpenRouter | `generate-ad-image.py` |
| Veo 3.1 (video gen) | Veo 3.1 via fal.ai | `generate-ad-video.py` |
| Kling 2.6 (motion design) | Kling 2.6 via fal.ai | `generate-ad-video.py --model kling` |
| ElevenLabs Studio (editing) | Manual / Remotion pipeline | `/video:1-video-editor` |
| ElevenLabs Music | ACE-Step via fal.ai | `generate-ad-music.py` |

**Verdict: 100% buildable with our existing stack. No ElevenLabs account needed.**

---

## The 6-Step UGC Workflow

### Step 1 — Generate AI Actor (Nano Banana Pro)

Generate the AI influencer who will appear in the ad. Key technique: the `phone, front, camera, selfie` prefix forces handheld UGC aesthetic.

```
phone, front, camera, selfie. [character description], [setting]. natural skin texture, realistic.
```

**Example prompt used in video:**
```
phone, front, camera, selfie. young woman with natural skin texture, no makeup, wearing comfortable yoga clothes, standing in a sunny white kitchen.
```

**Settings:** Aspect 9:16, Resolution 2K, generate 4 variants, select best.

---

### Step 2 — Generate 3×3 Product Grid (Nano Banana Pro) — Product ads only

The "product grid hack": generate multiple angles of the product before placing it. This dramatically improves realism when placing the product in the influencer's hand.

```
create a 3x3 grid of different angles of this product
```

**Settings:** Aspect 16:9, Resolution 2K, 1 generation (reference only — not the final asset)

**Why it works:** When Nano Banana Pro sees 9 different product angles as reference, it can correctly choose the right angle for the context and adjust lighting/shadows naturally.

---

### Step 3 — Place Product in Actor's Hand (Nano Banana Pro i2i) — Product ads only

Image-to-image generation: actor image + product grid as references.

```
place the [product_name] in the influencer's hand. Match the lighting of the product to the environment.
```

**Settings:** Aspect 9:16, Resolution **4K** (this image becomes the Veo start frame — higher quality = better video output)  
**References:** Image A = actor image (Step 1), Image B = product grid (Step 2)

**The lighting match instruction is critical** — without it, the product looks pasted in (wrong exposure/shadows).

---

### Step 4 — Generate UGC Video (Veo 3.1 i2v)

Use the product-in-hand image (Step 3) or actor image (non-product) as the start frame for Veo 3.1.

**Key principles (from official Google Veo docs):**
- When using a start frame, **prompt for motion only** — don't re-describe the character or background
- Use colon syntax for dialogue: `the subject says: [line]` — no quotation marks
- Refer to character as "the subject", "the woman", "she" — not by name
- Keep to ONE focused scene — 4/6/8s durations only

**Prompt template:**
```
UGC style video. The subject walks through [location], holding the product and speaking directly into the camera. The subject says: [dialogue line]. Handheld, slight natural sway. Ambient [location sounds].
```

**Settings:** Duration 8s, Resolution 1080p, Audio ON (Veo 3.1 generates native audio), model `veo-lite-i2v`

---

### Step 5 — Motion Design End Screen (Nano Banana Pro + Kling 2.6)

Two substeps: generate a static end screen image, then animate it.

**5a — End screen image (Nano Banana Pro):**
```
create a sleek looking product reveal motion design video clip of the [product/brand name]
```

Note: "video clip" in the prompt (even though it's generating an image) makes the result look like a video frame — cleaner motion design aesthetic.

**5b — Animate with Kling 2.6:**
```
slow motion design
```

Keep the Kling prompt minimal — the image defines the visual. Just direct the camera/motion.

**Settings:** 5s duration (sufficient for end card), silent mode OK for iteration

---

### Step 6 — Background Music (ACE-Step via fal.ai)

Generate royalty-free background music to underlay the final ad.

**Settings:** 45-60s generation (trim to 30s to avoid hard-ending artifact), `[instrumental]` tag required (no vocals competing with voiceover)

**Tag formula:** `genre, mood, primary_instrument, secondary_instrument, tempo BPM, [instrumental]`

---

## Cost Per Complete UGC Ad Variant

| Step | Operation | Cost |
|------|-----------|------|
| Actor gen | Nano Banana Pro, 4 images, 2K | ~$0.08 |
| Product grid | Nano Banana Pro, 1 image, 16:9 2K | ~$0.03 |
| Product placement | Nano Banana Pro i2i, 4 images, 4K | ~$0.18 |
| UGC video | Veo 3.1 Lite i2v, 8s, 1080p | ~$0.40 |
| End screen image | Nano Banana Pro, 1 image | ~$0.03 |
| End screen animation | Kling 2.6 t2v, 5s | ~$0.15 |
| Background music | ACE-Step, 45s | ~$0.009 |
| **Total (with product)** | | **~$0.87** |
| **Total (no product)** | | **~$0.60** |

**Scale economics:**
- 10 ad variants: ~$9
- 50 ad variants/month (5 angles × 10 batches): ~$44/month
- Human UGC creator equivalent: $100–500 per clip

---

## Programmatic Buildability

All steps are automatable via our existing scripts:

| Step | Script | Status |
|------|--------|--------|
| Actor gen | `generate-ad-image.py --prompt "phone, front, camera, selfie..." --count 4` | Requires `--count` flag (added) |
| Product grid | `generate-ad-image.py --prompt "3x3 grid..." --aspect 16:9` | Working now |
| Product placement | `generate-ad-image.py --ref-dir {dir_with_actor_and_grid} --count 4 --resolution 4K` | Requires `--resolution` flag (added) |
| UGC video | `generate-ad-video.py --start-frame {product_image} --model veo --tier lite` | Requires `--start-frame` for Veo (added) |
| End screen image | `generate-ad-image.py --prompt "slow motion design..."` | Working now |
| End screen anim | `generate-ad-video.py --model kling --image {end_screen}` | Working now |
| Background music | `generate-ad-music.py --prompt "..." --duration 45` | New script (added) |

**ElevenLabs Flows API** (visual pipeline builder): Currently waitlisted at `elevenlabs.io/flows-api-access-waitlist`. Not yet available, but when released would allow building the full pipeline as a single API call. Our fal.ai approach achieves the same result now.

---

## Prompting Best Practices by Tool

### Nano Banana Pro (Image Generation)

**Official Google 6-part formula:** Subject → Composition → Action → Location → Style → Edit instructions

Brief it like a creative director — descriptive paragraphs, not keyword lists.

**For UGC/selfie generation:**
- Always prefix with: `phone, front, camera, selfie`
- For realism: describe the scene first, then camera/lighting, then add imperfection cues last
- "Too clean" kills authenticity — add: `natural skin texture, slight lens softness`
- Never use "photorealistic" as a style label — describe the actual scene instead

**For character consistency:**
- Character anchor written ONCE and referenced across all generations
- Each reference image gets ONE job: Image A = subject identity, Image B = product reference
- Max 2–3 references (more creates competing signals and degrades output)
- ANY change to the character description produces a different-looking person

**For product placement (i2i):**
- Reference: actor image + 3×3 product grid (never single-angle product photo)
- Always include: `Match the lighting of the product to the environment`
- Generate at 4K — this image is the Veo start frame, quality directly affects video output
- "One layer at a time" editing rule — change one element per turn, verify before next edit

---

### Veo 3.1 (Image-to-Video)

**Official Google best practices (Vertex AI docs):**

1. Use a high-quality 4K start frame — it's the first frame of your film
2. **Prompt for motion ONLY** — never re-describe character/background (creates conflicting instructions)
3. Refer to character as "the subject", "the woman", "she" — not by name
4. Direct three movement types: Camera Motion + Subject Animation + Environmental Animation

**Dialogue syntax — CRITICAL:**
```
# BAD — model renders text on screen:
A woman says "Have you heard of 11 Labs?"

# GOOD — colon syntax, no quotes:
The subject says: Have you heard of 11 Labs?
```

**5-part Veo prompt structure (100–150 words optimal):**
```
[Shot type + camera] [Subject action] [Dialogue with colon syntax] [Setting + 3 fixed environment anchors] [Style + audio direction]
```

**UGC product demo rubric (from Veo 3.1 10-point self-check):**
```
Composition: single shot, waist-up, subject and product fully visible, product label facing camera.
Camera: static OR gentle handheld sway.
Setting: [specific room] with [3 fixed anchors, e.g., "white countertop, window light from left, plants in background"].
Continuity: subject position and product orientation must not change.
Action: subject walks toward camera holding product, then speaks directly into lens.
Audio: ambient [room sounds], the subject says: [exact dialogue line].
```

**Duration:** 4s, 6s, or 8s ONLY — one focused moment per clip, no chaining multiple story beats

---

### Kling 2.6 (Motion Design End Screens)

Think like a director. For text-to-video (not motion control):

**Prompt structure:** Scene + Object + Action + Camera + Audio

**For motion design end screens (product reveal):**
- Keep prompt minimal — the image defines the visual
- Focus entirely on: camera movement, lighting, atmosphere
- Best phrases: `slow motion design`, `cinematic product reveal`, `product floating in space`
- Negative prompts: `no text on screen, no camera shake, no fast cuts`
- Duration: 5s (sufficient for end card, cheaper)
- Always prototype in silent mode first, then enable audio for final render

**Key rules:**
- 1 main action per clip — 5–10s can't support multiple story beats
- Over-describing motion creates conflicting signals → choppy output
- For lip-sync: 1–2 sentences max, add `speaks slowly and clearly`

---

### ACE-Step (Background Music via fal.ai)

**Two inputs:** Style tags (comma-separated) + optional structured lyrics

**Tag order:** `Genre/Era, Mood/Emotion, Instruments, Tempo BPM, Texture, [instrumental]`

**Always use `[instrumental]` for ad background music** — vocals compete with voiceover.

**Proven tag formulas by ad emotional tone:**

| Ad Tone | Prompt |
|---------|--------|
| Calm/focused | `acoustic ambient, soft piano, gentle strings, calm, focused, 85 BPM, [instrumental]` |
| Energetic/confident | `upbeat electronic pop, synth, driving drums, energetic, 120 BPM, [instrumental]` |
| Anxious → relieved | `cinematic ambient, building tension, hopeful resolution, strings, 95 BPM, [instrumental]` |
| Professional/authority | `corporate instrumental, clean piano, minimal percussion, confident, 100 BPM, [instrumental]` |
| Lifestyle/wellness | `indie folk, acoustic guitar, warm, nostalgic, uplifting, 90 BPM, [instrumental]` |

**Rules:**
- Generate 45–60s then trim to 30s → avoids hard-ending artifact at exact duration
- Avoid conflicting style combinations (e.g. classical + hardcore metal → degraded output)
- `[instrumental]` with no lyrics = cleanest background result

---

## What's New vs What We Already Had

| Technique | Status |
|-----------|--------|
| `phone, front, camera, selfie` UGC prompt prefix | **NEW** — not in existing generate-videos.md |
| 3×3 product grid for better hand placement | **NEW** |
| Image-as-start-frame for Veo 3.1 (i2v) | **NEW** — existing script only supported Kling i2v |
| Kling 2.6 for motion design (not just animated graphics) | **NEW** — existing used Kling 3.0 for graphics |
| ACE-Step background music generation | **NEW** |
| Any-type UGC (lifestyle, testimonial, product, before/after) | **NEW** — existing was product-focused |
| Veo motion-only prompting for i2v | **NEW** — existing used 6-layer full-description prompt |
| Colon dialogue syntax for Veo | **NEW** — critical for correct dialogue rendering |

---
name: generate-scripts
description: Generate 15s AI video ad scripts in multiple styles (UGC, street interview, before/after, comparison, social proof montage) from batch angles for Meta ad placements via Seedance 2.0
menu-code: GS
---

# Generate Scripts

Generate AI video ad scripts for Meta Reels/Stories — 15-second multi-style ads produced via Seedance 2.0 (CDANCE). These are NOT filmed by the founder. Each script defines a video style, competitor-sourced actor casting, and tight dialogue for a 15-second AI-rendered ad.

Actor style, setting, lighting, and energy are sourced directly from competitor creative intelligence — from videos already performing in the market. Scripts feed into [GV] Generate Videos for Seedance 2.0 rendering and then [PC] to package.

## Why AI Video Scripts

Meta 2026 data: 6-15s video drives 20-30% higher engagement than longer formats. Seedance 2.0 produces 15s lip-synced video at ~$0.10-0.80/min — batch 5 variations cheaply and let data pick the winner. Testing multiple styles per batch maximises signal: UGC (+35% CTR), Before/After (+40% conversion), Comparison (+31% CTR), Social Proof Montage (+33% CTR). AI avatar ads perform within 2-4% of human UGC on hook rate. No filming logistics, no founder availability bottleneck, faster iteration.

## Process

1. **Load creative-data.json** — Read `marketing-plugin/data/creative-data.json`. When `{active_campaign}` is set, filter batches to those with matching `campaign_id`. When null, show all batches. Find the current batch (most recent matching) or ask the user which to use.

2. **Load references** — Read these before writing any scripts:
   - `context/brand/brand-voice.md` — ICP, pain/aspiration language, hex colour palette
   - `data/campaigns/{campaign_id}/competitor-data.json` — filter to ads with `local_path` ending `.mp4` and completed `analysis`. Extract `person_description`, `visual_style`, `hook_type`, `replicable_elements`, `creative_brief` from each. Prioritise ads with the longest `days_active` (Winners 30-59d, Super Winners 60+d). These are the inspiration source for actor casting and visual direction.
   - Read 2-3 top competitor video files from `competitor-assets/{page_id}/{ad_id}.mp4` via vision — directly observe actor style, setting, lighting, camera work, energy, and delivery.

   **If `competitor-data.json` is empty or has no analysed video ads:** Warn the user — "No competitor video intelligence found. Run `[CI]` competitor scan first for better casting. Proceeding with style-based defaults." Then use the fallback defaults in Step 4.

3. **Select 2-3 angles and assign video styles** — Not every angle suits every style. Present a selection with style assignment and rationale:

   **Style options:**

   | Style | Description | Best For | Meta Benchmark |
   |-------|-------------|----------|----------------|
   | **UGC Testimonial** | Person to camera, casual setting, phone-selfie feel | Trust, social proof, ROI claims | +35% CTR |
   | **Street Interview** | Vox-pop, someone stopped mid-task answering a question | Pattern interrupt, curiosity, opinion hooks | High hook rate |
   | **Before/After** | Sequential showing problem state → transformed result | Efficiency gains, cost savings, process improvement | +40% conversion |
   | **Comparison** | Side-by-side or A/B comparing old approach vs new | SaaS waste, tool replacement angles | +31% CTR |
   | **Social Proof Montage** | Quick cuts of multiple people/stats endorsing | Credibility, scale, multi-client proof | +33% CTR |

   **Selection criteria (in priority order):**

   | Criterion | Why |
   |-----------|-----|
   | **Framework fit** | PAS and BAB map well to UGC/Street Interview. Before/After maps directly to transformation frameworks. Curiosity Gap suits Street Interview. Data-heavy angles suit Comparison. |
   | **Hook strength spoken** | Test the hook line aloud. If it sounds natural as a casual statement, UGC or Street Interview. If it's a visual contrast, Before/After or Comparison. |
   | **Style diversity** | Select angles with DIFFERENT styles — minimum 2 different styles per batch. |
   | **Competitor signal** | If competitor winners use a particular style for this type of angle, match it. |

   **Present to user:**
   ```
   Recommended scripts (2-3 from {total} angles):

   1. {angle_name} ({framework}) → Style: {style} — {why this style fits}
   2. {angle_name} ({framework}) → Style: {style} — {why this style fits}
   3. {angle_name} ({framework}) → Style: {style} — {why this style fits}

   Skipped: {angle_name} — {why it's better as image/AI video without dialogue}

   Approve, adjust, or select different angles/styles?
   ```

   Wait for user approval before writing scripts.

4. **Competitor-Sourced Casting & Visual Direction** — Derive automatically from competitor intelligence loaded in Step 2. Do NOT ask the user for this information.

   **Actor casting:** From competitor `person_description` patterns, identify the demographic profile that's working for this ICP — age range, gender, wardrobe, energy level. Match to the angle's emotional register and assigned style. Vary across scripts so each features a different actor profile.

   **Environment:** Derive from competitor `visual_style` and the assigned style:
   - UGC Testimonial → home office, kitchen counter, coffee shop, warm natural light
   - Street Interview → outdoor urban setting, natural ambient light, slightly busy background
   - Before/After → dual setup: messy desk/cluttered screen first, clean workspace second
   - Comparison → clean neutral background, split-screen feel, good frontal light
   - Social Proof Montage → mix of environments across cuts

   **Camera/energy:** Source from what's working in competitor assets. Note whether competitor videos use handheld sway, static tripod, walking shot, close framing, etc.

   **Fallback defaults by style** (if no competitor data):
   - UGC: mid-30s professional, home office, natural window light, handheld phone, conversational
   - Street Interview: late-20s professional, city sidewalk, natural light, slight background movement
   - Before/After: neutral actor, clean desk environment, good frontal light
   - Comparison: mid-30s professional, clean white/grey background, confident gesture delivery
   - Social Proof Montage: multiple actor profiles across cuts

   **Music direction:** Map the angle's `emotional_register` to the table below.

   | Emotional register | Music prompt |
   |-------------------|-------------|
   | Relief, FOMO | `cinematic ambient, building tension, hopeful resolution, strings, 95 BPM, [instrumental]` |
   | Rational, analytical | `corporate instrumental, clean piano, minimal percussion, confident, 100 BPM, [instrumental]` |
   | Curiosity | `upbeat electronic pop, synth, light arpeggios, curious, 110 BPM, [instrumental]` |
   | Trust, safety | `acoustic ambient, soft piano, gentle strings, calm, focused, 85 BPM, [instrumental]` |
   | Safety, authority | `corporate instrumental, clean piano, minimal percussion, confident, 100 BPM, [instrumental]` |
   | Credibility / aspiration | `upbeat electronic pop, synth, driving drums, energetic, 120 BPM, [instrumental]` |

   Write the derived `ai_video_spec` directly into the script frontmatter — no questions, no confirmation step.

5. **For each selected angle, generate the script:**

   ### Seedance 2.0 Dialogue Constraints

   Seedance 2.0 generates 15-second videos with native lip-sync. Delivery pace is natural — with pauses, gestures, and reactions, effective spoken WPS is ~1.5-2.0 WPS.

   **Word limits for 15s generation:**

   | Duration | Target Words | Hard Max | Notes |
   |----------|-------------|----------|-------|
   | 15s | **22 words** | 28 words | Short sentences land best. 3-6 words each. |

   When writing, derive a condensed `seedance_dialogue` — this is the exact text fed to Seedance 2.0 for lip-sync generation. It must be tighter than the full script draft:
   - Use short, punchy sentences (3-6 words each)
   - Include natural pause beats with `...`
   - Ends cleanly — no trailing words that get cut off

   ### Script Structure

   15 seconds. Tight. Every word earns its place.

   | Section | Duration | WPS | Purpose |
   |---------|----------|-----|---------|
   | Hook | 2-3s | 4.0 | Stop the scroll. |
   | Body | 8-10s | 3.5 | 1-2 beats max — one clear idea each. |
   | CTA | 3-4s | 3.0 | Hard keyword or "Click below." |

   **Total: 15s.** This is shorter than organic content — paid ad attention is brutal.

   ### Style-Specific Script Rules

   Apply the rules for the assigned style alongside the base writing rules below:

   **UGC Testimonial:**
   - Actor looks directly into lens throughout
   - Casual, slightly imperfect delivery — no scripted-sounding polish
   - Hook pattern: direct problem statement or result reveal ("I had no idea my team was wasting...")
   - Single continuous setting, handheld feel

   **Street Interview:**
   - Opens with a question text overlay (e.g., "We asked business owners: how much do you spend on SaaS?")
   - Actor responds with slight surprise or recognition — the "wait, actually..." moment
   - Natural head tilt, brief thinking pause before answering — this is the authenticity signal
   - Background has ambient movement — not a static wall

   **Before/After:**
   - Script splits cleanly: first half describes/shows the problem state, second half the result
   - Can be voiceover-led (actor narrates while visuals show the contrast) — dialogue doesn't need full lip-sync
   - Transition is the money shot — make it explicit in the script
   - End on the result state, not the problem

   **Comparison:**
   - Actor presents two options side by side or gestures between them
   - Numbers and labels on screen (MG markers) do the heavy lifting — dialogue sets context
   - Avoid reading out every number — say "look at this" and let the MG show it
   - Ends with the winning option clear

   **Social Proof Montage:**
   - Multiple actors, 2-4 second cuts each
   - Each person delivers one short proof statement: a metric, a result, a reaction
   - Script format: list each cut as a separate line with speaker profile note
   - Stat overlay MG markers between or over cuts

   ### Writing Rules

   1. **Write for speaking, not reading.** Every sentence must sound natural aloud. No "In order to", "Furthermore", "It is worth noting".
   2. **Match the style's energy.** Source tone from competitor creative intelligence. UGC is casual and direct. Street Interview is reactive and spontaneous. Comparison is confident and clear. Don't default to generic "professional".
   3. **One idea per beat.** 1-2 beats in the body. Each beat is one complete thought.
   4. **Hook adapts, doesn't copy.** The angle's `hook_line` is for text (primary_text in Meta). Adapt it for spoken delivery — usually shorter and punchier.
   5. **Numbers land harder spoken.** "Five thousand dollars a month" beats "significant savings". Use the angle's specific metrics.
   6. **No throat-clearing.** No "So...", "Look...", "Here's the thing..." unless it genuinely fits the assigned style's conversational register.
   7. **CTA format — Meta ads always use "Click below."** Never "link in bio" — this is paid Meta, the button is below the ad. For keyword CTAs (organic only): "Comment [KEYWORD] and I'll send you the link."
   8. **No founder perspective.** The actor is a knowledgeable peer — not the company founder, not a company employee. No "we built this", "our audit", "I created APG". Use second-person ("your business", "your team") or third-person proof ("one company found", "businesses like yours"). The actor shares insights, they don't pitch a company they own.

   ### Motion Graphic Markers

   Insert `[MG: description]` markers where motion graphics overlay the actor during post-production. Consumed by the Video Editor pipeline.

   **MG marker rules:**
   - Minimum 2 MG markers per script (target 65-80% non-speaker visual coverage)
   - Each MG visualises the point being made — not decoration
   - Agency MG themes: SaaS cost comparisons, before/after dashboards, ROI counters, tool logo grids, case study metrics
   - MG prompt format (6-part, Hera-compatible):
     1. Format + orientation — always **"9:16 vertical motion graphic"**
     2. Subject (what's shown)
     3. Motion (how it moves)
     4. Style (flat/3D/isometric + colour palette)
     5. Colours (specific hex codes from brand guidelines)
     6. Timing (duration in seconds)

   ### Script Output Format

   Resolve `{script_path}` using SKILL.md path resolution rules:
   - **Campaign mode:** `data/campaigns/{campaign_id}/scripts/{batch_id}/`
   - **Standalone mode:** `data/creatives/standalone/{batch_id}/scripts/`

   Save each script to `marketing-plugin/{script_path}/{angle_id}-gs-{NN}.md`:

   ```markdown
   ---
   script_id: {angle_id}-gs-01
   batch_id: {batch_id}
   campaign_id: {campaign_id | null}
   angle_id: {angle_id}
   angle_name: {angle_name}
   framework: {PAS|AIDA|BAB|Curiosity Gap|Social Proof}
   video_style: {UGC Testimonial|Street Interview|Before/After|Comparison|Social Proof Montage}
   duration_target_s: 15
   word_count: {total}
   hook_type: {Pain Interrupt|Result Reveal|Curiosity|Authority|Social Proof}
   cta_type: {keyword|direct}
   inspiration_source: "{competitor ad ID or page that inspired casting/style}"
   date: {YYYY-MM-DD}
   status: script_written
   stepsCompleted: ['script-write']
   ai_video_spec:
     actor_demographic: "{age range, gender, appearance, wardrobe — sourced from competitor intelligence}"
     environment: "{location, lighting, mood — sourced from competitor intelligence}"
     ugc_style: "{phone selfie handheld | static tripod | walking shot | vox-pop outdoor}"
     has_product: false
     product_name: null
     product_image_path: null
     music_mood: "{mood description}"
     music_prompt: "{ACE-Step tag string with [instrumental]}"
     seedance_duration: 15
     seedance_dialogue_words: {integer}
     seedance_dialogue: "{condensed dialogue for Seedance — max 28 words, short 3-6 word sentences, ... for pauses}"
     seedance_voice_tone: "{friendly|confident|warm|relaxed|enthusiastic|conversational|reactive}"
     seedance_scene:
       environment: "{location with 3 fixed anchors e.g. 'kitchen counter with coffee mug, morning light, plants on windowsill'}"
       action: "{physical action and delivery e.g. 'leans against counter, looks to camera, gestures with open palm'}"
   ---

   # Ad Script: {angle_name}

   **Batch:** {batch_id} | **Angle:** {angle_id} | **Style:** {video_style} | **Duration:** 15s
   **Target:** Meta Ads (Reels/Stories 9:16)
   **Framework:** {framework}
   **Inspiration:** {competitor ad or page that informed casting}

   ## Script

   ### Hook (0:00–0:{HH}) — {W} words @ 4.0 wps = {T}s

   {Word-for-word spoken dialogue. Adapted from angle's hook_line for spoken delivery.}

   [MG: prompt="{Full Hera-compatible prompt with hex colours, motion, timing}" reference="none — prompt-only" duration="{N}s"]

   ### Body (0:{HH}–0:{BB}) — {W} words @ 3.5 wps = {T}s

   **Beat 1 (0:{HH}–0:{B1})** — {W} words @ 3.5 wps = {T}s
   {Spoken dialogue}

   [MG: prompt="{Full Hera-compatible prompt}" reference="none — prompt-only" duration="{N}s"]

   **Beat 2 (0:{B1}–0:{B2})** — {W} words @ 3.5 wps = {T}s (optional for 15s)
   {Spoken dialogue}

   [MG: prompt="{Full Hera-compatible prompt}" reference="none — prompt-only" duration="{N}s"]

   ### CTA (0:{BB}–0:15) — {W} words @ 3.0 wps = {T}s

   {Direct CTA: "Click below." for Meta ads. For keyword CTAs: "Comment AUDIT and I'll send you the link."}

   ### Word Count Validation

   | Section | Words | WPS | Calculated Duration | Allocated Duration | Delta |
   |---------|-------|-----|--------------------|--------------------|-------|
   | Hook    | {n}   | 4.0 | {n/4.0}s           | {alloc}s           | {delta}s |
   | Body    | {n}   | 3.5 | {n/3.5}s           | {alloc}s           | {delta}s |
   | CTA     | {n}   | 3.0 | {n/3.0}s           | {alloc}s           | {delta}s |
   | **Total** | {n} | —   | {total}s           | 15s                | {delta}s |

   > Validation: calculated duration must match 15s within +/- 1 second total.

   ---

   ## Motion Graphics

   ### MG-01: {name}

   **Hera Prompt:**
   > A sleek 9:16 vertical motion graphic showing {SUBJECT with specific details and hex colours}. {MOTION}. {STYLE}. Background: {hex colour}. {TIMING}.

   **Reference Image:** none — prompt-only
   **Aspect Ratio:** 9:16
   **Duration:** {N}s
   **In Script At:** 0:{start}–0:{end}

   ### MG-02: {name}
   {same structure}

   **Total MG clips:** {count}
   **Total MG duration:** {N}s

   ---

   ## AI Video Spec

   *Used by [GV] Generate Videos to render this script via Seedance 2.0.*

   - **Actor:** {actor_demographic}
   - **Environment:** {environment}
   - **Camera Style:** {ugc_style}
   - **Product:** none
   - **Music Direction:** {music_mood} — `{music_prompt}`
   - **Duration:** 15s
   - **Seedance Dialogue ({N} words):** {condensed dialogue — max 28 words}

   ---

   ## Seedance Dialogue

   {Condensed dialogue for Seedance 2.0 generation.
   One sentence per line.
   Max 3-6 words per line.
   ... for natural pauses.
   No markers, no formatting, no section labels.
   This is fed directly to Seedance for lip-sync.}
   ```

   ### Quality Gate

   Before saving each script, verify:

   1. [ ] Word count validation passes (total calculated duration within +/- 1s of 15s)
   2. [ ] Video style is assigned — one of: UGC Testimonial, Street Interview, Before/After, Comparison, Social Proof Montage
   3. [ ] Script follows style-specific rules for the assigned style
   4. [ ] Hook is adapted for spoken delivery (not copy-pasted from angle's hook_line)
   5. [ ] Body has 1-2 distinct beats (15s is tight — 2 beats is the max)
   6. [ ] At least 2 MG markers with 6-part Hera-compatible prompts
   7. [ ] CTA uses "Click below" — NEVER "link in bio". Direct CTAs end with "Click below." Keyword CTAs use "Comment [KEYWORD] and I'll send you the link."
   8. [ ] Voice is natural UGC style — no corporate jargon, no overly polished phrasing
   9. [ ] No founder perspective — no "we built", "our audit", "I created", "our company". Second-person or third-person proof only.
   10. [ ] Actor/environment is sourced from competitor intelligence (or fallback is noted)
   11. [ ] `inspiration_source` field is populated (competitor ad ID/page or "defaults — no competitor data")
   12. [ ] AI Video Spec block populated (actor_demographic, environment, music_prompt)
   13. [ ] `seedance_dialogue_words` is set and ≤ 28
   14. [ ] `seedance_dialogue` condensed version is written with short 3-6 word sentences
   15. [ ] `seedance_voice_tone` is set
   16. [ ] `seedance_scene` populated with environment and physical action

   Present each completed script to the user for review before saving.

6. **Save combined Seedance dialogue** — After all scripts are approved, generate a combined dialogue reference at `marketing-plugin/{script_path}/gs-all-seedance-dialogue.md`:

   ```markdown
   # Seedance Dialogue — Ad Scripts Batch {batch_id}

   ---
   ## Script 1: {angle_name} | {video_style} (15s)
   ---

   {seedance_dialogue text}

   ---
   ## Script 2: {angle_name} | {video_style} (15s)
   ---

   {seedance_dialogue text}

   ---
   ## Script 3: {angle_name} | {video_style} (15s)
   ---

   {seedance_dialogue text}
   ```

7. **Update creative-data.json** — For each scripted angle, add `ad_scripts` array:

   ```json
   {
     "ad_scripts": [
       {
         "script_id": "{angle_id}-gs-01",
         "path": "{script_path}/{angle_id}-gs-01.md",
         "video_style": "UGC Testimonial",
         "duration": 15,
         "word_count": 52,
         "cta_keyword": "AUDIT",
         "status": "script_written",
         "generated_video_path": null,
         "edited_video_path": null
       }
     ]
   }
   ```

   Update angle `status` to `"scripts_generated"` (only if images already generated; otherwise leave current status).

8. **Report:**

   ```
   Ad Script Generation Complete — Batch: {batch_id}

   | Angle | Framework | Style | CTA | Inspiration Source |
   |-------|-----------|-------|-----|--------------------|
   | {name} | {framework} | {style} | {keyword} | {competitor page/ad} |
   | ... |

   Scripts: {count}
   Styles tested: {list of unique styles}
   Combined Seedance dialogue: {script_path}/gs-all-seedance-dialogue.md
   Output directory: {script_path}/

   Next steps:
   1. Run [GV] to generate AI videos from these scripts via Seedance 2.0
   2. Run [PC] to package all creatives (images + AI videos) for upload
   ```

## Post-Generation Workflow

After [GV] generates the AI videos:

1. **Generated videos** land in `data/campaigns/{campaign_id}/video/generated/`
2. **Video Editor pipeline** (`/video:1-video-editor` [AE]) post-processes:
   - MG asset generation from script markers → Remotion render → MG overlays
   - Captions burned in (85% of Meta video is muted)
   - 9:16 output confirmed
3. **Edited videos** placed in `{creative_path}/` alongside AI-generated image assets
4. **Update creative-data.json** — set `ad_scripts[].generated_video_path` and `ad_scripts[].edited_video_path`; update status to `"generated"` then `"edited"`
5. **Run [PC]** to package everything into the upload guide

## Error Handling

- If `competitor-data.json` has no analysed video ads: warn user to run `[CI]` competitor scan first. Proceed with style-based fallback defaults and note `inspiration_source: "defaults — no competitor data"` in each script.
- If fewer than 2 angles are suitable for video scripts, inform the user and generate scripts for the best available angles with a note on why they're suboptimal.
- If word count validation fails, adjust the script — never save a script with total duration outside the 14-16s range.

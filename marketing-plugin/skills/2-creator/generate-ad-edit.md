---
name: generate-ad-edit
description: Generate ad-edit instruction files from filmed ad scripts for video editor [AE] pipeline
menu-code: AE
---

# Generate Edit Instructions

Reads ad script .md files (with their `[MG:]` markers, emphasis cues, and timing) and produces per-script edit instruction files that the video editor [AE] pipeline consumes.

## Path Resolution

- **Edit instructions output:** `data/campaigns/{campaign_id}/video/ad-edit-instructions/`
- **Script source:** `data/campaigns/{campaign_id}/scripts/{batch_id}/`

## Process

1. **Load creative-data.json** — Find the batch, identify angles with `ad_scripts` entries where `status == "script_written"`.

2. **For each script:**

   a. **Read the script .md file** — Parse frontmatter, script sections (Hook/Body/CTA), inline `[MG: prompt="..." reference="..." duration="..."]` markers, Motion Graphics section, and Teleprompter section.

   b. **Extract Section A (Edit Profile):**
   ```markdown
   ## Section A: Edit Profile

   - **Format:** 9:16 vertical (Meta Reels/Stories)
   - **Duration target:** {duration_target_s}s
   - **Source:** Landscape 16:9 4K (centre-crop for speaker segments)
   - **Pacing:** 12-15 layout changes/min (AE2)
   - **Speaker max hold:** 5s without overlay (AE1)
   - **Transitions:** 100% hard cuts (AE10)
   - **Subtitles:** 100% burned-in, phrase-level, highlight words
   - **B-roll:** None (filmed ads)
   - **Icon pop-ups:** None (ads too short)
   ```

   c. **Extract Section B (Script Section Map)** — From the script's timing structure:
   ```markdown
   ## Section B: Script Section Map

   | # | Section | Estimated Time | Duration | Speaker % | MG % |
   |---|---------|---------------|----------|-----------|------|
   | 1 | Hook    | 0:00–0:{HH}   | {N}s     | 50%       | 50%  |
   | 2 | Beat 1  | 0:{HH}–0:{B1} | {N}s     | 40%       | 60%  |
   | ... |
   | N | CTA     | 0:{BB}–0:{CC}  | {N}s     | 100%      | 0%   |
   ```

   d. **Extract Section C (MG Insertions)** — From the inline `[MG:]` markers. The trigger text is the last spoken phrase before each MG:
   ```markdown
   ## Section C: Motion Graphic Insertions

   | # | Section | Trigger Text | MG Name | Duration | Hera Prompt | Aspect |
   |---|---------|-------------|---------|----------|-------------|--------|
   | 1 | {section} | "{last words before MG}" | {MG name from Motion Graphics section} | {N}s | {full Hera prompt} | 16:9 |
   ```

   e. **Extract Section D (Emphasis Text Cues)** — Auto-derive from the script's key numbers and metrics. Scan for dollar amounts, percentages, multipliers, and time comparisons:
   ```markdown
   ## Section D: Emphasis Text Cues

   | # | Section | Trigger Text | Display Text | Highlight Words | Duration | Position |
   |---|---------|-------------|--------------|-----------------|----------|----------|
   | 1 | Hook | "200 hours down to 20" | "200 → 20" | "200, 20" | 2s | right |
   | 2 | Beat 1 | "$30,000 in senior staff time" | "$30K" | "$30K" | 3s | right |
   ```

   f. **Extract Section E (Subtitle Highlights)** — From the Teleprompter's ALL CAPS words:
   ```markdown
   ## Section E: Subtitle Highlights

   Words to highlight in brand accent (#4ADE80):

   **Hook:** {list of ALL CAPS words from teleprompter hook section}
   **Body:** {list from body section}
   **CTA:** {list from CTA section}
   ```

   g. **Generate Section F (Quality Targets):**
   ```markdown
   ## Section F: Quality Targets

   - **Runtime:** {duration_target_s}s
   - **Visual split:** 45% speaker / 55% MG+emphasis
   - **Layout changes:** 12-15/min ({expected_total} total)
   - **Total MGs:** {count from Section C}
   - **Emphasis text cues:** {count from Section D}
   - **Subtitle coverage:** 100%
   - **Speaker max hold:** 5s (AE1)
   - **CTA:** Speaker-direct, final 3-5s
   ```

3. **Save edit instruction files:**
   - Per script: `data/campaigns/{campaign_id}/video/ad-edit-instructions/{script_id}-edit-instructions.md`
   - Batch manifest: `data/campaigns/{campaign_id}/video/ad-edit-instructions/batch-edit-manifest.json`

   ```json
   {
     "batch_id": "{batch_id}",
     "campaign_id": "{campaign_id}",
     "generated_at": "{timestamp}",
     "scripts": [
       {
         "script_id": "{script_id}",
         "edit_instructions_path": "data/campaigns/{campaign_id}/video/ad-edit-instructions/{script_id}-edit-instructions.md",
         "script_path": "data/campaigns/{campaign_id}/scripts/{batch_id}/{script_id}.md",
         "duration_target_s": 25,
         "mg_count": 4,
         "emphasis_count": 3,
         "status": "instructions_generated"
       }
     ]
   }
   ```

4. **Report:**

   ```
   Edit Instructions Generated — Batch: {batch_id}

   | Script | MGs | Emphasis Cues | Subtitle Highlights | Status |
   |--------|-----|---------------|---------------------|--------|
   | {name} | {n} | {n}           | {n}                 | ready  |

   Output: data/campaigns/{campaign_id}/video/ad-edit-instructions/
   Manifest: batch-edit-manifest.json

   Next steps:
   1. Film all scripts using the combined teleprompter
   2. Drop raw video in data/campaigns/{campaign_id}/video/raw/
   3. Run video editor [AE] to produce 9:16 vertical ads
   ```

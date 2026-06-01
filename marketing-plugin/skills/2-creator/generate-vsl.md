---
name: generate-vsl
description: Full VSL pipeline — generate angle options, write the complete script with teleprompter copy and MG specs, then produce video editor handoff instructions.
menu-code: VS
---

# Generate VSL [VS]

Complete VSL creation in one guided flow: angles → script selection → full script → edit instructions handoff.

## Process

1. **Confirm campaign context** — If `{active_campaign}` is set, confirm: "Creating VSL for: **{active_campaign.name}**. Proceed?"
   Load campaign's `product`, `audience`, and `creatives.landing_page_copy` for context.

2. **Load references** — Read:
   - `{project-root}/marketing-plugin/references/video-prompt-templates.md` for VSL frameworks
   - `{project-root}/marketing-plugin/skills/2-creator/` — existing campaign scripts if any

3. **Generate angle options** — Produce 3–5 VSL angle options. For each:
   - Framework (PAS / AIDA / Before-After-Bridge / Story-Sell)
   - Core hook (opening 10 seconds)
   - Target audience emphasis
   - Estimated runtime
   - Tone (authority / empathy / urgency / story)

   Present as a numbered table. Ask user to select one.

4. **Generate full script** — For the selected angle, write a complete VSL script:

   **Script structure:**
   - HOOK (0–15s): Pattern interrupt opening
   - PROBLEM (15–45s): Agitate the pain
   - AGITATE (45–90s): Deepen the stakes
   - SOLUTION (90–150s): Introduce the product
   - PROOF (150–210s): Social proof + results
   - CTA (210–240s): Direct call to action

   **Output format per section:**
   ```
   ## [SECTION NAME] ({start}s–{end}s)

   **TELEPROMPTER:**
   {exact words to read}

   **VISUAL DIRECTION:**
   {what's on screen — talking head / B-roll / MG}

   **MOTION GRAPHIC (if any):**
   {text overlay / animation spec}
   ```

   **Word count and timing table** — After all sections are written, count words per section and produce:

   | Section | Words | WPM | Est. Duration |
   |---------|-------|-----|--------------|
   | Hook | {n} | 140 | {n/140 → mm:ss} |
   | Problem | {n} | 125 | {n/125 → mm:ss} |
   | Agitate | {n} | 135 | {n/135 → mm:ss} |
   | Solution | {n} | 125 | {n/125 → mm:ss} |
   | Proof | {n} | 115 | {n/115 → mm:ss} |
   | CTA | {n} | 115 | {n/115 → mm:ss} |
   | **Total** | **{n}** | **~128 avg** | **~{mm:ss}** |

   WPM rationale: Hook/Agitate carry more energy (135–140 WPM); Solution/Problem are deliberate (125 WPM); Proof/CTA carry emotional weight and slow down (115 WPM). Overall average ~128 WPM — comfortable teleprompter pace that doesn't rush.

5. **Generate teleprompter** — After the full script, produce a clean teleprompter section. Format rules (same as ad scripts):

   - Short lines — max 8–10 words per line
   - ALL CAPS on key emphasis words (stats, product name, guarantees, pivots)
   - `...` on its own line for breath points — every section break, every emotional beat
   - No section headers, no stage directions, no markers — pure spoken text only
   - Copy-paste ready into any teleprompter app

   ```markdown
   ## Teleprompter

   {first line of hook}
   {second line}

   ...

   {next beat}

   ...

   {continues through full script in same order}
   ```

7. **Generate edit instructions** — Produce a video editor handoff document:
   - Section-by-section edit notes
   - B-roll insert points with descriptions
   - Motion graphic insertion points with exact specs
   - Music direction (energy level, style, volume at key moments)
   - Pacing notes (cuts per minute by section)
   - End card spec: `{$config.company.name}` logo + `{$config.company.website}` + CTA button

8. **Save outputs** — Write to:
   - `data/campaigns/{active_campaign_id}/scripts/vsl-script.md`
   - `data/campaigns/{active_campaign_id}/scripts/vsl-edit-instructions.md`

   **Update `data/campaigns/{active_campaign_id}/vsl.json`** — Append the new VSL project entry (project_id, created, campaign_id, offer, target_audience, status, selected_angle, script_path, edit_instructions_path). Increment `meta.total_projects`.

9. **Confirm:**
   ```
   VSL Complete — {campaign_name}

   Script:          data/campaigns/{id}/scripts/vsl-script.md
   Edit handoff:    data/campaigns/{id}/scripts/vsl-edit-instructions.md
   Estimated runtime: ~{n} minutes

   Next: Film the teleprompter script, then hand edit-instructions.md to your editor.
   Or run [GV] to generate an AI video version using Veo 3.
   ```

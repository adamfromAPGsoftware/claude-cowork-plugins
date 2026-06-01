---
name: logo-overlay
description: Captions + full black logo/CTA overlay on the last 1.5s of confirmed UGC videos via Hyperframes
menu-code: LO
---

# [LO] Logo Overlay — Captions + Full Black End Card Overlay

Burn Instagram-style captions and a full black logo + CTA overlay into confirmed UGC videos. Runs automatically after video confirmation in [GV] Step 12b — invoke [LO] manually only if re-running on already-confirmed videos.

## Prerequisites

- [GV] Generate Videos complete — `ugc-raw.mp4` exists per angle
- User has confirmed raw videos are acceptable (Step 12a of [GV])
- `npx hyperframes` available (`npm install -g @hyperframes/cli` if not)
- FFmpeg available (for video muxing)

## Hyperframes Template

`marketing-plugin/hyperframes/ugc-overlay/ugc-finisher.html`

HTML-native composition — no Node build step, no React, works in Cowork via Playwright MCP Chrome.

## Overlay Design

The last 1.5 seconds of each video becomes a full black end card:
- **Background:** Solid black fades in over the video (~333ms)
- **Logo:** logo (light/white) springs in from 0.7x scale, centred upper-mid
- **Accent line:** `highlightColor` (#7DFF00) divider fades in under logo
- **CTA pill:** `accentColor` (#3B82F6) button slides up into position, delayed ~400ms after overlay start
- **Logo file:** Always use `data/reference-images/apg-logo-light.png` (white logo for black bg)

## Overlay Timing

| Video duration | totalFrames | overlayStartMs (last 1.5s) | logoStartMs | ctaStartMs |
|---|---|---|---|---|
| 8s  | 240 | 6500 | 6600 | 7000 |
| 16s | 480 | 14500 | 14600 | 15000 |

Formula: `overlayStartMs = (totalFrames - 45) / fps * 1000`

---

## Process

### Step 1: Load Data

1. Read `config.yaml` for `brand.colors.accent`, `brand.colors.highlight`
2. Read `creative.json` to identify batch and confirmed angles
3. Read `campaign.json` for `creatives.landing_page_copy.cta_primary`

### Step 2: Generate Caption Pages

Captions are generated directly from the known `scenes.json` dialogue — **no transcription API required**.

For each angle, read `{angle_dir}/scenes.json`. Extract the dialogue from each scene's "The subject says: ..." text. Distribute timing across the video:
- Scene 1 dialogue: starts at ~300ms, pace ~2.5 words/s
- Scene 2 dialogue: starts at ~8500ms, pace ~2.5–3 words/s (adjust for tone)
- Group into 3–4 words per caption page, break on sentence-ending punctuation
- Minimum 400ms display time per page, 100ms gap between pages

Write `{angle_dir}/caption-pages.json`:
```json
[
  { "text": "A full Meta campaign", "startMs": 300, "endMs": 1900 },
  { "text": "landing page ad creatives", "startMs": 2000, "endMs": 3500 },
  ...
]
```

### Step 3: Write Finisher Props

Write `{angle_dir}/finisher-props.json`:
```json
{
  "videoSrc": "ugc-raw.mp4",
  "logoSrc": "logo-light.png",
  "ctaText": "{cta_primary}",
  "captionPages": [ ...from caption-pages.json... ],
  "totalDurationFrames": {totalFrames},
  "overlayStartMs": {(totalFrames - 45) / 30 * 1000},
  "logoStartMs": {overlayStartMs + 100},
  "accentStartMs": {overlayStartMs + 300},
  "ctaStartMs": {overlayStartMs + 500},
  "accentColor": "{brand.colors.accent}",
  "highlightColor": "{brand.colors.highlight}"
}
```

### Step 4: Render Videos

For each angle, run from the plugin root:

```bash
npx hyperframes render hyperframes/ugc-overlay/ugc-finisher.html \
    --props {absolute_angle_dir}/finisher-props.json \
    --output {angle_dir}/ugc-final.mp4 \
    --video {angle_dir}/ugc-raw.mp4 \
    --logo data/reference-images/apg-logo-light.png \
    --codec h264 --crf 15
```

Verify `ugc-final.mp4` exists and report file size.

**No shared directory conflicts** — Hyperframes renders are stateless; each call is independent so angles can be rendered sequentially without cleanup between renders.

### Step 5: Update creative.json

For each rendered angle:
```json
{
  "final_video_path": "{relative_path}/ugc-final.mp4",
  "captions_applied": true,
  "overlay_applied": true,
  "overlay_cta": "{cta_text}",
  "status": "overlay_complete"
}
```

### Step 6: Report

```
Logo Overlay Complete — Batch: {batch_id}

| # | Angle | Duration | Captions | Final Video | Size |
|---|-------|----------|----------|-------------|------|
| 1 | {id}  | {N}s     | {pages}  | ugc-final.mp4 | {MB} |

CTA: "{cta_text}"
Overlay: last 1.5s — full black + logo spring + CTA pill

Next step:
  → [PC] Package Creatives — compile for Meta upload
```

---

## Output Structure

After [LO] runs:
```
ai-ugc/{batch_id}/
  {angle_id}/
    ugc-raw.mp4              (original Veo output — untouched)
    scenes.json              (Veo prompt source — used for caption timing)
    caption-pages.json       (generated caption display pages)
    finisher-props.json      (Hyperframes render props)
    ugc-final.mp4            (DELIVERED: captions + black end card overlay)
    music.wav                (background music — separate, for [PC] packaging)
```

## Notes

- `ugc-final.mp4` is the deliverable — no concatenation step needed
- Audio is preserved — Veo dialogue plays through in full
- `music.wav` is NOT mixed in here — it's packaged separately in [PC] for the video editor
- If a render fails for one angle, skip it and continue — don't block the batch
- Hyperframes works in Cowork (cloud Claude) — Playwright MCP provides Chrome for rendering
- To install Hyperframes CLI: `npm install -g @hyperframes/cli` — also available via `npx` without install

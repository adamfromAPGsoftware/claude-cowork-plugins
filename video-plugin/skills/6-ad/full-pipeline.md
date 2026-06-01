---
name: full-pipeline
description: Full ad pipeline — batch process all ad scripts from recording to campaign creatives
menu-code: FP
---

# [FP] Full Pipeline — Ad Edit

**Goal:** Batch process all ad scripts from a single continuous recording to individual 9:16 rendered MP4s — ready to copy to campaign creatives folder.

---

## Prerequisites

- Raw recording in `video/raw/` (one continuous landscape 16:9 recording of all scripts)
- Edit instructions in `video/ad-edit-instructions/` (from Creative Generator [GE])
- Batch manifest (`batch-edit-manifest.json`) listing all scripts

---

## Pipeline

```
PHASE 1: INFRASTRUCTURE (delegate to 1-video-editor if needed)
  [AA] + [TR] → audio analysis + transcription on full recording

PHASE 2: AD EDIT (this skill)
  [AE] Ad Edit → execute full ad-edit workflow
    → detect 3s pauses to split scripts
    → storyboard per script (V5 split-screen, speaker-first hook)
    → MG dispatch + Hera polling
    → Remotion scaffold + render per script
    → copy renders to creatives/{batch_id}/
```

---

## Hard Gates

- Duration 20-30s per ad (tighter preferred)
- Speaker face first on hook (not MG)
- MG coverage 50-60% via V5 split-screen
- No subtitles, emphasis text, or B-roll
- All AE1-AE7, AE10 pacing rules pass

## Execution

Run [AE] Ad Edit — it handles the full pipeline (Steps 1-6).

Reference workflow: `workflows/ad-edit/` data and `references/ad-edit-pacing-rules.md`

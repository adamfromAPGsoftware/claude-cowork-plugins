---
name: full-pipeline
description: Full VSL pipeline — style intake through final render
menu-code: FP
---

# [FP] Full Pipeline — VSL

**Goal:** Run the entire VSL post-production pipeline from style intake to rendered MP4.

---

## Prerequisites

VSL footage must be in `video-ingest/`. Edit instructions file (from marketing plugin's VSL Generator [GE]) must be in the same folder.

---

## Pipeline

```
PHASE 0: STYLE INTAKE (required before any editing)
  Collect VSL_THEME — theme, accent color, visual direction, caption style

PHASE 1: INFRASTRUCTURE (delegate to 1-video-editor if needed)
  [VI] Video Ingest → detect VSL video + edit instructions
  [AA] + [TR] → audio analysis + transcription (no visual analysis needed)

PHASE 2: VSL EDIT (this skill)
  [VE] VSL Edit → execute full VSL pipeline
    → face detection (detect-face-layout.py)
    → aggressive clipping (target 85-95% of original)
    → storyboard with density gate validation
    → AI B-roll image generation (if needed)
    → asset collection + Remotion build (Steps 5-7)
```

---

## Hard Gates

1. VSL_THEME established before storyboard
2. Face layout detected before storyboard
3. Storyboard passes density gate (≥4 MG cues/min, no 8s window without overlay)
4. All pacing rules V1-V12 pass before Remotion build begins

## Execution

Run [VE] VSL Edit — it handles the full pipeline (Steps 0-7).

Reference workflow: `workflows/vsl-edit/` data and `references/vsl-pacing-rules.md`

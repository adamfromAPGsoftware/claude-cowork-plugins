---
name: full-pipeline
description: Full short-form pipeline — batch process all 5 videos end-to-end
menu-code: FP
---

# [FP] Full Pipeline — Short-Form

**Goal:** Batch process all 5 short-form source videos from raw footage to 5 rendered 9:16 MP4s.

---

## Prerequisites

Source videos must be in the project's `video-ingest/` folder. If pre-storyboard analysis is not yet complete, activate `/video:1-video-editor` and run [PSB] Pre-Storyboard Pipeline for all 5 videos first.

---

## Pipeline

```
PHASE 1: INFRASTRUCTURE (delegate to 1-video-editor if needed)
  [PSB] Pre-Storyboard × 5 → [AA] + [TR] + [VA] + [VC] per video (parallel)

PHASE 2: SHORT-FORM EDIT (this skill)
  [SF] Short-Form Edit → execute full short-form-edit workflow
    → storyboard all 5 sequentially
    → MG Review Gate (consolidated Tier C prompt review)
    → Hera dispatch + polling for all 5

PHASE 3: REMOTION BUILD
  [RE] Remotion Edit → scaffold all 5 (parallel) → render sequentially
```

---

## Execution

Run [SF] Short-Form Edit — it handles the full pipeline (Steps 1-5) and triggers Remotion.

Reference workflow: `workflows/short-form-edit/workflow.md`

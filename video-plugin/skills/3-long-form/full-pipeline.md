---
name: full-pipeline
description: Full long-form pipeline — ingest through render with quality gates
menu-code: FP
---

# [FP] Full Pipeline — Long-Form

**Goal:** Run the entire long-form video post-production pipeline autonomously — from raw file drop to rendered MP4.

---

## Prerequisites

Infrastructure capabilities (ingest, analysis) require `/video:1-video-editor`. If pre-storyboard analysis is not yet complete, activate that skill first and run [PSB] Pre-Storyboard Pipeline before returning here for [LF] → [SB] → [RE].

If analysis JSON files already exist, begin directly at Phase 2.

---

## Pipeline

```
PHASE 1: INFRASTRUCTURE (delegate to 1-video-editor if needed)
  [VI] Video Ingest → detect raw file, create registry, generate proxy
  [PSB] Pre-Storyboard → [AA] + [TR] + [VA] + [VC] in one command

PHASE 2: LONG-FORM EDIT (this skill)
  [LF] Long-Form Edit → execute full long-form-edit workflow
    → intro decomposition, storyboard, Hera MG generation
    → hand off to Remotion Edit

PHASE 3: REMOTION BUILD
  [RE] Remotion Edit → scaffold, code, QA, render
```

---

## Execution

Run [LF] Long-Form Edit — it handles the full pipeline from Step 1 (init + analysis) through Step 5 (assets) and then triggers the Remotion Edit handoff.

Reference workflow: `workflows/long-form-edit/workflow.md`

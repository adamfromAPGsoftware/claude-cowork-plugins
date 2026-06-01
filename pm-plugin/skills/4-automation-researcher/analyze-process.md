---
name: analyze-process
description: Classify each process phase as automatable, human-in-the-loop, or keep manual
menu-code: AP
---

# AP — Analyse Process

Reads `scope/process-data.json` and classifies each phase and its steps for automation potential.

## Classification Framework

For each phase and step, assess:

| Label | Meaning |
|---|---|
| `full-auto` | Can be fully automated — no human needed after setup |
| `hitl` | Human-in-the-loop — AI does the work, human approves |
| `assisted` | AI assists, human executes — reduces time but not eliminated |
| `manual` | Keep manual — not worth automating (low volume, high judgment) |

**Factors to consider:**
- Volume: how often does this step occur?
- Variability: are there exceptions? How many?
- Judgment: does this require domain expertise or relationship context?
- Data access: is the data structured and accessible?
- Risk: what's the cost of an error?

## Pain Point Multiplier

Steps with flagged pain points in `process-data.json` get prioritized — they're where automation delivers the most felt value to the client.

## Output: automation-candidates.json

Write to `data/clients/{client_slug}/{project_slug}/automation/automation-candidates.json`:

```json
{
  "generated_at": "{ISO 8601}",
  "project_slug": "{project_slug}",
  "summary": {
    "total_steps": 0,
    "full_auto": 0,
    "hitl": 0,
    "assisted": 0,
    "manual": 0,
    "high_pain_points": 0
  },
  "phases": [
    {
      "phase_id": "{phase_id}",
      "phase_name": "{name}",
      "automation_class": "{full-auto|hitl|assisted|manual}",
      "rationale": "{why this classification}",
      "pain_points": [],
      "steps": [
        {
          "step_id": "{step_id}",
          "label": "{step label}",
          "automation_class": "{classification}",
          "rationale": "{why}",
          "estimated_time_saving_pct": 0,
          "dependencies": []
        }
      ]
    }
  ],
  "top_candidates": ["{step_ids of highest-value automation targets}"]
}
```

## Print Summary

```
PROCESS ANALYSIS COMPLETE — {project_slug}
────────────────────────────────────────────────────────
  Phase                     Class      Pain  Steps
  ────────────────────────  ─────────  ────  ─────
  {phase_name}              full-auto  HIGH  {N}
  {phase_name}              hitl             {N}
  {phase_name}              manual           {N}
────────────────────────────────────────────────────────
  Full auto: {N} | HITL: {N} | Assisted: {N} | Manual: {N}
  Top candidates: {step_ids}

Run RS to research automation tools for each candidate.
```

---
name: build-process-map
description: Synthesize all ingested materials into process-map.md (Mermaid) and process-data.json (structured)
menu-code: PM
---

# PM — Build Process Map

Synthesizes all available materials into a process map — a Mermaid flowchart (`process-map.md`) and structured data (`process-data.json`). Every step, decision, business rule, and pain point must be cited to a source material.

## Pre-flight

Verify `scope/materials-summary.json` exists. If not, run IM first.

Read all available materials:
- `materials-summary.json` — the index of what's available
- Loom transcripts (paths from materials-summary)
- Spreadsheet metadata (from materials-summary)
- Meeting transcripts from `data/clients/{slug}/meetings/`
- Documents from `data/clients/{slug}/materials/docs/`

---

## Construction Principles

- **Source-only.** Every step, decision, and business rule must trace to a specific material. If you can't cite it, don't include it.
- **Plain English.** Phase names are what the client would call them. Decision nodes are real questions they ask.
- **Granular.** Separate "the client checks availability" from "the client sends the schedule" — these are different steps.
- **Complete.** Include the exceptions, the workarounds, the things that "only happen sometimes". That's where the automation value lives.

---

## Process Map Structure

Build the map in these layers:

**Phases** (top-level groupings, 3–8 typically):
```json
{
  "id": "phase-{N}",
  "name": "{plain English phase name}",
  "description": "{what happens in this phase}",
  "steps": [],
  "source_citations": ["{material_id}"]
}
```

**Steps** (within each phase):
```json
{
  "id": "step-{phase}-{N}",
  "label": "{imperative verb phrase}",
  "actor": "{who does this: client | system | staff | customer}",
  "decision": false,
  "business_rules": [],
  "pain_points": [],
  "source_citation": "{material_id and quote}"
}
```

**Decision nodes** (branching points):
```json
{
  "id": "decision-{N}",
  "question": "{the real question being asked}",
  "yes_branch": "{step-id}",
  "no_branch": "{step-id}",
  "source_citation": "{material_id}"
}
```

---

## Output Files

**`process-map.md`** — Mermaid flowchart:
```mermaid
flowchart TD
    subgraph Phase1["Phase 1: {name}"]
        S1["{step label}"]
        D1{"{decision question}"}
        S2["{step label}"]
        S1 --> D1
        D1 -->|Yes| S2
    end
    Phase1 --> Phase2
    ...
```

**`process-data.json`** — Structured data with full detail (phases, steps, decisions, pain points, citations).

Write both to `data/clients/{client_slug}/{project_slug}/scope/`.

---

## Output Check

Before completing, verify against the gold standard:

> **"Could a 10-year-old read this process map and explain back what the client does?"**

If the answer is no: simplify the language. Break compound steps into two. Replace jargon with plain English.

---

## Summary

```
PROCESS MAP BUILT — {display_name} / {project_slug}
──────────────────────────────────────────────────────
  Phases:         {N}
  Steps:          {N}
  Decision nodes: {N}
  Business rules: {N}
  Pain points:    {N}

Files:
  scope/process-map.md    ← Mermaid flowchart
  scope/process-data.json ← Structured data

Next: GV — Generate visual (renders process-map.html)
```

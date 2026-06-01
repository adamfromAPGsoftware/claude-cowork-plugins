---
name: build-demo
description: End-to-end demo package — reads automation plan, picks best scenario, builds everything
menu-code: BD
---

# BD — Build Demo

End-to-end: reads the automation plan, picks the highest-impact scenario, generates demo data from real client materials, and produces the full demo package.

## Steps

### Step 1 — Load inputs

Read:
- `automation/automation-plan.json` → `demo_recommendation`, `interactions[]`
- `scope/process-data.json` → real client names, steps, business rules

### Step 2 — Select demo scenario

Use `demo_recommendation.primary_scenario`. If the recommended interaction's `demo_type` is:
- `Cowork Plugin` → run BP to build the SKILL.md
- `HTML Prototype` → run BT to build the prototype
- `Spreadsheet Demo` → build a populated demo spreadsheet with real client data

### Step 3 — Generate demo data

From `process-data.json`, extract:
- Real staff/participant names (from `staff_names_observed` in materials-summary)
- Real locations, tools, or constraints mentioned
- Real constraints from business rules

Use this real data to populate the demo — never use "John Doe" or placeholder names.

### Step 4 — Build the demo

Execute the appropriate sub-capability (BP, BT, or spreadsheet).

### Step 5 — Write demo-brief.md

Write to `data/clients/{client_slug}/{project_slug}/demo/demo-brief.md`:

```markdown
# Demo Brief — {project_name}

## What we're showing
{primary_scenario in plain English}

## The scenario
{specific situation from client's world, using real names/constraints}

## What to click / say
{step-by-step demo script}

## Before (without automation)
{how it works today — time, steps, pain}

## After (with automation)
{what happens now — time, steps saved}

## Technical setup
{how to load the demo — which file, which command}
```

### Step 6 — Print summary

```
DEMO BUILT — {project_slug}
════════════════════════════════════════════

  Scenario: {primary_scenario}
  Type:     {demo_type}
  Files:    demo/{SKILL.md | index.html | spreadsheet}
            demo/demo-brief.md

Next: GW — Generate walkthrough (full talk track with numbers and quotes)
```

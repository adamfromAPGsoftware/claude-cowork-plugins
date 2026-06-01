---
name: build-automation-plan
description: Synthesize research into a phase collapse strategy with automation plan JSON
menu-code: BA
---

# BA — Build Automation Plan

Synthesizes process analysis and research into a phase collapse strategy — the 2–3 key automation interactions that eliminate the most manual work.

## Phase Collapse Design

Don't automate step by step. Ask: "What's the fewest number of interactions to handle what currently takes {N} steps?"

Design the interactions:
- **Interaction 1:** [what the human does] → [what the system produces]
- **Interaction 2:** [what the human does] → [what the system produces]

Name each interaction using the client's language. "Schedule generation" not "Phase 2 automation."

## Output: automation-plan.json

Write to `data/clients/{client_slug}/{project_slug}/automation/automation-plan.json`:

```json
{
  "generated_at": "{ISO 8601}",
  "project_slug": "{project_slug}",
  "executive_summary": "{2-3 sentences: what changes, what stays, what the client will feel}",
  "phase_collapse": {
    "before": {
      "interaction_count": 0,
      "estimated_hours_per_week": 0
    },
    "after": {
      "interaction_count": 0,
      "estimated_hours_per_week": 0,
      "time_saving_pct": 0
    }
  },
  "interactions": [
    {
      "id": "interaction-{N}",
      "name": "{client-language name}",
      "description": "{what the human does and what the system returns}",
      "tool": "{Cowork Plugin | MCP | n8n | Custom}",
      "build_type": "{SKILL.md | mcp-integration | n8n-workflow | custom-script}",
      "phases_collapsed": ["{phase_id}"],
      "steps_eliminated": ["{step_id}"],
      "estimated_build_days": 0,
      "demo_scenario": "{specific scenario for the demo}",
      "demo_data_needed": ["{what real client data to use}"]
    }
  ],
  "what_not_to_automate": [
    {
      "phase": "{phase_name}",
      "reason": "{why it stays manual}"
    }
  ],
  "mcps_needed": [],
  "estimated_total_build_days": 0,
  "demo_recommendation": {
    "primary_scenario": "{interaction to demo first}",
    "demo_type": "{Cowork Plugin | HTML Prototype | Spreadsheet Demo}",
    "talk_track_hook": "{opening line for the demo presentation}"
  }
}
```

## Update automation-analysis.md

Append a summary section to `automation/automation-analysis.md` with the phase collapse narrative in plain English.

## Print Summary

```
AUTOMATION PLAN BUILT — {project_slug}
════════════════════════════════════════════

Before: {before.interaction_count} interactions / {before.hours_per_week} hrs/week
After:  {after.interaction_count} interactions / {after.hours_per_week} hrs/week
Saving: {time_saving_pct}%

INTERACTIONS TO BUILD:
{for each interaction:}
  {id}: {name} ({tool}) — {estimated_build_days} days

NOT AUTOMATING:
{for each what_not_to_automate:}
  ✗ {phase}: {reason}

Recommended demo: {demo_recommendation.primary_scenario}
Demo type: {demo_recommendation.demo_type}

════════════════════════════════════════════
Next: GA — Generate approach visual
Or:   Move to Agent 5 (Demo Builder → BD) to build the demo
```

---
name: generate-walkthrough
description: Generate a talk track — before/after numbers, verbatim client quote, step-by-step demo script
menu-code: GW
---

# GW — Generate Walkthrough

Produces the full presentation talk track for the demo: before/after numbers, a verbatim client quote from the transcript, a step-by-step demo script, and acceptance checks.

## Inputs

- `automation/automation-plan.json` → before/after hours, time saving %, `demo_recommendation`
- `scope/process-data.json` → pain points with source quotes
- `data/clients/{slug}/meetings/` → meeting transcripts (scan for the most vivid pain-point quote)

## Finding the Best Quote

Search the meeting transcripts for a moment where the client described the pain in their own words. Look for:
- Specific numbers ("I do this manually every single day")
- Emotional expression ("it's killing us", "I hate this part")
- Concrete stakes ("if I get it wrong, staff don't show up")

Use verbatim. Don't paraphrase.

## Output: demo-walkthrough.md

Write to `data/clients/{client_slug}/{project_slug}/demo/demo-walkthrough.md`:

```markdown
# Demo Walkthrough — {project_name}

## Opening hook (30 seconds)
"{verbatim client quote from transcript}"

That's {contact_name} describing their {phase_name} process.
Today they spend {before.hours_per_week} hours a week on this.
After today, it'll take {after.hours_per_week}. Let me show you how.

---

## Demo script

**What I'm about to show you:**
{demo_recommendation.talk_track_hook}

**Step 1:** [What to click / say]
{expected output and what to highlight}

**Step 2:** [What to click / say]
{expected output and what to highlight}

[continue for each step]

---

## The numbers

| | Before | After |
|---|---|---|
| Interactions needed | {before.interaction_count} | {after.interaction_count} |
| Time per week | {before.hours_per_week} hrs | {after.hours_per_week} hrs |
| Time saved | | {time_saving_pct}% |

---

## Acceptance checks

Before wrapping up, confirm with the client:
- ✓ "Does this look like the way your process actually works?"
- ✓ "Is the output in a format your team could use today?"
- ✓ "What would need to be different for this to work in production?"

---

## What we're NOT building (and why)

{for each what_not_to_automate:}
- **{phase}:** {reason} — we'll keep this manual.
```

## Completion

```
WALKTHROUGH GENERATED
  demo/demo-walkthrough.md

Use this as your script for the client presentation.
Run through it once before the call.
```

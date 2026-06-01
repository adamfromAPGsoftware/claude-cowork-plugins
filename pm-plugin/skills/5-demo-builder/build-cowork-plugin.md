---
name: build-cowork-plugin
description: Generate a working Cowork plugin (SKILL.md + capability prompts) implementing the automation
menu-code: BP
---

# BP — Build Cowork Plugin

Generates a working Claude Cowork plugin that implements the recommended automation. Can be loaded into Claude Desktop and run live on the call.

## Principles from cowork-demo-patterns.md

Read `pm-plugin/references/cowork-demo-patterns.md` before building. Key rules:
- The first message situates the user in the client's world immediately: "Today is Thursday. You have 47 staff to schedule."
- Capability names use the client's language, not technical terms
- Demo data is real: real names, real locations, real constraints
- The output looks like something the client already uses (same format as their spreadsheet / email / roster)
- User-friendly enough that a 10-year-old understands what just happened

## Files to Generate

**`data/clients/{client_slug}/{project_slug}/demo/SKILL.md`:**
- YAML frontmatter: `name`, `description`, `skill-id`
- Identity: who the agent is in the client's language
- On Activation: the situating first message with real data
- Capabilities: 2–3 capabilities matching the automation interactions

**Per-capability files in `demo/capabilities/`:**
- One `.md` file per capability
- Each starts with real client context (loaded from the process-data real names)
- Step-by-step flow the user follows
- Output format matches what the client would recognize (same column names, same terminology)

## Demo Data

Pull from `scope/process-data.json` → `staff_names_observed`, `tools_mentioned`, business rules. If real names are available, use them. If not, use generic but realistic names for the industry.

## Completion

```
COWORK PLUGIN BUILT — {project_slug}
──────────────────────────────────────────────
  demo/SKILL.md
  demo/capabilities/{capability-1}.md
  demo/capabilities/{capability-2}.md

To run live:
  1. Open Claude Desktop
  2. Settings → Extensions → Add → point to demo/SKILL.md
  3. Type /{skill-name} to activate
```

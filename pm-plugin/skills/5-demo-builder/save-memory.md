---
name: save-memory
description: Save session state to the demo-builder sidecar
menu-code: SM
---

# Save Memory (SM)

Saves current session state to `pm-plugin/data/.memory/demo-builder-sidecar/index.md`.

## Format

Append to the index:

```markdown
## Session {ISO 8601 date}

**Client:** {client_slug} — {display_name}
**Project:** {project_slug}
**Demo type:** {Cowork Plugin | HTML Prototype | Spreadsheet}
**Actions this session:**
- BD: demo built for {primary_scenario}
- BP: SKILL.md generated
- BT: prototype at demo/prototype/index.html
- GW: walkthrough generated

**Demo status:** {draft | client review pending | approved}
**Notes:** {any context for next session}
```

Confirm: "Session saved."

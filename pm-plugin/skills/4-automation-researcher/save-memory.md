---
name: save-memory
description: Save session state to the automation-researcher sidecar
menu-code: SM
---

# Save Memory (SM)

Saves current session state to `pm-plugin/data/.memory/automation-researcher-sidecar/index.md`.

## Format

Append to the index:

```markdown
## Session {ISO 8601 date}

**Client:** {client_slug} — {display_name}
**Project:** {project_slug}
**Actions this session:**
- AP: {N} phases classified, {N} full-auto, {N} HITL, {N} manual
- RS: {N} candidates researched
- BA: plan built — {time_saving_pct}% time saving, {N} interactions
- GA: approach visual generated

**Recommended demo:** {interaction name}
**Notes:** {context for next session}
```

Confirm: "Session saved."

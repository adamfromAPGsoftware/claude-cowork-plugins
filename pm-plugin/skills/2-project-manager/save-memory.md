---
name: save-memory
description: Save session state to the project-manager sidecar
menu-code: SM
---

# Save Memory (SM)

Saves the current session state to `pm-plugin/data/.memory/project-manager-sidecar/index.md`.

## What to Save

- Last active client and project
- Meetings analyzed in this session
- Tasks created in this session (task IDs + titles)
- Open blockers or issues worth flagging next session
- Any context worth preserving

## Format

Append to `pm-plugin/data/.memory/project-manager-sidecar/index.md`:

```markdown
## Session {ISO 8601 date}

**Client:** {client_slug} — {display_name}
**Project:** {project_slug}
**Actions this session:**
- SI: {N} meetings synced, {N} materials cataloged
- EA: {N} action items extracted, {N} decisions, {N} blockers
- CT: {N} tasks created
- {other actions}

**Open blockers:**
- {BLK-ID}: {title}

**Notes:** {any relevant context for next session}
```

Confirm: "Session saved."

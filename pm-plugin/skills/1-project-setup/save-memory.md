---
name: save-memory
description: Save session state to the project-setup sidecar
menu-code: SM
---

# Save Memory (SM)

Saves the current session state to `pm-plugin/data/.memory/project-setup-sidecar/index.md`.

## What to Save

- Last active client slug and display name
- Last active project slug and project name
- Any proposals generated in this session (client → project → status)
- Any invoices created (invoice ID, type, amount)
- Notes or context worth preserving for the next session

## Format

Append to `pm-plugin/data/.memory/project-setup-sidecar/index.md`:

```markdown
## Session {ISO 8601 date}

**Client:** {client_slug} — {display_name}
**Project:** {project_slug} — {project_name}
**Actions:**
- {action taken}
- {action taken}

**Notes:** {any relevant context}
```

Confirm: "Session saved to sidecar memory."

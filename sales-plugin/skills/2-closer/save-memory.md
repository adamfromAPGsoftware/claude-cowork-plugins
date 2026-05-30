---
name: save-memory
description: Save current session context to memory
menu-code: SM
---

# [SM] Save Memory

Save a compact summary of this session to the skill memory sidecar.

## Steps

1. Write a short session log entry to `{project-root}/apg-sales-plugin/skills/2-closer/memory.md` (create if missing):

```markdown
## {YYYY-MM-DD} Session

**Client:** {slug} ({company_name})
**Capabilities run:** {SC / CO / GP / GC / FE — list what was done}
**Outputs:**
  - {file paths written}
**Notes:**
  - {anything non-obvious worth remembering next session}
```

2. Confirm: "Session saved to memory."

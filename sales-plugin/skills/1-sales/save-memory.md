---
name: save-memory
description: Explicitly save current session context to memory.md
menu-code: SM
---

# Save Memory

Persist the current session context to `skills/1-sales/memory.md` (within this skill folder).

## Process

1. **Read current memory** — Load `memory.md` from this skill folder.
2. **Update sections in place:**
   - **Active Sequences** — leads currently in sequence with their label, step, and next-due date
   - **Last Run** — when, which capability, leads scanned, drafts created, sequences completed, human-review flag count
   - **Notes** — any patterns, observations, or things to try next (keep to a handful of bullets)
3. **Keep it compact** — memory.md is loaded into context every session. If a section is growing past ~20 lines, summarise and trim.

## Output

Confirm with a one-line summary: "Memory saved. {what-was-updated}"

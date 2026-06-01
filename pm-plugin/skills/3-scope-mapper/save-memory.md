---
name: save-memory
description: Save session state to the scope-mapper sidecar
menu-code: SM
---

# Save Memory (SM)

Saves current session state to `pm-plugin/data/.memory/scope-mapper-sidecar/index.md`.

## What to Save

- Last active client and project
- Materials analyzed (counts and types)
- Process map status (phases built, pending review)
- Client feedback or correction notes
- What still needs to be done

## Format

Append to `pm-plugin/data/.memory/scope-mapper-sidecar/index.md`:

```markdown
## Session {ISO 8601 date}

**Client:** {client_slug} — {display_name}
**Project:** {project_slug}
**Actions this session:**
- IM: {N} Looms, {N} sheets, {N} transcripts analyzed
- PM: {N} phases, {N} steps built
- GV: process-map.html generated

**Client review status:** {pending | approved with changes | approved}
**Notes:** {any feedback or context}
```

Confirm: "Session saved."

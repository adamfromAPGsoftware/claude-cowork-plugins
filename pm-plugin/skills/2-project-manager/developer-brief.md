---
name: developer-brief
description: Generate a standalone HTML developer brief with all project context
menu-code: DB
---

# DB — Developer Brief

Generates a standalone HTML developer brief for the current project — all context a developer needs without access to the full PM system.

## Steps

1. **Verify project-data.json exists** — if not, run SI first.

2. **Run generator:**
```bash
python3 pm-plugin/scripts/generate_dev_brief.py \
  --client-slug {client_slug} \
  --project-slug {project_slug}
```

3. **Report output:**
```
DEVELOPER BRIEF GENERATED
  HTML: data/clients/{client_slug}/{project_slug}/handoff/developer-brief.html

Open in browser to review, then share with your developer.
```

4. **Describe what's in the brief** (summarize the sections so the user knows what was generated):
   - Project overview and scope (in scope / out of scope)
   - All open action items with source context
   - All decisions made
   - Open blockers
   - Meeting summaries
   - Key resources and materials

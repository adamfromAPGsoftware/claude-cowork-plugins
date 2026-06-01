---
name: handoff-package
description: Generate meeting extractions, resource index, and handoff materials for a project
menu-code: HP
---

# HP — Handoff Package

Generates a complete handoff package for a project — meeting extraction summaries, a resource index, and a developer portal HTML.

## Steps

1. **Verify project-data.json exists** — check meeting and action item counts.

2. **Generate meeting extractions** — for each analyzed meeting in `project-data.json.meetings[]`:
   - Summarize key points, decisions, and action items from that meeting
   - Write to `data/clients/{client_slug}/{project_slug}/handoff/meeting-extractions/{meeting_id}.json`

3. **Generate resource index** — list all materials in `data/clients/{client_slug}/materials/`:
   - Group by type (Looms, Sheets, Docs)
   - Include file name, size, and any description from materials-summary.json if it exists
   - Write to `data/clients/{client_slug}/{project_slug}/handoff/resource-index.html`

4. **Generate developer portal** — a single HTML page linking to:
   - The process map (if `scope/process-map.html` exists)
   - The automation approach (if `automation/automation-approach.html` exists)
   - Meeting extraction summaries
   - The resource index
   - Run:
```bash
python3 pm-plugin/scripts/generate_developer_portal.py \
  --client-slug {client_slug} \
  --project-slug {project_slug}
```

5. **Print summary:**
```
HANDOFF PACKAGE GENERATED
══════════════════════════════════════════════

  Meeting extractions:   {N} meetings summarized
  Resource index:        {N} files cataloged
  Developer portal:      data/clients/{slug}/{project}/handoff/developer-portal/index.html

Share the developer-portal/ folder with your developer.

══════════════════════════════════════════════
```

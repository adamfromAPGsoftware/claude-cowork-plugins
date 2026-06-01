---
name: sync
description: Sync meeting transcripts and materials for a client project
---

Sync all inputs for the active client project.

Activate the `2-project-manager` agent and run [SI] Sync Inputs to:
- Scan `data/clients/{slug}/meetings/` for new transcripts
- Scan `data/clients/{slug}/materials/` for new files
- Pull from Fathom (if `integrations.fathom.enabled: true` in config.yaml)
- Update `project-data.json` with new meetings and materials

---
name: scope
description: Build and visualize the process map for a client project
---

Build the process map for the active client project.

Activate the `3-scope-mapper` agent and run [PM] Build Process Map → [GV] Generate Visual to:
- Synthesize all ingested materials into a granular process map
- Output `scope/process-map.md` (Mermaid flowchart) and `scope/process-data.json`
- Render `scope/process-map.html` — the branded client-facing visual

Run after `/pm:ingest` has completed.

---
name: generate-visual
description: Render process-map.html — a branded, interactive client-facing process map
menu-code: GV
---

# GV — Generate Visual

Renders `process-map.html` from `process-data.json` — a self-contained, branded, interactive HTML deliverable the client can review in a browser.

## Pre-flight

Verify `scope/process-data.json` exists. If not, run PM first.

## Steps

1. **Run generator:**
```bash
python3 pm-plugin/scripts/generate_process_map.py \
  --client-slug {client_slug} \
  --project-slug {project_slug}
```

2. **Report output:**
```
PROCESS MAP VISUAL GENERATED
  HTML: data/clients/{client_slug}/{project_slug}/scope/process-map.html

Open in browser and share the file with your client for review.
```

3. **Describe what's in the deliverable:**
   - Interactive BPMN-style process diagram with zoom/pan
   - Phase collapse and expansion
   - Click on any step to see its business rules and source citations
   - Two tabs: Process Diagram + Reference tables (pain points, business rules, citations)
   - Branded with colors from `config.yaml`

4. **Client review prompt** — suggest the user share the HTML with the client and ask:
   > "Does this accurately represent how your process works today? Any steps missing or labelled incorrectly?"

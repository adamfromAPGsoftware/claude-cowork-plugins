---
name: generate-approach
description: Render automation-approach.html showing the phase collapse and time savings
menu-code: GA
---

# GA — Generate Approach Visual

Renders `automation-approach.html` from `automation-plan.json` — a client-facing visual showing the phase collapse, time savings, and build plan.

## Pre-flight

Verify `automation/automation-plan.json` exists. If not, run BA first.

## Steps

1. **Run generator:**
```bash
python3 pm-plugin/scripts/generate_automation_approach.py \
  --client-slug {client_slug} \
  --project-slug {project_slug}
```

2. **Report output:**
```
AUTOMATION APPROACH VISUAL GENERATED
  HTML: data/clients/{client_slug}/{project_slug}/automation/automation-approach.html

Open in browser and share with your client.
```

3. **Describe what's in the deliverable:**
   - Three tabs: Phase Collapse view, Time Savings breakdown, Build Plan
   - Before/after interaction comparison
   - Expandable panels for each interaction with detail
   - "What we won't automate and why" section
   - Branded with colors from config.yaml

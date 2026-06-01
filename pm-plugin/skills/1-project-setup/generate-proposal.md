---
name: generate-proposal
description: Generate or regenerate the proposal PDF from an existing proposal-spec.json
menu-code: GP
---

# Generate Proposal (GP)

Re-renders the proposal from `proposal-spec.json`. Use this after editing the spec without re-running the full CP flow.

## Steps

1. **Select project** — List project folders under `data/clients/{client_slug}/`. Ask which one to regenerate if more than one.

2. **Verify spec** — Confirm `data/clients/{client_slug}/{project_slug}/proposal-spec.json` exists. If not, suggest running CP instead.

3. **Run generator:**
```bash
python3 pm-plugin/scripts/generate_proposal.py \
  --client-slug {client_slug} \
  --project-slug {project_slug}
```

4. **Report output:**
```
PROPOSAL REGENERATED
  HTML: data/clients/{client_slug}/{project_slug}/proposal.html
  PDF:  data/clients/{client_slug}/{project_slug}/proposal.pdf
```

5. **Verify key sections** — read back the spec and confirm the pricing, scope, and any payment section rendered correctly.

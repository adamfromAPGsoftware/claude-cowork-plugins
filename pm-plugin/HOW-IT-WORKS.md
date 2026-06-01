# How It Works — PM Plugin

A complete client delivery pipeline in 6 stages.

---

## The Core Workflow

```
SETUP              → Configure the plugin for your business
NEW CLIENT         → Create a client record and folder
NEW PROJECT        → Collect scope, generate a branded proposal
SYNC               → Pull meeting transcripts + materials
INGEST             → Analyze all materials → build materials index
SCOPE MAP          → Build process map → render interactive visual
RESEARCH           → Analyze process → research tools → automation plan
DEMO               → Build Cowork plugin / prototype + talk track
```

Each stage produces output files that the next stage consumes. You can pause between any two stages.

---

## Stage 1: Setup (`/pm:setup`)

**Agent:** 0-setup  
**Output:** `config.yaml`

Walk through 5 sections: company identity, consultant profile, brand colors, pricing & tax defaults, integrations (CRM and Fathom — both optional). Configuration is written to `config.yaml`. All downstream scripts and agents read from there.

---

## Stage 2: New Client (`/pm:new-client`)

**Agent:** 0-setup [NC]  
**Output:** `data/clients/{slug}/client.json`, `meetings/`, `materials/`

Creates the client folder structure. After creation, drop client-provided files into `materials/looms/`, `materials/sheets/`, or `materials/docs/`. Drop meeting transcripts into `meetings/{date-title}/transcript.txt`.

**Manual file drop format for meetings:**
```
data/clients/{client_slug}/meetings/
  2024-03-15-planning-call/
    transcript.txt        ← full meeting transcript text
    metadata.json         ← optional: { "title": "Planning Call", "date": "2024-03-15", "source_url": "..." }
```

---

## Stage 3: New Project (`/pm:new-project`)

**Agent:** 1-project-setup [CP]  
**Output:** `data/clients/{slug}/{project}/project.json`, `proposal-spec.json`, `proposal.html`, `proposal.pdf`

Collects the engagement scope (description, what's in/out, milestones, pricing). Generates a branded proposal using brand tokens from `config.yaml`. Pricing is fully configurable: currency, tax label, tax %, deposit %. R&D Tax offset can be enabled or hidden.

If `integrations.crm.enabled: true` in config.yaml: optionally creates a deposit invoice in your CRM.

---

## Stage 4: Sync (`/pm:sync`)

**Agent:** 2-project-manager [SI]  
**Output:** `data/clients/{slug}/{project}/project-data.json` (created or updated)

Scans `meetings/` and `materials/` for new files. If Fathom is enabled, pulls from the Fathom API first. Creates `project-data.json` with a meeting catalog and materials index. 

---

## Stage 5: Ingest (`/pm:ingest`)

**Agent:** 3-scope-mapper [IM]  
**Output:** `data/clients/{slug}/{project}/scope/materials-summary.json`

Analyzes each material type:
- **Looms** → extracts topics, tools mentioned, staff names, pain points
- **Sheets** → extracts column names, data types, row volume
- **Transcripts** → notes workflow steps and business rules
- **Docs** → skims for process descriptions and constraints

The `materials-summary.json` is the index used by the process map builder.

---

## Stage 6: Scope Map (`/pm:scope`)

**Agent:** 3-scope-mapper [PM] → [GV]  
**Output:** `scope/process-map.md`, `scope/process-data.json`, `scope/process-map.html`

Synthesizes all ingested materials into a granular process map. Every step, decision, and business rule is cited to its source material. Standard: "could a 10-year-old explain this back?"

`process-map.html` is a self-contained interactive client-facing deliverable — zoom/pan diagram, click-to-detail, source citations. Share this with the client for review.

---

## Stage 7: Research (`/pm:research`)

**Agent:** 4-automation-researcher [AP] → [RS] → [BA]  
**Output:** `automation/automation-candidates.json`, `automation/automation-analysis.md`, `automation/automation-plan.json`

Three steps:
1. **AP — Analyse:** classify each process phase as full-auto / human-in-the-loop / assisted / keep manual
2. **RS — Research:** find the best tool for each automation candidate (Cowork plugin, MCP, n8n, custom)
3. **BA — Build Plan:** design the phase collapse — the fewest interactions that eliminate the most manual work

The `automation-plan.json` includes a `demo_recommendation` specifying which interaction to demo and what format to use.

Run `[GA] Generate Approach` to render `automation-approach.html` — a visual client deliverable showing the phase collapse and time savings.

---

## Stage 8: Demo (`/pm:demo`)

**Agent:** 5-demo-builder [BD]  
**Output:** `demo/SKILL.md`, `demo/demo-prompt.md`, `demo/demo-brief.md`, `demo/demo-walkthrough.md`

Builds a working demo from the automation plan using real client data. The demo type matches the recommended approach:

| Demo type | When | Output |
|---|---|---|
| Cowork Plugin | AI-driven tasks with rules and judgment | `SKILL.md` loadable in Claude Desktop |
| HTML Prototype | Visual interfaces, forms, dashboards | `prototype/index.html` (offline) |

Run `[GW] Generate Walkthrough` for the full talk track: verbatim client quote, before/after numbers, step-by-step demo script, acceptance checks.

---

## Optional Flows

### Meeting Management (Project Manager)

After syncing inputs (`/pm:sync`):
- **EA — Extract Actions:** analyze transcripts for action items, decisions, blockers
- **CT — Create Tasks:** convert action items to tracked tasks (local by default, CRM push optional)
- **ET — Execute Task:** assemble full developer context for a specific task

### Developer Handoff

Run `/pm:brief` to generate `developer-brief.html` — all project context in a shareable HTML file.

Run Agent 2 [HP] Handoff Package for a complete package: meeting extractions, resource index, developer portal.

---

## Integration Options

All integrations are optional and configured in `config.yaml`.

| Integration | What it enables | Config |
|---|---|---|
| CRM (via MCP) | Invoice creation, CRM task push | `integrations.crm.enabled: true` |
| Fathom | Automatic transcript sync | `integrations.fathom.enabled: true` |
| WeasyPrint | PDF proposals | Install via `pip install weasyprint` |

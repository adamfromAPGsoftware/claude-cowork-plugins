# PM Plugin — Plugin Wiki

Auto-loaded by Claude Code any time a file in this plugin is touched.

---

## What This Plugin Does

Manages the full project delivery pipeline for client engagements — from kicking off a project with a branded proposal, through meeting extraction and task tracking, to scope mapping, automation research, and working demos.

The plugin is designed for consultants and agencies who do bespoke process automation work. It does not require any CRM — everything is tracked locally in `data/clients/`. CRM integration, Fathom transcript sync, and invoicing are all optional.

---

## Entry Points

| Command | Agent / code | What it does |
|---|---|---|
| `/pm:setup` | 0-setup [SW] | Configure the plugin for your business — writes config.yaml |
| `/pm:new-client` | 0-setup [NC] | Create a new client folder and client.json |
| `/pm:new-project` | 1-project-setup [CP] | Create a new project: collect scope, generate proposal |
| `/pm:sync` | 2-project-manager [SI] | Scan for new meeting transcripts and materials |
| `/pm:ingest` | 3-scope-mapper [IM] | Analyze all client materials → materials-summary.json |
| `/pm:scope` | 3-scope-mapper [PM]+[GV] | Build process map and generate interactive HTML visual |
| `/pm:research` | 4-automation-researcher [AP]+[RS]+[BA] | Full automation research pipeline |
| `/pm:demo` | 5-demo-builder [BD] | Build a working demo from the automation plan |
| `/pm:brief` | 2-project-manager [DB] | Generate HTML developer brief |
| `/pm:status` | Any | Show all clients and their pipeline stage |

Agent codes (`SI`, `EA`, `CT`, etc.) map to files in `skills/{N}-{name}/`. E.g. `SI` loads `skills/2-project-manager/sync-inputs.md`.

---

## Source of Truth

**`pm-plugin/config.yaml`** is the global business config — company identity, brand colors, pricing defaults, and integration settings. Every agent reads it on activation.

**`data/clients/{client_slug}/client.json`** is the client record — contact details, CRM IDs (if applicable), and list of projects.

**`data/clients/{client_slug}/{project_slug}/project.json`** is the project record — scope, pricing, status, and CRM IDs (if enabled).

**`data/clients/{client_slug}/{project_slug}/project-data.json`** is the PM state — meetings cataloged, action items extracted, tasks created. Written by Agent 2 (SI, EA, CT).

---

## Data Flow

```
config.yaml  (setup once)
     │
     ├── Agent 0: Setup     → configures business config + creates clients
     │
     ├── Agent 1: Project   → creates project.json + proposal-spec.json + proposal HTML/PDF
     │
     ├── Agent 2: PM        → syncs meetings/materials → extracts actions → tracks tasks
     │
     ├── Agent 3: Scope     → ingests materials → builds process-map.md + process-data.json + HTML
     │
     ├── Agent 4: Research  → analyzes map → researches tools → builds automation-plan.json + HTML
     │
     └── Agent 5: Demo      → builds SKILL.md + prototype + demo-walkthrough.md
```

---

## External Services & Env Vars

All secrets in **repo-root `.env`**. Only add what you use — everything is optional.

| Service | Purpose | Required env key | Config flag |
|---|---|---|---|
| Fathom | Meeting transcript sync | `FATHOM_API_KEY` | `integrations.fathom.enabled` |
| Your CRM (via MCP) | Invoicing, task push | Configured at OS/harness level | `integrations.crm.enabled` |
| WeasyPrint | PDF proposal generation | None — pip install | Always available if installed |

---

## Client Data Directory Structure

```
data/clients/{client_slug}/
  client.json                        ← client record
  meetings/                          ← meeting transcripts (drop here or Fathom sync)
    {date-title-slug}/
      transcript.txt
      metadata.json                  ← optional: title, date, source_url
  materials/                         ← client-provided files
    looms/                           ← Loom transcripts
    sheets/                          ← Spreadsheets / CSVs
    docs/                            ← PDFs, Word docs, etc.
  {project_slug}/
    project.json                     ← project record
    proposal-spec.json               ← scope inputs for proposal generator
    proposal.html                    ← rendered proposal
    proposal.pdf                     ← PDF (requires WeasyPrint)
    project-data.json                ← PM state: meetings, actions, decisions, tasks
    scope/
      materials-summary.json         ← materials index (from Agent 3 IM)
      process-map.md                 ← Mermaid flowchart
      process-data.json              ← structured process data
      process-map.html               ← interactive client-facing visual
    automation/
      automation-candidates.json
      automation-analysis.md
      automation-plan.json
      automation-approach.html
    demo/
      SKILL.md                       ← Claude Desktop skill
      demo-prompt.md                 ← paste-into-chat version
      demo-brief.md                  ← pre-call cheat sheet
      demo-walkthrough.md            ← full talk track
      capabilities/                  ← per-capability prompt files
      prototype/index.html           ← clickable HTML prototype (if BT run)
    handoff/
      developer-brief.html
      meeting-extractions/
      resource-index.html
      developer-portal/index.html
```

---

## Scripts

| Script | Purpose | Invoked by |
|---|---|---|
| `_config.py` | Shared config loader — `load_config()`, `get_brand_tokens()`, `get_pricing_config()` | Imported by all scripts |
| `generate_proposal.py` | Renders proposal HTML + PDF from `proposal-spec.json` | Agent 1 [CP], [GP] |
| `generate_process_map.py` | Renders `process-map.html` from `process-data.json` | Agent 3 [GV] |
| `generate_automation_approach.py` | Renders `automation-approach.html` from `automation-plan.json` | Agent 4 [GA] |
| `generate_dev_brief.py` | Renders `developer-brief.html` | Agent 2 [DB] |
| `generate_developer_portal.py` | Renders `developer-portal/index.html` | Agent 2 [HP] |
| `generate_handoff.py` | Generates meeting extractions + resource index | Agent 2 [HP] |
| `fetch-transcripts.py` | Fetches Fathom transcripts by client slug | Agent 2 [SI] (if Fathom enabled) |

All brand tokens (colors, logo, company name) come from `config.yaml` via `_config.py`. Nothing is hardcoded.

---

## Conventions

- **Agent memory** is stored in `data/.memory/{agent-name}-sidecar/index.md`. Each agent appends to this file on [SM] Save Memory.
- **No hardcoded brand values.** All proposal/visual scripts read from `config.yaml` via `_config.py`.
- **CRM is optional.** All agents check `config.yaml → integrations.crm.enabled` before making CRM calls. Default is disabled.
- **Fathom is optional.** Agent 2 [SI] checks `integrations.fathom.enabled`. If disabled, transcript files must be dropped manually.
- **Idempotent operations.** IM (Ingest Materials) and SI (Sync Inputs) can be re-run — they extend, not overwrite.
- **Sequential IDs** for action items, decisions, blockers: ACT-001, DEC-001, BLK-001, TASK-001.
- **Kebab-case** for client and project slugs.

---

## Where to Look for X

| Looking for | Look here |
|---|---|
| Business config (company, pricing, integrations) | `config.yaml` |
| Client contact details | `data/clients/{slug}/client.json` |
| Project scope and status | `data/clients/{slug}/{project}/project.json` |
| Project pricing | `data/clients/{slug}/{project}/project.json → pricing` |
| Proposal content | `data/clients/{slug}/{project}/proposal-spec.json` |
| Meeting transcripts | `data/clients/{slug}/meetings/` |
| Client materials | `data/clients/{slug}/materials/` |
| Action items and tasks | `data/clients/{slug}/{project}/project-data.json → action_items + tasks` |
| Process map data | `data/clients/{slug}/{project}/scope/process-data.json` |
| Automation plan | `data/clients/{slug}/{project}/automation/automation-plan.json` |
| Demo files | `data/clients/{slug}/{project}/demo/` |
| Agent memory | `data/.memory/{agent-name}-sidecar/index.md` |
| Brand tokens for scripts | `config.yaml → brand.colors` (loaded by `_config.py`) |
| Secrets / API keys | repo-root `.env` |
| Plugin manifest | `.claude-plugin/plugin.json` |
| Skill capability menus | `skills/{N}-{name}/SKILL.md` |
| Capability prompts | `skills/{N}-{name}/{capability}.md` |

---

## Gotchas

- **WeasyPrint required for PDF.** Install with `pip install weasyprint`. Without it, proposals are HTML-only.
- **First run each agent.** Each agent's SKILL.md creates its sidecar memory on first activation. If you get a "sidecar not found" error, just activate the agent once.
- **project-data.json is append-only.** Never delete action items or decisions — mark them `"status": "wont_do"` or `"status": "resolved"` instead.
- **Meetings are detected by folder structure.** Drop transcript files into `data/clients/{slug}/meetings/{date-slug}/transcript.txt`. A `metadata.json` alongside it is optional but improves the meeting listing display.
- **The demo uses real client data.** Agent 5 reads `staff_names_observed` from `materials-summary.json`. Make sure IM has been run before BD.

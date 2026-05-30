# APG Pipeline

Shared pipeline config loaded by all APG agents on activation. Provides cross-agent awareness of the full workflow.

## Offer Branching

The sales pipeline (Skills 1-2) is **offer-agnostic** — it runs identically for any offer (`audit`, `cowork-plugins`, etc.). The delivery pipeline branches based on `offer_id` after the follow-up email is sent:

- `offer_id == "audit"` → continue into audit-plugin pipeline (Skills 3-6 below)
- Other offers → engagement completes at GFE; delivery handled by the relevant plugin or manually

**Sales data lives in Google Sheets** (per-offer sheet, resolved from `data/offers/{offer_id}/offer.json → leads_sheet.sheet_id`). Each lead row tracks contact info, status, and artefact timestamps. Local `clients/{slug}/{offer_id}/` stores research blobs (research.json, phone-analysis.json, prospect-brief.md). `clients/{slug}/meetings/` is shared across offers.

`clients.json` at the repo root is **audit portal config only** (portal URLs, section visibility, allowed emails). It is owned by the audit plugin's deploy infrastructure and should not be read or written by the sales plugin.

## Plugin Split

| Plugin | Skills | Data Store | Purpose |
|--------|--------|------------|---------|
| **apg-sales-plugin** | 1-call-prep, 2-sales-closer | Google Sheet (per offer) + `clients/{slug}/{offer_id}/` | Offer-agnostic pre/post discovery, nurture |
| **apg-audit-plugin** | 3-audit-extractor, 4-improvement-researcher, 5-deliverable-builder, 6-solution-designer | `clients/{slug}/audit/audit-data.json` + Supabase CRM | Audit extraction, analysis, deliverables, solution design |

## CRM Integration (Audit Plugin Only)

- **Skills 3-6** → update CRM (Supabase via `apg-crm` MCP) project tasks and add task comments
- **Skills 1-2** → write to Google Sheet only, no Supabase CRM
- **Data flow**: one-way, local files → CRM. CRM IDs stored in `crm` block of `audit-data.json`
- **Best-effort**: CRM failures never block the pipeline

## Central Pricing

All cost calculations, tier assignments, and build estimates MUST reference:
**`${CLAUDE_PLUGIN_ROOT}/context/pricing/apg-pricing.md`** — single source of truth for APG pricing.

## Agents & Capabilities

| Agent | Code | Capability | Description | Runs When | Data Written |
|-------|------|------------|-------------|-----------|-------------|
| 1. Call Prep | NC | new-client | Search Sheet → create lead row + scaffold `clients/{slug}/{offer_id}/` | New prospect | Sheet Leads row |
| 1. Call Prep | RC | research-client | Research website + industry; cache in `research.json` | Before call | `{slug}/{offer_id}/research.json` + Sheet `research_completed_at` |
| 1. Call Prep | AT | analyze-transcript | Extract buying signals from phone transcript | After phone call | `{slug}/{offer_id}/phone-analysis.json` + Sheet `phone_analyzed_at` |
| 1. Call Prep | BC | build-battle-card | CLOSER framework call prep | Before discovery | `{slug}/{offer_id}/prospect-brief.md` + Sheet `battle_card_generated_at` |
| 2. Sales Closer | GDP | generate-discovery-page | Pre-call: research competitors, generate discovery page | Pre-call | `{slug}/close-page/pre-discovery.html` + Sheet status |
| 2. Sales Closer | GCP | generate-close-page | Post-call: analyse transcript, update discovery page with real findings | Post-call | `{slug}/close-page/close-page.html` + Sheet status |
| 2. Sales Closer | GFE | generate-followup-comms | Post-call: follow-up email and SMS | Post-call | `{slug}/follow-up-emails/` + Sheet status |
| 7. Nurture Sequencer | NDR | daily-nurture-run | Scan post-discovery leads, draft nurture emails | Daily (scheduled) |
| 7. Nurture Sequencer | NSL | single-lead-nurture | Run nurture for a single lead | On demand |
| 7. Nurture Sequencer | NS | nurture-status | Dashboard of all active nurture sequences | On demand |
| 7. Nurture Sequencer | NPR | pause-resume-nurture | Pause or resume a lead's sequence | On demand |
| 3. Audit Extractor | SU | sync-and-update | Sync transcripts + extract into audit-data.json | After every session | Project lookup/create, task board seed, task comments |
| 3. Audit Extractor | AC | audit-check | Completeness + contradiction diagnostics | On demand | — |
| 3. Audit Extractor | GQ | generate-questions | Deliverable readiness, questions, email export | After SU | — |
| 4. Improvement Researcher | TR | research-tool-stack | Research existing tool stack for API + MCP availability. Enriches tools[] in extraction.json. | audit_status = process_map_complete | extraction.json tools[] updated |
| 4. Improvement Researcher | EI | extract-improvements | Synthesise proposed_changes[] from audit data | After TR | Task "EI" → Done |
| 4. Improvement Researcher | RI | research-improvements | Per-change tool research + generate new opportunities | After EI | Task "RI" → Done |
| 4. Improvement Researcher | SA | build-strategic-approaches | Three SaaS implementation strategies (no custom build) | After RI | Task "SA" → Done |
| 4. Improvement Researcher | BO | build-outlook | Phased Gantt (Quick Wins / Core Builds / Future Sprints), short-term and long-term outlook narratives, risks across data flow, storage, AI adoption | After SA | strategy.json `transformation_blueprint` populated, Task "BO" → Done |
| 4. Improvement Researcher | BR | build-and-rate | Estimate weeks, calculate value, write modal content | After BO | Task "BR" → Done |
| 4. Improvement Researcher | TS | build-technical-specs | Swim-lane diagrams, implementation phases, API doc links per change | After BR | Task "TS" → Done |
| 4. Improvement Researcher | VR | verify-research | Multi-agent verification of strategic approaches | After TS | Task "VR" → Done |
| 5. Deliverable Builder | GP | generate-process-map | process-map.html | After SU | Task comment |
| 5. Deliverable Builder | GF | generate-findings | findings.html | After SU | Task comment |
| 5. Deliverable Builder | GV | generate-waste | waste.html | After waste items identified | Task comment |
| 5. Deliverable Builder | GB | generate-blueprint | blueprint.html (AI Blueprint scroll journey) | After Researcher [BR] | Task comment |
| 5. Deliverable Builder | GW | generate-website | client-website.html (progressive unlock) | After any update | Task "Deliverables" → Done |
| 6. Solution Designer | RE | extract-requirements | Internal requirements spec | After VR (pre-presentation) | Task "RE" → Done |
| 6. Solution Designer | BA | build-architecture | Architecture documentation (custom build alternative) | After RE | Task "BA" → Done |
| 6. Solution Designer | BP | build-prototype | Clickable HTML prototype (custom build demo) | After BA | Task "BP" → Done |
| 7. Feedback Reviewer | IF | ingest-feedback | Ingest Loom/video/text review, map feedback to audit items, present for approval | Any time after deliverables exist | reviews.json + audit-manifest.json |
| 7. Feedback Reviewer | AF | apply-feedback | Apply approved feedback to domain files, cascade recalculations, trigger auto-regen | After IF approval | All affected domain files + deliverables regenerated |
| 7. Feedback Reviewer | RH | review-history | Display all review rounds (internal or client-facing proof of human QA) | On demand | — |
| 7. Feedback Reviewer | LP | learn-patterns | Cross-client pattern analysis, process improvement recommendations | On demand | sidecar patterns.md |

## Pipeline Flow

```
PRE-CALL
  Sales Closer [GDP] → competitor research → discovery page (shown on call)

POST-CALL
  Sales Closer [GCP] → analyse transcript → update discovery page with real findings
  Sales Closer [GFE] → follow-up email + SMS

POST-DISCOVERY NURTURE  (automated, runs daily)
  Nurture Sequencer [NDR] → detect scenario → draft personalised emails → log to CRM
  Strategy doc: ${CLAUDE_PLUGIN_ROOT}/context/pipeline/nurture-sequence-strategy.md

SESSIONS 1–N  (repeat after each meeting)
  Extractor [SU] → sync + extract into audit-data.json
  Extractor [GQ] → audit readiness, questions, email
  Builder        → process-map.html, findings.html, waste.html, client-website.html

REVIEW LOOP (optional, any time after deliverables exist — repeatable)
  Feedback Reviewer [IF] → ingest Loom or text review → map feedback to audit items → approval table
  Feedback Reviewer [AF] → apply approved items → auto-regen fires → portal updates

PROCESS MAP COMPLETE  (audit_status = "process_map_complete")
  Researcher [TR] → research existing tool stack for API + MCP availability
  Researcher [EI] → synthesise proposed_changes[] from pain points + optimisations + waste
  Researcher [RI] → per-change tool research + generate new opportunities
  Researcher [SA] → three SaaS implementation strategies (no custom build)
  Researcher [BO] → transformation_blueprint: phases, outlook narratives, risks
  Builder [GB] → blueprint.html (Gantt + 'Where this takes you.' outlook + risks)
  Researcher [BR] → estimate weeks, calculate value, write modal content
  Researcher [VR] → multi-agent verification of strategic approaches

REVIEW LOOP (recommended before presentation)
  Feedback Reviewer [IF] → PM reviews full analyst output → approval table
  Feedback Reviewer [AF] → apply approved items → deliverables auto-regenerate

  Solution Designer [RE] → extract requirements (internal)
  Solution Designer [BA] → architecture documentation (custom build alternative)
  Solution Designer [BP] → clickable prototype (custom build demo)
  Builder [GW] → client-website.html (AI Blueprint section unlocked)

PRESENTATION
  Present blueprint.html + prototype
  Walk through three-tier recommendation → convert to implementation

CONVERSION
  → SOW generation from requirements_spec
```

## Recommended Next Steps

Use this table when an agent finishes and the user asks "what's next?":

| Just finished | Recommend next |
|---------------|----------------|
| Sales Closer [GFE] | Nurture Sequencer runs automatically — lead enters nurture pipeline |
| Extractor [SU] | Extractor [GQ] then Builder [GP] + [GF] + [GV] + [GW] |
| Extractor [GQ] | Another session OR mark audit_status = process_map_complete |
| Builder [GP/GF/GV/GW] | Feedback Reviewer [IF] if PM has a review recorded — else continue to next session |
| Feedback Reviewer [IF] | PM approves items → Feedback Reviewer [AF] |
| Feedback Reviewer [AF] | Deliverables auto-regen. Continue pipeline or another [IF] round |
| Researcher [EI] | Researcher [RI] |
| Researcher [RI] | Researcher [SA] |
| Researcher [SA] | Researcher [BO] then Builder [GB] |
| Researcher [BO] | Builder [GB] (auto-regen) then Researcher [BR] |
| Researcher [BR] | Researcher [VR] |
| Researcher [VR] | Feedback Reviewer [IF] (PM reviews full output before presentation) |
| Feedback Reviewer [AF] (post-VR) | Solution Designer [RE] |
| Solution Designer [RE] | Solution Designer [BA] then [BP] |
| Solution Designer [BP] | Builder [GW] |
| Builder [GW] | Presentation meeting |

## Data Contracts

| From | To | What travels |
|------|----|-------------|
| Extractor → Researcher | audit-data.json | processes[], tools[], pain_points[], optimisations[], waste_items[] |
| Researcher [EI] → [RI] | audit-data.json | proposed_changes[] (source: client), roi_items[] |
| Researcher [RI] → [SA] | audit-data.json | proposed_changes[].research, new proposed_changes[] (source: analyst) |
| Researcher [SA] → Builder [GB] | audit-data.json | strategic_approaches.service_tier_recommendation (three-tier model with plugin cards) |
| Researcher [SA] → [BO] | strategy.json | strategic_approaches, implementation_roadmap (inputs to phase grouping and narratives) |
| Researcher [BO] → Builder [GB] | strategy.json | transformation_blueprint.{phases, short_term_outlook, long_term_outlook, risk_outlook} (drives Gantt + outlook + risks section on blueprint.html) |
| Researcher [SA] → [BR] | audit-data.json | strategic_approaches{} informs value and implementation estimates |
| Researcher [BR] → [VR] | audit-data.json | proposed_changes[].implementation, .value, .modal_content |
| Researcher [VR] → Solution Designer [RE] | audit-data.json | proposed_changes[], strategic_approaches{} (verified) |
| Solution Designer [RE] → [BA] → [BP] | audit-data.json | requirements_spec{}, architecture_doc{}, prototype |
| Solution Designer [BP] → Builder [GW] | audit-data.json | Full audit-data.json → client-website.html (final unlock) |

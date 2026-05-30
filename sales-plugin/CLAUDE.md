# APG Sales Plugin — Plugin Wiki

> Auto-generated. Refresh with /refresh-plugin-wiki apg-sales-plugin.
> Last rebuilt: 2026-05-18

Auto-loaded by Claude Code any time a file in this plugin is touched.

---

## What This Plugin Does

Manages the full B2B sales pipeline and pre-conversion closing deliverables.

- **`1-sales`** agent: reads active leads directly from the CRM, classifies them, drafts personalised follow-up emails and SMS, and creates Gmail drafts for review. No Google Sheets. No Kanban server.
- **`3-reengage`** agent: works exclusively with leads in the Re-engage CRM stage — tiers by silence duration, drafts reactivation emails, restores responsive leads to the active pipeline, or archives frozen non-responders.
- **`2-closer`** agent: works from `clients/{slug}/` folders with no pipeline dependency to generate proposals and follow-up emails.

---

## Entry Points

| Command | Agent code | What it does |
|---------|-----------|-------------|
| `/sales:1-sales` | — | Activate the sales pipeline agent |
| `/sales:classify` | `CL` | Classify active leads using CRM comms history |
| `/sales:draft` | `DR` | Draft follow-ups for leads due today |
| `/sales:send` | `SD` | Create Gmail draft / send SMS for approved lead |
| `/sales:call-lead` | `CL2` | Initiate Twilio bridge call to a lead |
| `/sales:build-nurture-playbook` | `BNP` | Rebuild `data/sequences.yaml` from Exa research |
| `/sales:close` | — | Activate the closer agent (proposals and follow-ups from client folders) |
| `/sales:3-reengage` | — | Activate the re-engagement specialist |

---

## Source of Truth

**The CRM (Supabase via HTTP MCP at `your-crm.example.com/api/mcp`) is the single source of truth for leads and communication history.**

- Lead data is read live via `list_leads`, `get_lead`, `list_contact_emails`, `list_contact_sms`, `list_contact_calls`, `list_contact_meetings`
- Classification results stored as `[CLASSIFICATION]` prefixed lead comments
- AI context stored as `[AI-CONTEXT]` prefixed lead comments
- Nurture send records stored as `[NURTURE-SEND]` prefixed lead comments (these are the cadence cursors)
- Nurture cadence and skeletons: `data/sequences.yaml`

---

## External Services

| Service | Purpose | Required |
|---------|---------|---------|
| CRM MCP (`apg-crm`) | Lead CRUD, contact comms, SMS send | Yes — declared in `apg-audit-plugin/.mcp.json` |
| Gmail MCP | Create email drafts (`create_draft`) | Yes — for email follow-ups |
| Twilio (via `scripts/twilio-call-lead.py`) | Bridge call initiation | For call-lead only |
| Exa MCP | Web research for `[BNP]` and `[CL]` | For playbook building and classification |

`.mcp.json` is empty `{}` — MCP servers come from the parent OS harness or `apg-audit-plugin`.

---

## Gotchas

- **No leads.json.** CRM is queried live every time. There is no local cache to sync or refresh.
- **Gmail drafts only for email.** Nothing auto-sends. Adam reviews and sends from Gmail.
- **SMS sends immediately** via CRM `send_sms` after inline approval in conversation.
- **[NURTURE-SEND] comments are the cadence cursor.** The `[DR]` skill uses these comment timestamps to determine what's due today. If a comment is missing or malformed, the lead appears at step 0.
- **Reply stops the sequence.** `[DR]` checks for inbound emails after the last `[NURTURE-SEND]` and skips leads that have replied.
- **Two-legged Twilio bridge.** Flow: Twilio rings `MY_PERSONAL_MOBILE` → you answer → Twilio bridges to lead. TwiML served by Cloudflare Worker at `your-domain.example.com/twilio/bridge.xml` (not in this repo).
- **`sequences.yaml` is the only cadence config.** No per-offer cadence files. One file for all leads.
- **Re-engage skill (`3-reengage`) is separate.** It only touches Re-engage stage leads. The `1-sales` skill only touches New/Booking/Discovery/Awaiting Decision.

---

## Skill 1: Active Pipeline Capabilities

| Code | Name | What it does |
|------|------|-------------|
| **PR** | pipeline-review | Pull active leads (4 stages), show grouped summary |
| **CL** | classify-leads | Deep-classify via CRM comms, write results back to CRM |
| **DR** | draft-followups | Identify due-today leads, draft inline for review |
| **SD** | send-approved | Create Gmail draft / send SMS, log [NURTURE-SEND] comment |
| **CL2** | call-lead | Initiate Twilio bridge call |
| **BNP** | build-nurture-playbook | Rebuild sequences.yaml via Exa research |
| **SM** | save-memory | Save session notes |

## Skill 3: Re-engage Capabilities

| Code | Name | What it does |
|------|------|-------------|
| **RS** | review-stale | Pull Re-engage leads, tier by silence duration |
| **RC** | reclassify | Assign RE_WARM/RE_COOL/RE_FROZEN via CRM comms |
| **DR** | draft-reactivation | Draft reactivation emails from RE_* sequences |
| **SD** | send-approved | Create Gmail draft / send SMS for reactivation |
| **RL** | restore-lead | Move responded lead back to active pipeline |
| **AL** | archive-lead | Move frozen non-responder to Lost |
| **SM** | save-memory | Save session notes |

## Skill 2: Closer Capabilities

| Code | Name | What it does |
|------|------|-------------|
| **SC** | sync-client | Fetch Fathom + Gmail for a client slug |
| **CO** | client-overview | Scan folder, report status, recommend next step |
| **GP** | generate-proposal | 4-pass transcript extraction, generate versioned HTML/PDF proposal, draft email |
| **GD** | generate-doc-proposal | Google Doc with eSignature block |
| **FE** | follow-up-email | Draft contextual follow-up from client folder |
| **SM** | save-memory | Save session notes |

---

## Where to Look for X

| Looking for | Look here |
|-------------|----------|
| Active leads (runtime) | CRM — call `list_leads(stage: "...")` |
| Lead comms history | CRM — `list_contact_emails/sms/calls/meetings` |
| Classification result | CRM lead comments — filter by `[CLASSIFICATION]` prefix |
| AI context for a lead | CRM lead comments — filter by `[AI-CONTEXT]` prefix |
| Nurture send history | CRM lead comments — filter by `[NURTURE-SEND]` prefix |
| Nurture cadence and skeletons | `data/sequences.yaml` |
| Brand voice / email tone | `${CLAUDE_PLUGIN_ROOT}/context/brand/brand-voice.md` |
| Social proof / case studies | `${CLAUDE_PLUGIN_ROOT}/context/brand/social-proof.yaml` |
| Pricing and guarantee | `${CLAUDE_PLUGIN_ROOT}/context/pricing/apg-pricing.md` |
| Sales process framework | `references/sales-process-framework.md` |
| Nurture theory (T-V-D arc, Schwartz) | `references/nurture-frameworks.md` |
| Classification rubric | `skills/1-sales/_classification-rubric.md` |
| Business config + telephony | `config.yaml` |
| Secrets / API keys | repo-root `.env` |
| Session memory (1-sales) | `skills/1-sales/memory.md` |
| Session memory (3-reengage) | `skills/3-reengage/memory.md` |
| PDF proposal template | `templates/proposal-template.html` |
| Proposal spec sample | `templates/proposal-spec.sample.json` |
| Plugin manifest | `.claude-plugin/plugin.json` |

---

## Data Flow

```
CRM (live) ←──────────────────────────────────────────────┐
  list_leads / get_lead                                     │
  list_contact_emails/sms/calls/meetings                    │
  list_lead_comments                                        │
                                                            │
[1-sales] [PR] → review active pipeline                     │
[1-sales] [CL] → classify → create_lead_comment ([CLASSIFICATION] + [AI-CONTEXT])
[1-sales] [DR] → identify due-today → draft inline           │
[1-sales] [SD] → Gmail create_draft + CRM send_sms + [NURTURE-SEND] comment
                                                            │
[3-reengage] [RS] → review Re-engage stage                  │
[3-reengage] [RC] → reclassify → [CLASSIFICATION] comment   │
[3-reengage] [DR] → draft reactivation emails inline        │
[3-reengage] [SD] → Gmail draft + [NURTURE-SEND] comment    │
[3-reengage] [RL] → update_lead(stage: "Awaiting Decision") │
[3-reengage] [AL] → update_lead(stage: "Lost")              │
                                                   ─────────┘
```

---

## Script Inventory

| File | Type | Purpose |
|------|------|---------|
| `scripts/_paths.py` | module | Portable path resolution — monorepo vs standalone detection |
| `scripts/gmail_auth.py` | module | Gmail + Calendar + Docs OAuth |
| `scripts/twilio-call-lead.py` | runnable | Two-legged bridge call — accepts `--phone <E.164>` |
| `scripts/generate_proposal_sales.py` | runnable | Versioned PDF proposal from spec — outputs v1-proposal.pdf, v2-proposal.pdf, etc. (used by 2-closer [GP]) |
| `scripts/generate_proposal_gdoc.py` | runnable | Google Doc proposal with eSignature (used by 2-closer) |

**Hyphenated** = runnable CLI. **Underscored** = importable module.

---

## Conventions

- Stage names: New, Booking, Discovery, Awaiting Decision, Re-engage, Won, Lost
- CRM comment prefixes: `[CLASSIFICATION]`, `[AI-CONTEXT]`, `[NURTURE-SEND]`, `[STAGE-CHANGE]`, `[CALL-ATTEMPT]`, `[ARCHIVED]`
- All email sending creates Gmail drafts — never auto-sends
- SMS sends immediately after inline user approval
- Skill 1 scope: New/Booking/Discovery/Awaiting Decision only
- Skill 3 scope: Re-engage only
- Skill 2 scope: no pipeline dependency — `clients/{slug}/` folders only

---

*Rule: If you add, rename, or delete a file in `scripts/`, update the script inventory above.*

# APG Sales Plugin — How It Works

The APG Sales Plugin manages the full sales pipeline: from new inbound lead through to closed deal, with structured outreach at every stage.

---

## What It Does

The plugin reads leads directly from the CRM (Supabase via HTTP MCP), classifies them using communication history, and drafts personalised follow-up emails and SMS for review. Email creates a Gmail draft. SMS sends immediately via CRM after approval. No Google Sheets. No Kanban server. The conversation is the review interface.

---

## Three Agents

| Agent | Purpose |
|-------|---------|
| **1-sales** | Active pipeline — classifies New/Booking/Discovery/Awaiting Decision leads, drafts follow-ups, creates Gmail drafts or sends SMS. |
| **3-reengage** | Re-engagement specialist — works exclusively with Re-engage stage leads. Tiers by silence duration, drafts reactivation emails, restores responsive leads, archives frozen non-responders. |
| **2-closer** | Pre-conversion closing — proposals, web pages, and follow-up emails from client folders. No pipeline dependency. |

---

## 1-Sales Daily Flow

```
1. REVIEW    [PR] Pull active leads from CRM (4 stages) → grouped summary + attention flags
2. CLASSIFY  [CL] Fetch CRM comms history per lead → parallel Sonnet sub-agents → write
                  [CLASSIFICATION] + [AI-CONTEXT] comments back to CRM
3. DRAFT     [DR] Identify due-today leads via sequences.yaml cadence + [NURTURE-SEND] timestamps
                  → draft personalised emails and SMS inline for review
4. SEND      [SD] Approve draft → Gmail create_draft (email) or CRM send_sms (SMS)
                  → log [NURTURE-SEND] comment to CRM
```

---

## 3-Reengage Weekly Flow

```
1. REVIEW-STALE  [RS] Pull Re-engage leads → calculate days silent → tier into RE_WARM/RE_COOL/RE_FROZEN
2. RECLASSIFY    [RC] Assign tier via CRM comms → write [CLASSIFICATION] comment
3. DRAFT         [DR] Identify due reactivation steps → draft from RE_* sequences → inline review
4. SEND          [SD] Gmail draft or SMS after approval → [NURTURE-SEND] comment logged
5. RESTORE       [RL] If lead replied → update_lead(stage: "Awaiting Decision")
6. ARCHIVE       [AL] If RE_FROZEN complete + no reply → update_lead(stage: "Lost")
```

---

## Source of Truth

**CRM (Supabase via HTTP MCP)** — queried live every session.

| Data | Where it lives |
|------|---------------|
| Lead records | CRM `list_leads`, filtered by stage |
| Email / SMS / call / meeting history | CRM `list_contact_emails/sms/calls/meetings` |
| Classification results | CRM lead comments — `[CLASSIFICATION]` prefix |
| AI context | CRM lead comments — `[AI-CONTEXT]` prefix |
| Nurture cadence cursor | CRM lead comments — `[NURTURE-SEND]` prefix |
| Nurture sequences and skeletons | `data/sequences.yaml` |

---

## Key Design Decisions

**No local cache.** The CRM is queried live. This removes an entire sync layer and eliminates the "stale data" problem.

**Lead comments as the activity log.** Classification, AI context, and send history all live as structured CRM comments. This makes the CRM a single timeline view for any lead.

**Conversation as the review UI.** Drafts are presented inline. You review, edit if needed, say "good", and [SD] creates the Gmail draft or sends the SMS. No browser, no Flask server.

**Gmail drafts only for email.** Nothing auto-sends. You control when email goes out from Gmail.

**SMS sends immediately** via CRM `send_sms` after you approve inline.

**Single sequences.yaml.** One file for all leads. No per-offer cadence configs.

---

## Pipeline Stages

| Stage | Skill | Sequences used |
|-------|-------|----------------|
| New | 1-sales | No automated follow-ups — manual outreach |
| Booking | 1-sales | P2, P2a, P3 (pre-discovery, anchored on call date) |
| Discovery | 1-sales | P3 if call tomorrow; otherwise monitor |
| Awaiting Decision | 1-sales | HOT/WARM/OBJECTION/COOL/DQ |
| Re-engage | 3-reengage | RE_WARM/RE_COOL/RE_FROZEN |
| Won / Lost | Neither | Skipped by both skills |

---

## Closer (2-closer)

No pipeline dependency. Works entirely from `clients/{slug}/` folders:
- `[SC]` sync client — fetch Fathom + Gmail for a slug
- `[CO]` client overview — scan folder, recommend next step
- `[GP]` generate PDF proposal from transcript
- `[GW]` render web proposal
- `[GD]` Google Doc proposal with eSignature
- `[FE]` follow-up email from whatever exists in the folder

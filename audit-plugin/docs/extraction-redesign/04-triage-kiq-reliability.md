# Sprint 4: Triage, KIQ Library, and Source Reliability

**Depends on:** Sprint 1 (IATO + subject-following)
**Unlocks:** Sprint 8 (final schema/validation)
**Can run in parallel with:** Sprint 2
**Estimated effort:** 2-3 working sessions.

---

## Why This Change

Three problems this sprint solves:

1. **Scale problem:** When 80+ documents exist for a client, every document going to a full extraction sub-agent wastes tokens and dilutes signal with noise. A lightweight triage layer routes documents to the right handler.

2. **Coverage problem:** The extractor currently reads documents looking for whatever it finds. Key Intelligence Questions (KIQs) invert this: define what must be known before reading any document, then hunt for those answers specifically. A KIQ with no answer after full ingestion is a confirmed Type A gap.

3. **Reliability problem:** A clearly stated fact from an unreliable source should not be HIGH confidence. Source type is a stronger confidence signal than content clarity alone. Two-axis scoring (reliability by source type + credibility by claim specificity) makes confidence objective.

**Key insight from brainstorming:**
> "Inverts the pipeline. Instead of 'extract everything and see what we have,' you start with the questions and hunt for answers. Zero ambiguity about what constitutes a gap."

---

## Files to Read First

1. `apg-audit-plugin/skills/3-audit-extractor/sync-and-update.md` (full file — focus on Stage 3 and Stage 4)
2. `apg-audit-plugin/skills/3-audit-extractor/ingest-materials.md` (full file — Stage 4 Step B)
3. `apg-audit-plugin/skills/3-audit-extractor/sub-agent-extract.md` (current state after Sprint 1 — sources[] section and context packet section)
4. `apg-audit-plugin/skills/3-audit-extractor/scripts/validate_extraction_quality.py` (SQ08 added in Sprint 1)

---

## Change 1: Create `references/kiq-library.md`

**New file:** `apg-audit-plugin/skills/3-audit-extractor/references/kiq-library.md`

This library defines Key Intelligence Questions (KIQs) organized by Key Intelligence Topics (KITs). Built from APQC Process Classification Framework (PCF) v8.0 and adapted to APG's SME client base.

Write the full file with this structure (expand each section with 5-8 questions):

```markdown
# Key Intelligence Question Library

KIQs define what must be known about a client's business BEFORE extraction begins.
Every unresolved KIQ after full ingestion is a confirmed Type A gap.

Format: KIQ-[STAGE]-[NNN]

---

## Universal KITs (apply to all clients)

### KIT-ACQ: Customer Acquisition

KIQ-ACQ-001: How does a new customer inquiry first reach the business?
  Expected fields: entry_step_id, channel (phone/email/web/walk-in/referral), step actor
  
KIQ-ACQ-002: What qualifies a lead as worth pursuing? Is there a formal qualification step?
  Expected fields: decision gateway after initial contact, condition criteria
  
KIQ-ACQ-003: Who handles initial customer contact and through what system?
  Expected fields: actor on first steps, tool_ids on those steps
  
KIQ-ACQ-004: What data is captured about the prospect and where is it stored?
  Expected fields: tool_ids for CRM/records, iato.output on capture step
  
KIQ-ACQ-005: What is the typical time from first inquiry to first meeting or quote?
  Expected fields: time_estimate on interim steps, or business_metrics entry
  
KIQ-ACQ-006: What percentage of inquiries convert to a quote/proposal?
  Expected fields: volume_split on qualification gateway, or business_metrics entry

### KIT-QUO: Quoting and Estimation

KIQ-QUO-001: What triggers a quote or proposal?
  Expected fields: start_event or intermediate_catch_event for quoting process

KIQ-QUO-002: What information is needed before a quote can be prepared?
  Expected fields: iato.input on first estimation step

KIQ-QUO-003: Who is responsible for preparing the quote and what tools do they use?
  Expected fields: actor and tool_ids on estimation steps

KIQ-QUO-004: Does a quote require approval before it goes to the client? Under what conditions?
  Expected fields: exclusive_gateway with gateway_anatomy.condition (threshold, job type, etc.)

KIQ-QUO-005: How long does quote preparation typically take?
  Expected fields: time_estimate_hours_per_week on quoting steps

KIQ-QUO-006: How is the quote delivered to the client and in what format?
  Expected fields: send_task or iato.output on final quoting step

KIQ-QUO-007: What is the typical win rate on quotes and how are losses tracked?
  Expected fields: gateway_anatomy on acceptance/rejection gateway, volume_split

### KIT-DEL: Service Delivery / Fulfilment

KIQ-DEL-001: What triggers the start of delivery or fulfilment once a job is won?
  Expected fields: intermediate_catch_event or start_event for delivery process

KIQ-DEL-002: How are jobs scheduled and resources allocated?
  Expected fields: scheduling steps with tool_ids and actor

KIQ-DEL-003: Is there a quality check or sign-off before the deliverable reaches the client?
  Expected fields: gateway or intermediate event for quality/approval

KIQ-DEL-004: How are exceptions or problems during delivery handled?
  Expected fields: error event or exception gateway in delivery process

KIQ-DEL-005: How does the client confirm completion or provide sign-off?
  Expected fields: receive_task or end event triggered by client confirmation

KIQ-DEL-006: How long does a typical job take from start to completion?
  Expected fields: time_estimate at process level or business_metrics

### KIT-INV: Invoicing and Payment

KIQ-INV-001: What triggers invoice generation — job completion, milestone, time period?
  Expected fields: intermediate_catch_event or start_event for invoicing process

KIQ-INV-002: Who generates invoices and in what system?
  Expected fields: actor and tool_ids on invoice generation step

KIQ-INV-003: What is the typical payment terms and collection process?
  Expected fields: time_estimate on payment wait, follow-up steps

KIQ-INV-004: How is a payment received and reconciled against the invoice?
  Expected fields: reconciliation steps, tool_ids (accounting system)

KIQ-INV-005: What happens when a client doesn't pay on time?
  Expected fields: gateway or exception path for late payment

### KIT-OPS: Operations and Workforce Management

KIQ-OPS-001: How are staff/subcontractors scheduled and notified of jobs?
  Expected fields: scheduling steps, notification tool

KIQ-OPS-002: How is time tracked and how does it flow into payroll?
  Expected fields: timesheet steps, payroll steps, handoff between them

KIQ-OPS-003: How are subcontractor invoices managed and approved?
  Expected fields: approval steps for subcontractor invoices

---

## Industry-Specific KITs

### Industry: Construction (use when industry_tag = "construction" or "trade")

KIQ-CON-001: How are variations to the original scope documented and approved?
  Expected fields: variation gateway, approval steps, documentation tool

KIQ-CON-002: How are progress claims structured and when are they submitted?
  Expected fields: milestone events, claim generation steps

KIQ-CON-003: How are subcontractor invoices reviewed against progress?
  Expected fields: review steps, approval gateway

KIQ-CON-004: Is there a formal practical completion or defects liability process?
  Expected fields: completion gateway, defects steps

KIQ-CON-005: How is site safety documentation managed (SWMS, inductions)?
  Expected fields: safety steps, tool for safety records

### Industry: NDIS / Support Work (use when industry_tag = "ndis" or "disability_services")

KIQ-NDIS-001: How are NDIS plans and funding reviewed before services begin?
  Expected fields: plan review steps, portal tool

KIQ-NDIS-002: How are support worker shifts matched to participant needs?
  Expected fields: matching/rostering steps, rostering tool

KIQ-NDIS-003: How is service delivery documented for NDIS compliance?
  Expected fields: shift note steps, documentation tool

KIQ-NDIS-004: How are NDIS claims submitted and how often?
  Expected fields: claims steps, portal tool, frequency

KIQ-NDIS-005: How are incidents or complaints managed and documented?
  Expected fields: incident steps, reporting gateway

### Industry: Home Services (use when industry_tag = "home_services" or "field_service")

KIQ-HOME-001: How are jobs booked — phone, app, website? Is there a booking system?
  Expected fields: booking step, tool, channel

KIQ-HOME-002: How are technicians dispatched to jobs?
  Expected fields: dispatch steps, dispatch tool or method

KIQ-HOME-003: Is there a follow-up process after job completion?
  Expected fields: follow-up steps, review request, rebooking

KIQ-HOME-004: How are parts/materials managed — stock, ordering, reimbursement?
  Expected fields: parts steps, inventory tool

### Industry: Real Estate (use when industry_tag = "real_estate" or "property_management")

KIQ-RE-001: How are new property listings processed end to end?
  Expected fields: listing steps, portal tool

KIQ-RE-002: How are maintenance requests from tenants managed?
  Expected fields: maintenance request steps, trade coordination

KIQ-RE-003: How is rental income collected and reconciled?
  Expected fields: collection steps, trust accounting tool

KIQ-RE-004: How are lease renewals and inspections scheduled?
  Expected fields: renewal steps, inspection steps

---

## How to Use This Library

1. Before starting extraction, identify `industry_tag` from meta.json or client context
2. Load Universal KITs (always applicable) + the matching Industry KIT
3. For each KIQ, check if the expected fields already exist in extraction.json
4. Pass the list of UNRESOLVED KIQs to sub-agents in their context packet
5. Sub-agents output `kiq_evidence[]` — which KIQs they found evidence for
6. After all sub-agents complete: any KIQ with no evidence = confirmed Type A gap
```

---

## Change 2: Create `references/industry-archetypes.md`

**New file:** `apg-audit-plugin/skills/3-audit-extractor/references/industry-archetypes.md`

This file defines structural process archetypes for binary completeness checks. Used by [AC] and [GQ] to identify structurally missing stages.

```markdown
# Industry Process Archetypes

Archetypes define the structural shape of a complete business process — which stages must be present.
Used only for binary structural checks: does this stage exist? Not for field values or thresholds.

---

## ARCHETYPE: SME Services (default fallback)

Required stages:
1. Lead/Inquiry Acquisition — how new work enters the business
2. Quoting or Proposal — how the scope and price is determined
3. Booking/Acceptance — how work is confirmed and scheduled
4. Service Delivery/Fulfilment — how the work is executed
5. Invoicing and Payment — how the business gets paid
6. Completion/Closeout — how the job is formally closed

Optional but common stages:
- Lead qualification (before quoting)
- Subcontractor management (if subcontractors used)
- Defects/warranty (if applicable)
- Re-engagement/upsell (retention)

---

## ARCHETYPE: Construction

Required stages:
1. Lead/Tender Acquisition
2. Estimating and Quoting
3. Contract Execution
4. Site Setup and Mobilisation
5. Construction/Works Execution
6. Progress Claims and Payment
7. Practical Completion
8. Defects Liability

Optional: Variation management, Subcontractor management, Safety management

---

## ARCHETYPE: NDIS / Support Work

Required stages:
1. Participant Intake and Plan Review
2. Rostering and Matching
3. Shift Delivery and Documentation
4. NDIS Claims Submission
5. Payment and Reconciliation

Optional: Incident management, Complaint handling, Plan review scheduling

---

## ARCHETYPE: Home Services / Field Service

Required stages:
1. Job Booking
2. Technician Dispatch and Scheduling
3. Job Execution (on-site)
4. Invoice Generation
5. Payment Collection

Optional: Parts/materials management, Follow-up and review, Re-booking

---

## ARCHETYPE: Real Estate / Property Management

Required stages:
1. Property Listing Management
2. Tenant/Buyer Inquiry Handling
3. Lease/Contract Processing
4. Maintenance and Repair Management
5. Rental Collection and Reconciliation
6. Inspection and Renewal Management

Optional: Trust accounting, Compliance reporting

---

## How to Use

1. Load meta.json to get industry_tag
2. Select the closest archetype (exact match, or SME Services as fallback)
3. For each required stage: check if extraction.json has at least one process/step covering this stage
4. Binary result: PRESENT or MISSING
5. MISSING required stages → add to follow_up_questions[] with priority HIGH
6. MISSING optional stages → add with priority MEDIUM (note as "commonly present in this industry")
```

---

## Change 3: Add Source Triage to `sync-and-update.md`

**File:** `apg-audit-plugin/skills/3-audit-extractor/sync-and-update.md`

Add a new Stage 3b between the existing Stage 3 (Build Context Packet) and Stage 4 (Sequential Sub-Agent Extraction):

```
## Stage 3b — Source Triage

Purpose: Route each source to the right handler before full extraction. Protects the expensive extraction layer from noise.

For each source in the work queue (meetings, emails, documents):

### Classification

Classify as one of three categories:

**process_relevant** — The source directly describes HOW work is done: steps, actors, tools, decisions, timings. A meeting transcript where the client walks through their process. A procedure document. A workflow description.
→ Route to: full extraction sub-agent (existing pipeline)

**context_relevant** — The source provides background, numbers, or constraints but does not describe process steps. Company overview, pricing schedule, staff list, metric reports, email threads about a specific problem but not the process behind it.
→ Route to: lightweight context extraction (only populates new_business_metrics[], staff_updates[], tool_updates[] — no steps)

**noise** — Logistics, signatures, calendar invites, acknowledgements, spam, document headers/footers.
→ Route to: skip. Log in ingestion manifest as status: "skipped", skip_reason: "noise"

### Chunk-level triage for large documents

For any document over 5000 words (approximately 35KB of text):
1. Split into chunks of approximately 2000 words each
2. Classify each chunk independently
3. Forward only process_relevant chunks to the full extraction sub-agent
4. Combine context_relevant chunks into a single context brief (summary only)
5. Log skipped chunks in the ingestion manifest with chunk reference

### Output

After triage, update the work queue with classifications. Display summary before proceeding:
"SOURCE TRIAGE COMPLETE
  {n} sources → full extraction
  {n} sources → context only
  {n} sources → skipped (noise)
  {n} chunks extracted from {m} large documents"

Proceed to Stage 4 using only the process_relevant sources.
```

### KIQ injection to context packet

Also in Stage 3 (Build Context Packet), add a new step after the existing context packet build:

```
### Stage 3c — KIQ Injection

1. Read industry_tag from meta.json (or identify from company name/description)
2. Load references/kiq-library.md
3. Identify which KIQs are ALREADY answered:
   - For each KIQ's expected_fields, check if those fields exist in current extraction.json with non-null values
   - If expected fields exist: mark KIQ as "answered"
   - Otherwise: mark as "open"
4. Add to the context packet:
   {
     "open_kiq_ids": ["KIQ-ACQ-001", "KIQ-QUO-003", ...],
     "industry": "construction"
   }
5. Sub-agents receive this as part of their context and output kiq_evidence[] (see Sprint 1 Change 1 addition in sub-agent-extract.md)
6. After all sub-agents complete: any KIQ still in open_kiq_ids with no kiq_evidence entry → confirmed Type A gap → create gaps_register entry
```

---

## Change 4: Add Source Reliability Scoring to `sub-agent-extract.md`

**File:** `apg-audit-plugin/skills/3-audit-extractor/sub-agent-extract.md`

Find the Source Attribution Gate / sources[] schema definition. Add a `reliability` field to every source entry:

```json
{
  "kind": "fathom",
  "quote": "We usually just copy the invoice amounts across into Xero manually",
  "speaker": "Jane Smith",
  "confidence": "HIGH",
  "reliability": "A1",
  "session_id": 1,
  "timestamp_seconds": 1422
}
```

### Reliability rating guide (add inline in the prompt)

**Axis 1 — Source type (A-F):**
- A = Process owner describing their own process firsthand
- B = Manager or supervisor describing someone else's process
- C = Written documentation (procedure docs, policy, email — may be outdated)
- D = Third-party account (someone describing another team's process)
- E = System-generated data (automated logs, reports — not human narrative)
- F = Hearsay or unclear source

**Axis 2 — Claim specificity (1-6):**
- 1 = Specific and verifiable (exact tool name, specific number, named person)
- 2 = Specific but not independently verifiable (named but can't confirm)
- 3 = General/approximate ("usually", "about", "typically")
- 4 = Vague ("sometimes", "occasionally", "it depends")
- 5 = Opinion or preference ("we should", "ideally")
- 6 = Speculation ("I think", "probably", "I'm not sure but")

**Default ratings:**
- Fathom transcript, speaker = process owner: **A1** to **A3** (depending on specificity of claim)
- Fathom transcript, speaker = manager: **B2** to **B4**
- Email content: **C3**
- Client-provided document: **C2**
- Unknown speaker: **D4**

### Corroboration rule (add to confidence assignment logic)

```
## Confidence Assignment with Corroboration

A step cannot be marked confidence: "HIGH" unless:
- Its sources[] has at least 2 independent entries (different sessions, or one session + one document), AND
- At least one source has reliability starting with "A" or "B"

Steps with only 1 source are capped at confidence: "MEDIUM" regardless of clarity.
Steps with sources reliability "D", "E", or "F" only are capped at confidence: "LOW".
```

---

## Change 5: Add `kiq_evidence[]` to sub-agent output

**File:** `apg-audit-plugin/skills/3-audit-extractor/sub-agent-extract.md`

In the Output Format section, add after the subject_traces output:

```json
"kiq_evidence": [
  {
    "kiq_id": "KIQ-ACQ-001",
    "status": "answered",
    "answer_summary": "Inquiries arrive via email to info@, phone call, or web contact form. All three are then manually logged in Simpro by the office manager.",
    "supporting_step_ids": ["ACQ-001", "ACQ-002"]
  },
  {
    "kiq_id": "KIQ-ACQ-004",
    "status": "partial",
    "answer_summary": "Client mentioned logging in Simpro but did not describe what specific data fields are captured",
    "supporting_step_ids": ["ACQ-002"]
  }
]
```

`status` values: `answered` (sufficient evidence found), `partial` (some evidence but incomplete), `not_found` (no evidence in this source).

---

## Change 6: Update `ingest-materials.md` triage alignment

**File:** `apg-audit-plugin/skills/3-audit-extractor/ingest-materials.md`

Find Stage 4 Step B (document classification / audit value scoring). Update it to use the same three-category taxonomy as sync-and-update:

Replace any existing classification logic with:
```
Classify each document as:
- process_relevant: directly describes how work is done (step-by-step)
- context_relevant: provides background, numbers, constraints, but no process steps
- noise: logistics, headers, signatures, irrelevant content

For documents over 5000 words: classify at chunk level (2000-word chunks).
Only process_relevant chunks go to full extraction. Context_relevant chunks → lightweight context extraction.
```

---

## Verification After This Sprint

1. Run [SU] on a test client with mixed document types (some process-relevant, some background docs, some emails).
2. Verify triage correctly routes:
   - Meeting transcript → process_relevant
   - Company overview PDF → context_relevant
   - Calendar invite → noise (skipped)
3. Verify KIQ injection: context packet contains `open_kiq_ids`.
4. Verify sub-agents output `kiq_evidence[]`.
5. After sub-agents complete: verify any KIQ with no evidence becomes a Type A gap in gaps_register.
6. Verify `reliability` field appears on sources[].
7. Verify HIGH confidence is not assigned to single-source steps (SQ08 check from Sprint 1 should catch violations).

---

## What NOT to Change in This Sprint

- Do not touch Agent 4 files (Sprints 5-7)
- Do not touch question generation (Sprint 3)
- Do not change the BPMN validation scripts (Sprint 2 work)

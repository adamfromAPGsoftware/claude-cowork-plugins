# [CL] Classify Leads

Deep-classify selected leads using CRM communication history. Spawns parallel Sonnet sub-agents that produce citation-based reasoning and write results back to the CRM as structured lead comments.

---

## Three modes

```
(no args)              Incremental — leads that have never been classified, or whose
                       most recent comm post-dates the last [CLASSIFICATION] comment.

--all                  Full refresh — every active lead regardless of prior classification.
                       Use when sequences.yaml or the rubric changed.

--lead-id <id>[,<id2>] Targeted — exactly these lead IDs.
```

Skip leads in Won, Lost, Disqualified stages.

---

## Steps

### 1. Load and select leads

Call `list_leads` for New, Booking, Discovery, Awaiting Decision in parallel.

**Determine which leads to process:**

- **`--lead-id` present** → filter to exactly those IDs.
- **`--all` present** → every active lead.
- **Default (incremental)** → for each lead, call `list_lead_comments(lead_id, limit: 20)`. Find the most recent `[CLASSIFICATION]` comment. If none exists, or if any comm in the lead's contact history has a timestamp newer than the classification comment timestamp, include the lead.

Snapshot current labels for the diff report:
```
old_labels = {lead_id: label extracted from most recent [CLASSIFICATION] comment}
```

If no leads qualify: "All active leads already classified and up to date." Stop.

Print before starting:
```
About to classify {N} leads ({mode}).
  Estimated time: ~{ceil(N/5) * 45}s (batches of 5).
  Fetching CRM communication history...
```

---

### 2. Fetch CRM communication history

For each selected lead:
1. Get `contact_id` from `get_lead(lead_id)`
2. Call these in parallel:
   - `list_contact_emails(contact_id, limit: 100)`
   - `list_contact_sms(contact_id, limit: 100)`
   - `list_contact_calls(contact_id, limit: 50)`
   - `list_contact_meetings(contact_id, limit: 20)`
   - `list_lead_comments(lead_id, limit: 50)` — includes [CLASSIFICATION] and [NURTURE-SEND] history

Store the results per lead for injection into sub-agent prompts.

---

### 3. Load shared context (once, before fan-out)

Read once and store as strings:
- `{project-root}/apg-sales-plugin/skills/1-sales/_classification-rubric.md` → `{rubric}`
- `{project-root}/apg-sales-plugin/data/sequences.yaml` → `{sequences_yaml}` (for label aliases and stage context)

---

### 4. Fan-out — parallel Sonnet sub-agents (batches of 5)

Process all selected leads in batches of 5. Make all 5 `Agent` tool calls in a single message. Wait for all 5 before starting the next batch.

**Context for each sub-agent:**

- **`--all` mode or first-ever classify:** pass the full comms timeline from step 2.
- **Incremental:** extract the most recent `[AI-CONTEXT]` comment (the stored AI context from a prior run) and pass it as "Everything known so far:", then pass comms newer than the classification comment timestamp as "New activity since last classification:".

**Sub-agent prompt template:**

```
You are classifying a sales lead for an operational audit offer. Return ONLY a JSON object — no prose, no explanation, no markdown fences.

## Lead data

Lead ID: {lead_id}
Name: {lead_title}
Stage: {lead_stage}
Value: ${lead_value}
Contact ID: {contact_id}

## Communication history (from CRM)

Emails ({N} records):
{emails serialised as JSON, newest first, max 6000 chars — truncate oldest if needed}

SMS ({N} records):
{sms serialised as JSON}

Calls ({N} records):
{calls serialised as JSON}

Meetings ({N} records):
{meetings serialised as JSON}

Lead comments (last 50):
{comments serialised as JSON — includes prior [CLASSIFICATION], [NURTURE-SEND], [AI-CONTEXT] entries}

{EITHER "Full comms included above." OR "Everything known (prior AI context from {date}):\n{ai_context}\n\nNew activity since then: included above."}

## Classification rubric

{rubric}

## Sequences (for label aliases)

{sequences_yaml — first 2000 chars}

## Instructions

1. Assign sequence_id: "pre-discovery" (New/Booking/Discovery) or "post-discovery" (Awaiting Decision).

2. Assign closing_label (post-discovery only): HOT_VERBAL_YES | WARM_FOLLOWUP_ASKED | OBJECTION_RAISED | COOL_NOT_READY | DQ_NOT_A_FIT | null.
   For pre-discovery leads: set closing_label to null.

3. Write classification_reasoning: 1-2 sentences citing SPECIFIC evidence — a verbatim quote from
   an email, a call note, a meeting summary. Generic reasoning ("has engagement history") is not acceptable.

4. Extract context fields from all available data.

5. Run web research IF no company research has been run before (no prior [CLASSIFICATION] comment with company_summary):
   - WebFetch the company homepage (if extractable from emails/meetings)
   - WebSearch "{company_name}" site:linkedin.com for employee count and industry
   If research fails, set research_ran to false.

6. Write an updated ai_context. This is the most important output — it is the full context the draft agent uses to write personalised emails.

   Required depth:
   - Current state: one sentence on stage, label, days since last contact, what they're waiting on
   - Who they are: company size, role, tools used by name, industry specifics
   - Their exact pain in their own words: at least one verbatim quote from comms
   - What they want to build/achieve: specific enough for a developer to scope
   - Numbers: every figure mentioned — rates, headcount, hours/week, revenue, pricing discussed
   - Open commitments: who promised what and whether fulfilled
   - Objections and hesitations
   - How they found APG / relationship context

   No length limit. A 500-word context enabling a genuinely personal email beats a 100-word generic summary.

   Set ai_context_updated_at to the ISO timestamp of the NEWEST comm you processed.

## Return format

Return exactly this JSON (no extra keys, no prose):

{
  "lead_id": "{lead_id}",
  "sequence_id": "pre-discovery" | "post-discovery",
  "closing_label": "HOT_VERBAL_YES" | "WARM_FOLLOWUP_ASKED" | "OBJECTION_RAISED" | "COOL_NOT_READY" | "DQ_NOT_A_FIT" | null,
  "classification_reasoning": "<1-2 sentences citing specific evidence>",
  "context": {
    "company_summary": "<string or null>",
    "industry_tag": "<string or null>",
    "pain_points": ["<string>"],
    "objections": ["<string>"],
    "positive_signals": ["<string>"],
    "top_waste_quote": "<verbatim quote or null>",
    "urgency_signals": ["<string>"]
  },
  "research_ran": false,
  "research_notes": ["<string>"],
  "ai_context": "<detailed prose narrative — see instruction 6>",
  "ai_context_updated_at": "<ISO timestamp of newest comm incorporated>"
}
```

---

### 5. Write results back to CRM

For each sub-agent response:

1. Parse the returned JSON. If parse fails or `lead_id` doesn't match, log the error and skip.

2. Update the lead's `value` and `stage` if needed (leave stage unchanged).

3. Write classification to CRM as two comments:

   **Comment 1 — Classification record:**
   ```
   create_lead_comment(lead_id, body: "[CLASSIFICATION] {now_iso} | seq:{sequence_id} | label:{closing_label} | {classification_reasoning}")
   ```

   **Comment 2 — AI context (replaces prior context):**
   ```
   create_lead_comment(lead_id, body: "[AI-CONTEXT] {ai_context_updated_at}\n\n{ai_context}")
   ```

4. Update the lead's notes/priority if the closing_label changed:
   ```
   update_lead(lead_id, notes: "Label: {closing_label} | {classification_reasoning}")
   ```

---

### 6. Report

```
Classified {N} leads ({mode}).

Label changes:
  {lead_title}: WARM_FOLLOWUP_ASKED → HOT_VERBAL_YES  (replied: "let's get started")
  {lead_title}: unclassified → COOL_NOT_READY  (low-energy call, no specific pain articulated)
  ...

Sequence changes: {N}
No change: {N} leads
Research run: {N} leads

Next: run [DR] to draft follow-ups for leads due today.
```

If no leads changed: "No label changes — all {N} leads retained their existing classification."

---

## Notes

- `ai_context_updated_at` must be the NEWEST comm's own timestamp, not current time. It is the incremental cursor for the next run.
- Never re-classify Won, Lost, or Disqualified leads.
- If a lead has a manual closing_label set and no new comms since the last classification, respect the manual override in incremental mode.
- If web research fails, log a note and continue — don't block the batch.

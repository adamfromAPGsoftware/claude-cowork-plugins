# Sprint 1: Subject-Following + IATO Extraction Architecture

**Depends on:** Nothing — this is the foundation sprint.
**Unlocks:** Sprints 2, 4, and eventually all downstream sprints.
**Estimated effort:** 3-4 working sessions.

---

## Why This Change

The current extractor runs 5 passes over a transcript, cataloguing steps it finds and wiring them together post-hoc. The result is brittle: orphaned nodes, missing handoffs, vague labels like "Process submitted" that fail the "new hire on day one" test.

The correct mental model — the one human process analysts use — is subject-following: pick up the customer/order/claim and walk it through the organisation. Ask "what arrives at this step?" and "where does it go next?" at every node. This is how Lean manufacturing (Gemba Walks) and process mining (Case ID tracing) work.

Paired with IATO forcing (Input/Action/Actor/Output as mandatory fields), this produces deterministic, readable labels from structured data instead of freeform descriptions.

**Key insight from brainstorming session:**
> "The current extractor is doing step-cataloguing. The human version of this work is subject-following. That single mental model shift addresses the root cause of most accuracy and readability problems."

---

## Files to Read First

Before making any changes, read these files in full to understand the current state:

1. `apg-audit-plugin/skills/3-audit-extractor/sub-agent-extract.md` — the extraction prompt (full file)
2. `apg-audit-plugin/skills/3-audit-extractor/references/bpmn-examples.md` — gold-standard examples
3. `apg-audit-plugin/skills/3-audit-extractor/merge-extraction.md` — merge rules
4. `apg-audit-plugin/skills/3-audit-extractor/semantic-review.md` — post-extraction QA
5. `apg-audit-plugin/skills/3-audit-extractor/scripts/validate_sub_agent_output.py`
6. `apg-audit-plugin/skills/3-audit-extractor/scripts/validate_extraction_quality.py`

---

## Change 1: Rewrite `sub-agent-extract.md` Pass 1

**File:** `apg-audit-plugin/skills/3-audit-extractor/sub-agent-extract.md`

### What to change in Pass 1 (Process Flow section)

Replace the opening of Pass 1 with a subject-following methodology block. Find the section that starts the pass and insert this as the very first thing the sub-agent is asked to do:

```
## Pass 1 — Subject-Following Process Trace

### Step 1a: Identify the subject(s)

A subject is the THING being processed — not a person, not a department. It is what moves through the business:
- "a customer inquiry"
- "a job order"
- "a payment request"
- "an insurance claim"
- "a timesheet"

Find the subject(s) by looking for phrases like "when a [X] comes in", "once the [X] is submitted", "the [X] goes to", "after the [X] is received". There may be 1-3 subjects in a single transcript covering different processes.

### Step 1b: Follow the subject from entry to exit

For each subject, trace its complete journey:
1. Where does it enter the business? (trigger event — phone call, email, web form, walk-in)
2. What is the FIRST thing that happens to it?
3. What happens NEXT? And next after that?
4. What decisions are made along the way that change its path?
5. How and when does it leave the process? (delivered, approved, invoiced, closed)

Every point where the subject is TRANSFORMED, HANDED OFF, or WAITS is a process step.

### Step 1c: For every step, answer two mandatory questions

Before recording a step, you must be able to answer both:
- "What arrives at this step?" (the input)
- "Where does it go next?" (the output and downstream connection)

If you cannot answer either question from the source material, record the step with `_gaps` set on the missing field. Do NOT skip the step because it is incomplete.
```

### Step 1d: IATO fields on every task-type step

After the subject-following methodology, add this section to the output schema requirement for steps:

```
### IATO Fields (mandatory on all task-type steps)

Every step with `element_type` of `task`, `user_task`, `service_task`, `send_task`, `receive_task`, `manual_task`, or `business_rule_task` MUST have an `iato` object. These are four structured fields that replace freeform description as the primary characterisation of the step:

{
  "iato": {
    "input": "[What physically arrives at this step — the document, data, object, or trigger]",
    "action": "[The transformation verb phrase — what is DONE to the input. Start with a verb: 'Calculates...', 'Reviews...', 'Sends...', 'Copies...']",
    "actor": "[The specific role, system, or person responsible — not a department. 'Sam Carter (Estimator)', 'Xero (automated)', 'Operations Manager']",
    "output": "[What leaves this step and where it goes — the created/transformed artifact and its destination]"
  }
}

If any field cannot be extracted from the source material, set it to null and record it in `_gaps`.

### Display label from IATO

The `label` field is now DERIVED from IATO, not written freehand. Use this pattern:
  "[Actor short name] [Action verb phrase] → [Output noun]"

Examples:
  iato.actor="Sam Carter", iato.action="Creates line items for labour and materials", iato.output="Formatted PDF quote"
  → label: "Create quote line items" (action verb phrase only, drop actor and output if >10 words total)

  iato.actor="Xero (automated)", iato.action="Generates invoice from job record", iato.output="PDF invoice emailed to client"
  → label: "Generate invoice from job record"

If the `label` uses industry jargon (e.g., "Lodge BAS", "Apply NDIS pricing"), also write a `display_label` that unpacks it for a new hire:
  label: "Lodge BAS"
  display_label: "Submit quarterly tax statement to the ATO"

If no jargon, `display_label` equals `label`.
```

### Step 1e: `_gaps` object on every step

Add to the output schema for every step:

```json
"_gaps": {
  "missing_input": false,
  "missing_output": false,
  "missing_actor": false,
  "missing_action": false,
  "gap_type": null,
  "gap_note": null
}
```

Rules:
- Set `missing_*` to `true` when the corresponding IATO field is null.
- `gap_type` is null in Sprint 1 (gap taxonomy comes in Sprint 2). Leave as null for now.
- `gap_note` is a one-sentence description of what was not found in the source.
- `_gaps` is null if all four IATO fields are populated.

### Step 1f: `handoff` object on tool-transition steps

When a step involves data moving from one tool to another (i.e., `tool_ids[]` changes from the immediately preceding step), add a `handoff` object:

```json
"handoff": {
  "source_tool": "Simpro",
  "mechanism": "manual_export_import",
  "destination_tool": "Xero",
  "data_transferred": "Invoice amounts and line items"
}
```

`mechanism` values (use only these):
- `api_sync` — automated real-time sync via API
- `automated_sync` — scheduled or triggered automated sync
- `manual_export_import` — user exports from A, imports into B
- `copy_paste` — user copies content from A, pastes into B
- `email_forward` — sent via email to trigger action in B
- `verbal` — communicated verbally, no system transfer
- `paper` — physical paper moved between steps
- `unknown` — handoff exists but mechanism not described

If the client mentions the mechanism, record it. If not, set to `unknown`. `handoff` is null if no tool change occurs at this step or if both steps use the same tool.

### Step 1g: `volume_split` on gateway outgoing flows

When an `exclusive_gateway` step routes traffic and the client mentions how volume distributes across paths, add `volume_split` to the outgoing sequence flows:

```json
{
  "id": "SF-012",
  "from": "ACQ-D01",
  "to": "ACQ-005",
  "condition": "Meta Ads",
  "volume_split": {
    "percentage": 60,
    "confidence": "MEDIUM",
    "note": "Client said 'about 60% from Meta'"
  }
}
```

`volume_split` is optional. Only add it when volume is explicitly mentioned. Never estimate volume that was not stated.

### Step 1h: `subject_traces[]` output array

Add a new top-level output array after the per-step extraction:

```json
"subject_traces": [
  {
    "subject": "Customer job inquiry",
    "entry_step_id": "ACQ-S01",
    "exit_step_ids": ["ACQ-E01"],
    "steps_in_trace": ["ACQ-S01", "ACQ-001", "ACQ-002", "ACQ-D01", "ACQ-003", "ACQ-E01"],
    "completeness": "complete"
  }
]
```

`completeness` values: `complete` (unbroken chain from start to end), `partial` (chain exists but has gaps), `fragment` (no clear entry or exit found).

### Preserve existing validation tests

These tests remain unchanged and are applied AFTER the subject trace is built:
- Action Test: "Does this describe an action or just a state?"
- Visualization Test: "Could you watch someone doing this?"
- Granularity Test: "Is this one atomic action or multiple?"
- Decomposition Rules: depth limits, no nested extraction

---

## Change 2: Update `references/bpmn-examples.md`

**File:** `apg-audit-plugin/skills/3-audit-extractor/references/bpmn-examples.md`

Add IATO fields and `_gaps` to every task-type step in both examples (Sales Quoting Process and Construction Payroll Process). Also add `handoff` to steps where the tool changes between steps.

Example transformation for one step in the Sales Quoting Process:

**Before:**
```json
{
  "step_id": "QUO-002",
  "label": "Look up applicable labour rate",
  "description": "Estimator checks the relevant award rate for the job type and region using their rate schedule",
  "element_type": "task",
  "task_type": "user_task",
  ...
}
```

**After:**
```json
{
  "step_id": "QUO-002",
  "label": "Look up applicable labour rate",
  "display_label": "Look up labour rate for job type",
  "iato": {
    "input": "New job record in Simpro with client scope and location attached",
    "action": "Look up applicable labour rate for job type and region",
    "actor": "Sam Carter (Estimator)",
    "output": "Correct labour rate identified for quote line items"
  },
  "_gaps": null,
  "element_type": "task",
  "task_type": "user_task",
  ...
}
```

Also add one example of a step WITH `_gaps` populated (to show what a partial extraction looks like):

```json
{
  "step_id": "QUO-003",
  "label": "Request missing materials pricing",
  "display_label": "Request materials pricing from supplier",
  "iato": {
    "input": null,
    "action": "Contact preferred supplier to request current materials pricing",
    "actor": "Sam Carter (Estimator)",
    "output": "Supplier pricing received by email"
  },
  "_gaps": {
    "missing_input": true,
    "missing_output": false,
    "missing_actor": false,
    "missing_action": false,
    "gap_type": null,
    "gap_note": "Trigger for contacting supplier not described — unclear what prompts this vs using standard rate schedule"
  },
  ...
}
```

Add at least one `handoff` example on a step where data moves from Simpro to Xero.

---

## Change 3: Update `merge-extraction.md`

**File:** `apg-audit-plugin/skills/3-audit-extractor/merge-extraction.md`

In Step 3 (Merge Process Steps), add merge rules for the new fields:

```
### Merge rules for IATO fields

When a sub-agent extracts a step that already exists (matched by step_id):
- For each IATO field (input, action, actor, output):
  - If existing value is null and new value is non-null: UPDATE (fill the gap)
  - If existing value is non-null and new value is non-null AND new confidence is higher: UPDATE
  - If existing value is non-null and new value is non-null AND same confidence: KEEP EXISTING
- If a field was previously null (_gaps.missing_* = true) and is now filled: set _gaps.missing_* = false

### Merge rules for _gaps

- If new sub-agent fills a previously gapped field: set missing_* = false, clear gap_note
- If new sub-agent cannot fill a gap either: keep existing _gaps (do not overwrite with same information)
- Never set missing_* from false to true (do not un-fill a field)

### Merge rules for handoff

- If existing step has no handoff and new sub-agent provides one: ADD
- If existing step has handoff with mechanism="unknown" and new sub-agent provides a specific mechanism: UPDATE
- Otherwise: KEEP EXISTING

### Merge rules for volume_split on sequence flows

- If a sequence flow has no volume_split and new sub-agent provides one: ADD
- If existing volume_split has confidence="LOW" and new sub-agent provides MEDIUM or HIGH: UPDATE
- Otherwise: KEEP EXISTING

### Merge rules for subject_traces[]

- subject_traces is stored at the process level (inside processes[])
- When merging: add new traces from the sub-agent that don't overlap with existing traces (by subject name)
- If a trace already exists for the same subject: update entry_step_id, exit_step_ids, and steps_in_trace if the new version is more complete (completeness rank: complete > partial > fragment)
```

---

## Change 4: Update `semantic-review.md`

**File:** `apg-audit-plugin/skills/3-audit-extractor/semantic-review.md`

Add two new checks after the existing four:

```
### Check 5: IATO Chain Validation

Walk all processes in sequence flow order. For each consecutive step pair (step N → step N+1):
1. Compare step N's `iato.output` to step N+1's `iato.input`
2. If the output describes an artifact (e.g., "Formatted PDF quote") but the next step's input describes a different artifact or is null, flag as a potential flow gap
3. Produce a list of breaks in the chain as journey gaps — these become HIGH-priority follow-up items
4. Note: minor wording differences (synonyms) are NOT breaks. Look for substantive mismatches like "PDF document" → "data typed into system" (manual re-entry signal)

### Check 6: Transaction Walkthrough

After completing Checks 1-5, select the most complete process (highest completeness in subject_traces[], or longest unbroken sequence_flows chain if no subject_traces):

1. Pick one hypothetical transaction instance (e.g., "A landscaping company sends in a request for 5 garden installations on 2026-06-01")
2. Walk the transaction through the process step by step, narrating what happens at each step using the IATO fields
3. If the walkthrough stalls at any point (missing next step, ambiguous gateway, no actor, broken flow), record the stall point with its step_id and the reason
4. Stall points become blocking gaps in the follow-up questions output

The walkthrough narration should be included in the semantic-review output so the human reviewer can read it.
```

---

## Change 5: Update `scripts/validate_sub_agent_output.py`

**File:** `apg-audit-plugin/skills/3-audit-extractor/scripts/validate_sub_agent_output.py`

After the existing source attribution gate validation loop, add IATO validation:

```python
# IATO presence check
TASK_ELEMENT_TYPES = {
    "task", "user_task", "service_task", "send_task",
    "receive_task", "manual_task", "business_rule_task"
}
iato_warnings = []
for process in new_output.get("new_stages", []):
    for step in process.get("steps", []):
        et = step.get("element_type", "")
        if et in TASK_ELEMENT_TYPES:
            iato = step.get("iato")
            if iato is None:
                iato_warnings.append(
                    f"Step {step.get('step_id', '?')}: iato object missing on task-type step"
                )
            elif not iato.get("action"):
                iato_warnings.append(
                    f"Step {step.get('step_id', '?')}: iato.action is required but null"
                )

if iato_warnings:
    for w in iato_warnings:
        print(f"[IATO-WARNING] {w}")
    # Warnings only — do not fail the gate for missing IATO in Sprint 1
    # Sprint 2+ will escalate specific fields to errors
```

Also add `gaps_register` to the list of arrays that are checked for basic structure (not citation validation — gaps don't have sources):

```python
# Gaps register basic structure check
gaps_register = new_output.get("gaps_register", [])
for i, gap in enumerate(gaps_register):
    if not gap.get("gap_id"):
        print(f"[GAP-WARNING] gaps_register[{i}] missing gap_id")
    if not gap.get("affected_field"):
        print(f"[GAP-WARNING] gaps_register[{i}] missing affected_field")
```

---

## Change 6: Update `scripts/validate_extraction_quality.py`

**File:** `apg-audit-plugin/skills/3-audit-extractor/scripts/validate_extraction_quality.py`

Add three new quality checks after the existing SQ01-SQ05:

```python
# SQ06: IATO completeness
def check_sq06_iato_completeness(extraction, findings):
    """
    Advisory check: steps with 3+ null IATO fields are poorly characterised.
    """
    TASK_TYPES = {"task", "user_task", "service_task", "send_task",
                  "receive_task", "manual_task", "business_rule_task"}
    issues = []
    for process in extraction.get("processes", []):
        for step in process.get("steps", []):
            if step.get("element_type") not in TASK_TYPES:
                continue
            iato = step.get("iato") or {}
            null_count = sum(1 for f in ["input", "action", "actor", "output"] if not iato.get(f))
            if null_count >= 3:
                issues.append({
                    "rule": "SQ06",
                    "severity": "ADVISORY",
                    "step_id": step.get("step_id"),
                    "process": process.get("stage"),
                    "message": f"Step has {null_count}/4 IATO fields null — barely characterised"
                })
    return issues

# SQ07: Subject trace coherence
def check_sq07_subject_trace_coherence(extraction, findings):
    """
    Advisory check: subject traces should start at a start_event and end at an end_event.
    """
    issues = []
    for process in extraction.get("processes", []):
        step_map = {s["step_id"]: s for s in process.get("steps", [])}
        for trace in process.get("subject_traces", []):
            entry_id = trace.get("entry_step_id")
            if entry_id and entry_id in step_map:
                entry_step = step_map[entry_id]
                if entry_step.get("element_type") not in {"start_event", "start"}:
                    issues.append({
                        "rule": "SQ07",
                        "severity": "ADVISORY",
                        "message": f"Subject trace '{trace.get('subject')}' starts at non-start-event {entry_id}"
                    })
            for exit_id in trace.get("exit_step_ids", []):
                if exit_id in step_map:
                    exit_step = step_map[exit_id]
                    if exit_step.get("element_type") not in {"end_event", "end"}:
                        issues.append({
                            "rule": "SQ07",
                            "severity": "ADVISORY",
                            "message": f"Subject trace '{trace.get('subject')}' exits at non-end-event {exit_id}"
                        })
    return issues

# SQ08: Single-source confidence ceiling
def check_sq08_single_source_confidence(extraction, findings):
    """
    Advisory check: steps marked HIGH confidence with only one source should be MEDIUM.
    """
    issues = []
    for process in extraction.get("processes", []):
        for step in process.get("steps", []):
            if step.get("confidence") == "HIGH":
                sources = step.get("sources", [])
                if len(sources) <= 1:
                    issues.append({
                        "rule": "SQ08",
                        "severity": "ADVISORY",
                        "step_id": step.get("step_id"),
                        "message": "Step marked HIGH confidence with only 1 source — should be MEDIUM unless corroborated"
                    })
    return issues
```

Integrate these three checks into the main validation run and include them in the output report.

---

## Verification After This Sprint

1. Run the revised `sub-agent-extract.md` prompts against a real transcript (try Rodar session 1 or the closest available recent audit session).
2. Check that every task-type step has an `iato` object.
3. Check that `_gaps` is populated on steps where IATO fields are null.
4. Check that at least one `handoff` object is captured if there are tool transitions in the process.
5. Run `validate_sub_agent_output.py` against the new output — should see IATO warnings for any missing fields.
6. Run `validate_extraction_quality.py` — SQ06/SQ07/SQ08 should run without errors.
7. Compare label quality before vs after: check that new labels read as natural verb phrases derived from IATO.

---

## What NOT to Change in This Sprint

- Do not add gap_type A/B/C classification yet (Sprint 2)
- Do not add the gaps register output array yet (Sprint 2)
- Do not add gateway_anatomy yet (Sprint 2)
- Do not touch generate-questions.md yet (Sprint 3)
- Do not add KIQ library or triage yet (Sprint 4)
- Do not touch any Agent 4 files yet (Sprints 5-7)

# Sprint 2: Gap Detection and Classification

**Depends on:** Sprint 1 (IATO + subject-following must be in place)
**Unlocks:** Sprint 3 (question generation), Sprint 5 (Agent 4 EI)
**Estimated effort:** 2-3 working sessions.

---

## Why This Change

The current system treats all gaps identically: something is missing, so generate a follow-up question. This produces questions that waste client time because:
- Some gaps could be resolved through industry knowledge lookup (no question needed)
- Some gaps exist in source material but were missed during extraction (need re-scan, not a question)
- Only genuine unknowns (never communicated by anyone) should generate client questions

**Key insight from brainstorming:**
> "Treating all gaps as Type A generates useless questions and destroys client trust. Only genuine unknowns become questions — everything else gets resolved internally first."

Three gap types, three resolution paths:
- **Type A** — Never communicated. Fix = follow-up question to client.
- **Type B** — Communicated in industry shorthand. Fix = terminology decode + industry knowledge lookup.
- **Type C** — Exists in source material but missed during extraction. Fix = cross-reference search.

---

## Files to Read First

1. `apg-audit-plugin/skills/3-audit-extractor/sub-agent-extract.md` (current state after Sprint 1)
2. `apg-audit-plugin/skills/3-audit-extractor/generate-questions.md`
3. `apg-audit-plugin/skills/3-audit-extractor/audit-check.md`
4. `apg-audit-plugin/skills/3-audit-extractor/scripts/validate_bpmn_json.py`
5. `apg-audit-plugin/skills/3-audit-extractor/merge-extraction.md` (current state after Sprint 1)

---

## Change 1: Create `references/gap-taxonomy.md`

**New file:** `apg-audit-plugin/skills/3-audit-extractor/references/gap-taxonomy.md`

This reference file defines the three gap types and is loaded by the sub-agent prompt and question generation. Write the full content:

```markdown
# Gap Taxonomy

Every gap in the extraction has a root cause that determines the correct resolution path.
Misclassifying a gap wastes client time or misses information already available.

## Type A — Never Communicated

**Definition:** The information was genuinely never described in any session, document, email, SMS, or call material available for this client. Nobody in the room ever mentioned it.

**Test:** Search all available source material for any mention of this information. If nothing is found anywhere, it is Type A.

**Resolution:** Only Type A gaps generate follow-up questions to the client.

**Common examples:**
- The volume of transactions at a particular step was never mentioned
- A specific role was referenced ("our ops person") but the name and exact responsibilities were never stated
- A decision criterion was implied ("we have a threshold") but the actual threshold was never stated

## Type B — Industry Shorthand

**Definition:** The information WAS communicated, but using industry jargon, assumed knowledge, or shorthand that the extractor did not fully unpack. The speaker assumed the listener understood.

**Test:** Is there a phrase in the source material that implies this information but does not state it explicitly? Does the industry context explain what was left unsaid?

**Resolution:** Internal resolution — research the industry term, look up the standard process behind the shorthand, or apply industry knowledge. Do NOT ask the client for information they believe they already communicated.

**Common examples:**
- "We just do a BAS lodgement" — the 12-step ATO reporting process was never described step by step
- "We run the payroll" — whether this means TimeTarget → Xero → manual bank transfer or something else was not spelled out
- "We do our WHS checks" — which specific checks, forms, or systems are standard for this industry were assumed known

**How to resolve:** Look up the standard process for this industry operation. Document it as MEDIUM confidence with a note: "Standard [industry] process assumed." Flag for client confirmation at next session (low priority).

## Type C — Missed in Extraction

**Definition:** The information IS present in the source material but was not captured by the extraction sub-agent. It exists in a transcript, email, or document but was overlooked, misclassified, or attributed to the wrong step.

**Test:** Re-read the relevant source passages carefully. Is the information there but under a different framing or in a different context than expected?

**Resolution:** Internal resolution — re-scan source material for the specific value. Use the [RQ] Resolve Questions capability if available. Do NOT ask the client for information they have already provided.

**Common examples:**
- A tool name was mentioned in passing early in the transcript and not linked to the step it belongs to
- A duration was mentioned in a different context ("it takes about an hour") but not connected to the step it applies to
- A volume was stated ("we do about 30 jobs a week") but not linked to the specific decision gateway it informs

## Classification Rules for the Sub-Agent

When populating `_gaps.gap_type` on a step:

1. Did the client or any source material mention this information, even vaguely? → Check Type B or C first
2. If mentioned in vague shorthand without explanation → **Type B**
3. If mentioned somewhere in source material but not captured in this step → **Type C**
4. If never mentioned anywhere → **Type A**
5. If unsure between B and C → classify as **Type B** (less harmful than generating unnecessary questions)

## Impact on Question Generation

Only **Type A** gaps generate follow-up questions to the client.
**Type B** gaps are annotated with a research note (to be resolved before next session).
**Type C** gaps are flagged for re-scan of source material (the [RQ] capability handles this).
```

---

## Change 2: Add `gap_type` to `sub-agent-extract.md`

**File:** `apg-audit-plugin/skills/3-audit-extractor/sub-agent-extract.md`

Update the `_gaps` object definition (added in Sprint 1). Add `gap_type` classification:

The sub-agent must now classify every gap at the time of extraction. Find the `_gaps` schema definition and update:

```json
"_gaps": {
  "missing_input": true,
  "missing_output": false,
  "missing_actor": false,
  "missing_action": false,
  "gap_type": "A",
  "gap_note": "Trigger for this step was never described in any session material"
}
```

Add the classification instruction inline in the prompt:
```
When setting gap_type, load the gap taxonomy from references/gap-taxonomy.md:
- "A" = never communicated anywhere in source material
- "B" = communicated in industry shorthand or assumed knowledge
- "C" = likely present in source material but not captured here
- null = no gap (all IATO fields populated)
```

Also update the **Retraction Fallback rule** (when a finding cannot be attributed and is retracted to follow-up questions):

```
When retracting a finding:
- Type A gaps → retract to new_follow_up_questions[] with category: "client_required"
- Type B gaps → retract to new_follow_up_questions[] with category: "researchable"
- Type C gaps → retract to new_follow_up_questions[] with category: "extraction_gap"
```

`"extraction_gap"` is a new category for `follow_up_questions[].category`. It signals to the [RQ] capability (Resolve Questions) that this should be looked up in source material rather than sent to the client.

---

## Change 3: Add `gateway_anatomy` on exclusive gateways

**File:** `apg-audit-plugin/skills/3-audit-extractor/sub-agent-extract.md`

Find Pass 4 (Decision Points) and add the gateway anatomy requirement. Every `exclusive_gateway` step must have a `gateway_anatomy` object:

```json
"gateway_anatomy": {
  "condition": "Quote value exceeds $50,000",
  "data_source": "Simpro quote total field",
  "true_path_target": "QUO-004",
  "false_path_targets": ["QUO-005"],
  "_gaps": {
    "missing_condition": false,
    "missing_data_source": true,
    "missing_path": false,
    "gap_type": "A",
    "gap_note": "Client said 'there is a threshold' but did not state what the threshold is"
  }
}
```

Fields:
- `condition` — the evaluable criterion that determines which path to take (e.g., "value > $50K", "client has existing account", "approval required")
- `data_source` — what system or document provides the value being evaluated (e.g., "Simpro quote total", "manual check against client list", "manager decision")
- `true_path_target` — step_id of the primary/yes path
- `false_path_targets` — array of step_ids for the no/other paths
- `_gaps` — same structure as step _gaps, but for gateway-specific fields

Add to the sub-agent prompt: "A gateway with missing `condition` is structurally incomplete. Missing condition fields are ALWAYS classified as gap_type based on whether the client mentioned a threshold or decision point at all."

---

## Change 4: Add `gaps_register[]` to output format

**File:** `apg-audit-plugin/skills/3-audit-extractor/sub-agent-extract.md`

Add a new top-level output array. This is produced alongside the normal extraction output and becomes a parallel deliverable in `findings.json`:

```json
"gaps_register": [
  {
    "gap_id": "GAP-001",
    "gap_type": "A",
    "affected_step_id": "QUO-003",
    "affected_process": "quoting_process",
    "affected_field": "iato.input",
    "description": "Source of materials pricing data not described — what triggers the estimator to check supplier pricing vs use a standard rate schedule?",
    "recommended_action": "Ask: When you're pricing materials, do you use a standard rate schedule or contact the supplier for each job? What triggers the decision to contact the supplier?",
    "generates_fq": true,
    "fq_id": null
  },
  {
    "gap_id": "GAP-002",
    "gap_type": "B",
    "affected_step_id": "FIN-005",
    "affected_process": "payroll_processing",
    "affected_field": "gateway_anatomy.condition",
    "description": "Client mentioned 'running payroll' without describing the specific award rate lookup process",
    "recommended_action": "Research standard timesheet-to-payroll process for construction industry under applicable modern award",
    "generates_fq": false,
    "fq_id": null
  }
]
```

`generates_fq` is true for Type A gaps that should produce a follow-up question. `fq_id` is set after the question is generated.

**Sub-agent instruction:** "Build the gaps_register from every `_gaps` object that has at least one missing field. Generate one gaps_register entry per missing field on a step (not one per step)."

---

## Change 5: Update `merge-extraction.md`

**File:** `apg-audit-plugin/skills/3-audit-extractor/merge-extraction.md`

Add Step 3c (after the IATO merge rules added in Sprint 1):

```
### Step 3c: Merge gaps_register[]

The gaps_register is stored in findings.json under the key "gaps_register".

When merging:
1. Match existing gaps by affected_step_id + affected_field (unique key)
2. If gap already exists: check if new sub-agent fills the gap (i.e., the corresponding _gaps.missing_* is now false)
   - If filled: update gap status to "resolved", set resolved_at timestamp
   - If still missing: keep existing gap, do not duplicate
3. If gap is new: append to gaps_register[], assign next gap_id (GAP-NNN sequential)
4. After merge, link gap_id to any newly generated follow_up_questions via fq_id

Also update findings.json with the new `category: "extraction_gap"` for Type C questions — ensure the question generation prompts respect this category in Sprint 3.
```

---

## Change 6: Update `scripts/validate_bpmn_json.py`

**File:** `apg-audit-plugin/skills/3-audit-extractor/scripts/validate_bpmn_json.py`

Add six new validation rules after the existing BJ10:

```python
# BJ11: Gateway anatomy completeness
def check_bj11_gateway_anatomy(processes):
    """
    MEDIUM: Every exclusive_gateway should have at least 'condition' in gateway_anatomy.
    """
    issues = []
    for process in processes:
        for step in process.get("steps", []):
            if step.get("element_type") in {"exclusive_gateway", "decision"}:
                anatomy = step.get("gateway_anatomy") or {}
                if not anatomy.get("condition"):
                    issues.append({
                        "rule": "BJ11",
                        "severity": "MEDIUM",
                        "step_id": step.get("step_id"),
                        "message": "Exclusive gateway has no condition in gateway_anatomy"
                    })
    return issues

# BJ12: Exactly one start event per process (upgrade BJ01 to blocking)
# BJ01 already exists — update its severity from HIGH to BLOCKER in the output

# BJ13: At least one end event per process (upgrade BJ02 to blocking)
# BJ02 already exists — update its severity from HIGH to BLOCKER

# BJ14: Every non-start/end node has a lane_id
def check_bj14_lane_assignment(processes):
    """
    HIGH: Every task/gateway must have a lane_id assigned.
    """
    MUST_HAVE_LANE = {
        "task", "user_task", "service_task", "send_task", "receive_task",
        "manual_task", "business_rule_task", "exclusive_gateway", "parallel_gateway"
    }
    issues = []
    for process in processes:
        lanes = {l["id"] for l in process.get("lanes", [])}
        if not lanes:
            continue  # skip processes without lane definitions
        for step in process.get("steps", []):
            if step.get("element_type") in MUST_HAVE_LANE:
                lane_id = step.get("lane_id")
                if not lane_id:
                    issues.append({
                        "rule": "BJ14",
                        "severity": "HIGH",
                        "step_id": step.get("step_id"),
                        "message": "Step has no lane_id assigned"
                    })
    return issues

# BJ15: Every exclusive gateway has labelled outgoing flows
def check_bj15_gateway_labelled_flows(processes):
    """
    HIGH: Every outgoing flow from an exclusive_gateway must have a condition label.
    """
    issues = []
    for process in processes:
        gateways = {
            s["step_id"]: s for s in process.get("steps", [])
            if s.get("element_type") in {"exclusive_gateway", "decision"}
        }
        for flow in process.get("sequence_flows", []):
            if flow.get("from") in gateways:
                if not flow.get("condition"):
                    default_flow = gateways[flow["from"]].get("default_flow_id")
                    if flow.get("id") != default_flow:
                        issues.append({
                            "rule": "BJ15",
                            "severity": "HIGH",
                            "flow_id": flow.get("id"),
                            "message": f"Outgoing flow from gateway {flow['from']} has no condition label"
                        })
    return issues

# BJ16: No dead ends (non-end steps must have outgoing flows)
def check_bj16_no_dead_ends(processes):
    """
    HIGH: Every step except end_events must have at least one outgoing sequence flow.
    """
    END_TYPES = {"end_event", "end"}
    issues = []
    for process in processes:
        steps_with_outflow = {f.get("from") for f in process.get("sequence_flows", [])}
        for step in process.get("steps", []):
            if step.get("element_type") not in END_TYPES:
                if step.get("step_id") not in steps_with_outflow:
                    issues.append({
                        "rule": "BJ16",
                        "severity": "HIGH",
                        "step_id": step.get("step_id"),
                        "message": "Step has no outgoing sequence flows — dead end"
                    })
    return issues
```

**Important:** For the walkability test (BJ12-BJ16), add a function `check_process_walkability(processes)` that runs all five and returns a combined result. When `audit_status` is `"process_map_complete"`, any HIGH or BLOCKER finding from BJ12-BJ16 should prevent the status change.

---

## Change 7: Update `audit-check.md` — mandatory field gate

**File:** `apg-audit-plugin/skills/3-audit-extractor/audit-check.md`

In Step 3 (Gap Analysis), add a new critical gap category at the top:

```
### Critical Gap: Mandatory IATO Fields Missing

Process cannot be marked ready for BPMN generation until every task-type step has at minimum:
- `iato.actor` non-null
- `iato.action` non-null
- `iato.output` non-null

Run this check before any other gap analysis:

1. Load extraction.json processes[]
2. For each step with element_type in task types:
   - Check iato.actor, iato.action, iato.output
   - Any null field → add to critical_gaps list
3. If critical_gaps is non-empty:
   - Display: "MANDATORY FIELD GATE: {n} steps missing required IATO fields"
   - List each step_id and which fields are missing
   - "Resolve these before proceeding to BPMN generation"
4. If critical_gaps is empty: proceed to other gap checks
```

---

## Verification After This Sprint

1. Create a test extraction output (can be synthetic) with:
   - One step with all IATO fields populated (expect no _gaps)
   - One step with `iato.input` null (expect _gaps.missing_input = true, gap_type = "A" or "B")
   - One exclusive_gateway without gateway_anatomy.condition (expect _gaps on gateway)
2. Run `validate_bpmn_json.py` — verify BJ11, BJ14, BJ15, BJ16 fire correctly on malformed input.
3. Run `validate_bpmn_json.py` on a clean extraction — verify no false positives.
4. Check that `gaps_register[]` in the sub-agent output contains one entry per missing field.
5. Check that Type A gaps have `generates_fq: true` and Type B/C have `generates_fq: false`.

---

## What NOT to Change in This Sprint

- Do not touch question generation yet (Sprint 3)
- Do not add KIQ library or triage (Sprint 4)
- Do not touch Agent 4 files (Sprints 5-7)
- Do not change the PPTX export or GQ capability (Sprint 3)

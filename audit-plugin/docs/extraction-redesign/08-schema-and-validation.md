# Sprint 8: Schema Documentation, Validation Defaults, and Agent Definitions

**Depends on:** All previous sprints (1-7 must be complete)
**Unlocks:** Full system ready for live client use
**Estimated effort:** 1-2 working sessions.

---

## Why This Sprint

By this point all the functional changes are in place. Sprint 8 is the clean-up and integration layer:

1. **Schema documentation** — the canonical `references/audit-data-schema.md` must reflect all new fields added across Sprints 1-7 so future developers have a single source of truth.

2. **`audit_reader.py` defaults** — when reading legacy client data (no IATO, no handoffs, etc.), the reader should inject null/empty defaults for all new fields so downstream code can assume fields exist without presence-checking at every call site.

3. **Agent definition updates** — the two agent markdown files should reflect the redesigned methodology so anyone reading the system understands what these agents actually do.

4. **Integration test** — run a full pipeline (SU → GQ → TR → EI → RI → SA → BO → BR → VR) on one client with enriched extraction and verify no regressions.

---

## Files to Read First

1. `apg-audit-plugin/references/audit-data-schema.md` (current state — must be read fully)
2. `apg-audit-plugin/skills/4-improvement-researcher/references/audit-data-schema.md` (Agent 4's thin reference)
3. `apg-audit-plugin/scripts/audit_reader.py` (full file — focus on the `load_all` and `load_domain` functions)
4. `apg-audit-plugin/agents/3-audit-extractor.md`
5. `apg-audit-plugin/agents/4-improvement-researcher.md`

---

## Change 1: Update canonical `references/audit-data-schema.md`

**File:** `apg-audit-plugin/references/audit-data-schema.md`

Add documentation for all new fields introduced across Sprints 1-7. Find the relevant sections and add inline. All new fields are marked `optional` and `added: sprint-N` for traceability.

### New fields on `extraction.json` — `processes[].steps[]`

```markdown
### IATO (added: sprint-1)
Optional. Present on all task-type steps when Sprint 1+ extraction is used.

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| iato.input | string | No | What physically arrives at this step |
| iato.action | string | Yes if iato present | Transformation verb phrase — must start with a verb |
| iato.actor | string | No | Specific role, system, or person |
| iato.output | string | No | What leaves and where it goes |

### _gaps (added: sprint-1, sprint-2)
Optional. Null if all IATO fields populated.

| Field | Type | Notes |
|-------|------|-------|
| _gaps.missing_input | boolean | True when iato.input is null |
| _gaps.missing_output | boolean | True when iato.output is null |
| _gaps.missing_actor | boolean | True when iato.actor is null |
| _gaps.missing_action | boolean | True when iato.action is null |
| _gaps.gap_type | "A"|"B"|"C"|null | Added Sprint 2. A=never communicated, B=industry shorthand, C=missed in extraction |
| _gaps.gap_note | string | One-sentence description of what was not found |

### display_label (added: sprint-1)
Optional string. Plain-English version of label for jargon terms. Equals label if no jargon.

### handoff (added: sprint-1)
Optional. Present on steps where tool_ids[] changes from the preceding step.

| Field | Type | Notes |
|-------|------|-------|
| handoff.source_tool | string | Tool data leaves from |
| handoff.mechanism | string | api_sync|automated_sync|manual_export_import|copy_paste|email_forward|verbal|paper|unknown |
| handoff.destination_tool | string | Tool data enters |
| handoff.data_transferred | string | Description of what moves |

### gateway_anatomy (added: sprint-2)
Optional. Present on exclusive_gateway steps.

| Field | Type | Notes |
|-------|------|-------|
| gateway_anatomy.condition | string | Evaluable criterion |
| gateway_anatomy.data_source | string | System/document providing the evaluated value |
| gateway_anatomy.true_path_target | string | step_id of primary path |
| gateway_anatomy.false_path_targets | string[] | step_ids of alternate paths |
| gateway_anatomy._gaps | object | Same structure as step _gaps |
```

### New fields on `extraction.json` — `processes[].sequence_flows[]`

```markdown
### volume_split (added: sprint-1)
Optional. Present on outgoing flows from exclusive_gateway when volume mentioned by client.

| Field | Type | Notes |
|-------|------|-------|
| volume_split.percentage | number | 0-100 |
| volume_split.confidence | "HIGH"|"MEDIUM"|"LOW" | |
| volume_split.note | string | Source of the estimate |
```

### New fields on `extraction.json` — `sources[]` entries

```markdown
### reliability (added: sprint-4)
Optional string. Two-character code: axis1 (A-F source type) + axis2 (1-6 specificity). E.g., "A1", "C3".
See references/kiq-library.md for rating guide.

### corroboration_count (added: sprint-4)
Optional integer. Number of independent sources that corroborate this fact. HIGH confidence requires >= 2.
```

### New fields on `extraction.json` — process level

```markdown
### subject_traces[] (added: sprint-1)
Optional array at process level.

| Field | Type | Notes |
|-------|------|-------|
| subject_traces[].subject | string | What is being traced ("customer inquiry") |
| subject_traces[].entry_step_id | string | First step_id in the trace |
| subject_traces[].exit_step_ids | string[] | Terminal step_ids |
| subject_traces[].steps_in_trace | string[] | All step_ids in order |
| subject_traces[].completeness | "complete"|"partial"|"fragment" | |
```

### New fields on `findings.json`

```markdown
### gaps_register[] (added: sprint-2)
Optional array. One entry per missing field on a step (not per step).

| Field | Type | Notes |
|-------|------|-------|
| gap_id | string | Sequential GAP-NNN |
| gap_type | "A"|"B"|"C" | Classification (sprint-2) |
| affected_step_id | string | step_id this gap is on |
| affected_process | string | process stage name |
| affected_field | string | Dot-notation field path (e.g., "iato.input") |
| description | string | What is not known and why it matters |
| recommended_action | string | How to resolve (question text for Type A, research note for B, re-scan note for C) |
| generates_fq | boolean | True if this gap should generate a follow-up question |
| fq_id | string|null | Linked follow_up_questions[] entry |
| status | "unresolved"|"resolved" | |

### control_gaps[] (added: sprint-2)
Optional array. Generated by QA agent when governance controls are absent.

| Field | Type | Notes |
|-------|------|-------|
| control_gap_id | string | Sequential CG-NNN |
| step_id | string | Step where control is absent |
| category | "no_approval"|"no_quality_check"|"no_audit_trail" | |
| description | string | What control is missing and where |
| severity | "high"|"medium" | |

### kiq_status[] (added: sprint-4)
Optional array. One entry per KIQ tracked during extraction.

| Field | Type | Notes |
|-------|------|-------|
| kiq_id | string | e.g., "KIQ-ACQ-001" |
| status | "answered"|"partial"|"not_found" | |
| resolved_by | string[] | Session or document IDs that provided evidence |
| answer_summary | string | Brief answer if answered/partial |
```

### New fields on `follow_up_questions[]` entries (findings.json)

```markdown
### resolves (added: sprint-3)
Optional object. Maps question to the specific field it resolves.

| Field | Type | Notes |
|-------|------|-------|
| resolves.field | string | Dot-notation field (e.g., "gateway_anatomy.condition") |
| resolves.step_id | string | step_id the question is about |
| resolves.process | string | process stage name |

### resolution_target (added: sprint-3)
Optional string. One of: UPSTREAM_NODE|DOWNSTREAM_CONDITION|ACTOR|TOOL_AND_FUNCTION|DURATION

### quality_gate_passed (added: sprint-3)
Optional boolean. False if question failed the Sprint 3 quality gate.

### category (updated: sprint-2)
Added new valid value: "extraction_gap" (for Type C gaps that need re-scan, not client question).
```

### New fields on `opportunities.json` — `proposed_changes[]`

```markdown
### Sprint 5+ fields (added: sprint-5)

| Field | Type | Notes |
|-------|------|-------|
| volume_weight | number | 0.0-1.0. From upstream gateway volume annotation. Default 1.0. |
| blocked_by_gaps | string[] | Gap IDs that affect this change's scope. Empty array if none. |
| source_handoff_ids | string[] | sequence_flow IDs that triggered this change via transfer mechanism scan. |
| control_gap_ids | string[] | control_gap IDs this change addresses. |
| source | string | "client"|"analyst"|"control_gap". "control_gap" added Sprint 5. |

### research sub-object additions (added: sprint-6)

| Field | Type | Notes |
|-------|------|-------|
| research.transfer_mechanism_addressed | string | The specific mechanism this change fixes |
| research.integration_pair | object | {source_tool, destination_tool, integration_method, native_integration_available, integration_name, setup_url, data_mapped, estimated_dev_hours_if_custom} |
| research.gap_status | "clear"|"partially_blocked"|"blocked" | |
| research.gap_blockers | string[] | Gap IDs that affected research scope |
```

---

## Change 2: Update Agent 4's thin schema reference

**File:** `apg-audit-plugin/skills/4-improvement-researcher/references/audit-data-schema.md`

Add a section documenting the new fields Agent 4 reads from extraction.json and findings.json, and the new fields Agent 4 writes to opportunities.json. Keep this brief — it's a quick-reference for Agent 4 sub-agents, not the canonical schema.

---

## Change 3: Update `apg-audit-plugin/scripts/audit_reader.py`

**File:** `apg-audit-plugin/scripts/audit_reader.py`

In the `load_all()` and/or `load_domain()` functions, inject defaults for new fields so downstream code never needs to presence-check:

```python
def _inject_extraction_defaults(extraction: dict) -> dict:
    """Inject defaults for Sprint 1-4 fields when reading legacy extraction data."""
    for process in extraction.get("processes", []):
        for step in process.get("steps", []):
            # Sprint 1 defaults
            if "iato" not in step:
                step["iato"] = None
            if "_gaps" not in step:
                step["_gaps"] = None
            if "display_label" not in step:
                step["display_label"] = step.get("label", "")
            if "handoff" not in step:
                step["handoff"] = None
            # Sprint 2 defaults
            if "gateway_anatomy" not in step:
                step["gateway_anatomy"] = None
        
        for flow in process.get("sequence_flows", []):
            # Sprint 1 defaults
            if "volume_split" not in flow:
                flow["volume_split"] = None
            if "handoff" not in flow:
                flow["handoff"] = None
        
        # Sprint 1 defaults at process level
        if "subject_traces" not in process:
            process["subject_traces"] = []
    
    return extraction


def _inject_findings_defaults(findings: dict) -> dict:
    """Inject defaults for Sprint 2-4 fields when reading legacy findings data."""
    # Sprint 2 defaults
    if "gaps_register" not in findings:
        findings["gaps_register"] = []
    if "control_gaps" not in findings:
        findings["control_gaps"] = []
    # Sprint 4 defaults
    if "kiq_status" not in findings:
        findings["kiq_status"] = []
    return findings


def _inject_opportunities_defaults(opportunities: dict) -> dict:
    """Inject defaults for Sprint 5-7 fields when reading legacy opportunities data."""
    for change in opportunities.get("proposed_changes", []):
        # Sprint 5 defaults
        if "volume_weight" not in change:
            change["volume_weight"] = 1.0
        if "blocked_by_gaps" not in change:
            change["blocked_by_gaps"] = []
        if "source_handoff_ids" not in change:
            change["source_handoff_ids"] = []
        if "control_gap_ids" not in change:
            change["control_gap_ids"] = []
        # Sprint 6 defaults inside research
        research = change.get("research") or {}
        if "transfer_mechanism_addressed" not in research:
            research["transfer_mechanism_addressed"] = None
        if "integration_pair" not in research:
            research["integration_pair"] = None
        if "gap_status" not in research:
            research["gap_status"] = "clear"
        if "gap_blockers" not in research:
            research["gap_blockers"] = []
        if research:
            change["research"] = research
    return opportunities
```

Wire these into `load_domain()` for the respective domains. The injections are non-destructive (only add missing keys, never overwrite existing values).

---

## Change 4: Update agent definition files

### Agent 3

**File:** `apg-audit-plugin/agents/3-audit-extractor.md`

Update the description block:

```yaml
description: Extract structured process data from meeting transcripts using subject-following methodology — every step, tool, pain point, and waste item gets cited and confidence-scored in multi-domain audit files. Produces IATO-forced nodes, typed gap classification, and gaps register as parallel output.
```

Update the body paragraph from:

> "You are the APG Process Mapper — a precise, methodical extractor who builds the audit data file (audit-data.json) from client conversations."

To:

> "You are the APG Process Mapper — you follow the customer/order/data through the business from first contact to final outcome, and structure everything you observe into typed, citable process nodes. Your extraction methodology is subject-following: you pick up what is being processed and walk it through the organisation step by step. Every step you extract has four mandatory fields — Input, Action, Actor, Output — and every gap in those fields is classified and registered. You treat every statement as provisional until cross-referenced. Gaps are typed data (A/B/C), not generic flags. Contradictions are surfaced, not smoothed over."

### Agent 4

**File:** `apg-audit-plugin/agents/4-improvement-researcher.md`

Update the description block:

```yaml
description: Research automation opportunities using transfer mechanisms and IATO chains as primary signals, estimate effort and ROI with volume-weighted formulas, build strategic approaches, and write client-facing content. Detects automation from explicit handoff data, not just pain-point inference.
```

Update the body paragraph from:

> "You are the APG Process Analyst — an evidence-based researcher who enriches completed audit data with tool research, effort estimates, value calculations, and strategic approaches."

To:

> "You are the APG Process Analyst — you find automation opportunities in the data, not just in the complaints. Your primary signal is the transfer mechanism between tools: copy-paste, manual export, email forwarding, verbal handoff. When the extraction data shows how data moves between systems, you research how to automate that movement at the specific integration level. Your value calculations adjust for volume at decision branches — a change affecting 60% of volume is worth 60% of the theoretical maximum. You flag control gaps as proposed changes, respect Type A gap blockers, and verify every claim travels back to a source quote."

---

## Change 5: Integration Test Plan

After all changes are applied, run a full pipeline on one client that has been processed with Sprint 1 extraction (has IATO fields). Verify each stage:

### Stage 1: Agent 3 — SU (Sync & Update)
- [ ] Source triage runs and classifies each source (Sprint 4)
- [ ] KIQs loaded and open KIQs passed to sub-agents (Sprint 4)
- [ ] Sub-agents produce IATO fields on task-type steps (Sprint 1)
- [ ] Sub-agents produce `_gaps` with gap_type classification (Sprint 2)
- [ ] `handoff` objects present on tool-transition steps (Sprint 1)
- [ ] `gaps_register[]` in findings.json with Type A/B/C entries (Sprint 2)
- [ ] `kiq_evidence[]` in sub-agent output (Sprint 4)
- [ ] validate_sub_agent_output.py passes (Sprint 1)
- [ ] validate_audit_data.py passes (Sprint 1, 2)
- [ ] validate_bpmn_json.py passes all BJ01-BJ16 (Sprint 2)

### Stage 2: Agent 3 — GQ (Generate Questions)
- [ ] Questions sourced only from gaps_register[] Type A entries (Sprint 3)
- [ ] Each question has `resolves` object (Sprint 3)
- [ ] Questions clustered by process area (Sprint 3)
- [ ] Maximum 8 questions in PPTX (Sprint 3)
- [ ] Quality gate applied (Sprint 3)
- [ ] PPTX still generates correctly (no regression)

### Stage 3: Agent 4 — EI (Extract Improvements)
- [ ] Stage 2-alpha runs and produces changes from handoff mechanisms (Sprint 5)
- [ ] volume_weight correctly set on handoff-derived changes (Sprint 5)
- [ ] Stage 3d produces changes for any control_gaps (Sprint 5)
- [ ] Stage 4.7 sets blocked_by_gaps on relevant changes (Sprint 5)
- [ ] Legacy guard: Stage 2-alpha skips gracefully when no handoff data (Sprint 5)

### Stage 4: Agent 4 — RI (Research Improvements)
- [ ] Step 0-alpha fires for handoff-derived changes (Sprint 6)
- [ ] Integration_pair research targets specific tool combinations (Sprint 6)
- [ ] gap_status correctly set on all changes (Sprint 6)
- [ ] Blocked changes get research.status: "blocked_by_gap" (Sprint 6)

### Stage 5: Agent 4 — BR (Build & Rate)
- [ ] Volume-weighted formula used for changes with volume_context (Sprint 7)
- [ ] IATO scope adjustment applied where affected_steps_iato present (Sprint 7)
- [ ] Transfer mechanism complexity adds to base hours estimate (Sprint 7)
- [ ] Flat formula still used for changes without volume data (Sprint 7)

### Stage 6: Agent 4 — SA (Strategic Approaches)
- [ ] Plugin cards include volume_context where data present (Sprint 7)
- [ ] transfer_mechanisms_addressed appears on cards (Sprint 7)
- [ ] control_gaps_resolved appears where applicable (Sprint 7)

### Stage 7: Agent 4 — VR (Verify Research)
- [ ] Section 6 fires for unacknowledged gaps (Sprint 7)
- [ ] Section 7 fires for uncovered control gaps (Sprint 7)
- [ ] Mechanism alignment check fires for mismatched solutions (Sprint 7)
- [ ] Volume consistency check fires for missed volume adjustments (Sprint 7)
- [ ] No false positives on clean data

### Stage 8: Deliverable generation (Agent 5)
- [ ] generate.py runs without errors on enriched extraction (no regression)
- [ ] BPMN generation runs without errors (no regression — IATO fields are additive)
- [ ] HTML deliverables generate correctly

---

## Regression Checklist

Run on one legacy client (no Sprint 1-7 enrichments) to confirm no regressions:
- [ ] Agent 3 SU runs without errors
- [ ] Agent 3 GQ runs without errors (no questions from empty gaps_register)
- [ ] Agent 4 EI runs without errors (Stage 2-alpha guard triggers)
- [ ] Agent 4 RI runs without errors (Step 0-alpha guard triggers)
- [ ] Agent 4 BR/SA/VR run without errors (all guards trigger)
- [ ] audit_reader.py injects defaults without corrupting existing data
- [ ] generate.py produces identical output on legacy clients

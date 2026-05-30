# Sprint 5: Agent 4 — EI (Extract Improvements) Enrichment

**Depends on:** Sprints 1 and 2 (IATO, handoff fields, gaps_register, gap_type classification)
**Unlocks:** Sprint 6 (RI restructure)
**Estimated effort:** 2-3 working sessions.

---

## Why This Change

The current EI capability synthesises `proposed_changes[]` from `pain_points[]`, `optimisations[]`, and `waste_items[]`. This misses the richest source of automation signal in the newly enriched extraction data: the **transfer mechanism** on handoffs between tools.

When `iato.output` of step N flows into step N+1's `iato.input` via a `manual_copy_paste` handoff, that IS an automation opportunity — regardless of whether the client complained about it or not. The new EI scans transfer mechanisms first, then supplements with optimisation/pain point synthesis.

Three additional scans are added:
- **Control Gap Scan** — governance gaps become proposed changes
- **Gap Blocker Check** — unresolved Type A gaps that affect a change's scope are flagged
- **Volume weighting** — changes on high-volume branches are prioritised

**Backward compatibility:** All new scans are guard-wrapped. If the enriched extraction fields are absent (legacy data), the new scans produce zero candidates and EI runs exactly as before.

---

## Files to Read First

1. `apg-audit-plugin/skills/4-improvement-researcher/extract-improvements.md` (full file)
2. `apg-audit-plugin/skills/4-improvement-researcher/SKILL.md` (for context on EI's role)
3. `apg-audit-plugin/references/audit-data-schema.md` (for field reference)
4. Current `findings.json` structure (review a real client's file in Drive if available)
5. Current `opportunities.json` structure (review a real client's file if available)

---

## Change 1: Add Stage 2-alpha to `extract-improvements.md`

**File:** `apg-audit-plugin/skills/4-improvement-researcher/extract-improvements.md`

Insert a new stage BEFORE the existing Stage 2 ("Synthesise from Optimisations"). This is the transfer mechanism scan:

```
## Stage 2-alpha: Transfer Mechanism Scan

**Only run if enriched extraction is available.** Check: does any `sequence_flows[]` entry in extraction.json have a `handoff` object? If none exist, skip this stage and proceed to Stage 2.

If handoff objects exist:

### Step 2a-1: Walk all handoffs

For each process in extraction.json:
  For each sequence_flow with a `handoff` object:
    Load: source_tool, mechanism, destination_tool, data_transferred

### Step 2a-2: Classify automation signal

| mechanism | action |
|-----------|--------|
| copy_paste | STRONG signal → create proposed_change (change_type: "automate") |
| manual_export_import | STRONG signal → create proposed_change (change_type: "automate") |
| email_forward | MODERATE signal → create proposed_change if both tools have APIs |
| verbal | WEAK signal → create proposed_change (change_type: "consolidate") |
| paper | WEAK signal → create proposed_change (change_type: "consolidate") |
| unknown | CHECK — look at from_step and to_step iato fields for clues |
| api_sync | SKIP — already automated |
| automated_sync | SKIP — already automated |

### Step 2a-3: Create proposed_change for each signal

For each handoff with a strong/moderate signal:

{
  "change_id": "CH-{next_id}",
  "source": "analyst",
  "change_type": "automate",
  "affected_step_ids": [from_step_id, to_step_id],
  "source_handoff_ids": [flow_id],
  "stage": [process_stage of the from_step],
  "proposed_solution": "Automate the transfer of {handoff.data_transferred} from {handoff.source_tool} to {handoff.destination_tool}, replacing the current {handoff.mechanism} process.",
  "proposed_tools": [handoff.source_tool, handoff.destination_tool],
  "confidence": "MEDIUM",
  "source_evidence": []
}

Add source_evidence from the sources[] of the from_step and to_step.

### Step 2a-4: Set volume_weight

For each new proposed_change:
  Walk backwards through sequence_flows from the `from` step
  Find the nearest upstream exclusive_gateway with volume_split on its outgoing flows
  If found AND the path to this change's from_step has a volume_split:
    volume_weight = volume_split.percentage / 100
  Else:
    volume_weight = 1.0

### Step 2a-5: De-duplicate against Stage 2 candidates

If an optimisation from Stage 2 already describes the same handoff (same source_tool + destination_tool + stage):
  Merge: add handoff metadata to the existing change rather than creating a duplicate
  Specifically: add source_handoff_ids and set volume_weight on the existing change
```

---

## Change 2: Add IATO-aware step matching to Stage 2b

**File:** `apg-audit-plugin/skills/4-improvement-researcher/extract-improvements.md`

In the existing Stage 2b ("Find Affected Steps"), add a new matching method alongside the existing stage/type/tool matching:

```
### IATO Data Lineage Matching (new — runs if iato fields present)

After the existing step matching, also check:

1. For each proposed_change, look at the affected steps' iato.output fields
2. Find steps in adjacent positions (next step in sequence_flows) where iato.input differs substantially from the previous step's iato.output
   - "Substantially different" means: one is a physical document, the other is a system field; or one is structured data, the other is manually typed/copied
3. Steps where this format mismatch exists are automatic additional affected_step_ids
4. A format mismatch is itself a signal — add a note to the proposed_change's `proposed_solution` if this pattern is found: "Note: data format changes between steps ({step_A}: {iato.output} → {step_B}: {iato.input}), suggesting manual re-entry."
```

---

## Change 3: Add Stage 3d — Control Gap Scan

**File:** `apg-audit-plugin/skills/4-improvement-researcher/extract-improvements.md`

Add after the existing Stage 3c (unlinked pain points scan):

```
## Stage 3d: Control Gap Scan

**Only run if findings.json contains a non-empty control_gaps[] array.** If absent or empty, skip.

For each control gap in findings.json control_gaps[]:

### Control gap types and their proposed changes:

**"no_approval"** (no approval step before financial transaction or client-facing output):
  proposed_solution: "Add automated approval workflow with configurable threshold. Approvals below threshold auto-approve; above threshold route to {relevant_role} for review."
  change_type: "automate" (if a tool can handle it) or "consolidate" (if manual process needed first)
  value_type: "risk_reduction"

**"no_quality_check"** (no verification before customer-facing output):
  proposed_solution: "Add structured quality verification checklist before {deliverable} is sent to client. Verification logged automatically."
  change_type: "consolidate"
  value_type: "risk_reduction"

**"no_audit_trail"** (financial or compliance activity with no logging):
  proposed_solution: "Add automated logging and audit trail for {process}. All actions timestamped with actor and outcome."
  change_type: "automate"
  value_type: "risk_reduction"

Create the proposed_change:
{
  "change_id": "CH-{next_id}",
  "source": "control_gap",
  "change_type": [as above],
  "control_gap_ids": [control_gap.control_gap_id],
  "affected_step_ids": [control_gap.step_id],
  "stage": [process_stage of the affected step],
  "proposed_solution": [as above, with {placeholders} filled from control_gap fields],
  "confidence": inherit from control_gap.severity ("high" → "HIGH", "medium" → "MEDIUM"),
  "value_type": "risk_reduction",
  "volume_weight": 1.0
}

### De-duplicate: if an existing proposed_change already covers the same step, add the control_gap_id to that change's control_gap_ids[] rather than creating a duplicate.
```

---

## Change 4: Add Stage 4.7 — Gap Blocker Check

**File:** `apg-audit-plugin/skills/4-improvement-researcher/extract-improvements.md`

Insert after the existing Stage 4.5 (source evidence validation) and before Stage 5 (create/update ROI items):

```
## Stage 4.7: Gap Blocker Check

**Only run if findings.json contains a non-empty gaps_register[] array.** If absent, skip.

### Step 4.7a: Find overlaps

For each unresolved Type A gap in gaps_register[] (status != "resolved", gap_type == "A"):
  For each proposed_change in current session's proposed_changes[]:
    Check: does any of the gap's affected_step_ids appear in the change's affected_step_ids?
    If yes: match found

### Step 4.7b: Classify impact

For each matched (gap, change) pair:
  Count: what percentage of the change's affected_step_ids are covered by unresolved Type A gaps?
  If > 50%: serious impact — downgrade change confidence to "LOW", add gap_id to blocked_by_gaps[]
  If 1-50%: partial impact — keep confidence, add gap_id to blocked_by_gaps[] with note

### Step 4.7c: Display summary

Show before proceeding to Stage 5:

"GAP BLOCKER SUMMARY
  Type A gaps (unresolved): {n}
  Proposed changes affected: {n}
  
  Seriously blocked (>50% steps affected):
  - CH-003: {title} — blocked by GAP-001 ({gap description})
  - CH-007: {title} — blocked by GAP-005 ({gap description})
  Confidence downgraded to LOW for these changes.

  Partially affected:
  - CH-012: {title} — GAP-002 affects 1 of 3 steps (noted, confidence unchanged)"

### Output

Add to each affected proposed_change:
  "blocked_by_gaps": ["GAP-001", "GAP-005"]
(empty array [] if no gaps affect this change — always present as an array, never null)
```

---

## Change 5: Update Stage 8 (Save) — new fields

**File:** `apg-audit-plugin/skills/4-improvement-researcher/extract-improvements.md`

In the final save step, ensure these new fields are written to opportunities.json on each proposed_change:

```json
{
  "volume_weight": 0.85,
  "blocked_by_gaps": ["GAP-001"],
  "source_handoff_ids": ["SF-007", "SF-012"],
  "control_gap_ids": ["CG-001"],
  "source": "analyst"
}
```

Note: `source` already exists but add `"control_gap"` as a valid value alongside `"client"` and `"analyst"`.

Also update the Stage 7 summary display to show new columns: volume_weight, blocked_by_gaps count, control_gap_ids count.

---

## Backward Compatibility

Add this guard at the top of Stage 2-alpha, 3d, and 4.7:

```
[Guard: Legacy Data]
Before running this stage, check if the required fields exist:
- Stage 2-alpha: requires extraction.json sequence_flows[].handoff to be present. If no flows have handoff objects, log "[Stage 2-alpha] Skipped — no handoff data in extraction (legacy format)" and proceed.
- Stage 3d: requires findings.json control_gaps[] to be present and non-empty. If absent, log "[Stage 3d] Skipped — no control_gaps[] in findings (legacy format or not yet extracted)" and proceed.
- Stage 4.7: requires findings.json gaps_register[] to be present. If absent, log "[Stage 4.7] Skipped — no gaps_register[] in findings (legacy format)" and proceed.
```

---

## Verification After This Sprint

1. Run [EI] on a client whose extraction was processed with Sprint 1 changes (has `handoff` objects on sequence_flows).
2. Verify Stage 2-alpha runs and produces proposed_changes for copy_paste/manual_export_import mechanisms.
3. Verify de-duplication: if an optimisation already covers the same handoff, no duplicate change is created.
4. Verify `volume_weight` is set correctly (1.0 for changes with no upstream volume-annotated gateway, <1.0 for branch-specific changes).
5. Verify `blocked_by_gaps` is populated where Type A gaps overlap with affected steps.
6. Run [EI] on an old client (legacy data, no handoff fields). Verify it runs identically to before with the guard logs printed.

---

## What NOT to Change in This Sprint

- Do not touch RI, BR, SA, VR, or BO in this sprint (Sprints 6-7)
- Do not touch Agent 3 files
- Do not change opportunities.json structure beyond adding the new fields

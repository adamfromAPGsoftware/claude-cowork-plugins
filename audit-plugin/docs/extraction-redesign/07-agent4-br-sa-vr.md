# Sprint 7: Agent 4 — BR, SA, and VR Enrichment

**Depends on:** Sprint 6 (RI must produce integration_pair and gap_status)
**Unlocks:** Sprint 8 (final schema/validation)
**Estimated effort:** 2-3 working sessions.

---

## Why These Changes

Three sub-systems benefit from the enriched extraction data:

**BR (Build & Rate):** The flat `hours_saved_per_week × rate × 52` formula overcounts when a change only affects one branch of a decision gateway. Volume annotations make ROI calculations more precise. IATO fields give clearer scope boundaries for implementation estimation.

**SA (Strategic Approaches):** Plugin cards can now show volume context ("processes 60% of your leads — ~180/month") and reference control gaps being resolved. This makes cards more concrete and defensible.

**VR (Verify Research):** Three new verification checks needed: Does the proposed automation actually address the specific transfer mechanism? Does the ROI calculation correctly account for volume? Are control gaps covered by at least one proposed change?

---

## Files to Read First

1. `apg-audit-plugin/skills/4-improvement-researcher/sub-agent-rate.md` (full file)
2. `apg-audit-plugin/skills/4-improvement-researcher/build-strategic-approaches.md` (full file — focus on plugin card construction)
3. `apg-audit-plugin/skills/4-improvement-researcher/sub-agent-verify-compliance.md` (full file)
4. `apg-audit-plugin/skills/4-improvement-researcher/sub-agent-verify-technical.md` (full file)
5. `apg-audit-plugin/skills/4-improvement-researcher/verify-research.md` (overview of VR orchestration)

---

## Change 1: Update `sub-agent-rate.md` — Volume-Weighted Value

**File:** `apg-audit-plugin/skills/4-improvement-researcher/sub-agent-rate.md`

### Step 1: IATO-based scope estimation

Find the existing Step 1 ("Estimate Implementation") and add a pre-check before the existing heuristics:

```
### IATO Scope Assessment (new — runs if affected_steps_iato is present in change_packet)

If affected_steps_iato[] is in the change_packet:

1. Count distinct input formats across all IATO inputs:
   Each unique input format = +4 dev hours base (parsing/reading the input format)
   Examples: "PDF document" vs "spreadsheet row" vs "email body text" = 3 distinct formats

2. Count format transformation steps (where input format ≠ output format):
   Each format transformation = +8 dev hours (transformation logic)
   Example: "PDF quote" → "Xero invoice line items" = 1 transformation = +8 hrs

3. Check for _gaps on time_estimate_hours_per_week on any affected step:
   If any step has _gaps containing "time_estimate_hours_per_week":
     Add 30% to the weeks estimate range (uncertainty buffer)
     Set implementation.confidence to "MEDIUM" at most (never "HIGH")
     Note in estimation_rationale: "Time estimate widened 30% due to unverified duration on step {step_id}"

Log the IATO scope factors:
  "IATO scope: {n} distinct inputs, {n} transformations, {n} steps with time gaps"
  "Base adjustment: +{X} dev hours from IATO complexity"

Apply this adjustment to the base estimates from existing heuristics.
```

### Step 1b: Transfer mechanism complexity table

Find where implementation hours are estimated. Add a transfer mechanism adjustment table to the existing heuristics:

```
### Transfer Mechanism Complexity (new — applies when transfer_mechanism_addressed is set)

If the change addresses a specific transfer mechanism (research.transfer_mechanism_addressed is set):

| mechanism | Additional base dev hours | Reason |
|---|---|---|
| copy_paste | +8 hrs | Structured data, clear source/dest, simple field mapping |
| manual_export_import | +12 hrs | File format parsing, import validation |
| email_forward | +16 hrs | Email parsing, attachment handling, ambiguous structure |
| verbal | +24 hrs | Data capture UI needed, validation, human-in-the-loop design |
| paper | +24 hrs | Digitisation step, OCR if applicable, manual entry UI |
| unknown | +8 hrs (conservative default) | Use minimum until mechanism clarified |

Apply this as an additional component to the hours estimate, not a replacement.
Note in estimation_rationale: "Transfer mechanism ({mechanism}) adds ~{X} hrs to base estimate."
```

### Step 2: Volume-weighted value formula

Find the existing Step 2 ("Calculate Value") and add a conditional branch:

```
### Volume-Weighted Value (new — applies when volume_context is present in change_packet)

If volume_context is present AND volume_context.branch_volume_pct < 100:

  Use this formula INSTEAD of the flat formula:
  annual_saving_aud = hours_saved_per_occurrence × occurrences_per_week × (branch_volume_pct / 100) × hourly_rate_aud × 52

  Show the formula explicitly in calculation_note:
  "{hours_saved} hrs × {occurrences}/wk × {branch_volume_pct}% branch volume × ${rate}/hr × 52 wks = ${total}/yr"
  
  Also show: "Note: This change affects the '{branch_label}' path ({branch_volume_pct}% of volume). 
  Full-process saving would be ${full_formula_result}/yr — volume-adjusted to ${adjusted_result}/yr."

If volume_context is absent or branch_volume_pct == 100:
  Use the existing flat formula (unchanged).
```

---

## Change 2: Update `build-strategic-approaches.md` — Plugin Card Enrichment

**File:** `apg-audit-plugin/skills/4-improvement-researcher/build-strategic-approaches.md`

Find the section where plugin cards are constructed (service_tier_recommendation.mid_ticket.plugin_cards[]).

### Add `volume_context` field to plugin cards

When building the `what_it_does` or `simplification_metric` field on a plugin card, if `volume_context` data is available from any change in the bundle:

```
If any change in this plugin bundle has volume_context:
  Add a volume_context field to the card:
  {
    "volume_context": "Handles ~{total_volume × branch_volume_pct}% of your {subject} volume — approximately {monthly_estimate}/month based on current throughput."
  }

  Also update simplification_metric wording to reference volume:
  Instead of: "Saves 4 hrs/wk"
  Use: "Saves 4 hrs/wk on {volume}% of volume ({monthly_volume} per month)"
```

### Add `confidence_caveats` field

When any change in a bundle has `implementation.confidence == "MEDIUM"` or `"LOW"` due to gaps or single-source data:

```
{
  "confidence_caveats": [
    "Time savings on {step_label} estimated from a single session — recommend confirming duration at next meeting",
    "Volume on the {branch_label} path is approximate (client estimate, not measured)"
  ]
}
```

Only include non-trivial caveats. Do not include a caveat for every MEDIUM confidence field.

### Add `transfer_mechanisms_addressed` field

If any changes in the bundle include `research.transfer_mechanism_addressed`:

```
{
  "transfer_mechanisms_addressed": [
    "Manual copy-paste from Simpro to Xero (invoice data)",
    "Email forwarding for job allocation notifications"
  ]
}
```

Written in plain English, not the enum values. This appears on the plugin card as "What this replaces."

### Add `control_gaps_resolved` field

If any changes in the bundle have `control_gap_ids[]`:

```
{
  "control_gaps_resolved": [
    "Adds approval workflow for purchase orders over $5K (currently none)",
    "Adds audit trail for client data access (currently no logging)"
  ]
}
```

---

## Change 3: Add new checks to `sub-agent-verify-compliance.md`

**File:** `apg-audit-plugin/skills/4-improvement-researcher/sub-agent-verify-compliance.md`

Add these sections after the existing sections (preserve all existing checks):

```
## Section 6: Gap Blocker Verification

For each proposed_change in opportunities.json:

### 6a: Acknowledged gaps
If blocked_by_gaps[] is non-empty:
  Check: does research.feasibility_notes or research.gaps[] mention the gap?
  If not: flag as MEDIUM — "GAP_NOT_ACKNOWLEDGED: Change {change_id} has blocked_by_gaps but research does not acknowledge them"

### 6b: New gaps discovered after EI
Compare gaps_register[] timestamps against the EI run timestamp (stored in opportunities.json audit trail).
If any Type A gap was created AFTER EI ran AND its affected_step_ids overlap with a change's affected_step_ids:
  Flag as MEDIUM — "NEW_GAP_DISCOVERED: GAP-{id} affects {change_id} but was not present when EI ran — re-run EI or manually assess impact"

### 6c: Research on blocked changes
If any change has research.status == "blocked_by_gap" but research.feasibility_notes is missing or thin:
  Flag as HIGH — "RESEARCH_ON_BLOCKED: Change {change_id} is blocked but research notes don't adequately document why research was deferred"

## Section 7: Control Gap Coverage

Load findings.json control_gaps[] (if present).

For each control gap with severity == "high":
  Check: is there at least one proposed_change with this control_gap_id in its control_gap_ids[]?
  If no change covers this gap: flag as HIGH — "UNADDRESSED_CONTROL_GAP: {control_gap_id} ({category}: {description}) has no corresponding proposed_change"

For each control gap with severity == "medium":
  Same check, flag as MEDIUM if uncovered.
```

---

## Change 4: Add new checks to `sub-agent-verify-technical.md`

**File:** `apg-audit-plugin/skills/4-improvement-researcher/sub-agent-verify-technical.md`

Add to the existing evidence audit section:

```
## Transfer Mechanism Alignment Check (new)

For each proposed_change where research.transfer_mechanism_addressed is set:

1. Does the proposed_solution actually describe replacing/automating the specific mechanism?
   - If mechanism is "copy_paste" (Simpro → Xero): proposed_solution should describe automating the Simpro-to-Xero data flow, not generic "improve reporting"
   - If mechanism is "email_forward": proposed_solution should describe intercepting or replacing the email routing
   If the solution does not address the mechanism: flag as HIGH — "MECHANISM_MISMATCH: Proposed solution doesn't address the {mechanism} identified in extraction"

2. Does research.integration_pair correctly name both the source and destination tools?
   - If integration_pair.source_tool or destination_tool don't match the tools in proposed_tools[]: flag as HIGH — "INTEGRATION_PAIR_MISMATCH"

3. Is the handoff already automated?
   - If affected_flows shows mechanism: "api_sync" or "automated_sync": flag as MEDIUM — "ALREADY_AUTOMATED: This handoff appears to already be automated — verify change is still needed"
```

---

## Change 5: Add volume consistency checks to `sub-agent-verify-compliance.md`

**File:** `apg-audit-plugin/skills/4-improvement-researcher/sub-agent-verify-compliance.md`

In the existing Section 3 (Claims Verification), add:

```
### Volume Consistency (new — add to existing claims verification)

For each proposed_change where volume_context is set AND volume_context.branch_volume_pct < 100:

1. Does the value.calculation_note use the volume-adjusted formula?
   - Check: does calculation_note mention "{branch_volume_pct}%" or "branch volume"?
   - If flat formula used with no volume adjustment: flag as HIGH — "VOLUME_IGNORED: Change affects {branch_volume_pct}% branch but ROI uses 100% volume. Annual saving overstated by {overstatement_factor}x."

2. Does the modal content claim align with the volume-adjusted figure?
   - If modal content says "saves X hrs/wk" but X is the pre-volume-adjusted figure: flag as HIGH — "MODAL_VOLUME_MISMATCH: Modal claims {X} hrs/wk but volume-adjusted figure is {Y} hrs/wk"

3. Is volume_context present but volume_split.confidence is LOW?
   - If confidence is LOW: flag as MEDIUM — "LOW_CONFIDENCE_VOLUME: Volume annotations used for ROI calculation have LOW confidence. Recommend caveating the value."
```

---

## Change 6: Update `verify-research.md` — resolution handling for new finding types

**File:** `apg-audit-plugin/skills/4-improvement-researcher/verify-research.md`

In Stage 3 (Triage and Resolution), add the new finding categories to the resolution table:

```
New finding categories from updated sub-agents:

| Category | Severity | Default resolution |
|---|---|---|
| GAP_NOT_ACKNOWLEDGED | MEDIUM | Update research.feasibility_notes to reference the gap |
| NEW_GAP_DISCOVERED | MEDIUM | Flag for re-run of EI when gap is resolved; annotate change |
| RESEARCH_ON_BLOCKED | HIGH | Add comprehensive gap documentation to research notes |
| UNADDRESSED_CONTROL_GAP | HIGH | EI must be re-run to add a change for this control gap OR document why it's excluded |
| MECHANISM_MISMATCH | HIGH | Update proposed_solution to correctly describe the automation target |
| INTEGRATION_PAIR_MISMATCH | HIGH | Update research.integration_pair to match proposed_tools |
| ALREADY_AUTOMATED | MEDIUM | Verify with client; if confirmed automated, remove change or repurpose |
| VOLUME_IGNORED | HIGH | Recalculate using volume-adjusted formula |
| MODAL_VOLUME_MISMATCH | HIGH | Rewrite modal content with correct volume-adjusted figures |
| LOW_CONFIDENCE_VOLUME | MEDIUM | Add caveat to modal and plugin card |
```

---

## Backward Compatibility

All new functionality in BR, SA, and VR is conditional on the presence of enriched fields:

- **BR volume formula:** Only applies when `volume_context` is in the change_packet. If absent: existing flat formula runs unchanged.
- **BR IATO scope:** Only applies when `affected_steps_iato` is in the change_packet. If absent: existing heuristics run unchanged.
- **BR mechanism complexity:** Only applies when `research.transfer_mechanism_addressed` is set. If absent: existing estimates unchanged.
- **SA plugin card additions:** All four new fields (`volume_context`, `confidence_caveats`, `transfer_mechanisms_addressed`, `control_gaps_resolved`) are additive. If no data exists for a field, simply omit it from the card.
- **VR new checks:** Sections 6 and 7 in compliance, and mechanism alignment in technical, are all conditional on presence of the fields they check. If fields are absent (legacy data), the checks produce zero findings.

---

## Verification After This Sprint

1. Run [BR] on a change that has volume_context set (Sprint 6 output from a handoff-derived change with gateway volume).
2. Verify the volume-adjusted formula is used and displayed in calculation_note.
3. Verify the plain-language formula (showing the percentage) appears.
4. Run [SA] and verify plugin cards have `volume_context` and `transfer_mechanisms_addressed` where data exists.
5. Run [VR] and verify:
   - Section 6 (Gap Blocker) fires for changes with unacknowledged gaps
   - Section 7 (Control Gap Coverage) fires if a high-severity control gap has no proposed change
   - Mechanism alignment check fires for changes where proposed_solution doesn't match the mechanism
   - Volume consistency check fires for changes where flat formula was used despite branch-level data
6. Run [BR], [SA], and [VR] on a legacy client (no enriched data). Verify they run identically to before.

---

## What NOT to Change in This Sprint

- Do not touch the RI decision tree again (Sprint 6 work)
- Do not touch Agent 3 files
- Do not change BO (build-outlook.md) — the volume data from gateway annotations will naturally flow into the narrative text through the existing BO prompts; no structural changes needed

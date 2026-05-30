# Sprint 6: Agent 4 — RI Sub-Agent Decision Tree Restructure

**Depends on:** Sprint 5 (EI must produce the new fields that RI consumes)
**Unlocks:** Sprint 7 (BR/SA/VR)
**Estimated effort:** 2-3 working sessions.

---

## Why This Change

The current RI initiative classification decision tree infers the automation signal from the `proposed_solution` text and `proposed_tools` — it reads what the extractor wrote and decides what type of change this is. This is fragile: solution text is freeform and can be ambiguous.

The new enriched extraction data has a deterministic signal: the `handoff.mechanism` field directly states whether data moves via `copy_paste`, `api_sync`, `email_forward`, etc. The decision tree should start with this signal when available, making classification objective rather than inferred.

The second major change: when a handoff-derived change is classified as automation, the sub-agent researches the **specific integration pair** (source_tool → destination_tool), not just generic tool capabilities. This produces much more actionable research.

**Backward compatibility:** All new decision tree paths are guard-wrapped. For changes without `source_handoff_ids` or `handoff` data, the existing tree runs unchanged.

---

## Files to Read First

1. `apg-audit-plugin/skills/4-improvement-researcher/research-improvements.md` (full file — focus on Stage 2d change_packet construction and Stage 2e dispatch)
2. `apg-audit-plugin/skills/4-improvement-researcher/sub-agent-research.md` (full file — Steps 0-3)
3. `apg-audit-plugin/skills/4-improvement-researcher/references/audit-data-schema.md`

---

## Change 1: Enrich the change_packet in `research-improvements.md`

**File:** `apg-audit-plugin/skills/4-improvement-researcher/research-improvements.md`

Find Stage 2d where the `change_packet` JSON object is built for each sub-agent. Add these new fields to the packet construction:

```
### New fields to add to change_packet

After building the existing change_packet fields, add:

**affected_flows** (if source_handoff_ids[] is non-empty on the change):
  Load sequence_flows from extraction.json where flow_id is in source_handoff_ids[]
  Filter to flows that have a handoff object
  For each: include {flow_id, from_step_id, to_step_id, handoff: {source_tool, mechanism, destination_tool, data_transferred}}
  Cap: maximum 5 flows per packet (most changes have 1-2)

**volume_context** (if volume_weight < 1.0 on the change):
  Walk backwards through sequence_flows from the first affected_step_id
  Find the nearest upstream exclusive_gateway with volume_split annotations on its outgoing flows
  Include: {upstream_gateway_id, branch_label, branch_volume_pct, total_process_volume_note}
  If not found: volume_context = null

**blocked_by_gaps** (copy directly from proposed_change.blocked_by_gaps[]):
  Pass as-is. If empty array: still include as []

**control_gap_ids** (copy from proposed_change.control_gap_ids[]):
  Pass as-is.

**affected_steps_iato** (if iato fields present in extraction):
  For each affected_step_id, include: {step_id, iato: {...}, _gaps: {...}}
  Filter to steps that actually exist in extraction.json
  Cap: maximum 10 steps

### Packet size guard

After adding new fields, estimate packet size:
  If packet exceeds 12KB: drop affected_steps_iato first, then volume_context
  The 10KB cap is the target; 12KB is the hard limit
```

---

## Change 2: Add Step 0-alpha to `sub-agent-research.md`

**File:** `apg-audit-plugin/skills/4-improvement-researcher/sub-agent-research.md`

Insert a new step BEFORE the existing "Step 0: Closed-API Pre-Check":

```
## Step 0-alpha: Transfer Mechanism Analysis

**Only run if affected_flows[] in the change_packet is non-empty.**
If no affected_flows, skip to Step 0.

### 0-alpha-1: Identify the primary mechanism

Look at affected_flows[]. For each flow:
  Note: handoff.mechanism, handoff.source_tool, handoff.destination_tool

Most changes will have 1-2 flows. Take the mechanism from the highest-volume flow (use volume_split if available, or just take the first if equal).

Set: primary_mechanism = that mechanism value

### 0-alpha-2: Map mechanism to classification path

| primary_mechanism | Classification pre-disposition |
|---|---|
| copy_paste | Strong → automation (Step 1a) |
| manual_export_import | Strong → automation (Step 1a) |
| email_forward | Moderate → check Step 1a (if both tools have APIs) or Step 1b |
| verbal | Weak → Step 1b (data capture needed first) |
| paper | Weak → Step 1b (digitisation needed) |
| unknown | No pre-disposition → run normal tree from Step 0 |
| api_sync | Flag: "This handoff appears already automated. Verify change is still needed." → Step 1b or process |
| automated_sync | Same as api_sync |

Store: pre_disposition = [the path determined above]

### 0-alpha-3: Set integration research scope

If primary_mechanism is copy_paste, manual_export_import, or email_forward:
  Set: integration_pair = {
    source_tool: affected_flows[0].handoff.source_tool,
    destination_tool: affected_flows[0].handoff.destination_tool,
    data_to_transfer: affected_flows[0].handoff.data_transferred
  }
  This will be the primary research target in Step 2.

Proceed to Step 0 (Closed-API Pre-Check), keeping pre_disposition in mind.
```

---

## Change 3: Revise Step 1a (Automation Test) in `sub-agent-research.md`

**File:** `apg-audit-plugin/skills/4-improvement-researcher/sub-agent-research.md`

Find the existing "Step 1a: Automation Test" and update it:

### Current Step 1a test (preserve existing logic):
```
Is this purely moving data from System A to System B with no human judgment required?
All tools involved have APIs?
→ initiative_type: "automation"
```

### New addition — Transfer mechanism as primary signal:

```
## Step 1a: Automation Test (updated)

### 1a-i: Transfer mechanism pre-disposition (new — runs first if pre_disposition set)

If pre_disposition == "Step 1a" (from Step 0-alpha):
  The mechanism evidence is STRONG. Proceed directly to the API availability check:
  
  Check shared_context.tools[] for source_tool and destination_tool:
  - Does source_tool have api_available: true?
  - Does destination_tool have api_available: true?
  
  If BOTH have APIs: → initiative_type: "automation" (high confidence, mechanism evidence + API availability)
  If ONE has API: → Step 1b (plugin — human bridge needed until the closed-API tool is addressed or migrated)
  If NEITHER has API: → data_migration consideration (Step 0 already checked this — revisit)

### 1a-ii: Standard automation test (existing logic, runs when no pre_disposition or pre_disposition = "normal")

[Keep existing test exactly as-is]

### 1a-iii: Integration pair research (new — runs after automation classification)

If initiative_type == "automation" AND integration_pair is set from Step 0-alpha:
  Set initiative_type to "automation" AND flag for targeted research:
  research_focus = "specific_integration"
  research_query = "{integration_pair.source_tool} to {integration_pair.destination_tool} integration {current_year}"
  data_type_query = "{integration_pair.source_tool} API {integration_pair.data_to_transfer}"

This research_focus is used in Step 2 to direct WebSearch at the specific integration, not generic tool capabilities.
```

---

## Change 4: Add integration_pair research in Step 2

**File:** `apg-audit-plugin/skills/4-improvement-researcher/sub-agent-research.md`

Find Step 2 (the research section for automation initiative type). Add a conditional research block:

```
## Step 2 (automation pathway) — Integration Research

### 2a: Standard automation research (existing)
[Keep existing steps as-is]

### 2b: Targeted integration research (new — runs if research_focus == "specific_integration")

Run this WebSearch: "{integration_pair.source_tool} {integration_pair.destination_tool} integration"
Then: "{integration_pair.source_tool} {integration_pair.destination_tool} {integration_pair.data_to_transfer} sync"

Look for:
- Native integration (built-in connector): document the integration name and setup URL
- Third-party connector (Zapier, Make, n8n, etc.): document trigger, action, and data mapping
- API-to-API: document both endpoints and the data mapping required
- MCP wrapper possibility: check if either tool has an MCP server in the MCP marketplace

Store research result as:
{
  "integration_pair": {
    "source_tool": "{source}",
    "destination_tool": "{dest}",
    "integration_method": "native|zapier|make|api_to_api|mcp_wrapper|none_found",
    "native_integration_available": true/false,
    "integration_name": "Simpro → Xero Direct Sync",
    "setup_url": "https://...",
    "data_mapped": "Invoice line items, amounts, tax codes",
    "estimated_dev_hours_if_custom": null
  }
}

If no integration found: set integration_method: "none_found" and note in research.gaps[].
```

---

## Change 5: Add gap_status output

**File:** `apg-audit-plugin/skills/4-improvement-researcher/sub-agent-research.md`

In the Output Format section, add `gap_status` to the research output:

```json
"research": {
  "...existing fields...",
  "transfer_mechanism_addressed": "copy_paste",
  "integration_pair": {
    "source_tool": "Google Sheets",
    "destination_tool": "Xero",
    "integration_method": "api_to_api",
    "native_integration_available": false,
    "integration_name": null,
    "setup_url": null,
    "data_mapped": "Shift hours per contractor per week",
    "estimated_dev_hours_if_custom": 16
  },
  "gap_status": "clear",
  "gap_blockers": ["GAP-001"]
}
```

`gap_status` values:
- `"clear"` — no unresolved Type A gaps affect this change's scope
- `"partially_blocked"` — some affected steps have gaps but <50% coverage
- `"blocked"` — >50% of affected steps have unresolved Type A gaps

**Research gating rule:**
If `blocked_by_gaps[]` is non-empty AND >50% of affected steps are in gaps (i.e., gap_status == "blocked"):
```
Do NOT conduct full research. Set:
  research.status = "blocked_by_gap"
  research.gap_status = "blocked"
  research.feasibility_notes = "Research deferred — unresolved Type A gaps (GAP-001: {gap description}) affect the majority of steps in scope. Recommend resolving gaps first."
Skip Steps 1-3. Proceed to output.
```

---

## Backward Compatibility

Add this guard at the top of Step 0-alpha:

```
[Guard]
If the change_packet does not contain affected_flows[] or if affected_flows[] is empty:
  Log: "[Step 0-alpha] Skipped — no handoff data in change packet (legacy change or pre-Sprint-1 extraction)"
  Proceed to Step 0 unchanged.
```

All other changes in Steps 1a and 2 are conditional on pre_disposition and research_focus being set, which only happens when Step 0-alpha ran. If Step 0-alpha was skipped, pre_disposition is not set and the existing classification tree runs exactly as before.

---

## Verification After This Sprint

1. Run [RI] on a client where EI produced changes with `source_handoff_ids[]` (Sprint 5 output).
2. Verify Step 0-alpha fires for handoff-derived changes and sets pre_disposition.
3. Verify integration_pair research is conducted (WebSearch for "{source_tool} {dest_tool} integration").
4. Verify `integration_pair` is populated in the research output.
5. Verify `gap_status` is set correctly: changes with >50% blocked steps get `research.status: "blocked_by_gap"`.
6. Run [RI] on a legacy client (no handoff data). Verify Step 0-alpha skips and the existing tree runs unchanged.

---

## What NOT to Change in This Sprint

- Do not touch BR, SA, BO, or VR yet (Sprint 7)
- Do not change the existing initiative classification logic for non-handoff changes
- Do not touch Agent 3 files

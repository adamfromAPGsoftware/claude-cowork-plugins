# Sprint 3: Question Generation Redesign

**Depends on:** Sprint 2 (gaps register with gap_type classification must be in place)
**Unlocks:** Nothing downstream (terminal sprint for Agent 3 question layer)
**Estimated effort:** 1-2 working sessions.

---

## Why This Change

The current question generation scans for gaps across the audit data and generates questions from them. The results are too broad: questions that don't map to a specific missing field, multiple questions about the same process area, and no structure for how a client should answer them.

The redesigned system generates questions **only from `gaps_register[]` entries with `generates_fq: true`** (Type A gaps), with each question:
1. Mapping to exactly one of five resolution targets (field-specific)
2. Grouped by process area to enable compound questions
3. Ordered by impact (decision conditions first)
4. Hard-capped at 8 per session

**Key insight from brainstorming:**
> "Prevents the 20 random questions problem. Clustering by process area means a client answers one question and resolves three gaps simultaneously."

---

## Files to Read First

1. `apg-audit-plugin/skills/3-audit-extractor/generate-questions.md` (full file)
2. `apg-audit-plugin/skills/3-audit-extractor/audit-check.md`
3. `apg-audit-plugin/skills/3-audit-extractor/references/gap-taxonomy.md` (created in Sprint 2)
4. `apg-audit-plugin/skills/3-audit-extractor/references/industry-archetypes.md` (if Sprint 4 already ran — otherwise skip the archetype check for now)

---

## Change 1: Rewrite `generate-questions.md` Step 4 (Question Generation)

**File:** `apg-audit-plugin/skills/3-audit-extractor/generate-questions.md`

Replace the current Step 4 question generation logic with the new field-specific model.

### New Step 4a: Source from gaps_register only

```
## Step 4a: Source Questions from Gaps Register

Load findings.json gaps_register[]. Filter to entries where:
- gap_type == "A" (never communicated)
- generates_fq == true
- status != "resolved"

These are the ONLY gaps that generate client questions.

Do NOT generate questions from:
- Type B gaps (internal research resolves these)
- Type C gaps (re-scan of source material resolves these)
- Any gap where generates_fq is false
- Any gap that overlaps with an already-answered follow_up_question (check fq_id linkage)
```

### New Step 4b: Map each gap to one of five resolution targets

```
## Step 4b: Assign Resolution Target

Every question must resolve exactly one of these five field types:

1. UPSTREAM_NODE — "What happens before [step]?"
   → Use when: iato.input is null AND no incoming sequence_flow to the step
   → Question pattern: "What triggers [step label]? / What arrives at [step label] to begin the process?"

2. DOWNSTREAM_CONDITION — "After [step], what happens next and under what conditions?"
   → Use when: gateway_anatomy.condition is missing OR gateway_anatomy.true_path_target is missing
   → Question pattern: "After [step label], what determines which path the [subject] takes? What's the threshold/condition?"

3. ACTOR — "Who is responsible for [step]?"
   → Use when: iato.actor is null
   → Question pattern: "Who handles [step label]? Is it always the same person/role or does it vary?"

4. TOOL_AND_FUNCTION — "What tool do you use for [step] and specifically which feature?"
   → Use when: tool_ids[] is empty on a step where tool use is expected
   → Question pattern: "What system or tool do you use for [step label]? Which specific feature do you use?"

5. DURATION — "How long does [step] typically take?"
   → Use when: time_estimate_hours_per_week is null on a step with pain annotations or waste items
   → Question pattern: "How long does [step label] typically take? / How many hours per week does your team spend on [step label]?"

Assign one resolution target to each gap. If a gap touches multiple targets, pick the most impactful one (DOWNSTREAM_CONDITION > UPSTREAM_NODE > ACTOR > TOOL_AND_FUNCTION > DURATION).

Add to each question a `resolves` object:
{
  "resolves": {
    "field": "gateway_anatomy.condition",
    "step_id": "QUO-D01",
    "process": "quoting_process"
  }
}
```

### New Step 4c: Group by process area

```
## Step 4c: Cluster by Process Area

Group all generated questions by their `affected_process` field (the stage/process name).

For each process area:
1. Count questions in the group
2. If 3 or more questions target consecutive step_ids within the same process area:
   → MERGE into a compound question:
   "Walk me through what happens in [process area] between [step A label] and [step B label].
    Specifically, I'd like to understand: [bullet list of the merged questions]"
   → Set merged_question = true, constituent_gap_ids = [list of gap_ids merged]
3. If fewer than 3 questions in a group: keep as individual questions

The goal: a client should receive at most ONE question per process area per session.
```

### New Step 4d: Priority stack and hard cap

```
## Step 4d: Apply Priority Stack and Hard Cap

Sort all questions (individual and compound) by priority:

Priority order (highest first):
1. DOWNSTREAM_CONDITION questions (blocking BPMN gateway completion)
2. UPSTREAM_NODE questions (blocking process start/entry)
3. ACTOR questions (blocking lane assignment)
4. TOOL_AND_FUNCTION questions (enrichment but blocks automation detection)
5. DURATION questions (enrichment, waste calculation)

Within each priority tier, sort by: number of downstream gaps the answer would unblock (descending).

**Hard cap: Maximum 8 questions per session.**
If more than 8 questions exist after clustering:
- Take the top 8 by priority
- Save remaining to findings.json as pending_questions[] with status: "deferred_next_session"
- Display "Deferred {n} questions to next session — priority questions shown above"

Questions falling below the cap are still saved to findings.json but excluded from the PPTX slide deck.
```

### New Step 4e: Quality gate

```
## Step 4e: Quality Gate

Before finalising, each question must satisfy at least ONE of:
1. It has a `resolves` object mapping to a specific field and step_id
2. Its answer would unblock a waste calculation (linked waste_item)
3. Its answer would resolve a BPMN structural gap (BJ11-BJ16)
4. Its answer would complete a subject_trace (trace.completeness != "complete")
5. It addresses a decision condition (resolves.field starts with "gateway_anatomy")

Questions that fail all 5 criteria are saved to findings.json but excluded from the PPTX and marked `quality_gate_passed: false`.

This replaces the previous 5-criteria quality gate (which was applied per-question without the `resolves` structure).
```

---

## Change 2: Update question schema in findings.json

When writing questions back to `findings.json` under `follow_up_questions[]`, add the new fields:

```json
{
  "fq_id": "FQ-042",
  "question": "After the quote is reviewed by the office manager, what determines whether it goes to the director for sign-off or goes straight to the client? Is there a dollar threshold or another criteria?",
  "priority": "HIGH",
  "resolution_target": "DOWNSTREAM_CONDITION",
  "resolves": {
    "field": "gateway_anatomy.condition",
    "step_id": "QUO-D01",
    "process": "quoting_process"
  },
  "linked_gap_ids": ["GAP-003"],
  "merged_question": false,
  "constituent_gap_ids": [],
  "quality_gate_passed": true,
  "category": "client_required",
  "status": "pending",
  "slide_group": "quoting_process"
}
```

The existing fields (`fq_id`, `question`, `priority`, `category`, `status`) are preserved. New fields are added.

---

## Change 3: Update `audit-check.md` — industry archetype comparison

**File:** `apg-audit-plugin/skills/3-audit-extractor/audit-check.md`

Note: This change requires `references/industry-archetypes.md` from Sprint 4. If Sprint 4 has not run yet, add a placeholder step that says "archetype check pending — Sprint 4 required."

If Sprint 4 has run:

In Step 2 (Completeness Assessment), add Step 2b after the existing checks:

```
### Step 2b: Industry Archetype Structural Check

1. Read industry_tag from meta.json
2. Load references/industry-archetypes.md
3. Select the closest archetype (exact match on industry_tag, or "SME Services" as fallback)
4. For each archetype stage, check binary: does the extracted data have a process or step that plausibly covers this stage?
   - Yes = stage present
   - No = stage missing (flag as MEDIUM priority gap)
5. Display archetype coverage summary:
   "ARCHETYPE COVERAGE: {n}/{total} archetype stages present
    Missing: [list of missing stage names]"
6. Missing archetype stages that have no corresponding extracted process → add to follow_up_questions[] as compound questions (one per missing stage), unless the client has explicitly stated this stage is out of scope
```

---

## Verification After This Sprint

1. Run [GQ] on a client with an existing `gaps_register[]` populated by Sprint 2.
2. Verify that:
   - Only Type A gaps (`generates_fq: true`) produce questions
   - Each question has a `resolves` object
   - Questions for the same process area are merged if 3+ consecutive step_ids are involved
   - DOWNSTREAM_CONDITION questions appear first
   - No more than 8 questions in the PPTX
3. Check that the quality gate removes questions without a `resolves` mapping.
4. Run [AC] and verify the mandatory IATO field gate from Sprint 2 still works.
5. Check that existing PPTX generation still works (generate_follow_up_pptx.py reads the question format — verify it handles the new fields gracefully, since they're additive).

---

## What NOT to Change in This Sprint

- Do not touch sub-agent-extract.md (Sprint 1 work)
- Do not touch Agent 4 files (Sprints 5-7)
- Do not touch the PPTX script itself — only the question format that feeds it
- Do not change the KIQ library (Sprint 4)

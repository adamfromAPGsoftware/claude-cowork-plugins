---
name: extract-actions
description: Analyze unprocessed meeting transcripts for action items, decisions, and blockers
menu-code: EA
---

# EA — Extract Actions

Reads unanalyzed meeting transcripts and extracts action items, decisions, and blockers with source citations. Does NOT create tasks — that is CT.

---

## Step 1 — Identify Unanalyzed Meetings

From `project-data.json.meetings[]`, find all entries where `pm_analyzed: false`.

Show the list:
```
UNANALYZED MEETINGS — {project_slug}
──────────────────────────────────────────────
  Meeting                        Date
  ─────────────────────────────  ──────────
  {folder}                       {date}
  ...
──────────────────────────────────────────────
  {N} meetings to analyze

Analyze all? [Y / select specific IDs]
```

---

## Step 2 — Read Transcripts

For each meeting to analyze: read the transcript file at `meetings/{meeting_id}/transcript.txt` (or `.md`).

---

## Step 3 — Extract Using 5 Lenses

Analyze each transcript through these lenses:

**Lens 1: Action Items**
- Who committed to do what, by when?
- Assignments, deliverables, follow-ups discussed

**Lens 2: Decisions**
- What was decided? Include the reasoning if stated.

**Lens 3: Blockers**
- What is blocked or at risk? What's the dependency or blocker?

**Lens 4: Requirements**
- Any functional or non-functional requirements discussed

**Lens 5: Ownership**
- Explicit owner assignments for ongoing work

For each extracted item, find the most relevant quote from the transcript. Note the approximate location (paragraph number or time marker if available in the transcript).

---

## Step 4 — Deduplicate

Before adding to `project-data.json`, check existing `action_items[]`, `decisions[]`, and `blockers[]` for near-duplicates (same action, same person). If a match exists, update rather than duplicate.

---

## Step 5 — Build Entries

**Action items** (sequential IDs: ACT-001, ACT-002, ...):
```json
{
  "id": "ACT-{N:03d}",
  "title": "{short imperative title}",
  "description": "{full description with context}",
  "owner": "{person name or 'TBD'}",
  "priority": "{high|medium|low}",
  "status": "open",
  "source_meeting": "{meeting_id}",
  "source_quote": "{verbatim quote from transcript}",
  "acceptance_criteria": [],
  "related_decision_ids": [],
  "task_id": null,
  "crm_task_id": null,
  "extracted_at": "{ISO 8601}"
}
```

**Decisions** (sequential IDs: DEC-001, ...):
```json
{
  "id": "DEC-{N:03d}",
  "summary": "{what was decided}",
  "rationale": "{why, if stated}",
  "decided_by": "{person or 'group'}",
  "date": "{meeting date}",
  "source_meeting": "{meeting_id}",
  "source_quote": "{verbatim quote}"
}
```

**Blockers** (sequential IDs: BLK-001, ...):
```json
{
  "id": "BLK-{N:03d}",
  "title": "{what is blocked}",
  "dependency": "{what it depends on}",
  "owner": "{person responsible to resolve}",
  "status": "open",
  "source_meeting": "{meeting_id}",
  "source_quote": "{verbatim quote}"
}
```

---

## Step 6 — Update project-data.json

Append new entries to their respective arrays. Mark each processed meeting as `pm_analyzed: true`, `pm_analyzed_at: now`.

---

## Step 7 — Print Summary

```
EXTRACTION COMPLETE — {meeting_count} meetings
═══════════════════════════════════════════════════════

ACTION ITEMS ({N} new)
  ACT-001  Build scheduling constraint engine  [high]  {owner}
  ACT-002  Create preference form              [high]  {owner}
  ...

DECISIONS ({N} new)
  DEC-001  Use spreadsheet for initial phase
  ...

BLOCKERS ({N} new)
  BLK-001  Waiting on client to share staff roster
  ...

═══════════════════════════════════════════════════════
Run CT to convert action items to tracked tasks.
```

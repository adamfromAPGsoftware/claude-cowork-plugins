---
name: ingest-materials
description: Catalog and analyze all available client materials — Looms, spreadsheets, transcripts, docs — and produce materials-summary.json
menu-code: IM
---

# IM — Ingest Materials

> **Idempotent.** Re-running updates the summary with any newly added materials.

## Purpose

Before building the process map, catalog and analyze everything the client has shared. The output — `materials-summary.json` — is the index that tells the Process Map capability exactly what source data is available and where to find it.

---

## Pre-flight

Check materials in:
- `data/clients/{client_slug}/materials/` (client-provided files)
- `data/clients/{client_slug}/meetings/` (meeting transcripts)

If a `materials-summary.json` already exists at `{project_slug}/scope/materials-summary.json`, load it — this is a re-run and should extend, not overwrite.

---

## Stage 1 — Loom Transcripts

1. List `.txt` or `.md` files in `data/clients/{client_slug}/materials/looms/`.

2. For each Loom transcript, extract:
   - **Topics covered** — what workflow phases or steps are discussed
   - **Key decisions mentioned** — rules, exceptions, preferences
   - **Tools mentioned by name** — spreadsheet names, apps, platforms
   - **Staff/participant names** — real names (valuable for demo data later)
   - **Pain points expressed** — frustrations, manual steps, workarounds

---

## Stage 2 — Spreadsheet Tabs

1. List files in `data/clients/{client_slug}/materials/sheets/`.

2. For each sheet/CSV, extract:
   - **Column names** (exact, preserving the client's own labels)
   - **Data patterns** — what type of data each column holds (names, times, locations, flags)
   - **Approximate row count** (helps understand scale)

---

## Stage 3 — Meeting Transcripts

1. List transcript files in `data/clients/{client_slug}/meetings/`.

2. For each transcript not already analyzed by Agent 2:
   - Extract workflow steps, process descriptions, or business rules mentioned
   - Note the meeting folder name (date + title slug) for citation

---

## Stage 4 — Documents and Other Files

1. List files in `data/clients/{client_slug}/materials/docs/`.
2. For text-readable files: skim for process descriptions, rules, or tool lists.
3. For unreadable files (images, etc.): note filename and likely purpose.

---

## Stage 5 — Write materials-summary.json

Write to `data/clients/{client_slug}/{project_slug}/scope/materials-summary.json`:

```json
{
  "generated_at": "{ISO 8601}",
  "project_slug": "{project_slug}",
  "client_slug": "{client_slug}",
  "looms": {
    "count": 0,
    "analyzed": 0,
    "key_topics": [],
    "staff_names_observed": [],
    "tools_mentioned": []
  },
  "sheets": {
    "count": 0,
    "key_sheet_names": [],
    "column_inventory": []
  },
  "meeting_transcripts": {
    "count": 0,
    "date_range": ""
  },
  "docs": {
    "count": 0,
    "files": []
  },
  "synthesis_ready": true
}
```

---

## Stage 6 — Summary Report

```
MATERIALS INGESTED — {display_name} / {project_slug}
──────────────────────────────────────────────────────
Looms:        {N} transcripts analyzed
              Topics: {key_topics}
              Staff names: {names}
              Tools: {tools}

Sheets:       {N} files
              Key sheets: {sheet_names}

Meetings:     {N} transcripts ({date_range})

Docs:         {N} files

──────────────────────────────────────────────────────
Ready for:    PM — Build process map
```

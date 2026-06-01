---
name: sync-inputs
description: Scan for new meeting transcripts and client materials; pull from Fathom if enabled
menu-code: SI
---

# SI — Sync All Inputs

Scans for new meeting transcripts and materials dropped into client folders, and optionally fetches from Fathom. Does NOT run extraction — that is EA.

Run autonomously through all stages. Do not pause between stages.

---

## Stage 1a — Check Fathom (if enabled)

Read `pm-plugin/config.yaml` → `integrations.fathom.enabled`.

If `true`:
```bash
python3 pm-plugin/scripts/fetch-transcripts.py --client-slug {client_slug}
```
The script writes to `data/clients/{client_slug}/meetings/` and deduplicates by recording ID.

Print status:
```
FATHOM SYNC — {display_name}
─────────────────────────────────────────
  New: {n}  |  Already downloaded: {n}
```

If `false`:
```
Fathom sync disabled — using manually dropped transcripts only.
```

---

## Stage 1b — Scan Meetings Directory

List all subdirectories in `data/clients/{client_slug}/meetings/` that contain a transcript file (`.txt` or `.md`) or a `metadata.json`.

For each folder, read `metadata.json` if present to extract:
- `title`
- `date`
- `duration_seconds` (optional)
- `source_url` (Fathom URL or other meeting link, optional)

If no `metadata.json`: derive `title` and `date` from the folder name (e.g. `2024-03-15-planning-call` → title: "Planning Call", date: "2024-03-15").

---

## Stage 1c — Scan Materials Directory

Scan `data/clients/{client_slug}/materials/` for all files (any extension, all subdirectories).

For each NEW file (not already in `project-data.json.synced_materials[]`), build an entry:
```json
{
  "source_file": "{relative path from client folder}",
  "type": "{loom|spreadsheet|document|video|other}",
  "date": "{YYYY-MM-DD from folder name or file mtime}",
  "subject": "{filename without extension}",
  "synced_at": "{now ISO 8601}",
  "pm_processed": false
}
```

Print status:
```
MATERIALS SCAN — {display_name}
─────────────────────────────────────────
  File                          Type        Status
  ────────────────────────────  ──────────  ──────────
  {filename}                    {type}      NEW
  {filename}                    {type}      CATALOGED
─────────────────────────────────────────
  New: {n}  |  Already cataloged: {n}
```

---

## Stage 2 — Load or Create project-data.json

Read `data/clients/{client_slug}/{project_slug}/project-data.json` if it exists.

If it **doesn't exist**, create it with this skeleton:
```json
{
  "project_slug": "{project_slug}",
  "client_slug": "{client_slug}",
  "last_synced": null,
  "meetings": [],
  "action_items": [],
  "decisions": [],
  "blockers": [],
  "synced_materials": [],
  "tasks": {
    "local": [],
    "crm_enabled": false,
    "crm_tasks": []
  }
}
```

Read `config.yaml` → `integrations.crm.enabled` and set `tasks.crm_enabled` accordingly.

---

## Stage 3 — Reconcile Meetings

For each folder found in Stage 1b:
- Derive a `meeting_id` from the folder name (use as unique key)
- Check if already in `project-data.json.meetings[]`
- If **not present**: add a new entry:
```json
{
  "meeting_id": "{folder_name}",
  "title": "{title}",
  "date": "{date}",
  "duration_seconds": null,
  "source_url": "{url or null}",
  "transcript_file": "meetings/{folder_name}/transcript.txt",
  "pm_analyzed": false,
  "pm_analyzed_at": null,
  "action_items_extracted": []
}
```
- If **already present**: skip

---

## Stage 4 — Update project-data.json

Write the updated `project-data.json` with:
- New meetings added (from Stage 3)
- New `synced_materials[]` entries added (from Stage 1c)
- `last_synced` set to now ISO 8601

---

## Stage 5 — Print Combined Status

```
SYNC COMPLETE — {project_slug} ({display_name})
═══════════════════════════════════════════════════════

MEETINGS
  Folder                         Date        PM Status
  ─────────────────────────────  ──────────  ──────────
  {folder}                       {date}      UNANALYZED
  {folder}                       {date}      ANALYZED
  ...
  Total: {N} | Analyzed: {N} | Pending EA: {N}

MATERIALS
  New: {N}  |  Already cataloged: {N}

═══════════════════════════════════════════════════════
Run EA to extract action items from unanalyzed meetings.
```

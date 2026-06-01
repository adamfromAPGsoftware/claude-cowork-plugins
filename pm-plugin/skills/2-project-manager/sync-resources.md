---
name: sync-resources
description: Catalog shared materials and update the resource index
menu-code: SR
---

# SR — Sync Resources

Scans `data/clients/{client_slug}/materials/` and updates the resource catalog in `project-data.json`.

## Steps

1. **Scan materials directory** — recursively list all files in `data/clients/{client_slug}/materials/`.

2. **Categorize by type:**
   - `looms/` → Loom recordings or transcripts
   - `sheets/` → Spreadsheets (xlsx, csv, numbers)
   - `docs/` → Documents (pdf, docx, md, txt)
   - Other subdirectories → categorized by extension

3. **Update project-data.json** — update `synced_materials[]` with any new files found.

4. **Print summary:**
```
RESOURCES CATALOGED — {display_name}
──────────────────────────────────────────────
  Looms:        {N} files
  Spreadsheets: {N} files
  Documents:    {N} files
  Other:        {N} files
──────────────────────────────────────────────
  Total: {N} | New: {N}

Run IM in the Scope Mapper agent to ingest and analyze these materials.
```

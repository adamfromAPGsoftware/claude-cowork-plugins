---
name: status
description: Show the current status of all clients and their projects
---

Show a status overview of all PM Plugin data.

Scan `data/clients/` and for each client, list their projects and pipeline stage:

```
PM Plugin — Status
══════════════════════════════════════════

CLIENTS ({N} total)
  {client_slug} — {display_name}
    {project_slug}: {stage} | {last_synced}
    ...

══════════════════════════════════════════
Config: {company.name} | CRM: {enabled/disabled} | Fathom: {enabled/disabled}
```

Pipeline stages: kickoff → synced → ingested → scope-mapped → researched → demo-built

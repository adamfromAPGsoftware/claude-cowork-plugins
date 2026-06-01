---
name: create-tasks
description: Convert action items to tracked tasks — local by default, CRM push optional
menu-code: CT
---

# CT — Create Tasks

Converts action items into tracked tasks. By default, tasks are tracked locally in `project-data.json`. If `integrations.crm.enabled: true` in `config.yaml`, tasks are also pushed to your CRM.

---

## Stage 1 — Identify Pending Action Items

From `project-data.json.action_items[]`, find all items where `task_id` is null and `status` is not `"wont_do"`.

Show a preview:
```
ACTION ITEMS PENDING TASK CREATION — {project_slug}
──────────────────────────────────────────────────────
  ID       Title                                 Priority  Owner
  ───────  ────────────────────────────────────  ────────  ───────
  ACT-001  Build scheduling constraint engine    high      {name}
  ACT-002  Create preference form                high      {name}
──────────────────────────────────────────────────────
  {N} tasks to create

Proceed? (or specify which IDs to skip)
```

---

## Stage 2 — Build Task Descriptions

For each action item, build a rich task description:

```
{action_item.description}

## Meeting Context
- [{date} — {meeting_title}]: "{source_quote}"
  {if source_url available: (source_url)}

## Related Decisions
{for each related decision:}
- {decision_id}: {summary} — {decided_by}, {date}

## Acceptance Criteria
{for each criterion:}
- {criterion}

## Scope Note
Project: {project_slug} | Owner: {owner} | Priority: {priority}
```

---

## Stage 3 — Create Local Task Records

For each action item, generate a local task ID (`TASK-{N:03d}`) and update the action item:
- Set `task_id` to `TASK-{N:03d}`
- Append to `project-data.json.tasks.local[]`:
```json
{
  "task_id": "TASK-{N:03d}",
  "action_id": "{action_item_id}",
  "title": "{action_item.title}",
  "description": "{rich description}",
  "priority": "{priority}",
  "status": "todo",
  "owner": "{owner}",
  "created_at": "{ISO 8601}"
}
```

---

## Stage 4 — CRM Push (Optional)

Read `config.yaml` → `integrations.crm.enabled`.

If `true`:

Check `project-data.json.tasks.crm_tasks[]` for existing tasks with the same title (deduplication). If already exists: update description via `update_task`. If new: use `create_task`.

Priority mapping: `high` → 3, `medium` → 2, `low` → 1.

On success: set `action_item.crm_task_id` to the returned CRM task ID. Append to `tasks.crm_tasks[]`:
```json
{
  "crm_task_id": "{id}",
  "task_id": "TASK-{N:03d}",
  "action_id": "{action_item_id}",
  "title": "{title}",
  "created_at": "{ISO 8601}"
}
```

---

## Stage 5 — Update project-data.json and Print Results

```
TASKS CREATED — {project_slug}
────────────────────────────────────────────────────────
  ACT-001  →  TASK-001: Build scheduling constraint engine
  ACT-002  →  TASK-002: Create preference form
  {if CRM: + pushed to CRM as task {crm_id}}
────────────────────────────────────────────────────────
  {N} tasks created | CRM push: {enabled/disabled}

Run ET to assemble a full context brief for any specific task.
```

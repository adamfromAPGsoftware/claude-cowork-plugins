---
name: execute-task
description: Assemble full context brief for a developer on a specific task
menu-code: ET
---

# ET — Execute Task

Assembles everything a developer needs to execute a specific task: transcript context, related decisions, scope boundaries, and shared resources.

## Steps

1. **Select task** — Ask: "Which task are we working on?" List open tasks from `project-data.json.tasks.local[]`. Accept task ID or a title keyword.

2. **Load full context:**
   - Task record from `project-data.json.tasks.local[]`
   - Source action item from `project-data.json.action_items[]`
   - All related decisions (via `related_decision_ids`)
   - Source meeting transcript at `meetings/{meeting_id}/transcript.txt`
   - In-scope and out-of-scope lists from `proposal-spec.json`

3. **Output the Developer Brief for this task:**

```
═══════════════════════════════════════════════════════════════
TASK BRIEF — {TASK-ID}: {title}
Project: {project_slug} | Client: {display_name}
Generated: {date}
═══════════════════════════════════════════════════════════════

WHAT TO BUILD
{full description from action item}

ACCEPTANCE CRITERIA
{for each criterion:}
  ✓ {criterion}

SOURCE CONTEXT
Meeting: {meeting_title} ({date})
Quote: "{source_quote}"
{if source_url: Link: {source_url}}

RELATED DECISIONS
{for each related decision:}
  {DEC-ID}: {summary}
  Decided by: {decided_by} | Source: {meeting_title}

SCOPE BOUNDARIES
  IN SCOPE for this project:
    • {item}
    ...
  OUT OF SCOPE (do not build):
    • {item}
    ...

OPEN BLOCKERS
{for each open blocker related to this action:}
  {BLK-ID}: {title} — waiting on {dependency}
{if none: No open blockers for this task.}

PRIORITY: {priority} | OWNER: {owner} | STATUS: {status}
═══════════════════════════════════════════════════════════════
```

4. **Ask if the task should be marked in progress:**
> "Mark TASK-{id} as in-progress? [Y / N]"
If Y: update `project-data.json.tasks.local[].status` to `"in_progress"`.

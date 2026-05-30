# [PR] Pipeline Review

Pull all active leads from the CRM across the four active pipeline stages, compute recency, and flag leads needing attention.

---

## Steps

### 1. Pull leads from CRM

Call `list_leads` for each of the four active stages in parallel:
- New
- Booking
- Discovery
- Awaiting Decision

For each lead returned, note: `lead_id`, `title` (company/name), `value`, `stage`, `updated_at`, and any `contact_id`.

### 2. Get last contact date

For each lead, call `list_lead_comments(lead_id, limit: 5)` to find the most recent `[NURTURE-SEND]` comment (if any). Parse the date from the comment to determine last outreach.

If no `[NURTURE-SEND]` comment exists, fall back to `updated_at` as a rough proxy.

Compute `days_since_contact` = today - last_contact_date.

### 3. Get classification label

Look for the most recent `[CLASSIFICATION]` comment on each lead. Extract the `closing_label` from it (HOT, WARM, OBJECTION, COOL, DQ, or unclassified).

### 4. Present grouped summary

```
Pipeline Review — {today_date}

NEW ({count} leads):
  - {name} ({company}) — ${value} — {days_since_contact}d since contact — {label or "unclassified"}
  ...

BOOKING ({count} leads):
  - {name} ({company}) — ${value} — {days_since_contact}d since contact — {label or "unclassified"}
  ...

DISCOVERY ({count} leads):
  ...

AWAITING DECISION ({count} leads):
  ...

TOTAL: {N} active leads

Leads needing attention:
  - {name}: {days_since_contact}d silent in {stage} — consider {action}
  ...
```

Attention triggers:
- Any lead 7+ days silent in Awaiting Decision: "follow up or move to Re-engage"
- Any lead 14+ days silent in New: "follow up or move to Re-engage"
- Any unclassified lead in Discovery or Awaiting Decision: "run [CL] to classify"
- Any HOT lead that has been HOT for 3+ days: "check if payment has landed"

### 5. Suggest next action

End with a one-line recommendation:
"Run [CL] to classify {N} unclassified leads, or [DR] to draft follow-ups for leads due today."

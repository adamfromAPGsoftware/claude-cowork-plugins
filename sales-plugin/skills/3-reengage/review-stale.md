# [RS] Review Stale Leads

Pull all leads in the Re-engage stage from CRM, calculate silence duration, tier them, and present a prioritised summary.

---

## Steps

### 1. Pull Re-engage leads

Call `list_leads` filtered to stage: "Re-engage".

For each lead:
1. Call `list_lead_comments(lead_id, limit: 20)` to find:
   - Most recent `[NURTURE-SEND]` comment (last outreach date)
   - Most recent `[CLASSIFICATION]` comment (last known label)
2. Call `list_contact_emails(contact_id, limit: 10)` to check for any recent inbound replies

### 2. Calculate silence duration

For each lead:
- `last_contact_date` = date of most recent `[NURTURE-SEND]` comment, or `lead.updated_at` as fallback
- `days_silent` = today - last_contact_date

### 3. Tier each lead

| Tier | Days silent |
|------|------------|
| RE_WARM | 7-21 days |
| RE_COOL | 22-60 days |
| RE_FROZEN | 60+ days |

Flag separately: any lead with an inbound email AFTER the last [NURTURE-SEND] — these should be restored to active pipeline via [RL], not re-engaged.

### 4. Present summary

```
Re-engage Review — {today_date}
Total: {N} stale leads

RE_WARM — Recent (7-21 days): {N} leads
  - {name} ({company}) — ${value} — {days_silent}d silent — last: {last_label or "unclassified"}
  ...

RE_COOL — Cold (22-60 days): {N} leads
  - {name} ({company}) — ${value} — {days_silent}d silent
  ...

RE_FROZEN — Frozen (60+ days): {N} leads
  - {name} ({company}) — ${value} — {days_silent}d silent
  ...

Replied (restore to pipeline): {N} leads
  - {name} — inbound email on {date}: "{snippet}"
  ...
```

### 5. Suggest next action

"Run [RC] to classify untiered leads, or [DR] to draft reactivation emails. Run [RL] first for any leads that have already replied."

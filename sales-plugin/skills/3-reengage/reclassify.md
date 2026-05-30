# [RC] Reclassify Re-engage Leads

Re-classify Re-engage leads into tiers using CRM communication history. Writes tier classification back to the CRM.

---

## Steps

### 1. Select leads to reclassify

If `--lead-id` provided: classify only those IDs.
Otherwise: pull all Re-engage leads via `list_leads(stage: "Re-engage")`.

Skip leads that already have a RE_WARM/RE_COOL/RE_FROZEN classification from today (to avoid double-running).

### 2. Fetch CRM history per lead

For each lead:
1. `get_lead(lead_id)` → contact_id, notes, value
2. `list_contact_emails(contact_id, limit: 50)` — full email history
3. `list_contact_sms(contact_id, limit: 30)`
4. `list_contact_calls(contact_id, limit: 20)`
5. `list_contact_meetings(contact_id, limit: 10)`
6. `list_lead_comments(lead_id, limit: 30)` — prior classification and nurture history

### 3. Load shared context

Read:
- `{project-root}/apg-sales-plugin/skills/1-sales/_classification-rubric.md` → `{rubric}`
- Most recent `[AI-CONTEXT]` comment from each lead (prior AI context if it exists)

### 4. Classify each lead

For each lead, determine:

**Primary tier** (from silence duration):
- 7-21 days silent → RE_WARM
- 22-60 days silent → RE_COOL
- 60+ days silent → RE_FROZEN

**Warmth signal adjustment:**
- If inbound email or SMS exists after last `[NURTURE-SEND]`: flag as "replied — use [RL] instead"
- If the lead previously had HOT or WARM label and it's only 7-15 days: lean RE_WARM regardless
- If all comms were cold/unresponsive (no opens confirmed, no replies, no engagement): lean toward the frozen end of the range

**Write classification to CRM:**
```
create_lead_comment(lead_id, body: "[CLASSIFICATION] {now_iso} | seq:re-engage | label:{tier} | {reasoning}")
```

### 5. Report

```
Reclassified {N} leads:

  {name}: → RE_WARM (12 days silent — prior HOT, recently interested)
  {name}: → RE_COOL (38 days silent — no engagement since initial follow-up)
  {name}: → RE_FROZEN (72 days silent — completed prior sequence, no reply)
  ...

Replied leads (use [RL] to restore):
  {name}: inbound email on {date}
```

# [AL] Archive Lead

Move a frozen non-responder to Lost with a closing CRM comment. Use when a lead has completed the RE_FROZEN sequence (all 3 steps sent) with no reply.

---

## Steps

### 1. Identify the lead

If not already in context, ask which lead to archive. Call `search_leads(query)` if needed.

### 2. Verify eligibility

Check `list_lead_comments(lead_id)` for `[NURTURE-SEND]` entries. Confirm:
- Lead has a RE_FROZEN Day-0, Day-14, and Day-30 `[NURTURE-SEND]` comment, OR
- Lead has been silent for 90+ days with no RE_FROZEN sequence attempted

If the final RE_FROZEN email was sent less than 14 days ago, warn: "Final email was sent {N} days ago — recommend waiting until 14 days for a reply before archiving. Proceed anyway? [y/n]"

### 3. Confirm

"Archive {lead_title} ({company}) as Lost? This will move them out of the active pipeline. [y/n]"

### 4. Update the CRM

```
update_lead(lead_id, stage: "Lost")
```

Log the close-out:
```
create_lead_comment(lead_id, body: "[ARCHIVED] {now_iso} | Re-engage → Lost | reason: completed RE_FROZEN sequence, no response | {days_silent}d silent")
```

### 5. Report

"{lead_title} archived as Lost. {N} Re-engage leads remaining."

---

## Notes

- Archiving is reversible — if the lead reaches out in future, `update_lead(stage: "New")` to re-open them.
- Never archive a lead who has an unread inbound reply. Use [RL] instead.

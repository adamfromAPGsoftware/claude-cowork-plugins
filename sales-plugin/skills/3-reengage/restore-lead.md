# [RL] Restore Lead to Active Pipeline

Move a Re-engage lead that has replied or re-engaged back to an appropriate active pipeline stage.

---

## Steps

### 1. Identify the lead

If not already in context, ask which lead to restore. Call `search_leads(query)` if needed.

### 2. Determine the appropriate stage

Review the lead's latest inbound email/SMS via CRM contact tools:
- If they are asking about pricing, wanting to proceed, or re-opening the discovery conversation: move to **Awaiting Decision**
- If they want to schedule a call or reschedule: move to **Discovery** (or **Booking** if pre-discovery)
- If unclear: ask Adam which stage is appropriate

### 3. Confirm

"Move {lead_title} from Re-engage to {stage}? [y/n]"

### 4. Update the CRM

```
update_lead(lead_id, stage: "{new_stage}")
```

Log the restoration:
```
create_lead_comment(lead_id, body: "[STAGE-CHANGE] {now_iso} | Re-engage → {new_stage} | reason: lead replied — reactivated")
```

### 5. Report

"{lead_title} moved to {new_stage}. Run `/sales:1-sales` [CL] to re-classify them in the active pipeline and [DR] to pick up outreach."

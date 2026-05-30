# [SD] Send Approved Draft

Create a Gmail draft (for email) or send SMS immediately (for SMS) for the lead whose draft was just approved in conversation. Log the send as a CRM lead comment.

---

## Steps

### 1. Confirm the draft details

You should have from the [DR] step:
- `lead_id`
- `contact_name`, `contact_email`, `contact_phone`
- `step_label` (e.g. "WARM Day-0")
- `email_draft`: `{subject, body}` (if applicable)
- `sms_draft`: `{body}` (if applicable)

If anything is missing, ask before proceeding.

### 2. Create Gmail draft (email)

Use the Gmail MCP `create_draft` tool:
```
create_draft(
  to: "{contact_email}",
  subject: "{subject}",
  body: "{body}"
)
```

The draft appears in Gmail's Drafts folder. Adam reviews and sends from there.

Report: "Gmail draft created for {contact_name} — subject: '{subject}'. Review and send from Gmail."

### 3. Send SMS (if applicable)

If an SMS draft was included and the lead has a phone number:
- Get `contact_id` from the lead
- Use CRM `send_sms(contact_id: "{contact_id}", message: "{sms_body}")`

Report: "SMS sent to {contact_name}."

If no SMS draft or no phone number, skip silently.

### 4. Log the send to CRM

Create a lead comment with the send record:
```
create_lead_comment(
  lead_id: "{lead_id}",
  body: "[NURTURE-SEND] {now_iso} | step:{step_label} | email:'{subject}' | channel:email"
)
```

For SMS-only sends:
```
create_lead_comment(
  lead_id: "{lead_id}",
  body: "[NURTURE-SEND] {now_iso} | step:{step_label} | channel:sms"
)
```

This comment becomes the cursor for the next [DR] run's due-date calculation.

### 5. Report

```
Done — {contact_name} ({lead_title}):
  Email: Gmail draft created — '{subject}'
  SMS: sent ✓ (or skipped)
  CRM logged.

Next step: {step+1} due in {N} days.
```

---

## Notes

- Gmail draft creation means nothing auto-sends. Adam always controls when email goes out.
- SMS sends immediately via CRM — only do this after explicit user approval in conversation.
- The [NURTURE-SEND] comment timestamp is critical: it becomes the anchor for the next cadence step in [DR].
- If `create_draft` fails (Gmail not configured), report the error and ask Adam to send manually. Still log to CRM.

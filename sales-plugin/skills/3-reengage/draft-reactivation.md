# [DR] Draft Reactivation Emails

Draft reactivation emails for Re-engage leads using RE_WARM, RE_COOL, or RE_FROZEN sequences from sequences.yaml. Presents drafts inline for review.

---

## Process

### Step 1: Load sequences

Read `{project-root}/apg-sales-plugin/data/sequences.yaml`. Extract the RE_WARM, RE_COOL, and RE_FROZEN sections.

### Step 2: Get due-today Re-engage leads

Pull all Re-engage leads from CRM. For each lead:
1. Get most recent `[CLASSIFICATION]` comment → tier (RE_WARM/RE_COOL/RE_FROZEN)
2. Get most recent `[NURTURE-SEND]` comment → last send date and step
3. Get most recent `[AI-CONTEXT]` comment → AI context for personalisation

**Due-today logic:**
- If no prior `[NURTURE-SEND]` exists: lead is at step 0, due today
- If prior send exists: next step = step after last, due date = last_send_date + next_step.day
- If today >= due_date: lead is due
- If any inbound email/SMS after last `[NURTURE-SEND]`: skip (they replied — use [RL])

Collect all due-today leads.

If none due: "No Re-engage leads are due for reactivation today." Stop.

Print due list:
```
Due today ({N} leads):
  - {name} ({company}) — {tier} Day-{day} — {email_name}
  ...
```

Ask: "Draft all {N}? [y / skip {name}]"

### Step 3: Fetch AI context

For each confirmed lead, retrieve the `[AI-CONTEXT]` comment. Load `{brand-voice-path}` for voice rules.

Also retrieve: company name, contact name, email address, phone number from CRM.

### Step 4: Generate drafts inline

Use the skeleton from sequences.yaml for the lead's tier + step. Fill in variables from AI context.

**CRITICAL rules for reactivation drafts:**
- **Never reference specific call content, quotes, or discussion topics by name.** They may not remember. Frame with general context only: "what you mentioned about [general problem area]" not "when you said X on our call."
- Do not reference the number of times you've followed up.
- Treat RE_FROZEN emails as a fresh start. "It's been a while" is enough — don't elaborate on history.
- Apply all brand voice rules: no em dashes, no "I hope this email finds you well", no "I wanted to follow up."

Show each draft:
```
---
REACTIVATION DRAFT: {name} — {tier} {email_name} (Day {day})

EMAIL:
Subject: {subject}

{body}

SMS (optional):
{sms_body}
---
```

Ask after each: "Good to go, or any edits?"

### Step 5: On approval

When the user approves, immediately run [SD] for that lead.

---

## Notes

- Cadence and skeletons are entirely in `sequences.yaml`.
- AI context from `[AI-CONTEXT]` comments is the personalisation source — use general frames, not verbatim quotes from calls.
- RE_FROZEN at Day 30 is the final email. After it sends, use [AL] to archive if no response within 14 days.

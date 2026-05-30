# [DR] Draft Follow-Up Comms

Identify leads due for follow-up today using the sequences.yaml cadence and CRM comment timestamps. Draft personalised emails and SMS inline for review.

---

## Process

### Step 1: Load sequences

Read `{project-root}/apg-sales-plugin/data/sequences.yaml`. Store as `{sequences}`.

### Step 2: Get active leads from CRM

Call `list_leads` for Booking, Discovery, and Awaiting Decision in parallel. (New stage leads don't receive automated follow-ups — they get manual outreach.)

For each lead:
1. Call `list_lead_comments(lead_id, limit: 30)` to find:
   - Most recent `[NURTURE-SEND]` comment — parse step number and send date
   - Most recent `[CLASSIFICATION]` comment — extract `sequence_id`, `closing_label`
   - Most recent `[AI-CONTEXT]` comment — extract `ai_context` for personalisation
2. Call `list_contact_emails(contact_id, limit: 20)` to check for recent inbound replies

### Step 3: Determine due-today leads

For each lead, apply this logic:

**Pre-discovery leads** (Booking, Discovery stages):

The pre-discovery steps in sequences.yaml are anchored on `discovery_call_date`. Look in the lead's CRM notes/comments for a discovery call date.

- **P3** (24h before call): if discovery_call_date is tomorrow → due today
- **P2** (3 days before, only if 5+ days runway): if discovery_call_date is in 3 days AND runway was 5+ days → due today
- **P2a** (7 days before, only if 14+ days runway): if discovery_call_date is in 7 days AND runway was 14+ days → due today

If no discovery_call_date is found, skip pre-discovery scheduling.

**Post-discovery leads** (Awaiting Decision stage):

1. Find the sequence key from `closing_label` (or via `aliases` in sequences.yaml). If `DQ` or `no_nurture: true`, skip.
2. Find the last `[NURTURE-SEND]` comment. Parse: step number (day offset), send date.
3. If no prior send: lead is at step 0, due today.
4. If prior send exists:
   - Find the next step (next entry in the sequence by day offset)
   - Due date = send_date + next_step.day
   - If today >= due_date: lead is due for the next step
5. **Skip if:** any inbound email from the lead exists AFTER the last `[NURTURE-SEND]` date. A reply stops the sequence.

**Collect all due-today leads.**

If no leads are due: "No leads are due for follow-up today." Stop.

Print the due list:
```
Due today ({N} leads):
  - {lead_title} ({stage}) — {closing_label} Day-{day} — {email_name}
  ...
```

Ask: "Draft all {N}? [y / skip {name}]"

Proceed with the confirmed list.

---

### Step 4: Fetch AI context and comms for each confirmed lead

For each due lead, retrieve the `[AI-CONTEXT]` comment content. This is the personalisation source.

Also retrieve from CRM: company name, contact name, email address, phone number.

Load `{brand-voice-path}` (from config.yaml paths, or default brand-voice.md) for voice rules.

---

### Step 5: Generate drafts inline

For each due lead, write the draft using the skeleton from sequences.yaml for their label + step. Fill in variables from the AI context. Apply all brand voice rules.

**Normal path:** use `skeleton` from sequences.yaml as scaffold. Fill variables. Respect `max_words`.

**Reply path:** if an inbound reply was detected AFTER the prior [NURTURE-SEND] but before the due date check excluded it (i.e., a very recent reply on an unrelated thread), address their message directly. Keep under 150 words. Warm, specific.

**HOT / Payment Link path:** NEVER draft a payment request. Write a warm context email that picks up where the last conversation left off. Mirror their commitment, restate scope, end with a clear next step. A human adds payment details manually.

**Aged leads** (days_since_last_email > 14): if `close_url` or `portal_url` is in the AI context, include "here's the summary page: {url}" before the sign-off. Never include both URL types — pick whichever is more useful. Don't include for HOT leads or pre-discovery leads who haven't had a call.

**Booking link for cold leads** (days_since_last_email > 14 AND scenario is COOL, WARM, OBJECTION, RE_WARM, RE_COOL, RE_FROZEN, or unclassified): include `https://cal.com/apgsoftware/apg-software-audit-discovery` as a natural line before sign-off.

**Voice rules (non-negotiables):**
- First sentence MUST reference something specific — a quote, a number, a named process
- No "I hope this email finds you well"
- No "I wanted to follow up" — start with the actual thing
- No em dashes in emails, ever
- No forbidden phrases from brand-voice.md
- No payment links or Airwallex URLs
- SMS: max 320 chars, casual, one clear ask
- Sign-off: `Thanks,\n\nAdam\nAPG Software`

Show each draft inline in the conversation:

```
---
DRAFT: {lead_title} — {email_name} (Day {day})

EMAIL:
Subject: {subject}

{body}

SMS:
{sms_body}
---
```

Ask after each (or after all if doing bulk): "Good to go, or any edits?"

---

### Step 6: On approval

When the user approves a draft (says "good", "send it", "looks good", or equivalent), immediately run **[SD]** for that lead. No persistence to a file — send directly from conversation.

If the user edits a draft, incorporate the edit and confirm the updated version, then run [SD].

---

## Notes

- Cadence offsets and skeletons live entirely in `sequences.yaml`. Do not hardcode cadence constants here.
- `ai_context_updated_at` is the cursor for "what's new" — use it for incremental context decisions.
- DQ leads are never in the due list — they have `no_nurture: true` in sequences.yaml.
- If `skeleton` is null for a lead (unknown label), fall back to brand voice + AI context alone.
- All brand voice rules apply. Non-negotiables: contractions throughout, numbers as numerals, no forbidden phrases, no em dashes in emails.

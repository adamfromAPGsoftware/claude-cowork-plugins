---
name: follow-up-email
description: Draft a contextual follow-up email from whatever exists in the client folder
menu-code: FE
---

# [FE] Follow-up Email

Draft a personalised follow-up email based on whatever exists in the client folder. No pipeline dependency — works from transcripts, proposal data, or close page context alone.

## Steps

### Step 1: Load inputs

1. **Client slug** — confirm if not in context
2. **Scan client folder** — read what exists:
   - `clients/{slug}/03-audit/data/audit-data-lite.json` — if present, use as primary source for pain points, waste, contact name
   - `clients/{slug}/02-sales/proposal-spec.json` — if present, use for pricing and waste figure
   - `clients/{slug}/02-sales/v*-proposal.pdf` — if any versioned PDF exists, note it as a deliverable ready to attach
   - Most recent transcript in `clients/{slug}/01-materials/meetings/`
3. **Determine email moment** — based on what exists, classify the scenario:

| Scenario | What to write |
|----------|---------------|
| Transcript exists, no proposal PDF yet | Post-discovery follow-up — "here's what I heard" + booking link |
| Proposal PDF exists, not yet responded to | Post-proposal nudge — reference the specific waste figure + booking link, mention PDF was attached |
| Post-meeting (general) | Reference the most recent transcript topic specifically |

Ask Adam to confirm the scenario if unclear.

### Step 2: Draft email

Load `{brand-voice-path}` if not already in context (resolved at skill activation; skip if not found).

**Hard rules — enforce without exception:**
- Maximum 150 words (body only, not subject)
- Subject line references their specific business or a specific finding — no generic phrases
- Banned subject lines: "Following up on our call", "Great chatting today", "Next steps from our conversation"
- Opening: first name, reference something specific they said — not the call itself
- No "I hope this email finds you well" or equivalent
- No bullet points in the body
- No bold text
- Contractions mandatory — "don't", "that's", "you're", "we've"
- At least one natural qualifier — "just", "probably", "roughly"
- No forbidden phrases from brand-voice.md

**Post-discovery template:**

```
Subject: {specific to their business or a finding from the call}

Hey {first_name},

{One sentence referencing something specific from the call — a number they mentioned,
a process they described, a pain they expressed.}

{Single waste figure sentence if calculable: "At roughly {hrs}/week across {headcount} staff,
that's around ${monthly}/month just on {activity}."}

I've attached a proposal PDF based on our chat.

If the audit doesn't find at least $10,000/month in savings, you pay nothing and you keep everything we find.

Thanks,

Adam
APG Software
```

**Post-proposal nudge template:**

```
Subject: {company_name} — proposal + a question

Hey {first_name},

Just wanted to check you got the proposal I sent through.

The {top_waste_description} figure we talked about — that's roughly ${monthly}/month.
The audit is the fastest way to validate that and get a concrete fix in place.

{booking_url}

Thanks,

Adam
APG Software
```

Calibrate tone to industry (from brand-voice.md):
- Trades/construction: plain, direct, no jargon
- NDIS/support: warm but specific and fast
- Corporate/professional services: crisp, ROI-framed

### Step 3: Voice-check gate

Re-read the draft and ask: **"Would Adam copy-paste this into Gmail without editing?"**

If any sentence sounds corporate, stiff, or AI-generated — rewrite it. Scan against the forbidden phrases table from brand-voice.md.

### Step 4: Present for review

Show the draft. Ask: "Any changes before I save this?"

### Step 5: Save

Save to `clients/{slug}/02-sales/follow-up-email.md` (or `follow-up-email-{date}.md` if one already exists).

Format:
```markdown
# Follow-up Email — {company_name}
**Date:** {date}
**To:** {contact_name} <{email}>
**Scenario:** {post-discovery / post-proposal / post-meeting}

**Subject:** {subject_line}

---

{email_body}
```

Confirm the save path and note that the email is ready to copy into Gmail.

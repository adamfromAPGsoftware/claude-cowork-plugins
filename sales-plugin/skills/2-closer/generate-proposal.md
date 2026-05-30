---
name: generate-proposal
description: Post-discovery HTML/PDF proposal with social proof, versioned output, and email copy
menu-code: GP
---

# [GP] Generate Proposal

Post-discovery capability that extracts findings from a call transcript, generates a versioned HTML proposal (with optional Chrome PDF), and drafts the send email. All in one step.

## What this does

1. Extracts pain points, waste items, tools, and buying signals from a discovery call transcript
2. Generates a versioned proposal: `v1-proposal.html`, `v2-proposal.html`, etc. (`proposal.html` = latest)
3. PDF rendered via Chrome headless when available (`v1-proposal.pdf`, etc.)
4. Drafts personalised email copy to send with the proposal

## Character limits (template clips silently past these)

| Field | Recommended | Hard clip |
|-------|------------|-----------|
| `doc.opener` | 60-280 chars | 350 |
| `findings[].title` | 25-90 chars | 110 |
| `findings[].body` | 60-260 chars | 320 |
| `findings[].quote` | 30-180 chars | 220 |
| `biggestDrain.title` | 25-80 chars | — |
| `biggestDrain.quote` | 30-220 chars | — |
| `findings[]` array | 1-6 items | 4+ auto-compacts |

## Steps

### Step 1: Gather inputs

Ask for or confirm:
- **Client slug** — kebab-case (e.g. `ben-manning-resolute-painting`)
- **Company name** — as the client refers to it
- **Contact name** and **email**
- **Industry tag** — one of: `home-services`, `trades`, `construction`, `marketing-agency`, `saas`, `ai-tech`, `professional-services`, `consulting`, `real-estate`, `ndis`, `corporate`, `other`
- **Offer** — which offer for pricing/guarantee? Default: `audit`

Gather all available context:
1. Scan `clients/{slug}/01-materials/meetings/` — read ALL files found (transcripts, notes). Sort chronologically (oldest first). Read every transcript, not just the most recent.
2. Scan `clients/{slug}/01-materials/documents/` — read any files present (emails, docs, briefs). These supplement transcripts with additional context.
3. If no files found in either folder, check if context was pasted into the conversation.
4. If no context at all, offer to sync from the CRM via the [SC] sync-client capability (`list_contact_meetings` / `list_contact_emails`).

If multiple sources are found, note this in the review gate: "Found N context sources — extraction synthesises all available material."

Create the client directory if it doesn't exist:
```bash
mkdir -p {clients-dir}/{slug}/02-sales
mkdir -p {clients-dir}/{slug}/03-audit/data
mkdir -p {clients-dir}/{slug}/01-materials/meetings
mkdir -p {clients-dir}/{slug}/01-materials/documents
```

### Step 2: Load context

Read these files:
- `${CLAUDE_PLUGIN_ROOT}/context/pricing/apg-pricing.md` — pricing, guarantee, booking URLs
- `{brand-voice-path}` — email voice rules (may already be loaded; skip if not found)

### Step 3: Transcript extraction (4-pass)

Read the full transcript and extract in four passes:

**Pass 1 — Process flow and findings:**
- Identify 3-5 findings with verbatim quotes (exact words from transcript)
- For each: tag (category/stage — e.g. Quoting, Scheduling, Finance, Admin), title (25-90 chars), 1-2 sentence body (60-260 chars), verbatim quote (30-180 chars), confidence (HIGH/MEDIUM/LOW)
- Pick the top 3 by confidence and emotional resonance

**Pass 2 — Tools and tech stack:**
- Every tool, platform, or system mentioned (HubSpot, Monday.com, Xero, Excel, etc.)
- Current status: active, considering, abandoned

**Pass 3 — Time, waste, and labour rates:**
- Look for any mentions of time spent, headcount, labour rates, salary data
- Calculate the blended hourly rate: if salary data mentioned, use it. Otherwise default to $50/hr
- For the single biggest waste item: calculate `hrs/wk × headcount × rate × 52 = annual`, then `annual / 12 = monthly`
- The waste item should be the one with highest confidence + most quantifiable + most emotionally resonant

**Pass 4 — Decision signals and close intelligence:**
- Positive buying signals (e.g. "we're keen to", "what's the next step", "what do you need from us")
- Objections or concerns raised
- Decision timeline mentioned
- Who else is involved in the decision
- Budget indicators

### Step 4: Human review gate

Present the extracted data for approval:

```
PROPOSAL EXTRACTION — {company_name}
═════════════════════════════════════

OPENER (cover pull-quote, 60-280 chars):
  "{first_name}, {personalised sentence referencing the call}"

FINDINGS (top 3):
  1. [{tag}] {title}
     {body}
     "{quote}" ({confidence})
  2. ...
  3. ...

BIGGEST DRAIN:
  {description}
  {hrs} hrs/wk × {headcount} staff × ${rate}/hr × 52 = ${annual}/yr (${monthly}/mo)
  "{quote}"

TOOLS: {comma-separated list}

POSITIVE SIGNALS:
  - {signal 1}
  - {signal 2}

PRICE: ${price} ex GST (${price * 1.1} inc GST)
GUARANTEE: ${guarantee}/month

Any corrections before I generate the proposal?
```

Wait for explicit approval. Apply any corrections.

### Step 5: Write proposal-spec.json

Write to `clients/{slug}/02-sales/proposal-spec.json`:

```json
{
  "doc": {
    "title": "Operational Audit Proposal",
    "client": "{company}",
    "contact": "{name}",
    "date": "{formatted date, e.g. 1 May 2026}",
    "opener": "{personalised sentence referencing the call, 60-280 chars}"
  },
  "findings": [
    {
      "tag": "{category/stage, 3-18 chars}",
      "title": "{25-90 chars}",
      "body": "{context, 60-260 chars}",
      "quote": "{verbatim quote, 30-180 chars}"
    }
  ],
  "toolsMentioned": [],
  "biggestDrain": {
    "title": "{waste description, 25-80 chars}",
    "calc": [
      { "label": "Hours per week", "value": "{N} hrs" },
      { "label": "Staff affected", "value": "{N} people" },
      { "label": "Blended rate", "value": "${N}/hr" },
      { "label": "Frequency", "value": "52 weeks" }
    ],
    "monthly": "${formatted, e.g. $10,725}",
    "annual": "${formatted, e.g. $128,700}",
    "quote": "{verbatim, 30-220 chars}",
    "note": "This is one of a minimum 8-12 waste items typically identified in a full audit."
  },
  "guaranteeAmount": "${from pricing.md}",
  "price": "${ex GST, from pricing.md}",
  "currency": "AUD ex. GST",
  "bookingUrl": "cal.com/apgsoftware/strategy",
  "showPages": {
    "findings": true,
    "drain": true,
    "deliverables": true,
    "team": true,
    "proof": true,
    "demoPortal": true,
    "nextStep": true
  }
}
```

Also write `clients/{slug}/03-audit/data/audit-data-lite.json` if it doesn't exist — a minimal version with `company_name`, `contact`, `pain_points`, `waste_items`, and `tools`.

### Step 6: Draft email

Write a personalised email following all brand voice rules from `brand-voice.md`:

**Structure:**
- `Hey {first_name},`
- Reference something specific from the call (a quote, a number, a process they described)
- One sentence on the waste figure: "You mentioned [specific thing] — based on what you described, that's roughly ${monthly}/month in operational drag."
- Attach line: "I've put together a short proposal based on our chat — it's attached as a PDF."
- Guarantee: "If the audit doesn't find at least ${guarantee}/month in savings, you pay nothing."
- CTA: "Have a read and let me know if you've got any questions. Otherwise, here's the link to lock in: {booking_url}"
- Sign-off: `Thanks,\n\nAdam\nAPG Software`

**Rules:**
- Max 150 words
- No em dashes
- Contractions mandatory
- No forbidden phrases (see brand-voice.md)
- No bold text in body
- At least one natural qualifier ("just", "probably", "I think")
- Max 1 exclamation mark (on something genuinely positive)

Save to `clients/{slug}/02-sales/proposal-email.md`.

### Step 7: Render the proposal

Run the proposal renderer:

```bash
python3 {project-root}/apg-sales-plugin/scripts/generate_proposal_sales.py --client-slug {slug}
```

Parse the JSON output. Note the `version` field and `html`/`pdf` paths. The script auto-increments the version (v1, v2, etc.) and copies the latest to `proposal.html` and `proposal.pdf`.

### Step 8: Report

```
PROPOSAL READY — {company_name}

  Spec:    clients/{slug}/02-sales/proposal-spec.json
  HTML:    clients/{slug}/02-sales/v{N}-proposal.html
  PDF:     clients/{slug}/02-sales/v{N}-proposal.pdf  (if Chrome was available)
  Email:   clients/{slug}/02-sales/proposal-email.md

Open v{N}-proposal.html in Chrome to review. Attach v{N}-proposal.pdf to the email draft in Gmail.

Run [SM] to save session notes.
```

If Chrome headless was unavailable: "Open v{N}-proposal.html in Chrome and press Cmd+P → Save as PDF."

## Notes

- The waste calculation defaults to $50/hr blended rate if no salary data is mentioned on the call. Flag this confidence level in the review gate.
- Findings quotes must be verbatim from the transcript, never paraphrased or invented.
- The email is saved as markdown, not sent. Adam reviews and sends manually from Gmail.
- Re-running [GP] on the same client auto-increments the version number.
- Character limits are enforced by the template silently clipping overflow — stay within the recommended ranges.
- The `showPages` object controls which pages appear. Set any to `false` to hide that page entirely.

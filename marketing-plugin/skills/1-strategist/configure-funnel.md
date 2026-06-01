---
name: configure-funnel
description: Configure the qualification funnel for a campaign — inline questions, qualification rules, Cal.com booking embed on qualify, alternative offer on fail
menu-code: CF
---

# Configure Funnel [CF]

Add a qualification funnel to a campaign's landing page. Visitors answer 2–5 inline questions. If they qualify, a Cal.com booking calendar appears directly on the page. If they don't, a configurable alternative offer is shown.

---

## Process

### Step 1 — Load campaign

Read the active campaign's `campaign.json`. If a `funnel` block already exists, show the current config and ask:
```
Funnel already configured:
  Questions: {n}
  Qualification: {logic} — {n} rule(s)
  Pass: {action}
  Fail: {fail.action}

Would you like to update it or keep it as-is?
```

If no funnel block exists, proceed directly.

---

### Step 2 — Check if this is {YOUR_COMPANY}

If `config.yaml company.name` is "{YOUR_COMPANY}", offer a pre-built default:

```
Quick option — use the default funnel?

  Q1: Annual revenue? (slider, $0–$2M)
  Q2: Ready to invest in improving operations? (radio)
  Q3: How many people in your business? (radio)
  
  Qualifies: revenue ≥ $100K AND intent = active/research
  Pass: Cal.com inline booking
  Fail: {YOUR_FREE_COMMUNITY} link

[Y] Use default   [N] Custom setup
```

If yes, skip to Step 6 with the default config (see Section A).

---

### Step 3 — Gather questions

Ask:
> "What 2–5 questions do you want to ask visitors to qualify them? Describe them in plain English — I'll convert them to the right format."

For each question the user describes:
- **Revenue / money / dollar amounts** → `type: slider` (with currency format)
- **Hours / counts / numeric ranges** → `type: slider`
- **Yes/No or categorical choices** → `type: radio`
- **Multiple selections** → `type: checkbox`

Show the converted questions for confirmation before proceeding:
```
Here's how I'll structure those:

  Q1 — "What's your annual revenue?" (slider, $0–$2M AUD)
  Q2 — "Are you ready to invest?" (radio, 4 options)
  Q3 — "Team size?" (radio, 4 options)

Look right? [Y] Continue / [N] Adjust
```

For slider questions, generate sensible `min`, `max`, `step`, and `labels`. For radio questions, generate 3–5 option labels with slugified values.

---

### Step 4 — Qualification rules

Ask:
> "Which answers qualify someone as a good fit? Describe in plain English — e.g. 'revenue over $100K' or 'ready to invest (not just exploring)'."

Convert each rule to `{ field, operator, values }`:
- "over $100K" → `{ field: "revenue", operator: "gte", values: ["100000"] }`
- "active or research" → `{ field: "intent", operator: "in", values: ["yes_active", "yes_research"] }`

Then ask:
> "Should ALL of these rules need to pass to qualify someone, or just ANY ONE of them? (default: all)"

---

### Step 5 — Pass action

Ask:
> "When someone qualifies, what happens?
>   A) Show Cal.com booking inline — they book right there (recommended)
>   B) Just show a success message"

If A:
- Confirm cal_link: default from `config.yaml booking.username/event_slug`, or let them override
- Ask for a pass heading (default: "You're a great fit — book your free strategy call")
- Ask for pass subtext (default: "Choose a time below. 30 minutes, no pressure.")

If B:
- Ask for heading and message text

---

### Step 6 — Fail action

Ask:
> "When someone doesn't qualify, what do you want to show?
>   - A heading (e.g. 'Not quite the right fit — yet')
>   - A message explaining why
>   - An optional link/CTA to send them somewhere useful (e.g. a free resource, community, YouTube)"

---

### Step 7 — Write funnel block

Assemble the complete `funnel` object and write it to `campaign.json` under the `"funnel"` key. Update `campaign.updated_at` to now (ISO 8601).

Show confirmation:
```
✓ Funnel configured — {campaign_name}

  Questions: {n}
  Qualification: {logic} — {n} rule(s)
    {each rule summarised in plain English}
  Pass: {action} — {cal_link or "message only"}
  Fail: message + {alternative_offer.url or "no alternative CTA"}

Written to: data/campaigns/{slug}/campaign.json

Next step: Creator → [GL] Generate Landing Page — this will inject the funnel into the HTML.
```

---

## Section A — Default Funnel Config

```json
{
  "enabled": true,
  "heading": "See if we're a fit",
  "subtext": "Answer 3 quick questions — takes 30 seconds.",
  "questions": [
    {
      "id": "revenue",
      "label": "What's your approximate annual revenue?",
      "type": "slider",
      "required": true,
      "slider": {
        "min": 0,
        "max": 2000000,
        "step": 50000,
        "format": "currency",
        "currency": "AUD",
        "labels": ["$0", "$500K", "$1M", "$1.5M", "$2M+"]
      }
    },
    {
      "id": "intent",
      "label": "Are you ready to invest in improving your operations?",
      "type": "radio",
      "required": true,
      "options": [
        { "label": "Yes — I'm actively looking for solutions", "value": "yes_active" },
        { "label": "Yes — but still in research mode", "value": "yes_research" },
        { "label": "Not sure yet", "value": "unsure" },
        { "label": "No — just exploring", "value": "no" }
      ]
    },
    {
      "id": "team_size",
      "label": "How many people work in your business?",
      "type": "radio",
      "required": true,
      "options": [
        { "label": "Just me (owner-operator)", "value": "solo" },
        { "label": "2–10 people", "value": "2-10" },
        { "label": "11–50 people", "value": "11-50" },
        { "label": "50+ people", "value": "50+" }
      ]
    }
  ],
  "qualification": {
    "logic": "all",
    "rules": [
      { "field": "revenue", "operator": "gte", "values": ["100000"] },
      { "field": "intent", "operator": "in", "values": ["yes_active", "yes_research"] }
    ]
  },
  "pass": {
    "action": "booking",
    "heading": "You're a great fit — book your free strategy call",
    "subtext": "Choose a time below. 30 minutes, no pressure.",
    "booking_embed": {
      "cal_link": "{YOUR_HANDLE}/{YOUR_EVENT_SLUG}",
      "layout": "month_view",
      "theme": "dark",
      "brand_color": "#1B2A4A"
    }
  },
  "fail": {
    "action": "message",
    "heading": "Not quite the right fit — yet",
    "message": "Our done-for-you service works best for established businesses. But if you want to learn how to build AI systems yourself, our community is free to join:",
    "alternative_offer": {
      "label": "Free community",
      "url": "https://{YOUR_COMMUNITY_URL}",
      "cta_text": "Join {YOUR_FREE_COMMUNITY} — Free"
    }
  }
}
```

---

## Funnel Schema Reference

```
funnel.enabled               boolean   — When false, page shows standard form instead
funnel.heading               string    — Section heading shown above the quiz
funnel.subtext               string    — Supporting text below heading
funnel.questions[]           array     — Ordered questions
  .id                        string    — Unique key (used in qualification rules)
  .label                     string    — Question text
  .type                      enum      — radio | slider | checkbox | text
  .required                  boolean   — Default true
  .options[]                 array     — For radio/checkbox: { label, value }
  .slider{}                  object    — For slider: { min, max, step, format, currency, labels }
funnel.qualification.logic   enum      — all (AND) | any (OR)
funnel.qualification.rules[] array     — { field, operator, values }
  operator                   enum      — in | not_in | eq | gte | lte
funnel.pass.action           enum      — booking | message
funnel.pass.heading          string    — Text shown after qualification
funnel.pass.subtext          string    — Supporting text
funnel.pass.booking_embed{}  object    — { cal_link, layout, theme, brand_color }
funnel.fail.action           enum      — message | redirect
funnel.fail.heading          string    — Text shown on disqualification
funnel.fail.message          string    — Body text
funnel.fail.alternative_offer{}        — { label, url, cta_text }
```

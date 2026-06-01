---
name: battle-test
description: Pressure-test campaign angles by simulating ICP persona rejections — each persona challenges the strategy with realistic objections in their own voice
menu-code: BT
---

# Battle Test

Simulate a panel of ICP personas challenging the campaign strategy. Each persona reviews the angles and copy, delivers realistic rejections in their own voice, and scores the campaign. Synthesise patterns into actionable angle refinements.

## Prerequisites

Campaign must have been created with [NC] — product, audience, and USPs must be defined. [CS] is not required; BT can run before or after campaign strategy.

## Process

### 1. Resolve campaign context

- If `{active_campaign}` is set, confirm: "Running battle test for: **{active_campaign.name}**. Proceed?"
- If null, load `marketing-plugin/data/campaigns.json` and ask which campaign to test. Then load `data/campaigns/{id}/campaign.json`.

### 2. Load campaign data

Read `marketing-plugin/data/campaigns/{active_campaign_id}/campaign.json`. Extract:
- `product` — name, price, offer, guarantees, USPs
- `audience` — role, industry, company size, pain points, aspirations, buying triggers
- `creatives.angles` (if present) — formal angle themes and frameworks from [CS]
- `creatives.landing_page_copy` (if present) — headline, subheadline, benefits, CTA

**If formal angles exist ([CS] has been run):** test those angles directly.

**If no formal angles yet ([NC] only):** derive 3–5 implied angle themes from the product USPs and audience pain points. Label them clearly as "implied angles" and present them to the user for confirmation before running the panel:

```
No formal angles defined yet. Derived from your product and audience:

1. {implied angle name} — {one-line description}
2. {implied angle name} — {one-line description}
...

Proceed with these, or paste your own angles?
```

### 3. Construct the ICP persona panel

Build 3–5 personas drawn directly from the campaign's ICP definition. Each persona should represent a distinct archetype within the target audience — different seniority levels, risk tolerances, or decision-making styles. Avoid generic personas; every detail must trace back to the campaign's actual audience.

Persona card format:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PERSONA: {First name} {Last name initial}
Role: {Job title} at a {company type, size}
Mindset: {one-line archetype — e.g., "data-driven skeptic who's been sold snake oil before"}
Buying trigger: {what would actually make them act}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Announce the panel before starting:

```
Battle Testing: {campaign.name}
Panel: {N} ICP personas from your target audience
Angles under review: {angle count}

━━ THE PANEL ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{persona 1 card}
{persona 2 card}
...

Running each persona through your campaign now...
```

### 4. Run each persona

For each persona in sequence, output their full review:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{First name}'s Take — {Role}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

"{First-person objection 1 — specific to the angles/copy, in their voice}"

"{First-person objection 2}"

"{First-person objection 3 — optional, only if genuinely distinct}"

Would I click? {1–10}/10
Rationale: {one sentence — what would need to change to move the needle}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Rules for objections:
- First-person voice, present tense — they're speaking to you directly
- Reference the actual angles, headlines, or claims from the campaign — no abstract critique
- Each objection must be distinct (price, proof, relevance, urgency, trust — don't repeat the same type)
- Specific beats vague: "£2,500/month for a tool I'd have to train my team on?" not "seems expensive"

### 5. Synthesis

After all personas have spoken, output a synthesis table:

```
━━ SYNTHESIS ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Common Objection Patterns:
| Objection theme         | Personas affected | Angle that best handles it | Verdict       |
|-------------------------|-------------------|----------------------------|---------------|
| {theme}                 | {names}           | {angle name or "none"}     | keep/tweak/cut|
| ...                     |                   |                            |               |

Top 3 Messaging Fixes:
1. {specific change — headline, benefit, proof point, or CTA — and why it addresses the pattern}
2. {specific change}
3. {specific change}

Angle Verdicts:
{angle 1}: Keep — handles {objection pattern}
{angle 2}: Tweak — adjust {specific element} to address {persona name}'s concern
{angle 3}: Cut — no persona responded well; insufficient differentiation
```

### 6. Save results

Update `data/campaigns/{active_campaign_id}/campaign.json` — add `intelligence.battle_test`. Then sync `updated_at` to `data/campaigns.json`.

```json
{
  "battle_test": {
    "run_date": "{ISO date}",
    "personas": [
      {
        "name": "{First name L.}",
        "role": "{role}",
        "score": {1-10},
        "top_objection": "{primary objection summary}"
      }
    ],
    "common_objections": ["{theme 1}", "{theme 2}"],
    "messaging_fixes": ["{fix 1}", "{fix 2}", "{fix 3}"],
    "angle_verdicts": {
      "{angle name}": "keep|tweak|cut"
    }
  }
}
```

### 7. Offer iteration

```
Want to defend an angle against any of these objections?

Reply with: "[Angle name] — [your counter-argument or revised messaging]"
I'll re-run the relevant persona with your updated approach and show the revised score.

Or: [CS] to update the strategy, [SC] to view campaign status
```

**If user defends an angle:**
- Re-run only the personas who objected to that angle
- Show revised score vs original score
- Update `battle_test.angle_verdicts` in `data/campaigns/{active_campaign_id}/campaign.json` if score improves materially (3+ points)
- Offer to accept the revision back into the campaign strategy

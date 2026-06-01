---
name: campaign-strategy
description: Build creative strategy, angle direction, and landing page copy for a campaign
menu-code: CS
---

# Campaign Strategy

Build the creative strategy for a campaign — angle direction, messaging themes, and landing page copy. This is LLM-driven — the agent synthesises the market intelligence report into actionable creative direction.

## Process

1. **Resolve campaign context:**
   - If `{active_campaign}` is set from activation, confirm: "Building strategy for: **{active_campaign.name}**. Proceed?"
   - If `{active_campaign}` is null, load `marketing-plugin/data/campaigns.json` and ask which campaign to build strategy for. Then load `data/campaigns/{id}/campaign.json`.

2. **Load campaign context** — Read the campaign's product, audience, and intelligence from `data/campaigns/{active_campaign_id}/campaign.json`.

3. **Load market intelligence** — Read the report at `intelligence.market_report_path`.

4. **Load brand guidelines** — Read `context/brand/brand-voice.md`.

5. **Load setup strategy and creative framework** — Read both:
   - `marketing-plugin/references/campaign-setup-strategy.md` — ad set structure, bidding, targeting approach
   - `marketing-plugin/references/creative-testing-framework.md` — Andromeda-backed creative volume matrix

5b. **Derive creative_brief** — Using `meta_campaign.daily_budget` from the campaign config, look up the budget in the "Budget → Creative Volume Matrix" table in `creative-testing-framework.md`:
   - Match `daily_budget` to the correct tier row
   - Use the midpoint of each range (conservative for first campaigns, midpoint for proven ICP)
   - Apply Nick Shackelford's rule: if budget < $50/day, set `videos_per_angle = 0` (images only — test hook with static before committing to video)
   - Derive the full `{creative_brief}` object:
     ```
     budget_tier: {tier name from matrix}
     daily_budget: {meta_campaign.daily_budget}
     prescribed_angles: {midpoint of tier's Distinct Angles range}
     images_per_angle: {from tier row}
     videos_per_angle: {from tier row — 0 if budget < $50}
     total_prescribed_images: prescribed_angles × images_per_angle
     total_prescribed_videos: prescribed_angles × videos_per_angle
     primary_aspect: "3:4"
     stories_aspect: "9:16"
     format_split: {from tier row}
     refresh_cadence_days: {midpoint of tier's refresh range}
     testing_budget_pct: 20
     derived_from: "creative-testing-framework.md"
     ```
   - Store as `{creative_brief}` — will be written to campaign.json on approval

6. **Build angle direction** — Recommend exactly `{creative_brief.prescribed_angles}` angle themes for the Creative Generator:
   - Each theme should map to a specific audience pain point or activation opportunity
   - Suggest frameworks (PAS, AIDA, BAB, Curiosity Gap, Social Proof) per theme
   - Verify angles represent genuine conceptual diversity (Andromeda treats near-duplicates as one ad — see diversity checklist in `creative-testing-framework.md`)
   - Note which competitor patterns to adapt and which to avoid

7. **Build landing page copy:**
   - **Headline:** Bold, clear value proposition (max 10 words)
   - **Subheadline:** Supporting detail that adds specificity
   - **Benefits:** 3-5 bullet points, each with a clear outcome
   - **Social proof:** Testimonials, stats, logos, or case studies to include
   - **CTA text:** Action-oriented button text
   - **Form fields:** What to ask for (name, email, phone, company — keep minimal)

8. **Build UTM plan:**
   - utm_source: "meta" (default)
   - utm_medium: "paid" (default)
   - utm_campaign: kebab-case from campaign name

9. **Update `data/campaigns/{active_campaign_id}/campaign.json`:**
   - Set `creatives.landing_page_copy` with all copy elements
   - Set `tracking.utm_campaign`
   - Update status to `build`
   - Sync status + `updated_at` back to the entry in `data/campaigns.json`

10. **Present the strategy for approval (APPROVAL GATE 1):**

```
═══ APPROVAL GATE: Campaign Plan ═══

Campaign: {name} ({campaign_id})
Product: {product.name}
Audience: {icp_description}

Creative Brief (Andromeda — based on ${daily_budget}/day):
  Budget tier: {budget_tier}
  Angles: {prescribed_angles}
  Images: {total_prescribed_images} ({images_per_angle} per angle × {prescribed_angles}, 3:4 Feed)
  Videos: {total_prescribed_videos} ({videos_per_angle} per angle × {prescribed_angles}, 9:16 Reels/Stories){if videos_per_angle == 0: " — images only at this budget; add video once hook is proven"}
  Format split: {format_split}
  Refresh every: {refresh_cadence_days} days

Angle Direction:
1. {theme} — {framework} — {pain point it addresses}
2. {theme} — {framework} — {pain point it addresses}
3. {theme} — {framework} — {pain point it addresses}
...

Landing Page Copy:
  Headline: {headline}
  Subheadline: {subheadline}
  Benefits: {benefits list}
  Social Proof: {proof points}
  CTA: {cta_text}
  Form: {form_fields}

UTM: ?utm_source=meta&utm_medium=paid&utm_campaign={utm_campaign}

Approve this strategy? [yes / no / modify]
```

11. **On approval:**
    - Log approval in `approval_log`: gate="campaign_plan", status="approved"
    - Update campaign status to `build` in `data/campaigns/{active_campaign_id}/campaign.json`
    - Write `creatives.creative_brief = {creative_brief}` to `campaign.json`
    - Sync status to `data/campaigns.json`
    - Present next step: "Optional but recommended: **Battle Test [BT]** — run your angles through a panel of ICP personas to surface objections before spending on creative production. When ready: **Track A** — Campaign Launcher [GA] to setup GA4, then Landing Page Builder [GL]. **Track B** — Creative Generator [BA --campaign-id {id}] to build ad angles. These tracks are independent and can run simultaneously."

12. **On rejection/modify:**
    - Ask what to change
    - Revise and re-present

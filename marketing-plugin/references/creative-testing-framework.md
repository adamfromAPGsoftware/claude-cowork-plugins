# Creative Testing Framework — Meta Ads (Andromeda Era)

Research-backed reference for prescribing creative volume, format split, and refresh cadence for Meta campaigns. The Strategist [CS] reads this to derive a `creative_brief` for every campaign. The Creator [GI]/[GV] reads the brief to track production targets.

**Last updated:** April 2026. Sources: Jon Loomer Digital, Nick Shackelford, Savannah Sanchez (The Social Savannah), Motion App, Meta Business Help Center, Social Media Examiner.

---

## The Andromeda Shift — Why Creative Volume Changed

Meta's **Andromeda** algorithm (globally deployed October 2025) fundamentally changed how ads are selected and delivered. It is the most significant algorithm change since the introduction of Advantage+ in 2022.

### Creative IS Targeting

Under Andromeda, creative diversity replaced audience segmentation as the primary performance lever. The algorithm uses your creative set as a targeting signal — each distinct angle reaches a different psychological profile of user. Key implications:

- **Creative accounts for 56% of campaign outcomes** — targeting and bidding combined account for only 44%
- Near-duplicates (same concept with different background colour, same hook with re-worded body) are identified as redundant and effectively treated as one ad
- Diversity must be **conceptual** — different psychological drivers, not cosmetic variations
- Fewer, broader ad sets with more diverse creatives consistently outperforms many narrow ad sets with few creatives

### What Changed from Pre-Andromeda Guidance

| Area | Pre-Andromeda (Outdated) | Post-Andromeda (Current) |
|------|--------------------------|--------------------------|
| Max creatives per ad set | 6 (Meta's published cap) | No effective cap — 10–50+ at scale |
| Primary testing lever | Audience segmentation | Creative diversity |
| Ad set structure | Many narrow ad sets | Fewer broad ad sets |
| Creative differentiation | Headline/copy swaps | Conceptually distinct angles |
| Performance driver | Targeting precision | Creative quality + variety |

> "The 6-creative cap is obsolete under Andromeda. The algorithm can handle far more — the limit is now creative quality and budget, not delivery." — Jon Loomer Digital, 2025

---

## Budget → Creative Volume Matrix

Use this table to derive the `creative_brief` from a campaign's daily budget. Look up the row that matches the budget range.

| Daily Budget | Budget Tier | Distinct Angles | Images per Angle | Videos per Angle | Total Images | Total Videos | Format Split |
|---|---|---|---|---|---|---|---|
| **$20–50/day** | Testing | 3–4 | 1 (1:1 Feed) | 0–1 (9:16) | 3–4 | 0–4 | 65% image / 35% video |
| **$50–100/day** | Testing+ | 4–5 | 1 (1:1 Feed) | 1 (9:16) | 4–5 | 4–5 | 55% image / 45% video |
| **$100–300/day** | Validated | 5–8 | 1–2 (1:1 + 3:4) | 1 (9:16) | 5–16 | 5–8 | 50% image / 50% video |
| **$300–500/day** | Scaling | 8–12 | 2 (1:1 + 3:4) | 1–2 (9:16 + 1:1) | 16–24 | 8–24 | 45% image / 55% video |
| **$500+/day** | Aggressive | 10–20 | 2+ | 2+ | 20–40+ | 20–40+ | 40% image / 60% video |

### Notes on the Matrix

**At $20–50/day (Testing tier):**
- Nick Shackelford's rule: test every angle with a static image first before spending on video production
- 1 image per angle is sufficient at this budget — you're buying data, not reach
- Add 1 video only if you already have a strong, proven hook from a competitor
- If budget is below $50/day, prioritise images only — insufficient budget for meaningful video data at this stage
- Do NOT split budget across both image and video until images have proven the angle

**At $50–100/day (Testing+ tier):**
- At this level you have enough budget to test 1 video alongside each image angle
- Still use static images as the primary test vehicle (faster data, lower cost)
- Videos here serve as supplementary format coverage, not the primary test bet

**At $100–300/day (Validated tier):**
- Now running proven angles from Testing tier — you know which hooks work
- Add a second image format (3:4) for portrait Feed coverage
- 1 video per angle becomes standard — engage the Reels/Stories inventory
- This is the minimum budget level where a balanced image/video split makes strategic sense

**At $500+/day (Aggressive tier):**
- Video engagement premium justifies the higher CPM — video ROAS typically catches up with image at this scale
- 18% growth in Reels inventory (Q4 2025) makes 9:16 video critical for reach
- Creative refresh becomes the primary growth lever at this level

---

## Image vs Video Decision Rules

### When to Start with Images Only
- Daily budget < $50
- Angle is unproven (no competitor winners to reference)
- Production capability is limited (no filming setup available)
- Testing a new market or audience — images generate data faster per dollar

### When to Add Videos
- Budget is $50+/day
- The angle has a proven hook (competitor running 90+ days, or own image winner)
- The angle benefits from demonstration, social proof, or emotional storytelling (images can't carry it alone)
- Reels/Stories placements are in scope — 9:16 video is mandatory for full inventory coverage

### Cost Reference (April 2026)
- Static image ad CPM: ~$5
- Video ad CPM: ~$7 (40% higher)
- Video engagement: ~47% higher than static images
- Video ROAS catch-up point: typically at $100+/day daily budget

---

## Aspect Ratio Guide

| Format | Aspect | Primary Use | Priority |
|--------|--------|-------------|----------|
| **Feed (square)** | **1:1** (1080×1080) | Facebook Feed, Instagram Feed, Carousel | **Primary — start here** |
| **Feed (portrait)** | **3:4** (1080×1440) | Facebook Feed, Instagram Feed, Threads | Secondary (add at Validated tier) |
| **Stories / Reels** | **9:16** (1080×1920) | Instagram Stories, Facebook Reels, Instagram Reels | Critical for video; add for images at scale |
| **Landscape** | **1.91:1** | Right column, Audience Network | Low priority — rarely tested first |

### Why 1:1 First
- 1:1 (1080×1080) is natively supported by the image generation API — no cropping or padding required
- Renders correctly in Facebook Feed, Instagram Feed, and Carousel placements without format conversion
- Start with 1:1 for all Feed images — it's the single format that generates the most useful early data with zero production friction

### Note on 9:16 vs 1:1
- 9:16 generated images/videos fill the Stories and Reels inventory completely
- For video-first angles (hooks that work via motion or dialogue), 9:16 is non-negotiable
- For image-first angles (hooks that land via a single visual), 1:1 Feed is the priority

---

## Creative Refresh Cadence

| Budget Tier | Refresh Frequency | Trigger |
|-------------|-------------------|---------|
| $20–50/day (Testing) | Every 14–21 days | OR when frequency > 3.0, whichever comes first |
| $50–100/day (Testing+) | Every 10–14 days | OR when CTR drops >15% week-over-week |
| $100–300/day (Validated) | Every 7–14 days | OR when CPA rises >20% from baseline |
| $500+/day (Aggressive) | Every 5–7 days | OR when frequency > 2.0 in 7-day window |

### Refresh Discipline
- Never replace all creatives at once — Meta's learning phase resets
- 80/20 rule: keep 80% of budget on proven winners, allocate 20% to new creative tests
- When introducing new creatives, run them for minimum 7 days and $100–150 spend before evaluating

---

## Testing Discipline

### Minimum Data Thresholds Before Evaluation
- **Minimum spend per creative:** $100–150 before declaring a winner or loser
- **Minimum impressions:** 1,000+
- **Minimum days active:** 7 (14 for statistically significant conversion data)
- **Don't evaluate creative in the first 48 hours** — Meta's delivery is still exploring

### The 80/20 Rule
- 80% of budget: proven winners (angles with CPA < target for 3+ consecutive days)
- 20% of budget: creative testing (new angles, new formats, new hooks)
- Only 1–3 out of every 10 new creatives become true winners — account for this in volume planning

### Nick Shackelford's Static-First Rule
> "Test any angle for under $100 with a static image before spending $5K–20K on video/UGC production."
— Nick Shackelford, 2025

Apply this: generate images for every angle FIRST. Only graduate angles to video production once an image version has proven the hook converts.

---

## Andromeda Creative Diversity Checklist

Before finalising a creative batch, verify the angles represent genuine diversity (Andromeda treats redundant angles as one):

- [ ] Each angle addresses a **different psychological driver** (e.g., cost savings vs time savings vs FOMO vs social proof)
- [ ] Each angle uses a **different emotional register** (e.g., authority vs curiosity vs urgency vs relief)
- [ ] No two angles share the same **primary hook mechanism** (comparison, pain point, testimonial, guarantee, etc.)
- [ ] At least one angle is **rational/left-brain** (data, cost, proof)
- [ ] At least one angle is **emotional/right-brain** (aspiration, frustration, transformation)
- [ ] Visual compositions are **meaningfully different** — not just colour swaps

---

## Deriving the creative_brief (for Strategist [CS])

When running [CS] Campaign Strategy, derive the `creative_brief` from `meta_campaign.daily_budget`:

```
1. Match daily_budget to the Budget Tier matrix row above
2. Choose the midpoint of the prescribed ranges (conservative if first campaign, midpoint if proven ICP)
3. Set:
   - prescribed_angles = midpoint of angles range for the tier
   - images_per_angle = images_per_angle for the tier
   - videos_per_angle = videos_per_angle for the tier (0 if budget < $50)
   - total_prescribed_images = prescribed_angles × images_per_angle
   - total_prescribed_videos = prescribed_angles × videos_per_angle
   - primary_aspect = "1:1"
   - stories_aspect = "9:16"
   - format_split = from the tier's Format Split column
   - refresh_cadence_days = midpoint of refresh range for the tier
   - testing_budget_pct = 20
4. Write to campaign.json: creatives.creative_brief = { ... }
5. Show in the approval gate under "Creative Brief"
```

### Example: $50/day budget
- Tier: Testing+ ($50–100/day)
- Prescribed angles: 4 (midpoint of 4–5)
- Images per angle: 1 (1:1 Feed)
- Videos per angle: 1 (9:16) — but only after image test proves the hook
- Total images: 4 | Total videos: 4 (phase 2)
- Format split: 55% image / 45% video
- Refresh: every 12 days

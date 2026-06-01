# Campaign Setup Strategy Guide

Operational reference for configuring Meta ad campaigns. Use this guide to select budget tier, budget optimization method, bidding strategy, targeting approach, ad set structure, creative testing setup, and campaign objective.

---

## Budget Tier Decision Tree

Select the tier that matches the campaign's daily budget and maturity level.

### Tier 1: Testing ($20-50/day)

| Parameter | Recommendation |
|-----------|---------------|
| Ad sets | 1 (single broad ad set) |
| Creatives per ad set | 3-5 |
| Budget optimization | ABO (ad set level budget) |
| Targeting | Broad or Advantage+ Audience |
| Bidding | LOWEST_COST_WITHOUT_CAP |
| Placements | All placements (let Meta optimize) |
| Duration | 7-14 days minimum |
| Goal | Find winning creative angles before scaling |

- Don't split budget across multiple ad sets at this level — Meta needs volume to learn
- Test creative angles, not audiences — keep audience constant, vary creatives
- Expect 1-2 week learning phase before reliable data
- If zero conversions after 7 days and $150+ spend, re-evaluate creative angles (not targeting)

### Tier 2: Validated ($50-150/day)

| Parameter | Recommendation |
|-----------|---------------|
| Ad sets | 2-3 (audience segments or lookalikes) |
| Creatives per ad set | 3-5 (proven winners from Tier 1 + variations) |
| Budget optimization | ABO for distinct audience testing, CBO when comparing similar audiences |
| Targeting | Interest-segmented or 1-3% lookalikes |
| Bidding | LOWEST_COST_WITHOUT_CAP or COST_CAP (if CPA target is known) |
| Duration | 7-14 days per test cycle |
| Goal | Validate winning angles across audience segments |

- Graduate best-performing creatives from Tier 1 into Tier 2
- Create 1-2 variations of each winner (different hook, same angle)
- Compare audience segments: e.g., interest-based vs lookalike vs broad
- Can start CBO at $100+/day if ad sets target similar audiences

### Tier 3: Scaling ($150-500+/day)

| Parameter | Recommendation |
|-----------|---------------|
| Ad sets | 3-5 (audience layers) |
| Creatives per ad set | 3-6 (proven winners only) |
| Budget optimization | CBO (campaign-level budget) |
| Targeting | Advantage+ Audience or broad + lookalikes |
| Bidding | COST_CAP or MINIMUM_ROAS |
| Duration | Ongoing with weekly reviews |
| Goal | Maximize volume at target CPA/ROAS |

- Only scale creatives that have proven CPA < target for 3+ days
- Increase budget 10-20% every 48-72 hours (never more)
- Monitor CPA for 48h after each increase — revert if CPA spikes >30%
- Refresh creatives every 2-4 weeks as frequency climbs
- Use lookalike audiences built from Tier 1-2 converters

---

## Campaign Budget Optimization (CBO) vs Ad Set Budget (ABO)

### When to Use ABO (Ad Set Budget Optimization)

- **Testing phase** — ensures each ad set gets fair budget regardless of early performance signals
- **Comparing distinct audiences** — e.g., AU vs US vs UK, each needs guaranteed minimum spend
- **Small budgets (<$100/day)** — CBO needs room to distribute; small budgets get concentrated on one ad set
- **Specific budget allocation** — when you need exact control over how much each audience segment gets

### When to Use CBO (Campaign Budget Optimization)

- **Scaling phase ($100+/day)** — Meta distributes budget to best-performing ad sets in real time
- **Similar audiences** — when ad sets target overlapping or comparable segments
- **Proven creatives** — when you know what works and want Meta to find the cheapest conversions
- **Advantage+ campaigns** — CBO is required for Advantage+ (it's one of three auto-detection triggers)

### Migration Path: ABO → CBO

1. Run ABO for 7-14 days to identify winning ad sets and creatives
2. Create new CBO campaign with winning creatives
3. Set daily budget at campaign level = sum of winning ad set budgets
4. Let CBO run 7 days before evaluating — learning phase resets
5. Don't delete old ABO campaign immediately — pause it, keep as reference

### CBO Minimums

- Minimum $50/day campaign budget for CBO to distribute effectively
- Set ad set minimum spend to 10-20% of campaign budget to prevent starvation
- Remove minimum spend constraints after 7 days once CBO has learned

---

## Advantage+ vs Manual Targeting

### Advantage+ Audience (Recommended for Most Campaigns)

Best when:
- You have 50+ historical conversions on the pixel
- Running lead gen or sales campaigns
- Budget is $100+/day
- You trust Meta's algorithm over manual audience curation

How it works:
- Specify only geo_locations (required) and optionally age range
- Meta uses pixel data, conversion history, and engagement signals to find converters
- Reports show 22-32% CPA reduction vs manual detailed targeting

Set in targeting: `{"targeting_automation": {"advantage_audience": 1}}`

### Manual Detailed Targeting

Best when:
- New pixel with <50 conversions (Meta has no learning data)
- Very specific niche audience that Meta wouldn't find algorithmically
- Special Ad Categories (financial services, housing, credit) — Advantage+ restricted
- Testing specific interest segments to understand which audiences convert

### Advantage+ Auto-Detection Warning

Meta automatically converts a campaign to Advantage+ when ALL three conditions are met:
1. Campaign Budget Optimization (CBO) is enabled
2. No interest/demographic targeting constraints in flexible_spec
3. All placements enabled (no placement exclusions)

**To avoid unwanted Advantage+ conversion:** specify at least one targeting constraint (even a broad interest category) in `flexible_spec`.

**To intentionally create Advantage+:** enable all three conditions above. This is the recommended approach for scaling campaigns with mature pixel data.

---

## Bidding Strategy Selection

| Strategy | When to Use | How It Works | Risk |
|----------|-------------|--------------|------|
| `LOWEST_COST_WITHOUT_CAP` | Learning phase, testing, discovery | Meta finds cheapest results, no ceiling | CPA can spike during learning |
| `COST_CAP` | Scaling with known CPA target | Meta maintains average CPA around cap | May limit delivery if cap is too low |
| `BID_CAP` | Strict cost control, competitive niches | Hard maximum per-bid, never exceeded | Severely limits delivery if set too low |
| `MINIMUM_ROAS` | Mature campaigns with purchase tracking | Meta optimizes for ROAS target (e.g., 2.5x) | Requires purchase value data flowing through pixel |

### Decision Matrix

```
Is this a new campaign with no conversion data?
  → LOWEST_COST_WITHOUT_CAP (let Meta learn)

Do you know your target CPA from previous testing?
  → COST_CAP (set 10-20% above actual target to allow room)

Do you need hard cost control per auction?
  → BID_CAP (use sparingly — limits delivery significantly)

Do you have purchase value data and want to optimize for return?
  → MINIMUM_ROAS (set target 10-20% below current ROAS)
```

### Notes

- **COST_CAP is the sweet spot for most scaling campaigns** — it balances volume with cost control
- Set COST_CAP 10-20% above your actual target CPA — this gives Meta room to find conversions while maintaining average around your target
- Don't switch bidding strategies mid-learning-phase — it resets the learning
- MINIMUM_ROAS requires the pixel to receive `purchase` events with `value` and `currency` parameters

---

## Ad Set Structure Patterns

### Pattern 1: Broad Single Ad Set (Testing)

```
Campaign
└── Ad Set: Broad (geo + age only)
    ├── Creative 1 (angle A, image)
    ├── Creative 2 (angle B, image)
    ├── Creative 3 (angle C, video)
    └── Creative 4 (angle D, image)
```

Use for: Tier 1 testing, Advantage+ campaigns, when you trust Meta to find the audience.

### Pattern 2: Interest-Segmented (Audience Testing)

```
Campaign
├── Ad Set: Interest Cluster A (e.g., "small business owners")
│   ├── Creative 1 (winner)
│   └── Creative 2 (variation)
├── Ad Set: Interest Cluster B (e.g., "project management")
│   ├── Creative 1 (winner)
│   └── Creative 2 (variation)
└── Ad Set: Interest Cluster C (e.g., "SaaS founders")
    ├── Creative 1 (winner)
    └── Creative 2 (variation)
```

Use for: Tier 2, comparing which audience segments convert best with ABO.

### Pattern 3: Lookalike-Layered (Scaling)

```
Campaign (CBO)
├── Ad Set: 1% Lookalike (highest match)
│   └── Top 3 winners
├── Ad Set: 1-3% Lookalike (medium match)
│   └── Top 3 winners
└── Ad Set: 3-5% Lookalike (broad match)
    └── Top 3 winners
```

Use for: Tier 3, scaling with CBO. Requires custom audience seed (email list or pixel converters).

### Pattern 4: Retargeting

```
Campaign
├── Ad Set: Website Visitors (7 days)
│   └── Testimonial/case study creatives
├── Ad Set: Video Viewers (50%+ watched)
│   └── Offer/urgency creatives
└── Ad Set: Form Abandoners
    └── Simplified offer creatives
```

Use for: Separate retargeting campaign alongside prospecting. Lower budget (10-20% of total ad spend). Higher expected CTR and lower CPA than prospecting.

---

## Creative Testing Rules

> **Post-Andromeda (Oct 2025):** The guidance in this section has been updated to reflect Meta's Andromeda algorithm. The pre-Andromeda "max 6 creatives" cap is obsolete. For the full framework including budget → creative volume matrix, image/video split, and refresh cadence, see:
> **`marketing-plugin/references/creative-testing-framework.md`**
>
> The Strategist [CS] reads that framework to derive a `creative_brief` for every campaign automatically.

### Creative Volume by Budget (Summary)

| Daily Budget | Distinct Angles | Images per Angle | Videos per Angle | Format Split |
|---|---|---|---|---|
| $20–50/day | 3–4 | 1 (3:4 Feed) | 0–1 (9:16) | 65% image / 35% video |
| $50–100/day | 4–5 | 1 (3:4 Feed) | 1 (9:16) | 55% image / 45% video |
| $100–300/day | 5–8 | 1–2 (3:4 + 1:1) | 1 (9:16) | 50% / 50% |
| $300–500/day | 8–12 | 2 | 1–2 | 45% image / 55% video |
| $500+/day | 10–20+ | 2+ | 2+ | 40% image / 60% video |

See `creative-testing-framework.md` for the full rationale, Andromeda implications, aspect ratio guide, and refresh cadence.

### Dynamic Creative vs Individual Ads

| Approach | When to Use |
|----------|-------------|
| **Dynamic Creative** | Broad testing phase, want Meta to find best combination of headline/image/CTA |
| **Individual Ads** | Control testing, want to measure specific angle performance, need to track which exact creative wins |

**Recommendation:** Use individual ads for campaigns. This gives precise angle-level performance tracking that feeds into the creative iteration loop.

### Testing Discipline

- Test **one variable per batch**: headline OR image OR CTA, never multiple simultaneously
- Hold audience constant when testing creatives; hold creative constant when testing audiences
- **Nick Shackelford's rule:** test every angle with a static image first (under $100 spend) before investing in video production
- Minimum data for evaluation: 1,000+ impressions, $100–150 spend, 7 days active
- Don't declare a winner before 7 days of data
- Run each test for a minimum of 7 days (14+ days for statistical significance on conversions)

---

## Objective Selection (2025-2026)

Meta deprecated legacy objective names. Using old names (CONVERSIONS, LEAD_GENERATION, BRAND_AWARENESS) returns a **400 error** on new campaigns.

### Objective Mapping

| Legacy Objective (DEPRECATED) | New Objective | Use For |
|-------------------------------|---------------|---------|
| LEAD_GENERATION | `OUTCOME_LEADS` | Landing page leads, lead forms, messenger leads |
| CONVERSIONS, CATALOG_SALES | `OUTCOME_SALES` | Purchases, add to cart, checkout, message-driven sales |
| LINK_CLICKS, TRAFFIC | `OUTCOME_TRAFFIC` | Landing page views, link clicks |
| BRAND_AWARENESS, REACH | `OUTCOME_AWARENESS` | Reach, brand awareness, video views |
| POST_ENGAGEMENT, PAGE_LIKES | `OUTCOME_ENGAGEMENT` | Post engagement, page likes, event responses |

### Optimization Goal Pairing

Each objective requires a compatible `optimization_goal` on the ad set:

| Objective | Recommended optimization_goal | Alternative |
|-----------|-------------------------------|-------------|
| `OUTCOME_LEADS` | `LEAD_GENERATION` | `OFFSITE_CONVERSIONS`, `LINK_CLICKS` |
| `OUTCOME_SALES` | `OFFSITE_CONVERSIONS` | `VALUE` (for ROAS optimization) |
| `OUTCOME_TRAFFIC` | `LANDING_PAGE_VIEWS` | `LINK_CLICKS` |
| `OUTCOME_AWARENESS` | `REACH` | `IMPRESSIONS` |
| `OUTCOME_ENGAGEMENT` | `POST_ENGAGEMENT` | `THRUPLAY` (video) |

### Default

For campaigns (consulting lead generation):
- **Objective:** `OUTCOME_LEADS`
- **Optimization goal:** `LEAD_GENERATION` (if using lead forms) or `OFFSITE_CONVERSIONS` (if using landing page with pixel conversion tracking)
- **Billing event:** `IMPRESSIONS` (standard for all conversion-optimized campaigns)

---

## Special Ad Categories

If the campaign promotes financial products, housing, employment, or social/political issues, a Special Ad Category must be declared. This restricts targeting options.

| Category | Restrictions |
|----------|-------------|
| `CREDIT` / Financial Services | State-level geo only (no ZIP codes), age 18-65+, all genders, no detailed targeting expansion, no lookalikes from Meta data |
| `HOUSING` | Same restrictions as CREDIT |
| `EMPLOYMENT` | Same restrictions as CREDIT |
| `SOCIAL_ISSUES_ELECTIONS_POLITICS` | Same restrictions plus additional disclaimer requirements |

**campaigns are NOT in a special category** (consulting/SaaS services) unless a specific client's product falls into one of these categories. Always verify before campaign creation.

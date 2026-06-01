# Performance Optimization Playbook

Operational reference for evaluating campaign performance, detecting creative fatigue, scaling winners, and retiring losers. Phase-aware — different rules apply at different stages of a campaign's life.

---

## Campaign Phases

Every campaign moves through three phases. **Evaluation rules change by phase** — applying optimization-phase rules to a learning-phase campaign leads to premature kills.

### Phase 1: Learning (Days 1-7 or until 50 optimization events)

**What happens:** Meta's algorithm is exploring — delivery is unstable, CPA fluctuates wildly, daily metrics are not representative.

**What to monitor:**
- Delivery status (is the ad actually serving?)
- Spend pacing (is it spending the daily budget?)
- Ad review status (any rejections?)
- CPM range (sanity check — not a performance metric yet)

**What NOT to do:**
- Don't evaluate CPA or ROAS — they're meaningless during learning
- Don't pause ads based on early CTR or CPC
- Don't change budget, targeting, or bidding — this resets the learning phase
- Don't add or remove creatives from the ad set

**Hard kill criteria (learning phase only):**
- Ad rejected by Meta review → fix and resubmit
- Zero impressions after 48 hours → delivery issue (check targeting, budget, billing)
- CPM > 3x industry average → targeting too narrow or content policy issue

**When learning phase ends:**
- 50 optimization events (conversions for conversion campaigns, link clicks for traffic campaigns) accumulated, OR
- 7 calendar days elapsed, whichever comes first
- Update `performance.phase` to `evaluation` and `performance.phase_start_date` to today

### Phase 2: Evaluation (Days 7-14)

**What happens:** Algorithm is stabilizing. Metrics become directionally reliable but not yet statistically significant.

**Minimum data thresholds before scoring:**

| Metric | Minimum Data Required |
|--------|----------------------|
| CTR | 1,000+ impressions per ad |
| CPC | 50+ clicks per ad |
| CPA | 10+ conversions per ad (50+ preferred) |
| ROAS | 10+ purchases with value data |
| Frequency | 1,000+ reach |

**What to do:**
- Run first formal performance review
- Score ads that meet minimum data thresholds
- Label ads below thresholds as `insufficient_data` — extend review window, don't retire
- Compare against `auto_retire_threshold` from campaign config
- Identify early winner signals (CTR, CPC) even if conversion data is thin

**When evaluation phase ends:**
- 14 calendar days elapsed, OR
- All ads have 50+ conversions, whichever comes first
- Update `performance.phase` to `optimization`

### Phase 3: Optimization (Day 14+)

**What happens:** Algorithm is stable. Full performance scoring is reliable. This is the ongoing management phase.

**What to do:**
- Full scoring: CPA, ROAS, CTR, frequency, trend direction
- Week-over-week trend comparison
- Creative fatigue monitoring
- Budget scaling for winners
- Regular retirement of underperformers
- Fresh creative injection from the 10% innovation budget

---

## Kill Criteria

### Hard Kills (Immediate, Any Phase)

These indicate fundamental problems — don't wait for data accumulation.

| Signal | Threshold | Action |
|--------|-----------|--------|
| Ad rejected | Meta policy violation | Fix creative, resubmit |
| Zero impressions | 48+ hours, no delivery | Check targeting, budget, billing, ad account status |
| CPA > 5x target | After $200+ spend | Pause ad immediately |
| Spend > $500, zero conversions | Any phase | Pause ad, investigate tracking |

### Soft Kills (Phase-Gated)

Only apply after the ad has exited learning phase AND meets minimum data thresholds.

| Signal | Threshold | Source |
|--------|-----------|--------|
| CPA exceeds maximum | CPA > `auto_retire_threshold.max_cpa` | campaign-data.json |
| ROAS below minimum | ROAS < `auto_retire_threshold.min_roas` | campaign-data.json |
| CTR below minimum | CTR < `auto_retire_threshold.min_ctr` | campaign-data.json |
| Declining CTR | CTR down 20%+ for 3 consecutive days | Calculated from insights |
| Spend below minimum | Spend < `auto_retire_threshold.min_spend` | Don't retire — insufficient data |
| Days below minimum | Days < `auto_retire_threshold.min_days` | Don't retire — insufficient data |

### Verdict Assignment

```
if spend < min_spend OR days < min_days:
    verdict = "insufficient_data"
elif CPA > max_cpa (when set):
    verdict = "loser"
elif ROAS < min_roas (when set):
    verdict = "loser"
elif CTR < min_ctr (when set):
    verdict = "loser"
elif in top 25% by ROAS or CTR:
    verdict = "winner"
else:
    verdict = "okay"
```

---

## Creative Fatigue Detection

Creative fatigue occurs when the same audience sees the same ad too many times. Performance degrades even though the targeting and product are sound.

### Fatigue Indicators

| Indicator | Threshold | What It Means |
|-----------|-----------|---------------|
| Frequency > 3.0 | Each person has seen the ad 3+ times on average | Audience is saturated |
| CTR declining 20%+ WoW | Week-over-week CTR drop | People are ignoring the ad |
| CPA increasing 30%+ WoW | Week-over-week CPA rise while spend is stable | Diminishing returns |
| CPM increasing with stable targeting | Rising cost to reach same audience | Competition or fatigue |

### Fatigue vs Market Shift

Before declaring creative fatigue, check:
- Are ALL ads in the campaign fatigued, or just specific ones?
  - All fatigued → likely market/seasonal shift, not creative fatigue
  - Some fatigued → those specific creatives are exhausted
- Did targeting or budget change recently? Changes can cause similar symptoms
- Is there a seasonal factor (holidays, industry events)?

### Fatigue Response

| Severity | Action |
|----------|--------|
| Early fatigue (frequency 3.0-4.0, CTR down 10-20%) | Prepare new creatives, don't pause yet |
| Moderate fatigue (frequency 4.0-5.0, CTR down 20-30%) | Replace 50% of creatives with fresh angles |
| Severe fatigue (frequency 5.0+, CTR down 30%+) | Replace all creatives, consider audience refresh |

**Key principle:** Fatigue means refresh creatives, NOT pause the campaign. The audience still wants the product — they just need a new message.

---

## Budget Reallocation Rules (60-30-10)

When reallocating budget during optimization phase:

| Allocation | Category | Description |
|------------|----------|-------------|
| 60% | Winners | Ads with CPA < target and positive or stable trend |
| 30% | Variations | New creatives riffing on winner patterns (same angle, different hook/visual) |
| 10% | Fresh tests | Completely new angles or audiences — innovation budget |

### Reallocation Cadence

- Reallocate every 7 days (align with `review_cadence_days` in campaign config)
- Don't reallocate more frequently — insufficient data between changes
- Exception: hard kill criteria trigger immediate reallocation

### How to Apply

For ABO campaigns:
1. Calculate total daily budget across all ad sets
2. Allocate 60% to winner ad sets (increase their daily budget)
3. Create new ad set with 30% budget for winner variations
4. Create new ad set with 10% budget for fresh tests
5. Pause loser ad sets

For CBO campaigns:
1. CBO handles winner allocation automatically (the 60%)
2. Add new creatives (variations of winners) to existing winner ad sets (the 30%)
3. Create one new ad set for fresh angle tests (the 10%)
4. Pause losing ad sets or remove losing ads from ad sets

---

## Scaling Protocol

### When to Scale

All conditions must be met:
- Campaign is in optimization phase (day 14+)
- CPA has been below target for 3+ consecutive days
- At least 50 conversions accumulated
- Frequency is below 3.0 (audience not yet saturated)

### Vertical Scaling (Increase Budget)

1. Increase budget by **10-20% per adjustment** (never more)
2. Wait **48-72 hours** between increases
3. Monitor CPA for 48h after each increase
4. If CPA spikes >30% after increase → revert to previous budget, wait 72h, try a smaller increase
5. Maximum recommended scaling velocity: 2x budget in 2 weeks

### Horizontal Scaling (Expand Audience)

1. Duplicate winning ad set to new audience segment (e.g., broader lookalike, new geo, new age range)
2. Keep original ad set running — don't modify it
3. Test new audience segment at Tier 1 budget ($20-50/day)
4. Graduate to higher budget only if CPA matches or beats original

### Scaling Limits

- Stop scaling when frequency approaches 3.0 in any ad set
- Stop scaling when CPA rises to within 20% of target (diminishing returns)
- Creative lifespan at scale: typically 4-6 weeks before fatigue
- Plan creative refresh pipeline before scaling — you'll need new creatives within 2-4 weeks

---

## Performance Review Cadence

| Period | Review Type | Focus |
|--------|-------------|-------|
| Days 1-7 | Daily monitoring | Delivery status, spend pacing, ad rejections only |
| Days 7-14 | First formal review | CTR, CPC, early conversion signals, insufficient data flags |
| Day 14+ | Weekly reviews | Full scoring (CPA, ROAS, CTR, frequency, trends), retirement decisions |
| Emergency | Triggered by anomaly | Spend pacing 2x daily budget, zero conversions for 48h, ad rejection |

### Review Process (Weekly, Optimization Phase)

1. Pull latest data: `Campaign Collector [PM]`
2. Run Performance Analyst for metrics summary
3. Run Campaign Planner [PR] for angle-level scoring
4. Approve retirements → Campaign Launcher [RA]
5. Plan next creative batch based on winner patterns
6. Generate new creatives → Creative Generator [BA] + [GI] + [GV]
7. Upload and deploy → Campaign Launcher [UC] + [MC]

---

## Winner Pattern Extraction

When an ad is classified as a winner, capture these attributes for the next creative iteration:

### What to Capture

| Attribute | Where It Goes |
|-----------|---------------|
| Ad framework (PAS, AIDA, BAB, etc.) | `intelligence.key_themes` in campaign-data.json |
| Hook type (question, stat, pain point, curiosity) | `intelligence.key_themes` |
| Visual style (lifestyle, text-heavy, talking head, motion graphic) | `intelligence.key_themes` |
| CTA type (LEARN_MORE, SIGN_UP, BOOK_NOW) | `creatives.landing_page_copy.cta_text` |
| Audience segment that converted best | `audience` refinement |
| Copy length (short vs long primary text) | Creative brief notes |

### How to Use Winner Patterns

Feed into the next creative batch:
- **2 variations of each winner**: same angle, different hook or visual treatment
- **1-2 completely fresh angles**: avoid creative tunnel vision
- Store winner angle IDs in `intelligence.own_winner_angle_ids` for Creative Generator to reference
- Update `performance.iteration_count` to track which iteration produced which winners

### Pattern Anti-Patterns

- Don't over-optimize on one angle — creative diversity prevents audience fatigue
- Don't copy winners verbatim — Meta penalizes identical creatives across ad sets
- Don't ignore losers entirely — sometimes a loser angle works with different visuals or hook
- Winners have a shelf life (4-6 weeks at scale) — plan the next batch before fatigue hits

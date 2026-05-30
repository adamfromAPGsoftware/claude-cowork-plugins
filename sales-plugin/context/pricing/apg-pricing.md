# APG Pricing

> Central pricing reference loaded by all APG agents. Single source of truth for all cost calculations.
> Update this file when pricing changes — all agents and skills inherit automatically.
> All prices are AUD ex GST unless stated otherwise.

## Phase 1 — Operational Audit Pricing (Dynamic by Company Revenue)

The audit price scales with company revenue. Every audit fee is credited 100% toward Phase 2 spend.
If the audit does not identify monthly operational savings equal to or greater than the audit fee, the client pays nothing.

| Annual Revenue | Audit Price (AUD ex GST) | Rationale |
|----------------|--------------------------|-----------|
| Under $500K | $5,000 | Early-stage operator — focused, fast, high-impact audit |
| $500K–$1M | $7,000 | SMB sweet spot — ICP core, multi-process audit |
| $1M–$2M | $10,000 | Growing SME — multi-department, meaningful waste at stake |
| $2M–$10M | $20,000 | Mid-market — org-wide audit, multiple process owners |
| $10M+ | $30,000 | Enterprise-adjacent — multi-site, multi-stakeholder |

**Qualification note:** Determine company revenue early in the discovery call — it sets the audit investment and the appropriate Phase 2 tier expectation. For the $500K–$1M bracket ($7,000), Mid-ticket plugins ($12K–$25K total) are the default Phase 2 recommendation. Revenue is a better proxy for audit scope than staff count, as it reflects the value at stake and the client's capacity to invest in transformation.

---

## Audit Unit Economics (Target: 40% Net Margin)

Target margin is 40% (30% base + 10% risk buffer). This table shows the cost breakdown per audit tier and the commission/consultant spend that still lands at target margin. Commission rate is a placeholder — agree with the Sales Lead before execution.

### Hour caps per tier

Hours are hard-capped in proposals and contracts. Two components: **meeting hours** (live sessions with client) and **consulting hours** (extraction, research, deliverable build, review).

| Revenue Tier | Audit Price | Meeting Hrs | Consulting Hrs | Total Hrs Cap |
|--------------|-------------|-------------|----------------|---------------|
| Under $500K | $5,000 | 2 | 6 | 8 |
| $500K–$1M | $7,000 | 3 | 10 | 13 |
| $1M–$2M | $10,000 | 6 | 15 | 21 |
| $2M–$10M | $20,000 | 10 | 25 | 35 |
| $10M+ | $30,000 | 14 | 40 | 54 |

Meeting hours = discovery call + audit sessions. Consulting hours = post-session extraction, agent runs, deliverable review, and client Q&A. Hours are worked by the AI Consultant (and Adam until consultant is hired). Any work beyond the cap requires a change request.

### Cost breakdown per audit at 40% margin target

AI Consultant compensation model: lower base ($60K–$80K AU) plus heavy commission on engagements delivered and post-audit conversions. Effective internal rate estimated at **$55–$65/hr** when base + commission is amortised across billable hours (commission rewards throughput, not just time). Commission structure to be confirmed before first hire. the Sales Lead's commission rate marked as `[C%]` — to be agreed. Acquisition cost per closed deal marked as `[ACQ]` — calculated monthly from Meta spend ÷ deals closed (see below).

| Revenue Tier | Price | AI Consultant Cost | Commission [C%] | Acquisition [ACQ] | Available for overhead + profit | At 40% margin, max total costs |
|--------------|-------|--------------------|-----------------|-------------------|---------------------------------|-------------------------------|
| Under $500K | $5,000 | $480 (8 hrs × $60) | $750 (15%) | [ACQ] | $5,000 − $480 − $750 − [ACQ] | $3,000 |
| $500K–$1M | $7,000 | $780 (13 hrs × $60) | $1,050 (15%) | [ACQ] | $7,000 − $780 − $1,050 − [ACQ] | $4,200 |
| $1M–$2M | $10,000 | $1,260 (21 hrs × $60) | $1,500 (15%) | [ACQ] | $10,000 − $1,260 − $1,500 − [ACQ] | $6,000 |
| $2M–$10M | $20,000 | $2,100 (35 hrs × $60) | $3,000 (15%) | [ACQ] | $20,000 − $2,100 − $3,000 − [ACQ] | $12,000 |
| $10M+ | $30,000 | $3,240 (54 hrs × $60) | $4,500 (15%) | [ACQ] | $30,000 − $3,240 − $4,500 − [ACQ] | $18,000 |

**Commission sensitivity** — margin at each rate (excluding acquisition cost):

| Revenue Tier | Price | At 10% commission | At 15% commission | At 20% commission |
|--------------|-------|-------------------|-------------------|-------------------|
| Under $500K | $5,000 | 68% gross | 62.5% gross | 57% gross |
| $500K–$1M | $7,000 | 70% gross | 65% gross | 60% gross |
| $1M–$2M | $10,000 | 68% gross | 64% gross | 60% gross |
| $2M–$10M | $20,000 | 69% gross | 62% gross | 56% gross |
| $10M+ | $30,000 | 68% gross | 61% gross | 54% gross |

Gross margin here = (Price − AI Consultant cost − Commission) ÷ Price. Acquisition cost and overhead come out of this to reach net margin. Target net = 40%, so acquisition + overhead must stay within (gross% − 40%).

---

## Acquisition Economics (Meta Ads)

Track monthly. These figures feed directly into the cost breakdown above as `[ACQ]`.

| Metric | Formula | Current (update monthly) |
|--------|---------|--------------------------|
| Monthly Meta spend | Pull from Airwallex — FACEBK / METAPAY transactions | ~$1,500–$2,500/mo AUD (est. — verify from Airwallex) |
| Leads generated (Meta) | CRM leads with source = Meta in month | [update monthly] |
| Cost per lead (CPL) | Monthly Meta spend ÷ Meta leads | [CPL] |
| Close rate | Won ÷ (Won + Lost) | 59% (10W/7L historical) |
| Cost per closed deal | Monthly Meta spend ÷ deals closed from Meta | [ACQ] |
| Revenue from Meta deals | Sum of deal values closed from Meta leads | [update monthly] |
| Meta ROAS | Revenue from Meta deals ÷ monthly Meta spend | [ROAS] |
| Monthly KPI target | Minimum $40,000/month new deals closed (all sources) | Owner: the Sales Lead |

**How to calculate [ACQ]:** Take the last full month's Meta spend from Airwallex and divide by the number of audits closed that month where the lead source was Meta. This is the number that fills `[ACQ]` in the cost breakdown table above.

**Health check:** If (AI Consultant cost + Commission + ACQ) exceeds 60% of the audit price on any tier, margin is below 40% on that tier. Review pricing or acquisition spend.

---

---

## Post-Audit Conversion Offer — First Plugin at $1,000

To drive immediate post-audit conversion, APG offers the first Cowork plugin at $1,000 (heavily discounted from the standard $3,000–$8,000 range) if the client kicks off within 30 days of audit completion.

- **What it delivers:** the single highest-ROI quick-win initiative identified in the AI Blueprint — scoped and delivered as a working Cowork plugin
- **Who owns it:** Adam + AI Consultant (the Sales Lead not involved post-close). The AI Consultant drafts the SOW, Adam reviews, full team verifies before client sees it
- **Why:** gets the client into the delivery relationship before committing to a full bundle. Proof of value before the $12K–$25K conversation
- **Credit:** the $1,000 is credited toward the first full-price plugin bundle if the client upgrades within 90 days

---

## Product Tiers (Client-Facing Offers)

The three service tiers presented in audit deliverables. See `apg-audit-plugin/skills/4-improvement-researcher/references/apg-service-tiers.md` for full descriptions, classification logic, and presentation rules.

**Deliverable framing:** Audit deliverables show pricing as indicative ranges to guide discussion, not binding quotes. Fixed per-sprint dollar figures are not shown in client-facing HTML. The strategic-approaches page shows value stats (annual savings, payback period) alongside the sprint count and indicative range. Actual sprint pricing is confirmed in the follow-up conversation.

| Tier | Client-Facing Name | Price | Format |
|------|--------------------|-------|--------|
| Low | Starter Plugin | $3,000–$8,000 AUD (one plugin, per complexity) | One plugin · ~1 week to first version · 2–4 weeks to production · 4-week ROI guarantee |
| Mid | Done-For-You AI Systems (Cowork Plugins) | $3,000–$8,000 per plugin (indicative) | Per-plugin, training included |
| High | Custom Platform + AI Systems | $60,000–$80,000+ (Growth sprints) | Sprint-based, 2-week sprints |

**Add-on — AI OS Education Programme:** $5,000 AUD standalone (unlimited staff). Included free with any plugin bundle ≥ $15,000. Available as a $2,500 add-on for bundles < $15,000. Can also be sold standalone to clients who want education without plugin builds.

**Mid-ticket plugin complexity pricing:**

| Complexity | Connections | Indicative Price |
|-----------|-------------|-----------------|
| Simple | 1–2 tool connections | $3,000–$4,500 |
| Standard | 2–3 connections, API wrapper needed | $4,500–$6,500 |
| Complex | 3+ connections, custom API logic | $6,500–$8,000 |

**Education value-stack:**
- Any plugin engagement ≥ $15,000: Education Programme included free (valued $5,000 — Hormozi value stack)
- Any plugin engagement < $15,000: Education Programme available as $2,500 add-on

---

## Agency Charge-Out Rate

Fixed blended rate for all client-facing work. Includes agency profit margin.

| Rate Type | AUD/hr (ex GST) |
|-----------|-----------------|
| Agency charge-out (all work) | $150 |

This single rate is used for package tiers, sprint pricing, and ad-hoc work. Clients see $150/hr regardless of whether the work is dev or PM.

## Package Tiers (One-Off Engagements)

For automations, tool configurations, Cowork training, and small contract work.

| Tier | Client Price (AUD ex GST) | Billable Hours | Use Case |
|------|--------------------------|----------------|----------|
| Micro | $1,800 | ~12 | n8n workflow, Supabase Edge Function, single Cowork training use case, tool config |
| Standard | $3,800 | ~25 | Single integration, moderate custom work, form builder, 2-3 Cowork training use cases |
| Complex | $6,500 | ~43 | Multi-tool integration, custom module, data migration, full Cowork training programme |

**Notes:**
- Micro tier typically covers: n8n automation, Cowork + MCP training for a single use case, Supabase Edge Function, tool configuration. Not Zapier/Make — prefer n8n or Cowork.
- Hours are approximate — some engagements run slightly over/under. Fixed price to the client regardless.

## Sprint-Based Pricing (Custom Builds & Large Features)

For platform builds, major feature development, and multi-sprint engagements.

| Sprint Type | Client Price (AUD ex GST) | Billable Hours | Duration | Use Case |
|-------------|--------------------------|----------------|----------|----------|
| Basic | $7,500 | ~50 | 2 weeks | Smaller feature builds, incremental additions, part-time effort |
| Growth | $15,000 | ~100 | 2 weeks | Main sprint type — feature builds, custom modules, platform delivery |

- Typical engagement: 3-10 Growth sprints ($45,000-$150,000)
- 90-day ROI guarantee covering up to 3 sprints
- Sprint hours calculated at $150/hr agency charge-out

## Client Infrastructure (Paid Directly by Client)

Clients pay their own hosting and infrastructure costs directly to vendors. APG does not mark up infrastructure.

| Service | Typical Monthly (AUD) | Notes |
|---------|----------------------|-------|
| Vercel (hosting) | $0-30 | Free tier usually sufficient for small-medium apps |
| Supabase (database) | $0-25 | Free tier covers most small apps, Pro at $25/mo |
| Email service (Resend) | $0-20 | Free tier covers low volume |
| AI services (OpenAI/Claude API) | $5-50 | Usage-based, varies by feature set |
| Twilio (SMS/Voice) | $5-30 | Usage-based |
| n8n Cloud | $0-30 | For hosted automation workflows |
| Domain + DNS | $15-30/yr | Annual, not monthly |

**Typical total infrastructure cost:** $30-100/mo for a standard custom app. Client manages vendor accounts directly.

## Maintenance & Support Retainers

Tiered by client headcount. Client pays the retainer on top of their own infrastructure costs.

| Client Headcount | Monthly Retainer (AUD ex GST) | Includes |
|------------------|------------------------------|----------|
| <10 staff | $200 | Security monitoring, vulnerability alerts, uptime checks. No code changes — issues flagged to client, ad-hoc work billed at $150/hr |
| 10-20 staff (>$500k rev) | $500 | Above + minor bug fixes, dependency updates, security patches |
| 20-50 staff | $1,000 | Above + feature tweaks, priority response, quarterly review |
| 50-100 staff | $2,000 | Above + dedicated support hours, monthly review, proactive optimisation |
| 100+ staff | $5,000 | Above + SLA, dedicated account management, strategic planning |

**Key principle:** The $200/mo tier is hands-off monitoring. We detect issues and notify the client. Any changes are billed at the $150/hr agency rate. Higher tiers include progressively more hands-on work within the retainer.

## Internal Rates (Not Shown to Client)

Used for internal cost tracking, margin analysis, and effort estimation. Never shown to clients — they see the $150/hr agency charge-out rate.

| Role | Internal Cost (AUD/hr) |
|------|----------------------|
| Developer | $115 |
| Project Manager | $150 |

**Margin calculation:** Agency charges $150/hr. Dev cost is $115/hr = ~23% margin on dev time. PM cost is $150/hr = breakeven on PM time. Blended margin depends on dev/PM mix — typical 70/30 dev/PM split yields ~16% blended margin before overheads.

## Tier Assignment Heuristic

Used by analyst agents to assign `suggested_tier` on `roi_items[]`. Based on estimated billable hours × $150/hr:

| Estimated Billable Hours | Suggested Tier |
|--------------------------|----------------|
| 1-12 | micro |
| 13-25 | standard |
| 26-43 | complex |
| 44+ | sprint |

## Maintenance Retainer Assignment Heuristic

Used by analyst agents to estimate the ongoing support retainer for a client:

| Client `company_size` | Suggested Retainer |
|-----------------------|-------------------|
| <10 headcount | $200/mo |
| 10-20 headcount | $500/mo |
| 20-50 headcount | $1,000/mo |
| 50-100 headcount | $2,000/mo |
| 100+ headcount | $5,000/mo |

## Post-Audit Roadmap (Client-Facing Framing)

How the "What happens after" page in the follow-up proposal presents post-audit delivery. **Five build paths, shown in order**, each with an indicative range (not a binding quote — exact scope confirmed before any build):

Client-facing proposal ranges below (these may bundle scoping + delivery; see Product Tiers above for per-unit internal pricing). The proposal shows the **effective price after the 43.5% R&D refund** under each eligible line.

| # | Path | Indicative (AUD ex GST) | Effective after 43.5% R&D | Notes |
|---|------|-------------------------|----------------------------|-------|
| 1 | Plugins | $6,000–$20,000 per plugin | ~$3,390–$11,300 | Cowork plugins (Starter / Done-For-You). R&D-eligible. |
| 2 | Automations | $2,000–$10,000 per automation | ~$1,130–$5,650 | n8n / API automations. R&D-eligible when custom. |
| 3 | Data migration | Scoped per project | — | Source-dependent. Generally **NOT** R&D-eligible (routine, not experimental). |
| 4 | Workshops & training | Custom — on-site training | — | On-site delivery / AI OS Education Programme. **NOT** R&D-eligible (services, not software dev). |
| 5 | Custom builds | $20,000–$150,000 | ~$11,300–$84,750 | Sprint-based (3–10 Growth sprints). **ROI-gated** — only proceed when ROI is clearly positive. R&D-eligible. |

**Typical first engagement:** a plugin or two plus a handful of automations, expanding as each proves out.

**ROI / payback message:** "If it won't pay for itself, we don't build it." Every build is scoped to return its cost within **12 months — often inside 3–6**. This is the strong-case anchor for the page and on calls.

**R&D framing:** plugins, automations and custom builds are custom software → R&D-eligible (see below). Data migration and training generally are **not** — never imply they are.

---

## R&D Tax Incentive

Australian businesses with aggregated turnover under $20M may claim a **refundable R&D tax offset** on eligible custom software development costs. The offset equals the company tax rate plus an 18.5% premium — **43.5% for most businesses** (25% company tax rate) and **up to 48.5%** for companies on the 30% company tax rate. For companies in a tax-loss position it is paid back as cash. This applies to **both the custom platform and Cowork plugin builds** — any engagement where APG writes custom code (MCP wrappers, integration logic, plugin architecture) qualifies as R&D expenditure for the client. **The audit fee itself is consulting, not R&D — only the build work qualifies.**

> Headline figure for sales materials: "up to 48.5% back." Effective-cost tables use the conservative 43.5% rate (below).

**Effective cost after R&D offset (43.5% refunded as cash or tax reduction):**

| Engagement | Quoted Price | Effective Cost After 43.5% R&D |
|------------|-------------|--------------------------------|
| Plugin & automation bundle | $6,000 | ~$3,390 |
| Larger system | $20,000 | ~$11,300 |
| Custom platform | $150,000 | ~$84,750 |
| Single plugin | $3,000–$8,000 | ~$1,695–$4,520 |
| Growth sprint | $15,000 | ~$8,475 |

**What qualifies:** Custom software development where the client is engaged in experimental or innovative technical work — building MCP integrations, novel AI workflows, or bespoke automation logic that didn't previously exist. Standard off-the-shelf configuration does not qualify; custom code does.

**Qualification criteria (the "few criteria" to list on calls):**
- Australian company (incorporated or with a permanent establishment).
- Aggregated turnover under $20M for the refundable offset (≥$20M still gets a non-refundable offset).
- At least $20,000 of eligible R&D spend in the income year.
- Genuine technical work — building new automation, AI, or integration logic with a degree of technical uncertainty. Off-the-shelf configuration does not qualify; custom code does.
- Activities registered with AusIndustry before claiming (jointly administered with the ATO).

APG can refer clients to a registered R&D tax consultant (LOE-based engagement) to assess and claim.

**Upcoming changes (announced 2026–27 Federal Budget, effective 1 July 2028):** the refundable-offset turnover threshold rises from $20M to $50M, the minimum spend rises from $20K to $50K, the offset on *core* R&D activities increases (~6.5%), supporting activities are removed, and the refundable offset is limited to a company's first 10 years. Current rules (above) apply until then.

**How to present:** Always show both the full price and the effective post-R&D price in deliverables. Frame as: "Quoted investment: $X. If your business qualifies for the R&D Tax Incentive, effective cost after the ~43.5% offset: ~$Y." Lead with "up to 48.5% back" verbally, but base written effective-cost figures on 43.5% (conservative). Never guarantee eligibility — this is not tax advice; always recommend the client verify with their accountant or a registered R&D specialist.

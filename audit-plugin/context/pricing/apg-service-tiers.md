# APG Service Tiers — Cowork Plugin Delivery Model

> Loaded by RI (Stage 2e) when classifying each proposed change and generating the service tier recommendation for the client deliverable.
> This file supersedes the standalone Cowork training framing. Claude Cowork plugins are now the **primary delivery vehicle** for mid-ticket work.

---

## The Three-Tier Offer

Every audit client is presented with three service options. The improvement researcher's job is to populate each tier with client-specific ROI data from the audit, then present all three clearly — leading with the mid-ticket recommendation in most cases.

---

### Low Ticket — Starter Plugin ("Start Here")

**Client-facing name:** Starter Plugin
**Price:** $3,000–$8,000 AUD (one plugin, priced per complexity — see plugin pricing logic below)
**Format:** One bespoke Cowork plugin built around the client's single highest-ROI workflow

**What's included:**
- APG builds one custom Cowork plugin connected to the client's existing tools
- First version delivered in approximately 1 week; production-ready in 2–4 weeks
- Staff walkthrough and usage training for that plugin
- **4-week ROI guarantee — full refund if no measurable ROI at the 4-week mark**
- 100% of the investment credited toward a plugin bundle if the client upgrades

**Buyer framing:**
> "Start with one workflow. We'll have it running inside a week. If you don't see the value within 4 weeks, we give you every dollar back. No risk. And if your business qualifies for the R&D Tax Incentive, your effective investment could be as low as $1,700."

**Buyer mindset:** "Prove it works before I commit to more."

**When to recommend as primary:** Client wants to test the delivery model before committing to a bundle; price-sensitive; or needs a tangible result quickly to get internal buy-in.

**Bundle rule:** 100% credited toward any plugin bundle if the client upgrades. No discount on the single plugin itself — the guarantee is the value proposition.

---

### Mid Ticket — Done-For-You AI Systems (Cowork Plugins)

**Client-facing name:** Done-For-You AI Systems
**Price:** $3,000–$8,000 AUD per plugin (indicative range — see pricing logic below)
**Typical engagement:** 3–6 plugins, $12,000–$25,000 total.

**What's included per plugin:**
- APG builds a bespoke Cowork plugin for one specific operation
- Connected to the client's existing tools (Google Sheets, HubSpot, Xero, Gmail, etc. via MCP)
- Tested with real data
- Training session included — team learns to use it and make minor adjustments
- The client's existing data stays where it is — the plugin adds a Claude interface on top

**Buyer framing:**
> "You tell us what's eating your team's time — we build the AI system that handles it. Your team still runs it; they just do it through Claude instead of manually. You don't need to change your tools or move your data. We connect Claude to what you already have."

**Buyer mindset:** "I've seen enough. I want specific processes fixed. Show me what you're building."

**This is the primary recommended tier for most audit clients.** The audit has already documented their highest-cost manual workflows — those become the plugin list.

**Key differentiator vs automation tools (n8n/Make/Zapier):**
- The client's staff stays in the loop and in control — this is not a black-box automation
- Process changes don't require a developer — the team updates their Claude instructions
- Deploys in days, not weeks
- No ongoing automation hosting costs

**What Cowork plugins replace:**
- n8n / Make.com / Zapier workflows that are human-triggered (not fully autonomous)
- Manual processes where the person is the coordination layer across multiple tools
- SaaS tools being used primarily as an interface layer over data that could live in Sheets

**What Cowork plugins do NOT replace:**
- Fully autonomous background automations (scheduled jobs, webhooks, event-driven flows with no human in the loop)
- Compliance-critical automated processes (payroll calculations, NDIS claiming)
- High-volume batch processing (thousands of records per run)

---

### High Ticket — Custom Platform + Cowork

**Client-facing name:** Custom Platform + AI Systems
**Price:** $60,000–$100,000 AUD (Growth sprints × $15,000, typically 4–7 sprints for core platform)
**Format:** Sprint-based delivery, 2-week sprints, features ship every sprint

**What's included:**
- Full custom-built platform consolidating the client's data from their fragmented tool stack into one unified system
- Built on APG's production-ready Next.js / Supabase template — not starting from scratch
- Cowork plugins built on top — same as mid-ticket, but operating on unified data
- Client owns the platform and all their data
- No per-user SaaS fees at any headcount
- Ongoing maintenance retainer (see `apg-pricing.md`)

**Buyer framing:**
> "If you're sick of your data being in 10 different places, and you want one system your whole team runs through AI, this is the full overhaul. We replace your fragmented tool stack with one custom platform, and your team operates it through Claude."

**Buyer mindset:** "I want a full overhaul. I want one system. I'm ready to invest properly."

**When to recommend:** Client has data in 5+ disconnected tools, high operational complexity, strong ROI case, or has explicitly said they want to replace their current stack.

**Note:** High-ticket is genuinely resource-intensive for APG. It's reserved for clients with clear complexity and budget. Do not push clients toward high-ticket unless the audit data clearly supports it.

---

---

### Education Programme — Add-On (Not a Tier)

**Client-facing name:** AI OS Education Programme
**Price:** $5,000 AUD standalone (unlimited staff access)
**Format:** Self-paced, 40 hours of modules, 6 weeks

**What's included:**
- Full access for all staff
- Each staff member builds and configures their own Claude workspace — custom instructions for their role, personal automations, Cowork connected to their tools
- Completion = a functioning AI OS per team member, not just a certificate

**Buyer framing:**
> "Want your whole team working AI-native — not just the workflows we build for you? This teaches them to build and run their own Claude tools across every role. This is the new Excel: staff who are AI-native are 40–60% more efficient at any task they do."

**When to present:** Always stack it as a bonus inside the mid-ticket offer. On the Starter Plugin card, mention it in one line as an option available separately or free with any bundle. For clients who want education only without committing to plugin builds, it can be sold standalone.

**Bundle value-stack:** Always list the Education Programme on the mid-ticket card as *"Valued $5,000 — INCLUDED FREE"* for spend ≥ $15K, or *"Available as a $2,500 add-on"* for spend < $15K. This is Hormozi-style stacking: the education is presented as a bonus that increases perceived value without raising the price.

---

## Routing Logic

| Signal in Audit Data | Recommended Tier |
|---------------------|-----------------|
| Wants to test the delivery model before committing; price-sensitive | Low ticket (Starter Plugin) |
| 1–6 high-time-cost manual workflows, tools in Google Sheets / standard MCP tools | **Mid ticket (primary)** |
| Data in 5+ disconnected tools, 6+ proposed changes, high headcount | High ticket |
| Mid-ticket plugin spend ≥ $15,000 | Mid ticket + Education Programme free (value-stacked bonus) |
| Mid-ticket plugin spend < $15,000 | Education Programme as $2,500 add-on |
| Any combination | Present all three, lead with mid-ticket recommendation |

**Default posture:** Lead with mid-ticket. Present all three tiers. Let the client self-select. The deliverable is a menu they can annotate — not a proposal they accept or reject in full.

---

## Plugin Classification Framework

Use this framework during RI Stage 2e to determine whether each proposed change qualifies as a Cowork plugin opportunity.

### The Human Acceleration Test

A workflow qualifies as a **plugin candidate** when:
> A human doing this task through Claude would be **5x or more faster** than doing it manually today.

This is NOT "can this be automated?" (that routes to n8n/Make/Zapier). It is: "would a human using Claude to do this be dramatically faster?" The human stays in the loop — Claude accelerates them.

### Input / Output Model

For every proposed change, extract:

1. **Inputs** — what data does the workflow need, and where does it live?
   - Is it in Google Sheets, HubSpot, Xero, Gmail, a calendar, a CSV?
   - Is the data accessible via MCP or standard API?
   - How many tool connections are required?

2. **Output** — what does the workflow produce?
   - A schedule, a quote, a text message, a report, a drafted email, a set of calendar events?
   - Is this output definable and repeatable?

3. **Process** — what does the human currently do between input and output?
   - The audit has already documented this. That documentation becomes the Claude instructions.
   - If the audit has captured the process in detail, plugin viability is high.

**If inputs are accessible via MCP/API AND the output is definable → plugin candidate.**

### Positive Signals (Plugin Candidate)

- Human-triggered ("I need to build next week's schedule")
- Involves 1–3 existing tools the client already uses
- Produces a repeatable, definable output
- Currently takes 1+ hours and happens daily or weekly
- Data lives in Google Sheets, HubSpot, Xero, Gmail, Notion, or any MCP-supported tool
- Client currently bounces between 2–4 tools to complete the workflow (tool consolidation opportunity)
- Workflow involves judgment, context, or exceptions — Claude handles this better than rigid automation

### Negative Signals (Not a Plugin Candidate)

- Must run autonomously 24/7 with no human in the loop (→ automation build instead)
- Compliance-critical automated process (payroll, NDIS claiming) — needs certified software
- High-volume batch processing (hundreds or thousands of records per run)
- No one on the team would interact with it — it must be fully hands-off

### Excel / Google Sheets — Positive Signal, Not a Problem

When the audit shows a client using Excel/Sheets for a complex workflow:
- **Do NOT flag this as "needs a proper SaaS tool"**
- **DO flag it as a strong plugin candidate** — the data is already structured, accessible via Sheets MCP, no migration needed
- Claude can also generate visual outputs (formatted schedules, summary tables, dashboards) directly inside the plugin — the client may never need a new tool

### Sequential Workflow Bundling

When two workflows feed into each other manually (the output of one becomes the input of the next), classify them as **one plugin**, not two. The plugin spans the whole chain. This increases the combined time saving and the price point.

### Dual Entry — Run Both Passes

**Pass 1 — Pain First:** Start from the highest-scoring pain points and waste items (already in audit data). Which are human-triggered, involve existing tools, produce a repeatable output?

**Pass 2 — Output First:** Start from the key outputs this business produces that drive revenue or client delivery (quotes, schedules, invoices, reports, communications). Work backwards — what inputs feed those outputs, and where is the manual friction?

Workflows appearing in **both passes** = highest-priority plugin candidates.

---

## Plugin Complexity Tiers and Pricing

### Complexity Classification

| Tier | Criteria | Indicative Price | Effective Cost After R&D Offset |
|------|---------|-----------------|--------------------------------|
| **Simple** | 1–2 tool connections; data in Google Sheets or standard MCP tool; straightforward input/output | $3,000–$4,500 | ~$1,695–$2,543 |
| **Standard** | 2–3 tool connections; at least one API wrapper or custom data handling needed | $4,500–$6,500 | ~$2,543–$3,673 |
| **Complex** | 3+ tool connections; custom API wrapper required; multi-step process with significant logic | $6,500–$8,000 | ~$3,673–$4,520 |

**Floor:** $3,000 AUD per plugin — no exceptions.

**R&D Tax Incentive:** Plugin builds involve custom software development (MCP wrappers, integration logic, AI workflow architecture) and qualify for the 43.5% R&D tax offset on the same basis as custom platform builds. Always show both the full price and the effective post-R&D price in deliverables. See `apg-pricing.md` R&D section for full guidance on eligibility, presentation language, and referral process.

### Price Range Calculation

Generate a price range using two variables:

1. **Connection complexity** → sets the base range from the table above
2. **Annual value of time saved** → if ≥ $50,000/yr saved, push toward the upper end of the range

Formula for time savings (from audit waste data):
```
annual_saving_aud = hours_saved_per_week × hourly_rate_aud × 52
```

If `annual_saving_aud` > $50,000 → use upper bound of complexity range
If `annual_saving_aud` $20,000–$50,000 → use mid-range
If `annual_saving_aud` < $20,000 → use lower bound of complexity range

### Output Format

Always present as a **range**, never a fixed price. Accompany with:
> "Indicative pricing — once you've identified which plugins you want, we scope and price accurately before any commitment."

The range is not the proposal. It's enough for the client to understand the order of magnitude and decide if they want to scope further.

**APG human review:** All plugin prices are reviewed and adjusted by APG before the deliverable is presented. The skill generates ranges; the human finalises. Numbers are editable in the deliverable.

---

## Client-Facing Presentation Rules

### What to Show

For each plugin candidate, generate a **plugin card** containing:
- **Workflow name** — what is this plugin for? (e.g., "Scheduling & Staff SMS")
- **What it does** — one sentence: inputs → process → output
- **Tools connected** — which of their existing tools it connects to
- **Simplification metric** — "Currently: [N] tools, [X hrs/day] → After: 1 conversation with Claude, [Y min]"
- **Time saved** — from audit waste data
- **Annual value** — `hours_saved × rate × 52`
- **Indicative price range** — from complexity calculation above, shown as: "$X,000–$Y,000 (or ~$A,000–$B,000 after R&D tax offset)"
- **Payback period** — `price_range_midpoint ÷ annual_value × 12` months (calculate on the post-R&D effective cost for the most compelling payback figure)

### What NOT to Show

- Do not use the words "plugin", "MCP", "API wrapper" in client-facing content
- Do not explain the technical architecture — show the outcome
- Do not show a fixed price — always a range
- Do not present SaaS tool alternatives for workflows that qualify as plugin candidates

### ROI-First Ordering

Every tier must show the client their **cost of inaction** before showing price:
1. Here's what this workflow is costing you annually (from audit data)
2. Here's what changes with this plugin (time, tools, simplification)
3. Here's the indicative investment — full price, then effective cost after 43.5% R&D tax offset
4. Here's the payback period (calculated on the post-R&D effective cost)

---

## SaaS Research Rules

**Previous default:** RI researched SaaS tools for every proposed change.

**New rule:** SaaS research is **conditional**.

| Workflow Classification | SaaS Research |
|------------------------|--------------|
| Plugin candidate (`plugin_candidate: true`) | **Skip SaaS research** — present plugin option only |
| Not plugin candidate, compliance-critical | Research SaaS — certified tool required |
| Not plugin candidate, high-ticket scope | Research SaaS — part of strategic approaches |
| Not plugin candidate, standalone automation | Research SaaS + automation tools |

**Rationale:** Presenting SaaS alternatives alongside a plugin recommendation confuses the client and dilutes the offer. When a plugin solves the problem using tools they already have, a SaaS comparison is noise.

**Exception:** If the client explicitly asked for a SaaS recommendation for a specific workflow, include it — but also show the plugin option.

---

## Plugin Architecture — Claude Skill + Data Layer + Artifacts

Every Cowork plugin follows the same three-layer pattern. Understanding this helps classify changes and write accurate plugin cards.

### Three Layers

| Layer | What it is | Examples |
|-------|-----------|---------|
| **Data layer** | Where the workflow's data lives | Google Sheets, Xero, HubSpot, ShiftCare, Gmail |
| **Claude skill** | The instructions + process logic the human runs through Claude | Custom SKILL.md with the workflow steps, decision rules, and MCP connections |
| **Visualization** | On-demand outputs Claude generates from the data | Claude Artifacts — dashboards, kanban boards, formatted reports, schedules |

### Data Layer Decision Rule

| Client's data situation | Recommended data layer |
|------------------------|----------------------|
| Data already in an existing SaaS (Xero for invoices, HubSpot for leads, ShiftCare for rosters, etc.) | **Connect Claude to existing SaaS via MCP** — no migration, no new tool |
| Data is net-new or currently unstructured (paper, email threads, WhatsApp) | **Google Sheets** — structured, accessible via Sheets MCP, no new licensing cost |
| Data requires relational integrity or compliance-level audit trail (rare) | **Custom database** — only in high-ticket custom platform scope |

**Default:** Sheets for net-new data. If it's already in a SaaS they use, connect to that instead.

### Visualization via Claude Artifacts

Plugins do not require a separate hosted UI. Claude Artifacts generate dashboards, kanban boards, pipeline views, and reports on demand when the human asks for them. This means:
- No separate frontend build or hosting cost
- Visualization logic lives in the Claude skill instructions — editable by the client
- Scales with Claude's capabilities — no rebuild when requirements change

**Note in deliverables:** When a client asks "can we visualise our leads / schedules / invoices?" — the answer is yes, via Claude Artifacts. This is part of the plugin, not an extra.

### Implication for Solutions Overview

When a process is a plugin candidate, the Solutions Overview presents:
- **Claude skill** as the delivery mechanism (not a SaaS tool)
- **Data layer**: "Data stays in {Google Sheets | existing {SaaS name}}" with rationale
- **Visualization**: "Dashboards and reports generated by Claude Artifacts on demand"
- **SaaS tools** are shown only for non-plugin-candidate processes, as genuine alternatives

---

## MCP Tool Availability Reference

Common tools with MCP support (plugin viable):

| Tool | MCP Available | Notes |
|------|--------------|-------|
| Google Sheets | Yes | Read/write, create, formula support |
| Google Calendar | Yes | Read/write events, availability, scheduling |
| Gmail | Yes | Read/send/search/draft emails |
| Google Drive | Yes | List/read/upload files |
| HubSpot | Yes | Contacts, deals, pipeline management |
| Notion | Yes | Pages, databases, search |
| Slack | Yes | Messages, channels, search |
| Xero | Via API wrapper | Invoices, contacts, financial queries |
| Trello | Via API wrapper | Cards, boards, lists |
| Twilio | Via API wrapper | SMS send, voice logging |

**If a tool has an API but no MCP server:** A lightweight MCP wrapper can be built as part of the plugin — included in the plugin price, not billed separately.

---

## Demo Videos Reference

Four hero demos are available (or planned) to show clients what plugins look like in practice. Reference these in client-facing content when explaining the mid-ticket offer:

1. **Scheduling Plugin** — Voice-to-roster-to-SMS. Google Sheet roster → Claude builds schedule → sends SMSs. Before: 3–4 hrs/day. After: 10 min.
2. **Proposal Generation Plugin** — Inventory/labour data → voice brief → Claude generates formatted quote. Before: 45 min. After: 3 min.
3. **Marketing Funnel Plugin** — Campaign brief → Claude builds Meta campaign structure. Before: 2 hrs. After: 20 min.
4. **Sales Tracking Plugin** — Google Sheet CRM → lead tracking → automated follow-up drafts. Before: scattered. After: one conversation keeps pipeline clean.

Note: "Ask Adam for current demo video links before including in deliverables."

# APG Sales Plugin — Setup Guide

The sales plugin ships with APG Software defaults. Before using it for your own business, run the setup wizard to configure it for your company, products, and voice.

---

## Quick Start

### Step 1 — Configure credentials

Copy `.env.example` to `.env` at the project root and fill in:

| Variable | Where to get it |
|----------|----------------|
| `FATHOM_API_KEY` | [app.fathom.video](https://app.fathom.video) → Settings → API |
| `INTERNAL_CRM_SUPABASE_URL` | Supabase project URL for the APG CRM — e.g. `https://your-project.supabase.co` |
| `INTERNAL_CRM_SERVICE_ROLE_KEY` | Supabase **service-role** key from Project Settings → API. Server-side only — never exposed to clients. Needed by the nurture puller to read leads, contacts, emails, meetings, calls, SMS, comments, and activities. |

Gmail access is handled via the claude.ai Gmail MCP — no key needed. Authenticate once in your Claude session using `/gmail`.

### Step 2 — Run the setup wizard

```
/sales:setup
```

This launches the interactive setup wizard. It will walk you through 5 sections and write your answers to `config.yaml`. Takes about 10 minutes.

### Step 3 — Verify your config

```
/sales:validate-config
```

Checks that all required fields are set and no APG defaults remain.

### Step 4 — Run your first prep

```
/sales:1-call-prep
```

### Step 5 — Run your first nurture pull

The nurture agent reads from a local unified cache called `data/leads.json`. Build it the first time with:

```bash
python3 apg-sales-plugin/scripts/pull-lead-context.py
```

Expected output (one line):

```
pulled 43 leads, 688 events, wrote apg-sales-plugin/data/leads.json (863.3 KB)
```

Sanity-check:

```bash
python3 -c "import json; d=json.load(open('apg-sales-plugin/data/leads.json')); print(d['lead_count'], 'leads |', d['event_count'], 'events |', d['stages_included'])"
```

Then open the nurture agent and try a single-lead dry run:

```
/sales:3-nurture
> [NSL]
```

Pick a lead you know well. Confirm the drafted email references real conversation details from the transcript and audit data, not generic copy. Review in Gmail drafts — nothing auto-sends.

See `HOW-IT-WORKS.md` (alongside this file) for the full nurture data flow and flowchart.

---

## What the Wizard Configures

### Section 1 — Company Identity
Your legal entity name, website, email, tax ID, and address. Used in contract templates and email footers.

### Section 2 — Consultant Profile
Your name (email sign-off), title, credentials, social proof URLs (any platform), and client testimonials. All appear on close pages and in nurture emails.

### Section 3 — Products & Services
Define what you sell — no APG tiers are assumed. The wizard asks: "What is the primary offer you close discovery calls to?" and builds your product list from your answers. Supports any number of products with name, price, duration, and guarantee terms.

### Section 4 — Integrations
Your CRM API URL, calendar booking link (for discovery call scheduling), and Fathom account link (for transcript fetching).

### Section 5 — Sales Defaults
Your ICP definition (plain English — what makes a great client, what's a walk-away), your preferred hourly rate for waste calculations, and nurture email schedule (time + timezone).

---

## What Changes After Setup

| Feature | Before setup | After setup |
|---------|-------------|------------|
| Email sign-off | "Adam / APG Software" | Your name / company |
| Close page pricing | APG audit pricing | Your product prices |
| Guarantee line | APG $5K/month guarantee | Your guarantee |
| Battle card ICP | APG employee/tool thresholds | Your ICP definition |
| Nurture schedule | 8:47am AEST | Your timezone + time |
| Booking link | APG calendar link | Your calendar link |
| Contract company name | "APG Software Solutions Pty Ltd" | Your legal name |

---

## Updating Config Later

To update a single section without re-running the full wizard:

```
/sales:setup → [UC] Update Section
```

To validate your current config at any time:

```
/sales:validate-config
```

---

## File Reference

| File | Purpose |
|------|---------|
| `config.yaml` | Central config — all customizable values |
| `.env` | Secrets (API keys) — never committed |
| `.env.example` | Template for creating your `.env` |
| `references/offer-summary.md` | Sales methodology and frameworks (update with your own examples over time) |
| `${CLAUDE_PLUGIN_ROOT}/context/brand/brand-voice.md` | Email voice reference — update with your voice guidelines |

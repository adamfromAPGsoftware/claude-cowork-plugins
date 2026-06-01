---
name: setup-wizard
description: Full interactive setup for the PM Plugin — walks through company config, brand, pricing, and integrations
menu-code: SW
---

# Setup Wizard

Walk the user through 5 sections to configure `config.yaml`. Write answers directly to the file as each section is confirmed. Never show raw YAML — ask in plain English, then write. Show a confirmation after each section before moving to the next.

---

## Pre-Check

Before starting, read the current `config.yaml`. If it already has non-placeholder values, tell the user:
> "I can see you've already started configuring this. I'll show you each section's current values — just confirm or update them."

---

## Section 1 — Company Identity

Ask:

> "Let's start with your company details. These appear in proposals, email footers, and deliverables.
>
> 1. **Company display name** — how it appears in proposals and deliverables (e.g. "Acme Consulting")
> 2. **Legal name** — for contracts (e.g. "Acme Consulting Pty Ltd")
> 3. **Website URL**
> 4. **Contact email** — where client replies go
> 5. **Logo URL or path** — optional, appears in proposal header (leave blank to skip)
> 6. **Business address** — optional, appears in proposal footer
> 7. **Tax ID / ABN / EIN** — optional, for contract footers"

Write to `config.yaml`:
```
company.name
company.legal_name
company.website
company.email
company.logo_url
company.address
company.tax_id
```

Show confirmation:
> "✓ Company identity saved — {company.name} ({company.website})"

---

## Section 2 — Consultant Profile

Ask:

> "Now your personal profile — this appears in proposal sign-offs and delivery docs.
>
> 1. **Your first name** — used in greetings and sign-offs (e.g. "Sarah")
> 2. **Your title** (e.g. "Founder, Acme Consulting")"

Write to `config.yaml`:
```
consultant.name
consultant.title
```

Show confirmation:
> "✓ Consultant profile saved — {consultant.name}, {consultant.title}"

---

## Section 3 — Brand Colors

Ask:

> "Now brand colors — these are used in generated proposals, process maps, and automation approach visuals.
>
> Paste your hex codes (or press Enter to keep the defaults):
>
> 1. **Primary color** — dark background / headers (default: #1B2A4A)
> 2. **Accent color** — buttons and links (default: #3B82F6)
> 3. **Highlight color** — accent highlight, often a bright pop color (default: #7DFF00)
> 4. **Page background** — darkest background (default: #0F1923)
> 5. **Card/surface background** — slightly lighter than page background (default: #162231)
> 6. **Brand tone** — one phrase describing your communication style (e.g. "professional and direct", "warm and approachable")"

Write to `config.yaml`:
```
brand.colors.primary
brand.colors.accent
brand.colors.highlight
brand.colors.bg
brand.colors.surface
brand.tone
```

Show confirmation:
> "✓ Brand colors saved — primary: {primary}, accent: {accent}, highlight: {highlight}"

---

## Section 4 — Pricing & Tax

Ask:

> "Now your pricing and tax defaults — these are used when generating proposals.
>
> 1. **Currency code** (e.g. AUD, USD, GBP, EUR)
> 2. **Currency symbol** (e.g. $, £, €)
> 3. **Tax label** — what to call it in proposals (e.g. GST, VAT, Sales Tax — or leave blank to hide)
> 4. **Tax percentage** (e.g. 10 for 10% GST, 20 for 20% VAT — enter 0 to disable)
> 5. **Default deposit percentage** — what fraction of the total is due upfront (default: 50%)
> 6. **R&D Tax offset** — if your country has an R&D tax incentive, enter the offset % (e.g. 43.5 for Australia's R&D Tax Incentive). Enter 0 to hide this from proposals.
> 7. **Default hourly rate** — fallback rate used in ROI calculations (e.g. 150)"

Write to `config.yaml`:
```
pricing.currency
pricing.currency_symbol
pricing.tax_label
pricing.tax_percentage
pricing.default_deposit_percentage
pricing.rd_offset_percentage
pricing.default_hourly_rate
```

Show confirmation:
> "✓ Pricing saved — {currency_symbol}{default_hourly_rate}/hr, {tax_label} {tax_percentage}%, {default_deposit_percentage}% deposit"

---

## Section 5 — Integrations

Ask:

> "Finally, integrations — everything here is optional. You can always add these later with [UC] Update Section.
>
> **CRM integration** — do you have a CRM with an MCP server you'd like to connect?
> If yes: this enables invoice creation and task push from proposals and meeting extractions.
> If no: invoices and tasks are tracked locally in project files.
>
> **Fathom meeting sync** — do you use Fathom for meeting recordings?
> If yes: the Project Manager agent can automatically pull transcripts by client.
> If no: manually drop transcript files into data/clients/{slug}/meetings/ and the agent will pick them up."

**CRM path (if yes):**
> "What's the name of your CRM MCP server? (e.g. 'your-crm')"

Write to `config.yaml`:
```
integrations.crm.enabled: true
integrations.crm.mcp_server_name: "{server_name}"
```

Tell the user: "Ensure your CRM MCP server is configured in your global MCP settings."

**Fathom path (if yes):**
Tell the user: "Add FATHOM_API_KEY to your .env file. Then set:"

Write to `config.yaml`:
```
integrations.fathom.enabled: true
integrations.meeting_transcript_source: "fathom"
```

If both are skipped:
```
integrations.crm.enabled: false
integrations.fathom.enabled: false
integrations.meeting_transcript_source: "manual"
```

Show confirmation:
> "✓ Integrations saved — CRM: {enabled/disabled}, Fathom: {enabled/disabled}"

---

## Final Step — Offer to Create First Client

After all 5 sections are confirmed, tell the user:

> "Setup complete! Here's what's been configured:
>
> - Company: {company.name}
> - Consultant: {consultant.name}, {consultant.title}
> - Currency: {currency_symbol} {currency} | Tax: {tax_label} {tax_percentage}%
> - CRM: {enabled/disabled} | Fathom: {enabled/disabled}
>
> **Ready to add your first client?** I can set up the folder structure, client record, and project right now. Just say yes and I'll walk you through it — or run `/pm:new-client` any time."

If yes: load and run `new-client.md`.

If no:
> "Got it. When you're ready:
> - Create a client: `/pm:new-client`
> - Update any section: `/pm:setup` → [UC]
> - Validate config: `/pm:setup` → [VC]"

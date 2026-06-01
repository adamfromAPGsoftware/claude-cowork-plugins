# Setup Wizard [SW]

Walk the user through configuring all sections of `config.yaml` conversationally.
After each section, write the answers to the file and show a confirmation.

## Config file location

`{project-root}/marketing-plugin/config.yaml`

Read the current file first to prefill any existing values as defaults.

---

## Section 0 — Credential Verification (runs automatically)

Before touching any config, check all credentials and MCP connections. Run [VA] `verify-credentials.md` in full — it handles all checks and fix flows interactively.

**If all required credentials pass:**
```
✅ All required credentials verified. Let's get your config set up.
Proceeding to Section 1 of 6...
```

**If any required credential fails:**
Work through the fix flows in [VA] for each failure. The two required services are:
- **Meta Ads MCP** — connect via OAuth at `https://mcp.facebook.com/ads` (add MCP to Claude Code settings first)
- **Cloudflare** — `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID` in `.env`

Full instructions: see SETUP.md → "Connect MCP Servers" and "Cloudflare" sections.

Once all required checks pass, type 'continue' to proceed to Section 1.
If the user wants to configure settings before fixing credentials: proceed with a reminder banner on each section.

---

## Section 1 of 6 — Company Identity

Ask:
1. "What's your company name?" → `company.name`
2. "What's your main website URL?" → `company.website`  
   Example: https://acmecorp.com
3. "What email address should lead notifications go to?" → `company.email`  
   This appears on landing pages and in lead capture webhooks.
4. "Do you have a hosted logo URL? (This needs to be a web URL, not a file path — e.g. https://cdn.acmecorp.com/logo.png)"  
   → `company.logo_url`  
   If no: leave empty, they can add it later.

After collecting answers, write Section 1 to config.yaml.
Show confirmation:
```
✓ Section 1 of 6 saved — Company Identity:
  Name:    {company.name}
  Website: {company.website}
  Email:   {company.email}
  Logo:    {company.logo_url or "(not set — add later)"}
```

---

## Section 2 of 6 — Domains

Ask:
1. "What domain will your landing pages live on?"  
   Example: acmecorp.com → campaigns will be at audit.acmecorp.com, ai.acmecorp.com, etc.  
   → `domains.base`
2. "What subdomain will your primary paid traffic land on?"  
   Example: go.acmecorp.com (this is used as a label for your main GA4 property)  
   → `domains.landing_traffic`  
   Default: `go.{domains.base}` — confirm or let them change it.

Write Section 2, show confirmation:
```
✓ Section 2 of 6 saved — Domains:
  Base domain:     {domains.base}
  Landing traffic: {domains.landing_traffic}
  Example URL:     https://my-campaign.{domains.base}
```

---

## Section 3 of 6 — Brand

Ask:
1. "What's your primary brand color?"  
   Example: #FF5500, or describe it: "orange-red"  
   If they describe it, convert to a reasonable hex and confirm.  
   → `brand.colors.primary`
2. "What color do you use for CTA buttons and links?"  
   Default: same as primary, or a contrasting color.  
   → `brand.colors.accent`
3. "Do you have a highlight/badge color? (Used for callouts and stats)"  
   Default: a lighter version of primary, or bright green/yellow.  
   → `brand.colors.highlight`
4. "What's your page background color? Dark theme or light?"  
   If dark: offer #0a0a0a as default. If light: offer #ffffff.  
   → `brand.colors.bg`  
   → `brand.colors.surface` (auto: slightly lighter than bg)
5. "How would you describe your brand tone in 3–5 words?"  
   Example: "professional yet direct", "friendly and approachable", "bold and confident"  
   → `brand.tone`

Write Section 3, show a color palette preview:
```
✓ Section 3 of 6 saved — Brand:
  Primary:   ████ {primary}
  Accent:    ████ {accent}
  Highlight: ████ {highlight}
  BG:        ████ {bg}
  Surface:   ████ {surface}
  Tone: "{tone}"
```
(Use Unicode block characters ████ as color swatches)

---

## Section 4 of 6 — Social Proof

Explain: "This appears in landing page templates and ad creative prompts. You can skip this now and add it later — it won't block anything."

Ask:
1. "What's the name and title of the founder or main spokesperson?"  
   → `social_proof.founder.name`, `social_proof.founder.title`
2. "List 2–3 credentials or achievements (one per line):"  
   Example: "Top-rated agency on Clutch", "200+ projects delivered"  
   → `social_proof.founder.credentials` (array)
3. "What's your single boldest credibility claim in one sentence?"  
   Example: "500+ businesses automated", "Rated #1 agency in Australia"  
   → `social_proof.headline_stat`
4. "Do you have a testimonial to add? (Name, company, quote — you can add more later)"  
   If yes: collect author, company, quote  
   If no: leave testimonials as empty array  
   → `social_proof.testimonials`

Write Section 4, show confirmation.

---

## Section 5 of 6 — Integrations

### 5a. CRM

Ask:
1. "What's the base URL for your CRM API?"  
   Example: https://crm.acmecorp.com/api/mcp  
   If they're not sure: note this is where lead capture webhooks send data — they can set it later.  
   → `crm.api_base_url`
2. "What pipeline name should new marketing leads go into?"  
   Default: marketing-leads  
   → `crm.default_pipeline`

### 5b. Cloudflare Pages

Ask:
1. "What's the name of your Cloudflare Pages project?"  
   Note: this is the project landing pages will be deployed to.  
   If they haven't created one: tell them "Create a project at dash.cloudflare.com → Workers & Pages → Create → Pages → Direct Upload. Name it something like {company-name-kebab}-landing-pages. Then come back here."  
   Default suggestion: `{company-name-kebab}-landing-pages` (generate from company.name)  
   → `cloudflare.pages_project`

### 5c. GA4 (optional)

Ask:
1. "Do you have Google Analytics 4 set up? If yes, what's your landing page GA4 Property ID?"  
   Note: find it in Google Analytics → Admin → Property Settings → Property ID (it's a numeric value)  
   If no or unsure: say "That's fine — skip this for now. See SETUP.md → 'Setting Up Google Analytics 4' when you're ready to add tracking."  
   → `analytics.ga4_landing_property_id`
2. "Do you have a separate GA4 property for your main website?" (optional)  
   → `analytics.ga4_home_property_id`

Write Section 5, show confirmation.

---

## Section 5d — Google Sheets Lead Capture

Ask:
```
One last thing — every lead from your landing page can be automatically saved
to a Google Sheet in real time. It's a zero-effort safety net alongside your CRM.

Want to set this up now? It takes about 5 minutes. (yes / skip for now)
```

If **yes**: load and execute `setup-integrations.md` [SI].

If **skip**: note it in the completion summary as not configured.

---

## Section 6 of 6 — Validate & Finish

1. **Validate CRM endpoint** (if set and non-empty): make a simple GET request to `{crm.api_base_url}` and confirm it responds. Report pass/fail.
2. **Regenerate brand-guidelines.md**: Write a new `{project-root}/context/brand/brand-voice.md` from the config values (see brand-guidelines-template below).
3. **Show completion summary:**

```
✅ Setup complete! (6 of 6 sections saved)

  Company:    {company.name} — {company.website}
  Domain:     {domains.base}
  Brand:      {brand.colors.primary} / "{brand.tone}"
  CRM:        {crm.api_base_url or "⚠ not set"}
  Cloudflare: {cloudflare.pages_project}
  GA4:        {analytics.ga4_landing_property_id or "⚠ not set (optional)"}
  Sheets:     {integrations.google_sheets.spreadsheet_url or "⚠ not configured (run [SI])"}

config.yaml saved to: marketing-plugin/config.yaml
context/brand/brand-voice.md regenerated ✓

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Next step: run /marketing:1-strategist → type NC to create your first campaign.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## Brand Guidelines Template

When regenerating `context/brand/brand-voice.md`, use this structure:

```markdown
# Brand Guidelines — {company.name}

## Company

**Company:** {company.name}
**Website:** {company.website}
**Contact:** {company.email}

## Color Palette

| Role | Hex |
|------|-----|
| Primary | {brand.colors.primary} |
| Accent (CTAs) | {brand.colors.accent} |
| Highlight | {brand.colors.highlight} |
| Background | {brand.colors.bg} |
| Surface | {brand.colors.surface} |

## Tone of Voice

{brand.tone}

## Founder / Spokesperson

**{social_proof.founder.name}** — {social_proof.founder.title}

Credentials:
{social_proof.founder.credentials as bullet list}

## Headline Credibility

{social_proof.headline_stat}

## Testimonials

{social_proof.testimonials as formatted quotes}
```

---
name: generate-landing
description: Generate a landing page from campaign config and templates with variable substitution
menu-code: GL
---

# Generate Landing Page

Generate a complete landing page from campaign configuration — supports both HTML template substitution and React app forking workflows.

## Process

1. **Load campaign data** — Read `marketing-plugin/data/campaign-data.json`. List campaigns that have `creatives.landing_page_copy` populated. If none, inform the user they need to populate landing page copy first (via Campaign Planner).

2. **Resolve campaign context:**
   - If `{active_campaign}` is set from activation, confirm: "Generating landing page for: **{active_campaign.name}**. Proceed?"
   - If `{active_campaign}` is null, present a numbered list of campaigns with landing page copy. If multiple, ask which one. If only one, use it.

3. **Determine workflow** — Check `landing_page.template` and `landing_page.template_repo` on the selected campaign:
   - If `template` is `go-enhance` and `template_repo` is set → use the **React Template Workflow** (section below)
   - Otherwise → use the **HTML Template Workflow** (section below)

---

## React Template Workflow (go-enhance)

Use this workflow when `landing_page.template` is `go-enhance` and `landing_page.template_repo` points to a local React app directory.

### R1. Load campaign details

Extract from the selected campaign:
- `product.name`, `product.description`, `product.offer_details`, `product.guarantee`, `product.usp`
- `audience.pain_points`, `audience.aspirations`
- `creatives.landing_page_copy` (all fields: headline, subheadline, benefits, social_proof, cta_text, cta_description, faq)
- `tracking.utm_source`, `tracking.utm_medium`, `tracking.utm_campaign`
- `landing_page.template_repo` (absolute path to the source React app)
- `lead_capture.form_webhook_url`

### R2. Fork the source repo

Copy the entire `{template_repo}` directory to `marketing-plugin/data/campaigns/{campaign_id}/landing-page/`. This creates a standalone copy of the React app for this campaign.

### R3. Install dependencies

Run `npm install` inside the forked directory to ensure all dependencies are in place.

### R4. Edit component content

Edit each component file directly in the forked app, replacing content while preserving the React component structure, imports, and Tailwind/shadcn patterns. **DO NOT use template variables** — edit the actual TSX code with real campaign content.

Components to update:

- **`src/components/Hero.tsx`** — Replace headline, subheadline, and CTA button text using `creatives.landing_page_copy.headline`, `.subheadline`, and `.cta_text`

- **`src/components/Stats.tsx`** — Replace stat metrics using `product.usp` values (e.g., "200→20 hours", "90% reduction", concrete before/after numbers)

- **`src/components/ValueProposition.tsx`** — Replace benefit items using `creatives.landing_page_copy.benefits` (title + description for each)

- **`src/components/Testimonials.tsx`** — Replace testimonial content using `creatives.landing_page_copy.social_proof`

- **`src/components/QualificationQuiz.tsx`** — Adapt quiz questions for the campaign audience:
  - Team size, revenue range, scoping hours per week, concurrent projects
  - Set qualification criteria that match the campaign's ideal customer profile
  - Set booking URL from `lead_capture.form_webhook_url` or campaign booking link

- **`src/components/ROICalculator.tsx`** — Adapt calculator inputs and formulas for the campaign product (e.g., scoping time savings, cost reduction, hours reclaimed)

- **`src/components/Portfolio.tsx`** — Replace with demo screenshots or interactive prototype embed relevant to the campaign product

- **`src/components/FAQ.tsx`** — Replace Q&A items using `creatives.landing_page_copy.faq` or generate campaign-specific FAQs from product and audience data

- **`src/components/CTA.tsx`** — Replace CTA text and description using `creatives.landing_page_copy.cta_text` and `.cta_description`

- **`src/components/Header.tsx`** — Update logo reference, nav links, and branding for the campaign

- **`src/components/Footer.tsx`** — Update footer links, legal text, and company info

### R5. Leave tracking placeholder

Keep any existing tracking script placeholders or `<!-- TRACKING_SCRIPTS -->` comments in place. Tracking is injected separately via [ST].

### R6. Update campaign-data.json

Set:
- `landing_page.status` = `"generated"`
- `landing_page.deploy_path` = `"data/campaigns/{campaign_id}/landing-page"`
- `landing_page.workflow` = `"react"`
- `landing_page.generated_at` = current ISO 8601 timestamp

### R7. Report

```
Landing Page Generated (React) — {campaign.name}

Template: go-enhance (React fork)
Source: {template_repo}
Output: data/campaigns/{campaign_id}/landing-page/
Status: generated

Components updated:
- Hero: headline, subheadline, CTA
- Stats: {usp_count} metrics from product.usp
- ValueProposition: {benefit_count} benefits
- Testimonials: {social_proof_count} items
- QualificationQuiz: adapted for campaign audience
- ROICalculator: adapted for campaign product
- Portfolio: demo content
- FAQ: {faq_count} items
- CTA: text and description
- Header: branding
- Footer: links and legal

Next: Run [ST] to inject tracking codes, then [PV] to preview.
```

---

## HTML Template Workflow

Use this workflow when `landing_page.template` is anything other than `go-enhance`, or when `template_repo` is not set.

### H1. Load campaign details

Extract from the selected campaign:
- `product.name`, `product.description`, `product.offer_details`, `product.guarantee`, `product.usp`
- `audience.pain_points`, `audience.aspirations`
- `creatives.landing_page_copy` (all fields)
- `tracking.utm_source`, `tracking.utm_medium`, `tracking.utm_campaign`
- `landing_page.template` (default: "lead-gen")
- `lead_capture.form_webhook_url`

### H2. Run Gate 1 — Pre-Generation Content Gate

Before writing any HTML, audit the campaign data. Present this check to the user:

```
Pre-Generation Anatomy Gate — {campaign.name}
Based on: SwipeFile Anatomy of a High-Converting AI SaaS Landing Page (179% conversion increase)

CRITICAL — missing any of these blocks generation:
- [pass/fail] landing_page_copy.headline present?
- [pass/fail] landing_page_copy.subheadline present?
- [pass/fail] landing_page_copy.cta_text present? (not "Submit" / "Send" / "Contact Us")
- [pass/fail] landing_page_copy.benefits — ≥3 items?
- [pass/fail] landing_page_copy.social_proof — ≥2 items?

RECOMMENDED — missing items will be auto-generated from campaign data:
- [pass/fail] landing_page_copy.stats — ≥3 numeric metrics?
- [pass/fail] landing_page_copy.how_it_works — 3–5 step objects?
- [pass/fail] landing_page_copy.faq — ≥3 Q&A objects?
- [pass/fail] landing_page_copy.integrations — ≥3 tool names?
- [pass/fail] landing_page_copy.product_screenshot_url — image URL set?

COPY QUALITY (advisory):
- [pass/fail] Headline follows [Desired Outcome] — [Objection] formula?
             (contrast words: "without", "even if", "no more", " — ", dash separator)
- [pass/fail] Benefits written as outcomes, not feature specs?
             (warn if no "you" language: "you get", "your", "so you can")
- [pass/fail] CTA is a "Call to Value"? (not generic "Submit"/"Send"/"Contact Us")
```

**On CRITICAL failures:** Stop. Report which fields are missing. Tell the user to run Campaign Planner [CS] to populate them, or enter the values manually.

**On RECOMMENDED failures:** Do NOT stop. For each missing recommended field, auto-generate a sensible default from existing campaign data:
- Missing `stats` → derive 3 stats from `product.usp` and `audience.pain_points` (e.g., time saved, cost reduction, efficiency gain). Format: `{ "value": "10x", "label": "faster delivery", "data_target": "10", "data_suffix": "x" }`
- Missing `how_it_works` → generate 3–4 steps from `product.description` and `product.offer_details`. Format: `{ "title": "...", "description": "..." }`
- Missing `faq` → generate 3 Q&As addressing common objections from `audience.pain_points`. Format: `{ "question": "...", "answer": "..." }`
- Missing `integrations` → extract tool names from `product.description` or `audience.pain_points`. Fallback: list 3 generic business tools.
- Missing `product_screenshot_url` → use a placeholder div with caption "Screenshot coming soon"

Show generated defaults to the user before proceeding. Ask: "These defaults have been generated. Proceed with generation, or would you like to edit any?"

**On COPY QUALITY failures:** Show advisory only. Suggest the [Desired Outcome] — [Objection] formula rewrite:
```
Suggested headline: "{product.usp[0]} — without {audience.pain_points[0]}"
```
Do not block. Proceed regardless.

### H3. Load template

Read `marketing-plugin/templates/landing-pages/{template}.html` where `{template}` is from `landing_page.template`.

### H4. Load form component

Read `marketing-plugin/templates/landing-pages/components/form.html`.

### H5. Build section HTML blocks

Build each HTML block for injection into the template:

**`{{social_proof_early_html}}`** — Early trust signals (before features). For each item in `landing_page_copy.social_proof` that is a logo/name/rating (not a full testimonial quote), generate:
```html
<span class="sp-item">{name or endorsement}</span>
```
If none are logos/short endorsements, use the first social_proof item as a short attribution.

**`{{features_html}}`** — For each item in `landing_page_copy.benefits` (first 3–4 items, framed as features):
```html
<div class="feature-item">
  <div class="feature-check">
    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="3" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M4.5 12.75l6 6 9-13.5" /></svg>
  </div>
  <div>
    <h3>{feature_title}</h3>
    <p>{feature_description}</p>
  </div>
</div>
```

**`{{solution_visual_html}}`** — If `landing_page_copy.product_screenshot_url` is set:
```html
<img src="{product_screenshot_url}" alt="Product screenshot" class="solution-screenshot" loading="lazy">
```
Otherwise (placeholder):
```html
<div class="solution-placeholder">
  <span>Product screenshot / demo will appear here</span>
</div>
```

**`{{stats_html}}`** — For each stat in `landing_page_copy.stats`:
```html
<div class="stat">
  <span class="number" data-target="{numeric_value}" data-suffix="{suffix}" data-prefix="{prefix}">{display_value}</span>
  <span class="label">{label}</span>
</div>
```
Where `data-target` is the raw number (e.g., `10`), `data-suffix` is the unit (e.g., `x`, `%`, `hrs`), and `{display_value}` is the initial text shown before animation.

**`{{benefits_html}}`** — For each benefit in `landing_page_copy.benefits`, generate:
```html
<div class="benefit-card">
  <div class="benefit-icon">{emoji_or_icon}</div>
  <h3>{benefit_title}</h3>
  <p>{benefit_description}</p>
</div>
```
If benefits are simple strings, use as both title; generate a 1-sentence description from `product.description` context.

**`{{how_it_works_html}}`** — For each step in `landing_page_copy.how_it_works` (max 5):
```html
<div class="step">
  <div class="step-number">{n}</div>
  <div class="step-content">
    <h3>{step.title}</h3>
    <p>{step.description}</p>
  </div>
</div>
```

**`{{integrations_html}}`** — For each tool in `landing_page_copy.integrations`:
```html
<div class="integration-badge">{tool_name}</div>
```

**`{{testimonials_html}}`** — For each testimonial in `landing_page_copy.social_proof` (prefer items with full quotes):
```html
<div class="testimonial">
  <div class="testimonial-stars">★★★★★</div>
  <blockquote>"{quote}"</blockquote>
  <div class="testimonial-author">
    <div class="author-avatar">{initials}</div>
    <div>
      <div class="author-name">{name}</div>
      <div class="author-title">{title_or_company}</div>
      {if result: <span class="author-result">{measurable_result}</span>}
    </div>
  </div>
</div>
```

**`{{faq_html}}`** — For each item in `landing_page_copy.faq`:
```html
<details class="faq-item">
  <summary>{question}</summary>
  <div class="faq-answer">{answer}</div>
</details>
```

### H6. Resolve all template variables

Map campaign data to template variables:

| Variable | Source |
|----------|--------|
| `{{campaign_name}}` | `campaign.name` |
| `{{hero_badge}}` | `landing_page_copy.hero_badge` or `"Limited Availability"` |
| `{{headline}}` | `landing_page_copy.headline` |
| `{{subheadline}}` | `landing_page_copy.subheadline` |
| `{{navbar_cta_text}}` | `landing_page_copy.cta_text` |
| `{{navbar_cta_href}}` | `"#lead-form"` |
| `{{social_proof_early_html}}` | built in H5 |
| `{{features_heading}}` | `landing_page_copy.features_heading` or `"What's included"` |
| `{{features_subheading}}` | `landing_page_copy.features_subheading` or `"Everything you need to get results fast"` |
| `{{features_html}}` | built in H5 |
| `{{solution_heading}}` | `landing_page_copy.solution_heading` or `"See it in action"` |
| `{{solution_subheading}}` | `landing_page_copy.solution_subheading` or `product.name` |
| `{{solution_visual_html}}` | built in H5 |
| `{{solution_caption}}` | `landing_page_copy.solution_caption` or `product.description` (first sentence) |
| `{{stats_html}}` | built in H5 |
| `{{benefits_heading}}` | `landing_page_copy.benefits_heading` or `"Why businesses choose us"` |
| `{{benefits_subheading}}` | `landing_page_copy.benefits_subheading` or `""` |
| `{{benefits_html}}` | built in H5 |
| `{{how_it_works_heading}}` | `landing_page_copy.how_it_works_heading` or `"How it works"` |
| `{{how_it_works_subheading}}` | `landing_page_copy.how_it_works_subheading` or `"Simple process, real results"` |
| `{{how_it_works_html}}` | built in H5 |
| `{{integrations_html}}` | built in H5 |
| `{{testimonials_heading}}` | `landing_page_copy.testimonials_heading` or `"What our clients say"` |
| `{{testimonials_subheading}}` | `landing_page_copy.testimonials_subheading` or `""` |
| `{{testimonials_html}}` | built in H5 |
| `{{faq_heading}}` | `landing_page_copy.faq_heading` or `"Frequently asked questions"` |
| `{{faq_subheading}}` | `landing_page_copy.faq_subheading` or `"Got questions? We have answers."` |
| `{{faq_html}}` | built in H5 |
| `{{cta_heading}}` | `landing_page_copy.cta_heading` or `landing_page_copy.headline` |
| `{{cta_description}}` | `landing_page_copy.cta_description` or `landing_page_copy.subheadline` |
| `{{cta_text}}` | `landing_page_copy.cta_text` |
| `{{cta_trust_note}}` | `landing_page_copy.cta_trust_note` or `"No obligation. Free to start."` |
| `{{form_heading}}` | `landing_page_copy.form_heading` or `"Get started today"` |
| `{{form_subheading}}` | `landing_page_copy.form_subheading` or `"Fill in your details and we'll be in touch within 24 hours."` |
| `{{form_action}}` | `lead_capture.form_webhook_url` or `"#"` |
| `{{form_fields_html}}` | built from `landing_page_copy.form_fields` |
| `{{utm_source}}` | `tracking.utm_source` |
| `{{utm_medium}}` | `tracking.utm_medium` |
| `{{utm_campaign}}` | `tracking.utm_campaign` |

Perform variable substitution on the loaded template. After substitution, verify no `{{` double braces remain.

### H7. Leave tracking placeholder

Keep `<!-- TRACKING_SCRIPTS -->` in place. Tracking is injected separately via [ST].

### H8. Write output

Save to `marketing-plugin/data/campaigns/{campaign_id}/landing-page/index.html`. Create the directory if it doesn't exist.

### H9. Run Gate 2 — Post-Generation Structural Gate

After writing the file, parse the generated HTML and verify all 13 required section markers are present:

```
Post-Generation Structural Check — {campaign.name}

- [pass/fail] <nav class="navbar"> present
- [pass/fail] class="hero" present
- [pass/fail] class="social-proof-early" present (positioned before class="benefits")
- [pass/fail] class="features" present
- [pass/fail] class="solution" present
- [pass/fail] class="stats" present with ≥3 .stat elements
- [pass/fail] class="benefits" present with ≥3 .benefit-card elements
- [pass/fail] class="how-it-works" present with ≥3 .step elements
- [pass/fail] class="integrations" present
- [pass/fail] class="testimonials" present
- [pass/fail] class="faq" present with ≥3 .faq-item elements
- [pass/fail] class="cta-section" present (distinct Call to Value section)
- [pass/fail] <footer class="footer"> present
```

If any markers are missing: warn with the missing section names and offer to patch-generate them before marking status `"generated"`. If all pass, proceed.

### H10. Update campaign-data.json

Set:
- `landing_page.status` = `"generated"`
- `landing_page.deploy_path` = `"data/campaigns/{campaign_id}/landing-page"`
- `landing_page.workflow` = `"html"`
- `landing_page.generated_at` = current ISO 8601 timestamp

### H11. Report

```
Landing Page Generated (HTML) — {campaign.name}

Template: {template}
Output: data/campaigns/{campaign_id}/landing-page/index.html
Status: generated

Gate 1 (Content): {pass_count}/{total_count} checks passed
Gate 2 (Structure): {section_count}/13 sections present

Sections generated:
- Navbar with persistent CTA
- Hero: {headline}
- Social Proof (early): {sp_early_count} endorsements
- Key Features: {feature_count} items
- Solution: {screenshot or placeholder}
- Stats: {stat_count} metrics
- Benefits: {benefit_count} items
- How It Works: {step_count} steps
- Integrations: {integration_count} tools
- Testimonials: {testimonial_count} items
- FAQ: {faq_count} Q&As
- Call to Value CTA
- Lead Capture Form
- Footer with trust links

Next: Run [ST] to inject tracking codes, then [PV] to preview.
```

---

## Error Handling

- If template file is missing (HTML workflow), report which template was expected and where
- If template_repo directory does not exist (React workflow), report the expected path and ask user to verify
- If landing_page_copy is incomplete on CRITICAL fields, list missing fields and block generation
- If form_webhook_url is not set, warn but proceed with `action="#"` — can be updated later
- If `npm install` fails (React workflow), report the error and suggest checking Node.js/npm installation

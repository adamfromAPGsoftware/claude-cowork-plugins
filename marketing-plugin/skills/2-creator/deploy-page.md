---
name: deploy-page
description: Deploy landing page to production — Cloudflare deploy, then inject Meta Pixel and GA4 tracking with Exa-sourced best practices. Covers setup, injection, and verification instructions.
menu-code: DP
---

# Deploy Page [DP]

Deploy the generated landing page to its live subdomain and inject Meta Pixel + GA4 tracking. Uses Exa to pull current best-practice tracking snippets. After deployment, run `[VT]` to verify both are firing before launching the campaign.

## Prerequisites

- Landing page HTML must exist (`landing_page.status` = "generated" or "preview")
- `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` set in `.env`

## Process

### Step 1 — Confirm and Preview

Load campaign config, confirm: "Deploying landing page for: **{active_campaign.name}**."

Show current state: template used, target domain, tracking IDs configured (or missing).

If `tracking.meta_pixel_id` is null or `tracking.ga4_measurement_id` is null, prompt:
```
Tracking IDs not set in campaign.json. Please provide:

Meta Pixel ID:          _______________ (from Meta Events Manager)
GA4 Measurement ID:     _______________ (format: G-XXXXXXXXXX, from GA4 Admin → Data Streams)
```

Write provided values to `campaign.json` → `tracking` block before continuing.

### Step 2 — Cloudflare Deployment

**One project per campaign.** Each campaign deploys to its own isolated Cloudflare Pages project so campaigns never overwrite each other. The project name comes from `campaign.landing_page.pages_project` — if not set, the script derives it as `apg-lp-{campaign_id}`. The script auto-creates the project if it doesn't exist yet, then adds the custom domain.

| Campaign | Pages project | Custom domain |
|----------|--------------|---------------|
| `marketing-plugin` | `apg-lp-marketing-plugin` | `marketing.{YOUR_DOMAIN}` |
| `ai-scoping-engine-for-agencies` | `apg-lp-scoping-engine` | `scope.{YOUR_DOMAIN}` |

Dry run preview:
```
run_script({ script: "marketing/deploy-landing-page", args: "--campaign-id {id} --dry-run" })
```

Present:
- Pages project to deploy to (existing or will be created)
- Custom domain that will be configured
- Files to deploy: `{n} files from {path}`

```
═══ APPROVAL GATE: Deploy Landing Page ═══
Domain:        {landing_page.domain}
Pages project: {landing_page.pages_project}

Deploy to Cloudflare? [yes / no]
```

On approval:
```
run_script({ script: "marketing/deploy-landing-page", args: "--campaign-id {id} --execute" })
```

The script will:
1. Create the Pages project if it doesn't exist
2. Upload files with the correct manifest format
3. Add the custom domain to the project (auto-creates CNAME if domain is on Cloudflare DNS)

If DNS is not yet propagated, note: "The custom domain CNAME may take a few minutes. The pages.dev URL is immediately live."

**DNS note:** If `domain` is on Cloudflare's nameservers, the CNAME is created automatically. If on an external registrar, you'll need to manually add: `{subdomain} CNAME {pages_project}.pages.dev`

---

### Step 3 — Meta Pixel Injection

Use Exa to fetch the current Meta Pixel base code and event setup:

```
mcp__exa__web_search_exa({
  query: "Meta Pixel base code install HTML 2025 PageView Lead event best practices fbq",
  num_results: 3
})
```

Using the fetched code as the source of truth for the exact snippet format, inject the following into the deployed landing page HTML (replace `<!-- TRACKING_SCRIPTS -->` placeholder):

**Base Pixel code** — using `tracking.meta_pixel_id`:
```html
<!-- Meta Pixel Code -->
<script>
!function(f,b,e,v,n,t,s)
{if(f.fbq)return;n=f.fbq=function(){n.callMethod?
n.callMethod.apply(n,arguments):n.queue.push(arguments)};
if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';
n.queue=[];t=b.createElement(e);t.async=!0;
t.src=v;s=b.getElementsByTagName(e)[0];
s.parentNode.insertBefore(t,s)}(window, document,'script',
'https://connect.facebook.net/en_US/fbevents.js');
fbq('init', '{tracking.meta_pixel_id}');
fbq('track', 'PageView');
</script>
<noscript><img height="1" width="1" style="display:none"
src="https://www.facebook.com/tr?id={tracking.meta_pixel_id}&ev=PageView&noscript=1"
/></noscript>
<!-- End Meta Pixel Code -->
```

**Lead event** — inject on form submit (add to existing form submit handler in the HTML):
```javascript
// Fire Lead event on form submission
document.querySelector('form').addEventListener('submit', function() {
  fbq('track', 'Lead');
});
```

If the page has no existing JS form handler, add a small `<script>` block before `</body>`:
```html
<script>
(function() {
  var form = document.querySelector('form');
  if (form) {
    form.addEventListener('submit', function() {
      if (typeof fbq !== 'undefined') fbq('track', 'Lead');
    });
  }
})();
</script>
```

After injecting, redeploy the updated HTML:
```
run_script({ script: "marketing/deploy-landing-page", args: "--campaign-id {id} --execute" })
```

Update `campaign.json`:
- `tracking.meta_pixel_id` = confirmed pixel ID
- `tracking.conversions_api_enabled` = false (until CAPI configured)

---

### Step 4 — GA4 Injection

Use Exa to fetch the current GA4 gtag.js installation snippet:

```
mcp__exa__web_search_exa({
  query: "GA4 gtag.js install HTML landing page 2025 measurement ID generate_lead event",
  num_results: 3
})
```

Using the fetched snippet as source of truth for the exact format, inject the following into `<head>` of the landing page (add before the closing `</head>` tag):

**GA4 base snippet** — using `tracking.ga4_measurement_id`:
```html
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id={tracking.ga4_measurement_id}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', '{tracking.ga4_measurement_id}');
</script>
```

**generate_lead event** — add to the form submit handler (alongside the Meta Pixel Lead event):
```javascript
if (typeof gtag !== 'undefined') {
  gtag('event', 'generate_lead', {
    'currency': 'AUD',
    'value': 0
  });
}
```

After injecting, redeploy:
```
run_script({ script: "marketing/deploy-landing-page", args: "--campaign-id {id} --execute" })
```

Update `campaign.json`:
- `tracking.ga4_measurement_id` = confirmed measurement ID

---

### Step 5 — Update Campaign State

Update `campaign.json`:
- `landing_page.status` = `"deployed"`
- `landing_page.full_url` = `https://{landing_page.domain}/`
- `landing_page.deployed_at` = current ISO 8601 timestamp

Add to `approval_log`:
```json
{
  "gate": "landing_page",
  "status": "approved",
  "timestamp": "{ISO 8601 now}",
  "notes": "Deployed to Cloudflare Pages. Meta Pixel: {meta_pixel_id}. GA4: {ga4_measurement_id}."
}
```

---

### Step 6 — Deployment Report

```
Page Deployed — {campaign_name}

URL:          https://{domain}/
Status:       live
Meta Pixel:   {meta_pixel_id} injected (PageView + Lead events)
GA4:          {ga4_measurement_id} injected (page_view + generate_lead events)

Next: Verify tracking is firing before launching ads → [VT] Verify Tracking
```

---

## Error Handling

- DNS setup fails → check Cloudflare token has DNS edit permissions
- Deployment fails → check Pages project name in `config.yaml` matches your Cloudflare account
- Pixel ID unknown → go to Meta Events Manager (business.facebook.com/events_manager) → your pixel → Settings → Pixel ID
- GA4 Measurement ID unknown → GA4 Admin → Data Streams → select stream → Measurement ID (starts with G-)
- `<!-- TRACKING_SCRIPTS -->` placeholder not found → search the HTML file for where `</head>` is and inject immediately before it

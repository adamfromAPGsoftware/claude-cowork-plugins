# Validate Config [VC]

Read `{project-root}/marketing-plugin/config.yaml` and run a full validation check.
Report each field as pass ✓, warning ⚠, or fail ✗.

## Checks to run

### Required fields — HARD FAIL if empty or missing
For each of these, check the value is set (non-empty string, not `""`):

| Field | Fail if... |
|-------|------------|
| `company.name` | Empty |
| `company.website` | Empty |
| `company.email` | Empty |
| `domains.base` | Empty |
| `domains.landing_traffic` | Empty |
| `brand.colors.primary` | Empty |
| `brand.colors.accent` | Empty |
| `brand.colors.bg` | Empty |
| `brand.tone` | Empty |
| `cloudflare.pages_project` | Empty |
| `crm.api_base_url` | Empty |

Mark each as ✗ if empty. The plugin cannot function without these.

### Optional fields — WARN if empty, don't fail
- `company.logo_url`
- `social_proof.founder.name`
- `social_proof.headline_stat`
- `social_proof.testimonials` (warn if empty array)
- `analytics.ga4_landing_property_id`
- `analytics.ga4_home_property_id`

Mark each as ⚠ if empty — missing social proof and GA4 limits functionality but doesn't break core features.

### Live checks (only run if field is set and non-empty)
1. **CRM endpoint** — GET `{crm.api_base_url}` — expect any 2xx/3xx response. Timeout 5s.
2. **Logo file** — If `company.logo_url` starts with `./` or `/`, check the file exists on disk relative to plugin root. If it's an https:// URL, skip the check.

## Output format

```
Config Validation — {company.name or "⚠ Not set"}
config.yaml: {path}

REQUIRED FIELDS
  ✓ company.name             {value}
  ✗ company.email            Not set — run [SW] to configure
  ✓ domains.base             {value}
  ✗ cloudflare.pages_project Not set — run [SW] to configure
  ✓ crm.api_base_url         {value}
  ...

OPTIONAL FIELDS
  ✓ social_proof.founder.name   {value}
  ⚠ analytics.ga4_landing_property_id   (not set — GA4 tracking disabled)
  ⚠ social_proof.testimonials           (none added — landing pages will lack social proof)

LIVE CHECKS
  ✓ CRM endpoint        responded in {n}ms
  ✗ Logo file           not found at {path}

Summary: {n} passed, {n} warnings, {n} failed
```

If any required fields are missing (✗):
```
⛔ Setup incomplete — {n} required field(s) missing.
Run /marketing:setup → [SW] to complete configuration.
The plugin will not work correctly until all required fields are set.
```

If all required fields pass but there are warnings (⚠):
```
✅ Core setup complete — {n} optional field(s) not configured.
These are optional but improve your landing pages and tracking.
Run /marketing:setup → [UC] to add them when ready.
```

If everything passes:
```
✅ All checks passed — configuration is complete.
Next step: run /marketing:1-strategist → [NC] to create your first campaign.
```

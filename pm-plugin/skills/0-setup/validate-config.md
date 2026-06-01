---
name: validate-config
description: Health check — flags required fields that still have placeholder values
menu-code: VC
---

# Validate Config (VC)

Read `config.yaml` and check each field against its expected value. Flag anything still using a `{YOUR_*}` placeholder or left blank where a value is expected.

## Check Rules

| Field | Required | Valid if |
|---|---|---|
| `company.name` | Yes | Not `{YOUR_COMPANY}` |
| `company.email` | Yes | Contains `@` |
| `company.website` | Yes | Starts with `https://` |
| `consultant.name` | Yes | Not `{YOUR_FIRST_NAME}` |
| `consultant.title` | Yes | Not empty |
| `pricing.currency` | Yes | 3-letter code |
| `pricing.tax_percentage` | Yes | Number 0–99 |
| `pricing.default_deposit_percentage` | Yes | Number 1–100 |
| `pricing.default_hourly_rate` | Yes | Number > 0 |
| `brand.colors.primary` | No | Hex format `#RRGGBB` |
| `integrations.crm.mcp_server_name` | Only if `crm.enabled: true` | Not empty |

## Output Format

```
PM Plugin — Config Validation
══════════════════════════════════════════════

REQUIRED FIELDS
  ✓ company.name         Acme Consulting
  ✓ company.email        hello@acme.com
  ✗ company.website      Still showing placeholder — run [UC] to update

OPTIONAL FIELDS
  ✓ company.logo_url     (blank — OK)
  ✓ brand.colors.primary #1B2A4A

INTEGRATIONS
  ─ CRM integration      Disabled — local tracking only
  ─ Fathom               Disabled — manual transcript drop

══════════════════════════════════════════════
Status: {N issues found | All good}
```

If issues found, recommend: "Run [UC] Update Section to fix specific sections, or [SW] Setup Wizard to walk through everything again."

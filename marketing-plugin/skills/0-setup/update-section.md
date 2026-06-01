# Update Section [UC]

Update one specific section of `config.yaml` without running the full wizard.

## Step 1 — Select section

If the user hasn't already specified, ask:

```
Which section would you like to update?

  1. Company     (name, website, email, logo)
  2. Domains     (base domain, landing traffic domain)
  3. Brand       (colors, tone)
  4. Social proof (founder, headline stat, testimonials)
  5. CRM         (API endpoint, pipeline)
  6. Cloudflare  (Pages project name)
  7. Analytics   (GA4 property IDs)
  8. Integrations (Google Sheets, webhooks) → runs [SI]
```

## Step 2 — Show current values

If user selected **8. Integrations**: load and execute `setup-integrations.md` [SI] — the integrations section has its own multi-step flow and cannot be edited field-by-field here.

For all other sections: Read `config.yaml` and display the current values for the selected section.
Ask which field(s) they want to change, or offer to walk through all fields in that section.

## Step 3 — Collect new values

Ask for each field being updated. Show the current value as a default they can accept or replace.

Example:
```
Current: company.name = "{YOUR_COMPANY}"
New value (or Enter to keep):
```

## Step 4 — Write and confirm

Update `config.yaml` with the new values.
Show a diff-style confirmation:

```
Updated company section:
  name:    "{YOUR_COMPANY}" → "Acme Corp"
  website: (unchanged)
  email:   "{YOUR_EMAIL}" → "hello@acmecorp.com"

Saved to config.yaml ✓
```

If the brand section was updated, offer to regenerate `references/brand-guidelines.md`.

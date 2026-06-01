---
name: update-section
description: Update a single config section without re-running the full wizard
menu-code: UC
---

# Update Section (UC)

Let the user update one section of `config.yaml` without re-running the full wizard.

## Steps

1. Show the available sections:

```
Which section would you like to update?

  1  Company Identity    (name, legal name, website, email, address)
  2  Consultant Profile  (name, title)
  3  Brand Colors        (primary, accent, highlight, bg, surface, tone)
  4  Pricing & Tax       (currency, tax %, deposit %, R&D offset, hourly rate)
  5  Integrations        (CRM, Fathom)
```

2. Load the selected section from `config.yaml` and display current values:
> "Current values for [section]:"
> Show each field name and its current value in plain English (not YAML).

3. Ask for updates: "What would you like to change?"

4. Write the updated values to `config.yaml`.

5. Confirm: "✓ {Section} updated."

---
name: 0-setup
description: Setup wizard for the PM Plugin — configures config.yaml and creates the first client
skill-id: bmad-pm-setup
---

# PM Plugin — Setup Skill

## What This Skill Does

Walks the user through configuring `config.yaml` for their business and optionally creates their first client. Every other skill in this plugin reads from `config.yaml` — until it's configured, agents use `{YOUR_COMPANY}` defaults.

## Capabilities

| Code | Name | Description |
|------|------|-------------|
| SW | Setup Wizard | Full interactive setup — walks through all 5 sections and writes config.yaml |
| NC | New Client | Create a new client folder with client.json, meetings/, and materials/ |
| VC | Validate Config | Health check — flags required fields that haven't been set |
| UC | Update Section | Update a single config section without re-running the full wizard |

## On Activation

1. Read `config.yaml` from the plugin root
2. Check if it has been configured (company.name is still `{YOUR_COMPANY}` = first run)
3. If first run: offer to run [SW] setup wizard
4. If already configured: show a summary of current config and offer [VC] validate, [UC] update, or [NC] new client

## Capability Menu

Present this menu after the status check:

```
PM Plugin — Setup

[SW] Setup Wizard     Walk through all 5 config sections
[NC] New Client       Create a new client with their project folder
[VC] Validate Config  Check for unconfigured defaults
[UC] Update Section   Edit a single section

What would you like to do?
```

Load capability files from this directory based on the user's selection.

---
name: create-project
description: End-to-end project setup — collect spec, generate proposal, save project record
menu-code: CP
---

# Create Project (CP)

Sets up a new project for the selected client. Runs all stages in sequence. Pause before creating any invoice (if CRM enabled).

---

## Stage 1 — Load or Collect Spec

### 1a. Check for existing spec

Check `data/clients/{client_slug}/{project_slug}/proposal-spec.json`.

If it exists: load it and display a summary:
```
Found existing spec for {project_slug}. Review:
  Project: {project_name}
  Total: {currency_symbol}{total_ex_tax} ex {tax_label} ({currency_symbol}{total_inc_tax} inc {tax_label})
  Deposit: {currency_symbol}{deposit_inc_tax} inc {tax_label}
  Status: proposal-spec.json loaded

Continue with this spec? [Y / edit]
```
On Y: skip to Stage 2.
On edit: collect updated values (prompt only for fields the user wants to change).

### 1b. Collect new spec (if no existing spec)

First, read `pm-plugin/config.yaml` to get pricing defaults: `currency`, `currency_symbol`, `tax_label`, `tax_percentage`, `default_deposit_percentage`.

Ask for the following:

**Required:**
- `project_slug` — kebab-case identifier (e.g. `scheduling-plugin`)
- `project_name` — display name (e.g. `Scheduling Automation`)
- `total_ex_tax` — total price excluding tax (integer, e.g. `5000`)
- `deposit_percentage` — default from config (`default_deposit_percentage`)

**Derived automatically from config:**
- `tax_percentage` ← from `config.yaml`
- `total_inc_tax` ← `total_ex_tax * (1 + tax_percentage/100)`
- `deposit_ex_tax` ← `total_ex_tax * deposit_percentage / 100`
- `deposit_inc_tax` ← `deposit_ex_tax * (1 + tax_percentage/100)`
- `rd_offset_percentage` ← from `config.yaml` (0 = disabled)
- `rd_effective_cost` ← `round(total_inc_tax * (1 - rd_offset_percentage/100))` if rd_offset_percentage > 0
- `date` ← today's date

**Content fields** (collect interactively):
- `overview` — one paragraph describing what this engagement delivers
- `target_outcome` — the headline result (e.g. "~80% reduction in scheduling time")
- `annual_value` — integer (estimated annual value to client)
- `in_scope` — list of bullet points
- `out_of_scope` — list of bullet points ("List what's explicitly out of scope")
- `milestones` — list of `{week, description}` objects (typically 3–4 entries)
- `client_responsibilities` — list of bullet points
- `passthrough_costs` — list of `{name, amount}` objects (e.g. hosting, API costs)
- `acceptance_criteria` — list of bullet points
- `payment` — optional: `{method, details}` for bank transfer or payment link. Leave blank to omit payment section from proposal.

**Save to file before continuing:**
Write `data/clients/{client_slug}/{project_slug}/proposal-spec.json`.
Create the directory if it doesn't exist.

---

## Stage 2 — Generate Proposal

Run:
```bash
python3 pm-plugin/scripts/generate_proposal.py \
  --client-slug {client_slug} \
  --project-slug {project_slug}
```

On success, report:
```
PROPOSAL GENERATED
  HTML: data/clients/{client_slug}/{project_slug}/proposal.html
  PDF:  data/clients/{client_slug}/{project_slug}/proposal.pdf
```

Display a brief preview of key sections so the user can verify content:
```
PROPOSAL PREVIEW — {project_name}
══════════════════════════════════════
  Client:   {display_name} ({contact_name})
  Date:     {date}
  Total:    {currency_symbol}{total_ex_tax} ex {tax_label} / {currency_symbol}{total_inc_tax} inc {tax_label}
  Deposit:  {currency_symbol}{deposit_inc_tax} inc {tax_label} (due on receipt)
  {if rd_offset_percentage > 0: R&D offset: ~{currency_symbol}{rd_effective_cost} effective cost}

  IN SCOPE ({n} items):
    • {item 1}
    ...

  OUT OF SCOPE ({n} items):
    • {item 1}
    ...

  MILESTONES:
    {week}: {description}
    ...
══════════════════════════════════════
Happy with this? [Y / corrections]
```

On corrections: apply changes to spec, regenerate, re-display.

---

## Stage 3 — Create Invoice (Optional)

**Check:** Read `config.yaml` → `integrations.crm.enabled`.

If `false`: skip this stage and note:
> "CRM integration is disabled — invoice tracking will be local only. Enable it in config.yaml to push invoices to your CRM."

If `true` and user confirmed proposal (Y):

Use the configured CRM MCP server (`integrations.crm.mcp_server_name`) to create a deposit invoice. The MCP server must support a `create_invoice` tool with at least: `contact_id`, `project_id`, `line_items`, `tax_percentage`, `currency`, `due_date`.

Read CRM IDs from `data/clients/{client_slug}/client.json` → `crm.contact_id` and `crm.project_id`.

If CRM IDs are null: ask the user to enter them manually or search their CRM for the client.

Capture the returned `invoice_id`.

---

## Stage 4 — Save Project Record

Write `data/clients/{client_slug}/{project_slug}/project.json`:

```json
{
  "project_slug": "{project_slug}",
  "project_name": "{project_name}",
  "client_slug": "{client_slug}",
  "display_name": "{display_name}",
  "status": "active",
  "created_at": "{ISO 8601}",
  "pricing": {
    "total_ex_tax": {total_ex_tax},
    "tax_percentage": {tax_percentage},
    "tax_label": "{tax_label}",
    "total_inc_tax": {total_inc_tax},
    "deposit_percentage": {deposit_percentage},
    "deposit_ex_tax": {deposit_ex_tax},
    "deposit_inc_tax": {deposit_inc_tax},
    "currency": "{currency}"
  },
  "crm": {
    "enabled": {crm_enabled},
    "contact_id": "{crm_contact_id or null}",
    "project_id": "{crm_project_id or null}",
    "invoices": []
  },
  "deliverables": {
    "proposal_html": "proposal.html",
    "proposal_pdf": "proposal.pdf",
    "proposal_spec": "proposal-spec.json"
  }
}
```

If CRM invoice was created, append to `crm.invoices[]`:
```json
{
  "invoice_id": "{invoice_id}",
  "type": "deposit",
  "amount_ex_tax": {deposit_ex_tax},
  "amount_inc_tax": {deposit_inc_tax},
  "created_at": "{ISO 8601}",
  "status": "draft"
}
```

Update `data/clients/{client_slug}/client.json` → append `{project_slug}` to `projects[]`.

---

## Stage 5 — Summary

```
PROJECT SETUP COMPLETE — {project_name}
══════════════════════════════════════════════

  Client:    {display_name}
  Proposal:  data/clients/{client_slug}/{project_slug}/proposal.html
  Total:     {currency_symbol}{total_inc_tax} inc {tax_label}
  Deposit:   {currency_symbol}{deposit_inc_tax} (due on receipt)
  {if CRM: Invoice: {invoice_id} (draft)}

NEXT STEPS:
  Drop client materials into:  data/clients/{client_slug}/materials/
  Drop meeting transcripts into: data/clients/{client_slug}/meetings/
  Then run /pm:sync → /pm:ingest → /pm:scope

══════════════════════════════════════════════
```

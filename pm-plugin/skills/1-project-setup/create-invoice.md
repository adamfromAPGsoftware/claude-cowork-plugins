---
name: create-invoice
description: Create a deposit or completion invoice in your CRM (requires integrations.crm.enabled: true)
menu-code: CI
---

# Create Invoice (CI)

Creates an invoice in the connected CRM. Only available when `integrations.crm.enabled: true` in `config.yaml`.

## Pre-Check

Read `config.yaml` → `integrations.crm.enabled`.

If `false`:
> "CRM integration is not enabled. To use invoice creation, set `integrations.crm.enabled: true` in config.yaml and configure your CRM MCP server. See SETUP.md for instructions."

Stop here if disabled.

## Steps

1. **Select project and invoice type** — Ask: "Which project are we invoicing? And what type — deposit (first payment) or completion (final payment)?"

2. **Load project record** — Read `data/clients/{client_slug}/{project_slug}/project.json`. Get pricing, CRM IDs.

3. **Confirm CRM IDs** — Check `crm.contact_id` and `crm.project_id`. If null, ask the user to provide them.

4. **Calculate amounts:**
   - Deposit: `deposit_ex_tax`, `deposit_inc_tax` from project.json
   - Completion: `total_ex_tax - deposit_ex_tax` (balance remaining)

5. **Show preview before creating:**
```
INVOICE PREVIEW — {invoice_type} for {project_name}
──────────────────────────────────────────────────
  Client:  {display_name} ({contact_name})
  Amount:  {currency_symbol}{amount_ex_tax} ex {tax_label} / {currency_symbol}{amount_inc_tax} inc {tax_label}
  CRM:     project {crm_project_id} / contact {crm_contact_id}

Create this invoice? [Y / cancel]
```

6. **Create via CRM MCP** — Use the MCP server named in `config.yaml → integrations.crm.mcp_server_name`. The server must support a `create_invoice` tool.

7. **Save to project.json** — Append to `crm.invoices[]`:
```json
{
  "invoice_id": "{returned_id}",
  "type": "{deposit|completion}",
  "amount_ex_tax": {amount},
  "amount_inc_tax": {amount_inc},
  "created_at": "{ISO 8601}",
  "status": "draft"
}
```

8. **Confirm:**
```
INVOICE CREATED
  ID:     {invoice_id}
  Type:   {invoice_type}
  Amount: {currency_symbol}{amount_inc_tax} inc {tax_label}
```

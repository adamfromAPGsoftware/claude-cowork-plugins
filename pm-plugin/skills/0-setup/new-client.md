---
name: new-client
description: Create a new client with folder structure, client.json, and optionally a first project
menu-code: NC
---

# New Client (NC)

Creates a new client folder under `data/clients/` with a `client.json` record, `meetings/` folder for transcripts, and `materials/` folder for client-provided files. Optionally creates a first project under that client.

---

## Step 1 — Collect Client Details

Ask:

> "Let's create a new client. I'll need:
>
> 1. **Client company name** (e.g. "Acme Corp")
> 2. **Client slug** — a short kebab-case ID used for folders (e.g. "acme-corp"). I'll suggest one from the company name.
> 3. **Primary contact name** (e.g. "Jane Smith")
> 4. **Primary contact email**
> 5. **Notes** — any context about this client (optional)"

Auto-suggest `{client_slug}` by lowercasing the company name and replacing spaces with hyphens. Confirm with user before proceeding.

---

## Step 2 — Create Folder Structure

Create the following structure:

```
data/clients/{client_slug}/
  client.json
  meetings/
    .gitkeep
  materials/
    looms/
      .gitkeep
    sheets/
      .gitkeep
    docs/
      .gitkeep
```

Use the Bash tool to create directories:
```bash
mkdir -p pm-plugin/data/clients/{client_slug}/meetings
mkdir -p pm-plugin/data/clients/{client_slug}/materials/looms
mkdir -p pm-plugin/data/clients/{client_slug}/materials/sheets
mkdir -p pm-plugin/data/clients/{client_slug}/materials/docs
```

---

## Step 3 — Write client.json

Write `data/clients/{client_slug}/client.json`:

```json
{
  "client_slug": "{client_slug}",
  "display_name": "{company_name}",
  "contact_name": "{contact_name}",
  "contact_email": "{contact_email}",
  "notes": "{notes}",
  "created_at": "{ISO 8601 timestamp}",
  "crm": {
    "contact_id": null,
    "project_id": null
  },
  "projects": []
}
```

---

## Step 4 — Offer to Create First Project

Tell the user:

> "Client **{company_name}** created at `data/clients/{client_slug}/`.
>
> Drop client materials (Looms, spreadsheets, docs) into `materials/` and meeting transcripts into `meetings/` — the agents will pick them up automatically.
>
> **Ready to set up a project for {company_name}?** A project is a specific body of work (e.g. "scheduling-plugin", "crm-integration"). Each project gets its own proposal, scope map, and automation plan."

If yes: tell the user to run `/pm:new-project` or activate Agent 1 (`/pm:1-project-setup`) to create a project for this client.

If no:
> "Got it. When you're ready:
> - Create a project: `/pm:new-project`
> - Sync meetings/materials: `/pm:sync`
> - Ingest materials: `/pm:ingest`"

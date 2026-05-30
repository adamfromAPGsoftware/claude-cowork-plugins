---
name: sync-client
description: Fetch meetings and emails for a client from the CRM into the local client folder
menu-code: SC
---

# [SC] Sync Client

Fetch all available meetings and communications for this client into the local folder via the `apg-crm` MCP.

## Steps

### Step 1: Confirm slug

If not already in context, ask: "Which client slug do you want to sync?"

### Step 2: Ensure folder exists

If `{clients-dir}/{slug}/` does not exist, create all subdirectories:

```bash
mkdir -p {clients-dir}/{slug}/01-materials/meetings
mkdir -p {clients-dir}/{slug}/01-materials/documents
mkdir -p {clients-dir}/{slug}/01-materials/emails
mkdir -p {clients-dir}/{slug}/02-sales
mkdir -p {clients-dir}/{slug}/00-admin
mkdir -p {clients-dir}/{slug}/03-audit/data
```

### Step 3: Resolve CRM contact

Read `crm.contact_id` from `clients.json` (the client's `crm {}` block). If not set, resolve via the CRM MCP:
- `search_contacts(query: "{company_name}")` → `contact_id`
- If no match: `search_contacts(query: "{contact_email}")` → `contact_id`

If the contact cannot be resolved, tell the user and ask them to confirm the company/email, or to copy materials in manually.

### Step 4: Fetch meetings

1. Call `list_contact_meetings(contact_id: "{contact_id}")` — transcripts are returned inline.
2. Scan existing `{clients-dir}/{slug}/01-materials/meetings/*/metadata.json` for known `recording_id`s.
3. For each new meeting, create `{clients-dir}/{slug}/01-materials/meetings/{YYYY-MM-DD}-{slugified-title}/` and write `transcript.txt` + `metadata.json` (`recording_id`, `title`, `date`, `duration_seconds`, `fathom_url`).

### Step 5: Fetch emails

1. Call `list_contact_emails(contact_id: "{contact_id}")` — full bodies are returned inline.
2. For each new email, write a folder under `{clients-dir}/{slug}/01-materials/emails/` with the body and a `metadata.json` (`from`, `subject`, `date`, message id).

### Step 6: Report

Count what was fetched and report:

```
SYNC COMPLETE — {company_name or slug}

  Transcripts: {N} meetings in clients/{slug}/01-materials/meetings/
  Emails:      {N} emails in clients/{slug}/01-materials/emails/

Next: Run [CO] to see a full status overview, or [GP] to generate a proposal.
```

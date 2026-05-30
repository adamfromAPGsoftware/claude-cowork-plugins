---
name: client-overview
description: Scan a client folder and report what exists, what's missing, and what the next step is
menu-code: CO
---

# [CO] Client Overview

Scan the client folder and produce a concise status report with a recommended next action.

## Steps

### Step 1: Confirm client slug

If not already in context, ask: "Which client? (slug or name)"

### Step 2: Scan the folder

Check all of these paths and note what exists vs what's missing:

```
clients/{slug}/
├── 00-admin/                          ← MSA, contracts
├── 01-materials/meetings/                       ← any transcript files?
├── 01-materials/documents/                      ← any emails, docs, Looms?
├── 02-sales/
│   ├── proposal-spec.json            ← proposal spec written?
│   ├── v*-proposal.pdf               ← proposal PDF rendered? (check for v1, v2, etc.)
│   └── proposal-email.md             ← send email drafted?
├── 03-audit/data/
│   ├── audit-data-lite.json          ← lite structured data from discovery?
│   └── audit-data.json               ← full audit data (post-sign-on)?
├── 01-materials/emails/               ← any follow-up drafts?
└── {NN}-{engagement-slug}/            ← any delivery engagement started?
```

Also check `clients/clients.json` — is this client registered? If yes, note their `portal_url` and `sections` enabled.

### Step 3: Report

Present a clear status table:

```
CLIENT OVERVIEW — {company_name or slug}
══════════════════════════════════════════

FOLDER STATUS:
  Meetings/transcripts:    {count} found / {dates}
  Client materials:        {found or none}
  Proposal spec:           {yes / no}
  Proposal PDF:            {yes / no — if yes, latest version number}
  Follow-up email:         {yes / no}
  Audit data (lite):       {yes / no}
  Audit data (full):       {yes / no}
  In clients.json:         {yes / no — if yes, portal_url}

RECOMMENDED NEXT STEP:
  {one clear action based on what exists}

NOTES:
  {anything unusual — e.g. transcript exists but no close-page, or proposal exists but no email}
```

### Recommended next step logic

| What exists | Recommend |
|-------------|-----------|
| Transcripts, no proposal | [GP] — extract findings and generate proposal PDF |
| Proposal exists, no email | [GP] step 8 only — draft the send email from existing spec |
| Proposal + email exist, no audit-data-lite | [GP] will write it automatically on next run |
| Everything exists | Proposal is ready — attach PDF and send from Gmail |

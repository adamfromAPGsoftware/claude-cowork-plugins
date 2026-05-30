# Audit Setup Wizard [SW]

Verify and configure audit-specific prerequisites. The PM setup (`/pm:0-setup`) must be completed first.

## Step 1: Check PM Setup

Read `{project-root}/apg-pm-plugin/config.yaml`.

If missing or `team_member.setup_completed` is null:
"The PM team setup hasn't been completed. Run `/pm:0-setup` first to configure Google Drive, CRM access, and plugins."
STOP here.

If present: show "PM Setup: Completed ({team_member.name}, {team_member.role})"

## Step 2: Client Data Directory

Read `{project-root}/apg-pm-plugin/config.yaml` for `paths.clients_dir`.

**If PM has a `clients_dir` set:**

Show: "Client data directory (from PM config): `{clients_dir}`"
Ask: "Use the same path for the audit plugin? [Y/n]"

If yes: write it to `{project-root}/apg-audit-plugin/config.yaml` → `paths.clients_dir`.
If no: ask for a custom path (see below).

**If PM has no `clients_dir` (blank or missing):**

There are two scenarios depending on the user's Google Drive access:

**Scenario A: Full Shared Drive access (Founder/Admin)**

Auto-detect the Shared Drive:
```bash
ls ~/Library/CloudStorage/ 2>/dev/null | grep GoogleDrive
ls ~/Library/CloudStorage/GoogleDrive-*/Shared\ drives/ 2>/dev/null
```

If "APG Client Delivery" is visible:
- Construct path: `~/Library/CloudStorage/GoogleDrive-{detected-email}/Shared drives/APG Client Delivery`
- Open in Finder: `open "{path}"`
- Ask user to confirm: "Is this your client data folder?"
- Write to `{project-root}/apg-audit-plugin/config.yaml` → `paths.clients_dir`

**Scenario B: Individual client folders shared (PM/limited access)**

Show: "You don't have the full APG Client Delivery Shared Drive. That's normal for PMs. Leave `clients_dir` blank. When you run any audit skill, it will automatically find client folders in your Google Drive (Shared with me, My Drive, etc.) and save the paths for next time."

Write empty `clients_dir` to config.yaml. The per-client path resolution happens inline when skills activate (see the "Resolve client directory" step in each skill's On Activation).

To manually configure a client folder path, edit `{project-root}/apg-audit-plugin/config.yaml` → `paths.client_paths.{slug}`.

**Verification:**

Verify by running:
```bash
python3 {project-root}/apg-audit-plugin/scripts/_paths.py
```

Show the output. Confirm `clients_dir` resolves correctly.

## Step 3: CRM Data Access

The audit plugin uses the APG CRM as the sole external data connector. All meetings, emails, SMS, and calls are fetched through CRM contact endpoints — no additional integrations required.

### 3a: CRM Connection

Test by calling: `list_contacts(limit: 1)`

If it succeeds: show "CRM: Connected"

If it fails:
```
CRM is not accessible. Make sure the apg-audit plugin is installed:
  claude plugin install audit@apg-plugins
Then re-run this setup step.
```

### 3b: Meeting Data Access

If any client in `clients.json` has a known `crm.contact_id` in their `meta.json`, test meeting access:

Call `list_contact_meetings(contact_id: "{contact_id}", limit: 1)`

If it returns data: show "Meeting sync: Available ({n} meetings found)"
If it returns empty: show "Meeting sync: Available (no meetings recorded yet)"
If it fails: show "Meeting sync: Error — check CRM connectivity"

If no contact_id is available yet: show "Meeting sync: Will be verified on first SU run"

### 3c: Email Data Access

Using the same contact_id from 3b (if available):

Call `list_contact_emails(contact_id: "{contact_id}", limit: 1)`

If it returns data: show "Email sync: Available ({n} emails found)"
If it returns empty: show "Email sync: Available (no emails recorded yet)"
If no contact_id available: show "Email sync: Will be verified on first SU run"

## Step 4: CRM Access

Test CRM by calling:
```
mcp__plugin_audit_apg-crm__list_contacts(limit=1)
```

If it works: "CRM: Connected"
If it fails: "CRM: Not accessible. Make sure the `audit` plugin is installed (`claude plugin install audit@apg-plugins`)."

## Step 5: Client Folder Structure

Ask which client to verify (or verify all).

For each selected client, verify the local folder structure exists (use the `clients_dir` configured in Step 2):
```
{clients_dir}/{slug}/
  00-admin/                   {exists/missing}
  01-materials/meetings/      {exists/missing}
  01-materials/documents/     {exists/missing}
  01-materials/emails/        {exists/missing}
  02-sales/                   {exists/missing}
  03-audit/data/              {exists/missing}
  03-audit/deliverables/      {exists/missing}
  03-audit/handoff/           {exists/missing}
  _archive/                   {exists/missing}
```

Create any missing directories:
```bash
mkdir -p "{clients_dir}/{slug}/00-admin" "{clients_dir}/{slug}/01-materials/meetings" "{clients_dir}/{slug}/01-materials/documents" "{clients_dir}/{slug}/01-materials/emails" "{clients_dir}/{slug}/02-sales" "{clients_dir}/{slug}/03-audit/data" "{clients_dir}/{slug}/03-audit/deliverables" "{clients_dir}/{slug}/03-audit/handoff" "{clients_dir}/{slug}/_archive"
```

## Step 6: Verification Report

```
APG Audit Setup -- Verification Report
=======================================
PM Setup:            Completed ✓
CRM:                 Connected ✓  (or: Not accessible — see Step 3a)
Meeting sync:        Available ✓  (or: Will verify on first SU run)
Email sync:          Available ✓  (or: Will verify on first SU run)
Client folders:      {N} clients verified ✓

Status: READY -- run /audit:3-audit-extractor to begin
```

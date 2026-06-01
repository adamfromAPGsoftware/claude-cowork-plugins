# Setup Integrations [SI]

Configure Google Sheets lead capture and optional webhook destinations.
Every form submission fans out to all enabled destinations — best-effort alongside the CRM.

---

## On Entry

Read `{project-root}/marketing-plugin/config.yaml`. Check `integrations.google_sheets`:

**If already configured (`enabled: true` and `spreadsheet_id` set):**
```
Google Sheets integration is active.

  Sheet URL: {integrations.google_sheets.spreadsheet_url}
  Shared with: {integrations.google_sheets.share_with_email}
  Created: {integrations.google_sheets.created_at}

What would you like to do?
  1. Show sheet URL
  2. Reconfigure (create a new sheet)
  3. Add or update webhook destinations
  4. Done
```

**If not configured:** proceed with setup below.

---

## Step 1 — Explain

Say:

```
Let's connect your lead capture to Google Sheets.

Every lead submitted from your landing page will be appended to a Google Sheet
in real time — alongside your CRM. It's a zero-effort safety net that gives you
(or your client) instant visibility into who's coming in.

This uses the same Google service account already set up for GA4 analytics.
You just need two extra APIs enabled on your GCP project — takes about 60 seconds.

Let's check if that's already done.
```

---

## Step 2 — Verify Prerequisites

Check that `GOOGLE_APPLICATION_CREDENTIALS` is set in `.env` and the file exists.

Run:
```bash
cd {project-root} && python3 marketing-plugin/scripts/create-leads-sheet.py \
    --campaign-id {active_campaign_id} --dry-run
```

Show the output. If it errors with a missing credentials file or env var, say:

```
GOOGLE_APPLICATION_CREDENTIALS is not set.

Set it in your .env file:
  GOOGLE_APPLICATION_CREDENTIALS=ga4-service-account.json

If you don't have a service account yet:
  1. Go to: console.cloud.google.com/iam-admin/serviceaccounts
  2. Select your project
  3. Create a service account → download the JSON key
  4. Save it to the project root and set GOOGLE_APPLICATION_CREDENTIALS in .env

Come back once that's done.
```

If credentials are present, continue to Step 3.

---

## Step 3 — Enable Google APIs

Say:

```
Your service account is configured. Now enable two APIs on your GCP project
(if not already done):

  1. Open this URL: https://console.cloud.google.com/apis/library?project={gcp_project_id}
     (Your project ID is in ga4-service-account.json → "project_id")

  2. Search for and enable:
     • Google Sheets API
     • Google Drive API

  Each takes about 30 seconds. Type 'done' when both are enabled.
```

Wait for user to confirm, then proceed.

---

## Step 4 — Share Email

Ask:

```
What email address should the sheet be shared with?
This person will get Editor access and a notification from Google.

(Default: {config.company.email} — press Enter to use this)
```

Store the answer as `{share_email}`.

---

## Step 5 — Create the Sheet

Run:
```bash
cd {project-root} && python3 marketing-plugin/scripts/create-leads-sheet.py \
    --campaign-id {active_campaign_id} \
    --execute \
    --share-with {share_email}
```

Show the output. On success, extract and display:

```
Google Sheet created:

  URL:        {spreadsheet_url}
  Shared with: {share_email}

Bookmarking this link now — every lead will appear here in real time
once your worker is redeployed (Step 6 below).
```

On failure with a 403 or API-not-enabled error:
```
The API isn't enabled yet — Google returned a 403.
Go to: https://console.cloud.google.com/apis/library
Enable: Google Sheets API AND Google Drive API
Then type 'retry' to try again.
```

---

## Step 6 — Optional Webhooks

Ask:

```
Do you want leads sent anywhere else?

For example:
  • HubSpot CRM webhook
  • n8n / Make / Zapier automation
  • A custom POST endpoint

Each destination receives the same JSON payload as the Sheet.
(Type 'skip' if Google Sheets is enough for now)
```

For each webhook they want to add:
1. Ask for a label: "What do you want to call this destination? (e.g. HubSpot, n8n workflow)"
2. Ask for the URL: "What's the POST endpoint URL?"
3. Optionally offer to send a test payload via `curl -s -X POST {url} -H 'Content-Type: application/json' -d '{...}'`
4. Write to `config.yaml`:

```yaml
integrations:
  webhooks:
    - name: {label}
      url: {url}
      enabled: true
```

Repeat until they type 'done' or 'skip'.

---

## Step 7 — Redeploy Workers

Check `campaign.json` → `lead_capture.form_webhook_url`. If a worker is deployed:

```
Your lead capture worker is already deployed:
  {campaign.name} → {form_webhook_url}

Redeploy now to enable Google Sheets appending for live traffic? (yes / no)
```

If yes, run:
```bash
cd {project-root} && python3 marketing-plugin/scripts/setup-lead-webhook.py \
    --campaign-id {active_campaign_id} --execute
```

Show the output.

---

## Step 8 — Completion Summary

```
Lead capture destinations configured:

  1. CRM          → {crm.api_base_url or "(not set)"}
  2. Google Sheet → {spreadsheet_url}
  3. Meta CAPI    → Pixel {tracking.meta_pixel_id}
  {4+. Webhooks if configured}

Every lead now flows to all active destinations in real time.
Sheet link to share with your client: {spreadsheet_url}
```

---

## Important Notes

- The Google Sheet is owned by the service account, not your Google account. The `--share-with`
  email gives you Editor access. If the GCP project is ever deleted, the sheet goes with it.
  For long-term client work, consider exporting or migrating the sheet to a client-owned Drive.

- The service account's private key is stored as a Cloudflare Worker secret (`GOOGLE_SA_PRIVATE_KEY`).
  It is never written to any file or visible in logs.

- Lead appending is best-effort — a Sheets API failure never blocks the lead submission.
  Leads always land in the CRM first.

---

## Section 2 — Calendar Booking Setup

Configure the booking link shown after form submission, and set up automated email reminders.

### On Entry

Read `{project-root}/marketing-plugin/config.yaml`. Check `booking.booking_url`:

**If already configured (`booking_url` is non-empty):**
```
Calendar booking is already configured.

  Provider:    {booking.provider}
  Booking URL: {booking.booking_url}
  Reminders:   {booking.reminder_workflow_id or "not configured"}

What would you like to do?
  1. View booking URL
  2. Reconfigure
  3. Set up reminders (if not done yet)
  4. Skip
```

**If not configured:** proceed with setup below.

---

### Step C1 — Explain

Say:

```
Let's connect a booking calendar so leads can schedule a call straight after submitting the form.

We recommend cal.com — it's free, has a public API for automated reminders, and works
out of the box with no credit card required.

If you already have a cal.com account, you just need your username and event slug.
If not, sign up at cal.com (takes 2 minutes) and create an event type first.
```

---

### Step C2 — Collect Credentials

Ask:

```
What's your cal.com username?
(The part after cal.com/ — e.g. for cal.com/{YOUR_HANDLE} it's "{YOUR_HANDLE}")
```

Store as `{cal_username}`.

Ask:

```
What's the event slug for the booking type you want to use?
(The second part of the URL — e.g. for cal.com/{YOUR_HANDLE}/30-minute-chat it's "30-minute-chat")
```

Store as `{cal_event_slug}`.

Compute and display:

```
Booking URL: https://cal.com/{cal_username}/{cal_event_slug}

Verifying this URL is publicly accessible...
```

---

### Step C3 — Verify URL

Use Exa to confirm the page exists:

```
mcp__exa__web_fetch_exa({ url: "https://cal.com/{cal_username}/{cal_event_slug}" })
```

**If accessible (HTTP 200, page content returned):**
```
✓ https://cal.com/{cal_username}/{cal_event_slug} — accessible
```

**If 404 or error:**
```
⚠ That URL returned an error.

Common fixes:
  • Check your username is correct (go to cal.com → Settings → Profile → Username)
  • Check the event slug is correct (go to cal.com → Event Types → edit → URL)
  • Make sure the event type is set to "Public"

Fix the issue and type 'retry' to try again, or 'skip' to configure manually later.
```

---

### Step C4 — Set Up Email Reminders

Say:

```
Now let's set up automatic email reminders for anyone who books a meeting.
Recommended: 1 day before, 1 hour before, and 10 minutes before.
```

Check if `CAL_COM_API_KEY` is in the environment:

**If `CAL_COM_API_KEY` is set:**

```
Cal.com API key found. Creating reminder workflows automatically...
```

Run:
```bash
cd {project-root} && python3 marketing-plugin/scripts/setup-cal-reminders.py \
    --username {cal_username} \
    --event-slug {cal_event_slug}
```

Show output. On success, extract `reminder_workflow_id` from the output JSON and store it.

```
✓ 3 reminder workflows created and attached to {cal_event_slug}:
  • 1 day before  — "Your meeting is tomorrow"
  • 1 hour before — "Your meeting starts in 1 hour"
  • 10 min before — "Your meeting starts in 10 minutes"
```

**If `CAL_COM_API_KEY` is NOT set:**

```
CAL_COM_API_KEY not found in .env — set it to automate this step.

To get your API key:
  1. Go to cal.com → Settings → Developer → API Keys
  2. Create a new key and add it to your .env file:
     CAL_COM_API_KEY=cal_live_xxxxxxxxxxxx

For now, set up reminders manually (takes ~3 minutes):
  1. Go to cal.com → Settings → Workflows
  2. Click "Create workflow"
  3. Trigger: "Before event" — set to 1440 minutes (1 day)
     Action: Email attendee — Subject: "Your meeting is tomorrow"
     Body: "Hi {ATTENDEE_NAME}, this is a reminder that your meeting with {ORGANISER_NAME}
            is scheduled for tomorrow at {EVENT_TIME}. Looking forward to speaking with you."
  4. Attach to your "{cal_event_slug}" event type
  5. Repeat for: 60 minutes (1 hour before) and 10 minutes before

Type 'done' when reminders are configured, or 'skip' to do this later.
```

---

### Step C5 — Write Config

Update `config.yaml`:

```yaml
booking:
  provider: "cal.com"
  username: "{cal_username}"
  event_slug: "{cal_event_slug}"
  booking_url: "https://cal.com/{cal_username}/{cal_event_slug}"
  reminder_workflow_id: "{workflow_id or ''}"
```

If there is an active campaign, also update `campaign.json` → `lead_capture.booking_url`:

```json
"lead_capture": {
  ...existing fields...,
  "booking_url": "https://cal.com/{cal_username}/{cal_event_slug}"
}
```

---

### Step C6 — Confirmation

```
Calendar booking configured:

  Booking URL:  https://cal.com/{cal_username}/{cal_event_slug}
  Reminders:    {configured / manual setup required}

When leads submit the form, they'll be directed to this link to book a call.
Run [VT] Verify Tracking to confirm the full funnel works end-to-end.
```

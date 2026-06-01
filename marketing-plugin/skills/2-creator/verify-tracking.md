---
name: verify-tracking
description: Verify Meta Pixel and GA4 are firing correctly on the deployed landing page — uses Exa for current verification methods, then walks through browser-based confirmation steps.
menu-code: VT
---

# Verify Tracking [VT]

Confirm Meta Pixel and GA4 are both firing on the live landing page before launching any ad spend. Uses Exa to pull current verification methods, then presents a step-by-step checklist the user completes in their browser.

## Prerequisites

- Landing page deployed (`landing_page.status = "deployed"`)
- Meta Pixel and GA4 tracking injected (`[DP]` completed)
- Chrome browser recommended (Pixel Helper extension required)

## Process

### Step 1 — Load Tracking Config

Read `campaign.json`. Show:

```
═══ TRACKING VERIFICATION ═══

Campaign:          {campaign.name}
Landing page:      {landing_page.full_url}
Meta Pixel ID:     {tracking.meta_pixel_id or "⚠ NOT SET — run [DP] first"}
GA4 Measurement:   {tracking.ga4_measurement_id or "⚠ NOT SET — run [DP] first"}
```

If either tracking ID is null, stop: "Tracking IDs not injected. Run [DP] first."

---

### Step 2 — Fetch Current Verification Methods

Use Exa to get up-to-date verification guidance:

```
mcp__exa__web_search_exa({
  query: "verify Meta Pixel firing 2025 Pixel Helper Chrome extension test PageView Lead event",
  num_results: 2
})
mcp__exa__web_search_exa({
  query: "verify GA4 tracking firing 2025 DebugView real-time report page_view event",
  num_results: 2
})
```

Note any new tools or methods Meta or Google have released. Incorporate them into the checklist below.

---

### Step 3 — Meta Pixel Verification

Present these steps:

```
META PIXEL VERIFICATION
═══════════════════════

Tool: Meta Pixel Helper Chrome Extension
Install: https://chromewebstore.google.com/detail/meta-pixel-helper/fdgfkebogiimcoedlicjlajpkdmockpc

Steps:
1. Install Meta Pixel Helper if not already installed
2. Open {landing_page.full_url} in Chrome
3. Click the Meta Pixel Helper icon in your Chrome toolbar

What to look for:
✓ Green icon = pixel found and firing
✓ Pixel ID shown = {tracking.meta_pixel_id}
✓ "PageView" event listed = base code working

If red icon or wrong pixel ID:
→ Check that the pixel code was injected correctly in [DP]
→ Check pixel ID in campaign.json matches your Meta Events Manager pixel

4. Test the Lead event:
   - Fill in the form on the landing page with test data (e.g. name: "Test User", email: "test@test.com")
   - Submit the form
   - Check Pixel Helper: "Lead" event should now appear in the list

What to look for on Lead:
✓ "Lead" event appears after form submit
✓ No errors shown in Pixel Helper
```

Mark off:
```
Meta Pixel:
[ ] Pixel Helper shows green icon
[ ] Pixel ID matches {tracking.meta_pixel_id}
[ ] PageView event fires on page load
[ ] Lead event fires on form submit
```

---

### Step 4 — GA4 Verification

Present these steps:

```
GA4 VERIFICATION
════════════════

Two methods — use whichever is faster:

METHOD A — GA4 DebugView (recommended)
1. Open {landing_page.full_url}?debug_mode=1 in Chrome
   (The ?debug_mode=1 parameter activates GA4 debug mode for this session)
2. Open GA4: analytics.google.com → select property for {tracking.ga4_measurement_id}
3. Go to Admin → DebugView
4. You should see your session appear under "Debug devices" within ~30 seconds

What to look for:
✓ Your session appears in DebugView
✓ "page_view" event fires immediately on load
✓ Event parameters include: page_location = {landing_page.full_url}

Test generate_lead event:
1. Submit the landing page form (use test data)
2. Check DebugView: "generate_lead" event should appear

What to look for:
✓ "generate_lead" event fires after form submit
✓ No console errors related to gtag

METHOD B — GA4 Realtime Report (if DebugView isn't available)
1. Open {landing_page.full_url} in Chrome
2. In GA4 → Reports → Realtime
3. Look for active users on your page (may take 1–2 minutes to appear)
```

Mark off:
```
GA4:
[ ] Session appears in GA4 DebugView (or Realtime)
[ ] page_view event fires on page load
[ ] generate_lead event fires on form submit
[ ] Measurement ID matches {tracking.ga4_measurement_id}
```

---

### Step 5 — UTM Parameter Test

Verify UTM tracking is captured end-to-end:

```
UTM PARAMETER TEST
══════════════════

1. Open this URL in Chrome (simulates a Meta ad click):
   {landing_page.full_url}?utm_source=meta&utm_medium=paid&utm_campaign={tracking.utm_campaign}&utm_content=test-creative

2. In GA4 DebugView, check that the page_view event includes:
   - source: meta
   - medium: paid
   - campaign: {tracking.utm_campaign}

3. After 24 hours, verify in GA4 → Acquisition → Traffic acquisition:
   - "meta / paid" should appear as a traffic source
```

Mark off:
```
UTM:
[ ] UTM URL loads correctly (no redirect errors)
[ ] GA4 DebugView shows correct source/medium/campaign on page_view
```

---

### Step 6 — Meta Events Manager Verification (Optional but Recommended)

```
META EVENTS MANAGER CHECK
═════════════════════════

1. Open Meta Events Manager: business.facebook.com/events_manager
2. Select your pixel: {tracking.meta_pixel_id}
3. Go to "Test Events" tab
4. Enter your landing page URL: {landing_page.full_url}
5. Click "Open Website" — this loads your page in a test session

What to look for:
✓ PageView event appears in the Events Manager feed
✓ Lead event appears after form submission
✓ Event match quality: "Good" or "Great"
✓ No duplicate events firing

[ ] Events Manager shows PageView + Lead firing correctly
```

---

### Step 6A — Google Sheets Verification

**Skip this step if** `integrations.google_sheets.enabled` is not `true` in `config.yaml`.

```
GOOGLE SHEETS VERIFICATION
═══════════════════════════

You submitted a test form in Step 3. Open the sheet now and confirm the row appeared.

Sheet: {integrations.google_sheets.spreadsheet_url}

What to look for:
✓ A new row with your test data (name, email, timestamp)
✓ UTM columns populated (source: meta, medium: paid)
✓ Campaign ID column matches {campaign_id}
```

Mark off:
```
Google Sheets:
[ ] Test lead row visible with correct data
[ ] UTM columns populated
```

If the row is missing:
- Check that the worker was redeployed after Sheets was configured (run [SI] → Step 7)
- Check Cloudflare Worker logs for errors: `wrangler tail {worker_name}`

---

### Step 6B — Calendar Link Verification

**Skip this step if** neither `booking.booking_url` (config.yaml) nor `lead_capture.booking_url` (campaign.json) is set.

Load the booking URL: prefer `lead_capture.booking_url` from campaign.json, fall back to `booking.booking_url` from config.yaml.

Fetch the page to confirm it's live:

```
mcp__exa__web_fetch_exa({ url: "{booking_url}" })
```

Display result:
```
CALENDAR LINK VERIFICATION
═══════════════════════════

Booking URL: {booking_url}
Status:      {✓ Accessible / ⚠ Not found — check username and event slug in config.yaml}
```

If accessible, present these steps:

```
Manual verification (takes 2 minutes):

1. Open {booking_url} in your browser
2. Confirm the calendar loads with available time slots
3. Book a test slot (use your own email — you'll receive reminder emails)
4. Check your email for the booking confirmation
5. Wait a few minutes and check for the first reminder email
   (If you just set up reminders via API, they may be in test/sandbox mode)
6. Cancel the test booking after confirming everything works

What to look for:
✓ Calendar loads and shows available times
✓ You can select a slot and complete a booking
✓ Booking confirmation email arrives
✓ Reminder emails arrive at configured intervals
```

Mark off:
```
Calendar:
[ ] Booking URL loads with available slots
[ ] Test booking completed successfully
[ ] Confirmation email received
[ ] Reminder emails confirmed (or manually verified in Cal.com workflow settings)
[ ] Test booking cancelled
```

---

### Step 6C — Full Funnel Test

End-to-end manual test — run this regardless of which integrations are active.

```
FULL FUNNEL TEST
════════════════

Complete this in your browser before launching any ad spend.

1. Open this URL (simulates a Meta ad click with UTM tracking):
   {landing_page.full_url}?utm_source=meta&utm_medium=paid&utm_campaign={tracking.utm_campaign}&utm_content=funnel-test

2. Fill in the form with real test data (use your own email):
   • Name:    Test User
   • Email:   {your email}
   • Company: Test Co
   • (fill remaining fields with realistic values)

3. Submit the form and check every destination:

[ ] Thank-you / redirect page loads correctly after submit
[ ] CRM: lead appears in {crm.default_pipeline} pipeline
[ ] Google Sheet: new row appears (if configured)
[ ] Meta Pixel Helper: "Lead" event fires on submit
[ ] GA4 DebugView: "generate_lead" event fires on submit
[ ] Booking link: cal.com page loads (if redirect is configured)
[ ] Confirmation email: arrives in your inbox within 2 minutes

4. If you completed a test booking in Step 6B:
[ ] Reminder emails confirmed working
[ ] Test booking cancelled in cal.com

Note: Delete the test lead from CRM and Google Sheet after confirming everything.
You can ignore the Meta/GA4 test events — they won't affect campaign data.
```

---

### Step 7 — Results and Sign-Off

Ask the user to confirm all checks:

```
Tracking verification complete?

All checks passed? [yes / some failed]
```

**On "yes" — all passed:**

Update `campaign.json`:
- `tracking.verified_at` = current ISO 8601 timestamp

Build the notes string dynamically based on which steps ran:
- Base: `"Meta Pixel {meta_pixel_id} confirmed: PageView + Lead firing. GA4 {ga4_measurement_id} confirmed: page_view + generate_lead firing. UTM capture verified."`
- If Step 6A ran: append `" Google Sheets: test lead row confirmed."`
- If Step 6B ran: append `" Calendar: {booking_url} accessible, test booking confirmed."`
- If Step 6C ran: append `" Full funnel test passed — all destinations verified."`

Add to `approval_log`:
```json
{
  "gate": "tracking_verified",
  "status": "approved",
  "timestamp": "{ISO 8601 now}",
  "notes": "{dynamically built notes string}"
}
```

```
Tracking Verified — {campaign.name}

Meta Pixel:    {meta_pixel_id} ✓ (PageView + Lead firing)
GA4:           {ga4_measurement_id} ✓ (page_view + generate_lead firing)
UTM capture:   ✓
Google Sheets: {✓ confirmed / — not configured}
Calendar:      {✓ confirmed / — not configured}
Full funnel:   ✓ all destinations verified

Next: Launch the campaign [GO]
```

**On "some failed":**

Ask which checks failed. Based on the failure:
- Pixel not found → re-inject tracking via [DP], check for typo in pixel ID
- Lead event not firing → check that the form submit JS was injected correctly
- GA4 not appearing → check measurement ID format (should start with G-), check that `<head>` injection is before `</head>`
- UTM not captured → check URL encoding, ensure no redirect strips params
- Sheet row missing → redeploy worker after [SI] Sheets setup, check Cloudflare Worker logs
- Calendar 404 → check `booking.username` and `booking.event_slug` in config.yaml, ensure event type is set to Public
- CRM lead missing → check `crm.api_base_url` in config.yaml and worker environment variables

---

## Error Handling

- Pixel Helper shows red → pixel code not in the HTML, or pixel ID mismatch
- GA4 DebugView shows no session → debug_mode=1 param may not work for all setups — try the GA4 Test Stream method instead
- Events firing multiple times → duplicate pixel/GA4 snippet injected — check the HTML for two `fbq('init')` or two `gtag` blocks
- Form submit not triggering events → check browser console for JS errors, check that the form selector matches the actual form element in the HTML

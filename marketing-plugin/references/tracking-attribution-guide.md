# Tracking & Attribution Guide

Operational reference for the three-layer tracking stack (Meta Pixel, Conversions API, GA4), UTM conventions, verification procedures, and iOS 14.5+ attribution impact.

---

## Three-Layer Tracking Stack

campaigns use three independent tracking layers. Each serves a different purpose and compensates for the others' blind spots.

### Layer 1: Meta Pixel (Browser-Side)

**What it does:** JavaScript snippet that fires events in the user's browser when they visit the landing page or submit a form.

**Events fired:**
- `PageView` — on every page load (automatic)
- `Lead` — on form submission
- `ViewContent` — on landing page load (optional, for retargeting)

**Strengths:**
- Automatic audience building (retargeting, lookalike seeds)
- Real-time optimization signal for Meta's algorithm
- Easy to implement (script tag in HTML)

**Weaknesses:**
- Blocked by ad blockers (~25-30% of desktop users)
- Blocked by iOS 14.5+ App Tracking Transparency (~60% of iOS users opt out)
- Cookie restrictions in Safari (7-day ITP limit on third-party cookies)
- Not server-side — depends on browser executing JavaScript

**Implementation:** Injected into landing page via `components/tracking.html` template. Pixel ID from `campaign-data.json → tracking.meta_pixel_id`.

### Layer 2: Conversions API — CAPI (Server-Side)

**What it does:** Server-to-server event reporting. When a lead submits a form, the Cloudflare Worker webhook sends the event directly to Meta's servers — bypassing browser restrictions entirely.

**Events fired:**
- `Lead` — on form submission (via webhook worker)

**Strengths:**
- Not affected by ad blockers, browser privacy settings, or iOS ATT
- Recovers 15-30% of conversions that Pixel misses
- Higher data quality (server-validated, no JavaScript errors)
- Improved Event Match Quality (EMQ) from server-side user data

**Weaknesses:**
- Requires server infrastructure (Cloudflare Worker)
- Must implement deduplication with Pixel events (both fire on same conversion)
- 2-7 day validation period after setup before Meta confirms integration

**Implementation:** Cloudflare Worker deployed via `setup-lead-webhook.py`. Fires to `POST https://graph.facebook.com/v25.0/{pixel_id}/events`.

**Deduplication:** Both Pixel and CAPI fire on the same form submission. Meta deduplicates using the `event_id` field — the landing page JavaScript generates a unique `event_id` per form submission and includes it in both the browser Pixel event and the webhook payload sent to CAPI. Meta matches on `event_id` + `event_name` and counts only once.

### Layer 3: GA4 (Independent Measurement)

**What it does:** Google Analytics 4 tracking, completely independent of Meta. Provides a second-opinion view of landing page traffic and conversions.

**Events fired:**
- `page_view` — automatic on page load
- `generate_lead` — on form submission
- Custom events: `quiz_complete`, `quiz_open`, `booking_complete` (if applicable)

**Strengths:**
- Independent from Meta — serves as verification layer
- Rich traffic source analysis (organic vs paid vs direct)
- UTM parameter tracking for cross-platform attribution
- Funnel visualization and user flow analysis

**Weaknesses:**
- Also browser-side (affected by ad blockers, though less than Meta Pixel)
- Not connected to Meta's optimization algorithm
- Typically shows 10-30% fewer conversions than Meta reports

**Implementation:** GA4 property created via `setup-ga4-property.py`. Measurement ID from `campaign-data.json → tracking.ga4_measurement_id`. Injected via `components/tracking.html`.

### How They Work Together

```
User clicks Meta ad → lands on page
  ├── Meta Pixel fires PageView (browser) ─────────┐
  ├── GA4 fires page_view (browser)                 │
  │                                                  │
  User submits form                                  │
  ├── Meta Pixel fires Lead (browser) ──────────────┤── Meta deduplicates
  ├── GA4 fires generate_lead (browser)             │   (counts once)
  ├── Form webhook → Cloudflare Worker              │
  │   ├── Creates CRM lead                          │
  │   └── CAPI fires Lead (server) ────────────────┘
  │
  Result: Meta sees 1 lead (deduped), GA4 sees 1 lead (independent)
```

**Discrepancy is normal:** GA4 will typically show 10-30% fewer conversions than Meta due to:
- GA4 uses last-click attribution by default; Meta uses click-through + view-through
- GA4 doesn't count view-through conversions (user saw ad but clicked later via direct/organic)
- Different cookie windows (GA4: session-based by default; Meta: 7-day click, 1-day view)

**When to investigate:** If GA4 shows >40% fewer conversions than Meta, check:
1. Is the Pixel double-firing? (Check with Pixel Helper)
2. Is CAPI deduplication working? (Check Events Manager for duplicate events)
3. Is GA4 tracking code loading correctly? (Check GA4 DebugView)

---

## UTM Parameter Naming Conventions

All Meta ad landing URLs must include UTM parameters for GA4 tracking and cross-platform attribution.

### Standard Format

```
https://landing-page.com/?utm_source=meta&utm_medium=paid&utm_campaign={campaign_slug}&utm_content={angle_name}&utm_term={audience_segment}
```

### Field Definitions

| Parameter | Value | Example |
|-----------|-------|---------|
| `utm_source` | Always `meta` | `meta` |
| `utm_medium` | Always `paid` | `paid` |
| `utm_campaign` | Kebab-case campaign name from campaign-data.json | `ai-scoping-engine-lead-gen-apr-2026` |
| `utm_content` | Angle name or creative variant identifier | `drowning-in-admin-v1` |
| `utm_term` | Audience segment (ad set level) | `au-smb-owners-broad` |

### Rules

- Always kebab-case (lowercase, hyphens, no spaces)
- `utm_source` and `utm_medium` are fixed — never change them
- `utm_campaign` matches campaign-data.json `tracking.utm_campaign`
- `utm_content` enables creative-level attribution in GA4
- `utm_term` enables audience-level attribution in GA4
- Maximum 50 unique utm_source values per GA4 property (Meta limit for integration)

### Where UTMs Are Set

- Stored in `campaign-data.json → tracking` section (source, medium, campaign)
- Content-level UTMs set per creative when building ad landing URLs
- Landing page JavaScript captures UTMs from URL on load and stores in `sessionStorage`
- Form submission includes stored UTMs in hidden fields → webhook → CRM lead record

---

## Verification Checklist

Run this checklist after deploying a new landing page and before activating ads.

### Meta Pixel Verification

1. Install **Meta Pixel Helper** Chrome extension
2. Load the landing page
3. Verify:
   - [ ] `PageView` event fires on load
   - [ ] Pixel ID matches `tracking.meta_pixel_id` in campaign-data.json
   - [ ] No errors or warnings in Pixel Helper
4. Submit a test lead form
5. Verify:
   - [ ] `Lead` event fires on form submission
   - [ ] Event parameters present: `content_name` (campaign name)
6. Check **Meta Events Manager** → Data Sources → select Pixel:
   - [ ] Events appearing in real-time view
   - [ ] No "event received but not matched" warnings

### CAPI Verification

1. Submit a test lead via the landing page form
2. Check **Cloudflare Worker logs** (Cloudflare Dashboard → Workers → lead-capture-{campaign-id} → Logs):
   - [ ] Worker received the form submission
   - [ ] CRM lead created (check CRM for test lead)
   - [ ] CAPI event sent successfully (200 response from Meta)
3. Check **Meta Events Manager** → Data Sources → select Pixel → Server Events:
   - [ ] Server event received within 5 minutes
   - [ ] Event shows as "Deduplicated" (not counted twice alongside Pixel event)
4. Check **Event Match Quality (EMQ):**
   - [ ] EMQ score visible (may take 24-48 hours after first event)
   - [ ] Target: 6.0+ out of 10

### GA4 Verification

1. Open **GA4 DebugView** (GA4 Admin → DebugView, requires GA4 Debugger Chrome extension)
2. Load the landing page with UTM parameters in the URL
3. Verify:
   - [ ] `page_view` event fires
   - [ ] `session_start` event fires
   - [ ] UTM parameters visible in event parameters
4. Submit a test lead form
5. Verify:
   - [ ] `generate_lead` event fires
   - [ ] Event label includes `utm_campaign` value
6. Check **GA4 → Reports → Traffic Acquisition:**
   - [ ] "meta / paid" appears as a source/medium
   - [ ] Campaign name appears in campaign dimension

### Cross-Layer Deduplication Test

1. Submit one test lead
2. Wait 5 minutes
3. Check Meta Events Manager:
   - [ ] Shows exactly 1 Lead event (not 2)
   - [ ] Event shows both "Browser" and "Server" sources
   - [ ] Deduplication status: "Deduplicated"
4. Check GA4:
   - [ ] Shows exactly 1 `generate_lead` event
5. Check CRM:
   - [ ] Shows exactly 1 new lead record

---

## Event Match Quality (EMQ)

EMQ measures how effectively Meta matches server-side CAPI events to Facebook user profiles. Higher EMQ = better attribution = better optimization.

### Target Score: 6.0+ out of 10

### How to Check

Meta Events Manager → Data Sources → select Pixel → Overview → Event Match Quality

### Fields That Improve EMQ

| Field | Impact | Implementation |
|-------|--------|----------------|
| Email (hashed SHA256) | High | Captured from form, hashed in Worker before sending |
| Phone (hashed SHA256) | High | Captured from form (if provided), hashed in Worker |
| Client IP address | Medium | Extracted from `CF-Connecting-IP` header in Worker |
| Client User Agent | Medium | Extracted from `User-Agent` header in Worker |
| `fbc` cookie | High | Click ID from Meta ad click, captured by landing page JS, forwarded in form data |
| `fbp` cookie | Medium | Browser ID, captured by landing page JS, forwarded in form data |
| External ID | Low | CRM lead ID (optional) |

### Current Implementation Coverage

The lead capture Worker (`setup-lead-webhook.py`) sends:
- `em` — SHA256 hashed email (always available from form)
- `ph` — SHA256 hashed phone (when provided in form)
- `client_ip_address` — from Cloudflare `CF-Connecting-IP` header
- `client_user_agent` — from `User-Agent` header
- `fbc` — from form hidden field (captured by landing page JS from `_fbc` cookie)
- `fbp` — from form hidden field (captured by landing page JS from `_fbp` cookie)

This covers all high-impact fields. EMQ of 6.0+ is achievable with this configuration.

---

## iOS 14.5+ Impact

Since iOS 14.5 (April 2021), Apple requires apps to ask permission before tracking. ~60% of iOS users opt out. This permanently affects Meta ad tracking.

### What's Lost

| Affected Area | Impact |
|---------------|--------|
| Conversion reporting | 15-30% of conversions underreported |
| Reporting delay | Up to 72 hours for some conversions to appear |
| Breakdown data | Age, gender, placement breakdowns limited |
| Attribution window | Reduced from 28-day to 7-day click, 1-day view (default) |
| Retargeting pools | Smaller website visitor audiences |
| Lookalike quality | Seed audiences may be less complete |

### Mitigations (Already Implemented)

1. **CAPI (Server-side tracking)** — bypasses browser ATT restrictions. The lead capture Worker fires events server-to-server.
2. **UTM parameters** — user-controlled tracking that works regardless of iOS settings. GA4 captures UTMs independently.
3. **First-party data** — CRM lead records are unaffected by iOS restrictions. The form-to-CRM pipeline captures all lead data.

### Practical Guidance

- **Reported CPA will be higher than actual.** Meta undercounts conversions due to iOS opt-outs. Actual CPA is likely 10-25% lower than reported.
- **Use GA4 as a secondary signal.** If Meta says 10 leads and GA4 says 8, actual is probably 12-15 (accounting for both platforms' blind spots).
- **Don't over-optimize on Meta's reported numbers.** An ad showing $60 CPA might actually be $45-50. Wait for more data before killing.
- **7-day click attribution window** is the default and most reliable. Don't compare against campaigns that used the old 28-day window.

### 8-Event Domain Limit

Meta limits each domain to 8 priority conversion events under Aggregated Event Measurement (AEM).

**Priority order for landing pages:**
1. `Lead` (highest priority — this is the conversion goal)
2. `ViewContent` (landing page view — for retargeting)
3. `PageView` (automatic — lowest priority)

Configure event priority in Meta Events Manager → Data Sources → Aggregated Event Measurement.

---

## Cookie and Parameter Handling

### Key Cookies

| Cookie | Set By | Contains | Purpose |
|--------|--------|----------|---------|
| `_fbp` | Meta Pixel JS | Browser ID (e.g., `fb.1.1234567890.987654321`) | Identifies the browser for attribution |
| `_fbc` | Meta Pixel JS (on ad click) | Click ID (e.g., `fb.1.1234567890.AbCdEfGhIj`) | Links the conversion to the specific ad click |

### Parameter Flow

```
1. User clicks Meta ad → URL contains ?fbclid=AbCdEfGhIj
2. Landing page loads → Meta Pixel JS reads fbclid from URL
3. Pixel JS stores fbclid in _fbc cookie
4. Pixel JS generates/reads _fbp cookie (browser ID)
5. Landing page JS captures _fbc and _fbp values
6. User submits form → JS includes _fbc and _fbp as hidden form fields
7. Webhook receives form data including _fbc and _fbp
8. Worker sends _fbc and _fbp to CAPI in user_data
9. Meta matches the CAPI event to the original ad click via _fbc
```

### Landing Page JavaScript (Already Implemented)

The `components/tracking.html` template includes:
- `fbclid` capture from URL query parameters on page load
- `_fbc` and `_fbp` cookie value extraction
- Hidden form field population with cookie values
- UTM parameter capture and sessionStorage persistence
- Form submission event that bundles all tracking data into the webhook payload

### Troubleshooting

| Issue | Check |
|-------|-------|
| `_fbc` cookie missing | User didn't come from a Meta ad click (organic, direct, or ad blocker stripped fbclid) |
| `_fbp` cookie missing | Pixel JS didn't load (ad blocker, JS error) — CAPI still works without it |
| EMQ low despite sending all fields | Check that SHA256 hashing is applied correctly (lowercase, trimmed, UTF-8) |
| Dedup not working (double-counted) | Verify `event_id` is identical in both Pixel and CAPI events |
| GA4 not seeing UTMs | Check that UTM parameters are in the landing URL, not just the ad click URL |

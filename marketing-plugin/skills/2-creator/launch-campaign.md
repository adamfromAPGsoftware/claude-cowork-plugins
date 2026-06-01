---
name: launch-campaign
description: API-first Meta campaign management — always reads live campaign state first, then offers create/link/upload/edit/activate actions. Replaces the manual Ads Manager guide with direct Meta MCP execution.
menu-code: GO
---

# Launch Campaign [GO]

API-first Meta campaign manager. On every activation, fetches live campaign state from Meta via MCP, reconciles with `campaign.json`, and presents a status summary. From there the user can launch, edit, upload creatives, link existing campaigns, or activate — all via Meta MCP, with dry-run confirmation before any write.

## On Activation — Always Read First

**Step 1: Load local state**

Read `campaign.json` and `creative.json` for the active campaign. Note:
- `meta_campaign.campaign_id` — is it set?
- `meta_campaign.status` — `not_created` / `created` / `live`
- `meta_campaign.ad_ids` — are ads registered?
- `tracking.conversions_api_enabled`
- Active angles in `creative.json` and whether each has `meta_creative_id`

**Step 2: Fetch live Meta state**

Call Meta MCP to get current campaign state (read-only, always safe):

```
Call Meta MCP → get_campaigns (account: {meta_ad_account_id from config.yaml})
Call Meta MCP → list_ads (account: {meta_ad_account_id})
Call Meta MCP → get_insights (account: {meta_ad_account_id}, level: "ad")
```

If the MCP returns an auth error, surface it immediately with the [DC] debug path.

**Step 3: Reconcile and present status**

Cross-reference live Meta data against `campaign.json`. Display:

```
═══ CAMPAIGN STATUS — {campaign.name} ═══

Local config:   {campaign_id}  |  {meta_campaign.status}
Landing page:   {landing_page.status}  |  {landing_page.full_url}
Daily budget:   ${daily_budget}/day  |  Spend today: ${live_spend}

Meta Campaign:  {campaign_id or "not linked"}  |  {ACTIVE/PAUSED/not found}
Ad Set:         {adset_id or "—"}  |  {ACTIVE/PAUSED/—}

Ads ({count} registered):
  ✓ {angle_name}  [{ad_id}]  Status: {ACTIVE/PAUSED/IN_REVIEW/DISAPPROVED}
  ✓ ...
  ✗ {angle_name}  No ad — creative ready (meta_creative_id set)
  ✗ {angle_name}  No creative — needs upload

Creatives:
  {count} angles with meta_creative_id  |  {count} angles missing it
  CAPI: {enabled/DISABLED ⚠}

Issues: {list any — missing IDs, disapproved ads, tracking warnings}
```

Show the appropriate action menu based on state:

```
ACTIONS:
  [LK] Link Existing    — Register a manually-created Meta campaign's IDs
  [UC] Upload Creatives — Upload assets + create Meta ad creatives
  [CA] Create Ads Only  — Add ads to existing campaign/adset
  [LC] Launch Campaign  — Full create (no Meta IDs yet)
  [DC] Debug Config     — Test MCP connection, permissions, pixel status
  [AC] Activate         — Flip campaign PAUSED → ACTIVE
  [RA] Retire Ads       — Pause specific ads

  Or describe a change (budget, creative swap, pause/resume ad, copy update)
```

Highlight the most relevant next action based on current state.

---

## ⚠ AI Agent API Risk (March 2026)

**Before every write operation**, surface this warning once per session:

> ⚠ **AI agent API risk.** Meta has been banning ad accounts for connecting external AI agents (including Claude) directly to the Marketing API for write operations. The pattern: **browser automation** → instant ban, **API call volume bursts** → flagging, **write/execute access** → higher risk than read-only. This skill uses the official Meta MCP (not browser automation), so the risk is low if call rates stay conservative. Confirmed safe practices:
> - Read-only calls (get_campaigns, list_ads, get_insights) are low risk
> - Write calls (upload creatives, create ads) should be done one at a time with delays between calls
> - Never chain multiple write operations in a single burst
> - Use a dedicated Business Portfolio with partner access — not your main account directly — so a ban on the API-connected account doesn't take your primary account offline
> - If your account has significant spend history, consider doing the first creative upload manually in Ads Manager and using [LK] to link, rather than [UC] via MCP

Ask the user: "Your account has `{account_history}` spend history. Do you want to proceed via MCP or upload manually in Ads Manager then use [LK] to link? [mcp / manual]"

---

## ⚠ Copy Policy Pre-Flight

**Before [UC] or [LC]**, run a compliance check on all ad copy against these Meta triggers. Flag any that apply:

| Copy Pattern | Risk | Fix |
|---|---|---|
| "Guaranteed" / "guarantee" in headline | High — misleading claims | Move to body text, add conditions context |
| "Full refund" / "money back" | Medium — needs context | Ensure conditions are visible on landing page |
| "$X/mo → $Y/mo" cost comparisons | Medium — financial claims | Ensure landing page substantiates the comparison |
| "You're paying $X" (second-person + financial amount) | High — personal attributes + financial status | Reframe as "Businesses paying $X..." or "Replace a $X retainer..." |
| "Steal what's working" | Low — could trigger prohibited content | Consider "Replicate what's working" |
| "Replace your agency" | Low — generally fine for SaaS positioning | Keep |
| Fake UI elements (play buttons, checkboxes in image) | High — deceptive UI | Never add these to creative images |
| Before/after without disclaimers | High | Add "results may vary" if used |

**Known flags in this campaign's copy:**
- `retainer-to-subscription`: "You're paying $5,000–$10,000 a month" → high risk personal attributes trigger. Suggested fix: "Replace a $5K–$10K/month agency retainer."
- `two-hour-campaign-build` headline: "Full campaign in 2 hours. Guaranteed." → "Guaranteed" in headline is a flag. Move guarantee to body text or add qualifier: "Typically 2 hours."
- `stacked-guarantee` hook: "Two guarantees" → guarantee framing is higher risk; ensure landing page clearly shows conditions

These do not need to be fixed before uploading (Meta may approve them), but flag them so the user can decide. If an ad is disapproved, these are the first places to edit.

---

## ⚠ CAPI Warning

If `tracking.conversions_api_enabled` is `false`, warn at the top of the status summary:

> ⚠ **CAPI disabled.** Meta requires Conversions API for the conversion leads goal. Without it the campaign falls back to click-optimised leads (lower quality). To fix: Meta Events Manager → Conversions API → Partner integration. Proceed as-is (click-optimised) or set up CAPI first?

---

## [LK] Link Existing Campaign

Use when the campaign was created manually in Meta Ads Manager and the IDs need to be registered in `campaign.json`.

1. The `get_campaigns` call from activation already has the data. Match campaigns by name to `campaign.name` in `campaign.json` — auto-confirm if there's a strong match, otherwise list all campaigns and ask the user to identify the correct one.

2. For the matched campaign, extract:
   - `campaign_id`
   - `adset_id` (first ad set under that campaign)
   - Any existing `ad_id`s

3. Confirm with user:
   ```
   Found: "{meta_campaign_name}"  [{campaign_id}]
   Ad Set: "{adset_name}"  [{adset_id}]
   Ads found: {count}

   Register these IDs in campaign.json? [yes / no]
   ```

4. On confirm — write to `campaign.json`:
   ```json
   "meta_campaign": {
     "status": "created",
     "campaign_id": "...",
     "ad_set_ids": ["..."],
     "ad_ids": ["..."],
     "linked_at": "ISO-8601-now"
   }
   ```
   Add to `approval_log`: `{ "operation": "link_existing", "timestamp": "...", "campaign_id": "..." }`

5. Report: "Campaign linked. {count} ads already registered." → suggest [UC] if creatives not yet uploaded.

---

## [UC] Upload Creatives

Uploads image/video assets to Meta and creates Ad Creative objects. Required before [CA].

1. Show which angles are missing `meta_creative_id`:
   ```
   Angles to upload (batch-{batch_id}):
     ✗ two-hour-campaign-build    — marketing-plugin/data/campaigns/.../creatives/batch-.../two-hour-campaign-build-1x1.png
     ✗ retainer-to-subscription   — ...
     ✓ competitor-copy-intelligence — already uploaded (skip)
   ```

2. Confirm: "Upload {count} creative assets to Meta? This creates Ad Creatives linked to your page. [yes / no]"

3. **Advantage+ opt-out reminder:** When calling `create_ad_creative`, set `degrees_of_freedom_spec` to OPT_OUT for `image_touchups` and `text_optimizations`. This prevents Meta from auto-modifying ad copy and images. If the MCP does not support this field directly, note it as a manual fix in Ads Manager after upload (Edit Creative → Advantage+ Creative → turn off all enhancements).

4. Execute for each asset without `meta_creative_id`:
   - For images:
     ```
     Call Meta MCP → upload_ad_image (image file: {file_path})
     → returns image_hash
     Call Meta MCP → create_ad_creative (object_story_spec with image_hash, degrees_of_freedom_spec: OPT_OUT)
     → returns creative_id
     ```
   - For videos:
     ```
     Call Meta MCP → (video upload endpoint) with video file: {file_path}
     → poll until processing complete
     Call Meta MCP → create_ad_creative (object_story_spec with video_id, degrees_of_freedom_spec: OPT_OUT)
     → returns creative_id
     ```

5. Write `meta_creative_id` back to `creative.json` for each uploaded asset. Report the result per angle.

6. Next step: [CA] to create ads using the uploaded creatives.

**Note:** Do not immediately run [CA] after [UC] without confirming the creatives uploaded successfully. Meta creative processing is near-instant for images but allow a moment before creating ads.

---

## [CA] Create Ads Only

Creates ads on an **existing** campaign and ad set. Requires `meta_campaign.campaign_id` and `meta_campaign.ad_set_ids` to be set (via [LK] or [LC]).

1. Verify all active angles have `meta_creative_id`. If any are missing, prompt to run [UC] first.

2. Dry-run first (always) — show which ads would be created, which creative IDs they reference, which campaign/adset they attach to. Present the plan and confirm:
   ```
   Create {count} PAUSED ads on campaign {campaign_id}?
   {For each ad: angle_name, creative_id, adset_id}
   [yes / no]
   ```

3. On confirm, for each angle:
   ```
   Call Meta MCP → create_ad (campaign_id: {id}, adset_id: {id}, creative_id: {meta_creative_id}, status: PAUSED)
   → returns ad_id
   ```

4. Write all returned `ad_id` values to `campaign.json`. Report per-ad result. Meta will review ads (1–24h).

5. Next step: [AC] once Meta approves the ads.

---

## [LC] Launch Campaign (Full Create)

Use only when `meta_campaign.status = "not_created"` and no campaign exists in Meta.

1. Run [DC] first to validate the MCP connection.
2. Run [UC] to upload all creatives.
3. Dry-run — show the full campaign structure that will be created (campaign name, objective, ad set targeting/budget, all ads with creative IDs). Confirm:
   ```
   Create full campaign structure (Campaign + Ad Set + {count} Ads) in PAUSED state? [yes / no]
   ```
4. On confirm:
   ```
   Call Meta MCP → create_campaign (name, objective, daily_budget, status: PAUSED)
   → returns campaign_id
   Call Meta MCP → create_adset (campaign_id, targeting, daily_budget, status: PAUSED)
   → returns adset_id
   For each angle:
     Call Meta MCP → create_ad (campaign_id, adset_id, creative_id, status: PAUSED)
     → returns ad_id
   ```
5. Write all IDs to `campaign.json`. Update status to `"created"`. Report result. Next: wait for Meta approval then [AC].

---

## [DC] Debug Config

Tests the MCP connection and validates configuration before making any writes.

1. Call Meta MCP → `health_check`. If connected, auth is valid. If not, the user needs to reconnect the Meta MCP OAuth at mcp.facebook.com/ads.
2. Call Meta MCP → `get_ad_accounts` — confirm the returned account ID matches `meta_ad_account_id` in `config.yaml`.
3. Check `tracking.meta_pixel_id` — if the pixel ID is in the account's pixels list, mark as confirmed.
4. Report:
   ```
   Config Check:
     MCP Connection: ✓ Connected  (or ✗ Disconnected — reconnect at mcp.facebook.com/ads)
     App Mode:       ✓ Live   (or ✗ Development — write operations blocked on real accounts; switch to Live in App Dashboard)
     Ad Account:     ✓ act_{id}  (or ✗ Mismatch — check meta_ad_account_id in config.yaml)
     Page ID:        ✓ {page_id} found  (or ✗ Missing — set meta_campaign.page_id in campaign.json)
     Pixel {id}:     ✓ Found on account  (or ✗ Not found — check meta_pixel_id in config.yaml)
     CAPI:           ✓ Enabled  (or ⚠ Disabled — leads will be click-optimised)
     API Version:    Meta MCP uses the latest stable API version automatically.
   ```

   **Meta MCP uses OAuth — no token management needed.** If the MCP disconnects, reconnect via mcp.facebook.com/ads.

   **Common cause of Permissions error on adimages/adcreatives:** App is in Development mode. Fix: App Dashboard → toggle "Live". Does not require App Review for a Business app managing its own ad accounts.

   **Page ID resolution order:** `meta_campaign.page_id` in `campaign.json` → `meta_page_id` in `config.yaml`. Store it in campaign.json so it travels with the campaign config.

---

## [AC] Activate

Flips campaign from PAUSED → ACTIVE. Only run after Meta has approved the ads.

1. Show current ad approval statuses from the live Meta fetch (already available from activation).
2. Warn if any ads are still `IN_REVIEW` or `DISAPPROVED`.
3. Confirm: "Activate campaign {campaign_id}? Daily budget of ${daily_budget}/day will start spending immediately. [yes / no]"
4. Execute:
   ```
   Call Meta MCP → resume_campaign (campaign_id: {campaign_id})
   ```
5. Update `campaign.json` status to `"live"`. Report activation result per entity (campaign / ad set / each ad).

---

## [RA] Retire Ads

Pauses specific underperforming ads without touching the campaign or ad set.

1. List current ads from live Meta state with spend, CTR, and CPL if available.
2. User names which ads to pause (by angle name or ad ID).
3. Dry-run: show which ad IDs would be paused.
4. On confirm, for each ad:
   ```
   Call Meta MCP → update_campaign (ad_id: {id}, status: PAUSED)
   ```

---

## Conversational Editing

After the status summary, the user can describe changes in plain English. Interpret against live state and execute via Meta MCP.

**Examples and how to handle them:**

- *"Increase the budget to $150/day"*
  - Identify the ad set ID from `meta_campaign.ad_set_ids[0]`
  - State: "Change daily budget on ad set {id} from $100 → $150. Confirm? [yes/no]"
  - On confirm: Call Meta MCP → `update_campaign` (adset_id, daily_budget: 15000)

- *"Pause the forty-seven-minute-demo ad"*
  - Match angle name to ad ID in `meta_campaign.ad_ids` / live fetch
  - Use [RA] flow with that specific ad ID

- *"Swap the creative on approval-screen to the 9:16 version"*
  - Check if 9:16 version has `meta_creative_id` — if not, run [UC] for that creative first
  - Then: Call Meta MCP → `update_campaign` (ad_id, creative: {creative_id: "..."})
  - State exact change and confirm before executing

- *"Duplicate the ad set with AU-only targeting"*
  - This requires creating a new ad set — use the [LC] pattern but ad-set-only
  - Call Meta MCP → `create_adset` with AU targeting
  - Confirm the full targeting spec before executing

For any edit that can't be cleanly expressed as a Meta MCP call, clearly state: "This change isn't directly supported via MCP yet — here are the exact steps in Ads Manager: ..." and note it as a future candidate.

---

## Safety Guardrails

- **Always read live state before writing** — never make changes based solely on `campaign.json`
- **Always dry-run before execute** — show exactly what will change and confirm
- **Always create/keep ads PAUSED** — human activates via [AC], never auto-activate
- **Rate limiting** — make write calls one at a time with a pause between them. Never chain multiple write MCP calls in a single burst
- **One operation at a time** — don't chain [UC] + [CA] in a single message; confirm each step completed successfully before proceeding
- **Never delete** — prefer PAUSED over deletion; deleted ads lose performance history
- **API version** — Meta MCP uses the latest stable API version automatically
- **Landing page re-crawl** — Meta re-crawls your landing page every ~72 hours after ad approval. If you update the landing page post-approval, any content mismatch with the ad can trigger a re-review or disapproval on running ads. Test landing page changes against live ad copy before deploying
- **Ad review triggers** — any change to creative, ad copy, or targeting re-triggers Meta's review process. Budget and bid changes do NOT trigger re-review. Avoid unnecessary creative edits on approved ads

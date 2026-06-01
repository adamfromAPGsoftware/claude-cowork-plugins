---
name: new-campaign
description: Create a new campaign — define product, audience, buying triggers, and campaign config
menu-code: NC
---

# New Campaign

Create a new campaign with its own scoped data files. This is LLM-driven — the agent walks the user through defining their campaign.

## Process

1. **Ask for the product/service:**
   - "What product or service is this campaign for?"
   - "What's the price point?"
   - "What's the offer — what does the prospect get?"
   - "Any guarantee or risk reversal?"
   - "What are the unique selling propositions?"

2. **Define the audience:**
   - "Who is your ideal customer? (industry, role, company size)"
   - "What are their main pain points?"
   - "What do they aspire to?"
   - "What triggers them to buy NOW? (events, frustrations, deadlines)"
   - "What locations are you targeting?"
   - "What age range?"

3. **Set campaign config:**
   - "What subdomain should we use? (e.g., audit.{$config.domains.base})"
   - "What landing page template? (lead-gen, webinar, case-study, quiz)"
   - "What daily budget are you planning?"
   - "What's the campaign objective? (leads, traffic, awareness)"

4. **Apply setup strategy** — Read `marketing-plugin/references/campaign-setup-strategy.md`. Based on the daily budget from step 3:
   - Determine the budget tier (testing/validated/scaling) and recommend:
     - CBO vs ABO (ABO for testing, CBO for scaling)
     - Bidding strategy (LOWEST_COST for new campaigns, COST_CAP if CPA target is known)
     - Ad set structure pattern (broad single for testing, segmented for validated)
     - Advantage+ suitability (only if 50+ historical conversions exist)
   - Validate the objective uses OUTCOME_* format (legacy names return 400 errors)
   - Present the recommendation: "Based on your ${budget}/day budget, I recommend: {tier} tier, {ABO/CBO}, {bid_strategy} bidding, {ad_set_pattern}. This matches the {tier} configuration profile."
   - Set `meta_campaign.bid_strategy`, `meta_campaign.campaign_budget_optimization`, `meta_campaign.budget_tier`, and `meta_campaign.advantage_plus` in the campaign entry

5. **Generate campaign_id (slug)** — Slugify the campaign name: lowercase → replace spaces with hyphens → strip non-alphanumeric/hyphen chars → collapse consecutive hyphens.
   - Example: "Marketing Plugin" → `marketing-plugin`
   - Read `marketing-plugin/data/campaigns.json`. Check existing `campaign_id` values for collision. If slug already exists, append `-2` (then `-3`, etc.) until unique.

6. **Create campaign directory and files** — `data/campaigns/{slug}/`:
   - Write `campaign.json` with the campaign object (product, audience, intelligence empty, creatives empty, performance defaults, landing_page config from step 3, tracking UTMs from campaign name, meta_campaign not_created, lead_capture defaults, approval_log empty). Status: `draft`.
   - Write `creative.json` scaffold: `{ "meta": { "last_generation": null, "total_batches": 0, "total_creatives": 0 }, "batches": [] }`
   - Write `marketing.json` scaffold: `{ "last_sync": null, "meta_ad_account_id": null, "meta_campaign_id": null, "sync_status": "never_synced", "meta": { "last_sync": null, "campaigns": [], "ad_sets": [], "ads": [], "insights": [] }, "ga4": null }`
   - Write `vsl.json` scaffold: `{ "meta": { "last_generation": null, "total_projects": 0 }, "projects": [] }`
   - Create the full folder structure with README files:

   **`video/README.md`** — explains the video production folder:
   ```
   # Video Production — {Campaign Name}

   All video production assets for this campaign live here.

   | Folder | Purpose |
   |--------|---------|
   | `raw/` | **DROP RAW VIDEO FILES HERE** — camera footage, teleprompter takes, B-roll |
   | `vsl/` | VSL (Video Sales Letter) production pipeline — analysis → clips → renders |
   | `ad-edit/` | Short-form ad edits for Reels/Stories — clips, motion graphics, final renders |

   ## Workflow
   1. Drop raw MP4/MOV files into `raw/`
   2. Run `/video:1-video-editor` — it reads from `raw/` and routes to `vsl/` or `ad-edit/`
   3. Final outputs land in `vsl/renders/` or `ad-edit/renders/`
   ```

   **`video/raw/README.md`** — the drop zone for raw footage:
   ```
   # Raw Video — Drop Files Here

   Drop raw camera footage into this folder before running the video editor agent.

   ## What to drop here
   - Teleprompter recordings (talking head footage for VSL)
   - B-roll footage (screen recordings, product demos, environment shots)
   - Interview or testimonial clips

   ## Accepted formats
   MP4, MOV, MKV — any resolution, preferably 4K or 1080p

   ## After dropping files
   Run `/video:1-video-editor` — it will ingest, analyse, and route footage to
   `../vsl/` or `../ad-edit/` based on the campaign's vsl.json config.
   ```

   Also create `.gitkeep` files in:
   - `video/vsl/analysis/`
   - `video/vsl/clips/`
   - `video/vsl/motion-graphics/`
   - `video/vsl/hyperframes/`
   - `video/vsl/renders/`
   - `video/ad-edit/analysis/`
   - `video/ad-edit/clips/`
   - `video/ad-edit/motion-graphics/`
   - `video/ad-edit/hyperframes/`
   - `video/ad-edit/renders/`

   **`creatives/README.md`**:
   ```
   # Creatives — Static Image Ads

   Auto-populated by the [GI] Generate Images command. Each batch is saved as:
     creatives/batch-{YYYY-MM-DD}-{NNN}/

   Do not manually add files here — batches are tracked in creative.json.
   ```

   **`competitor-assets/README.md`**:
   ```
   # Competitor Assets

   Auto-populated by the [CI] Competitor Scan command. Scraped competitor ad
   creatives are saved here, organised by Meta Page ID:
     competitor-assets/{page_id}/{ad_id}.jpg
     competitor-assets/{page_id}/{ad_id}.mp4

   Do not manually add files here — assets are tracked in competitor-data.json.
   ```

   **`reports/README.md`**:
   ```
   # Reports

   Strategy and intelligence reports generated during this campaign:
   - market-intelligence.md — generated by [MR] Market Report
   - creative-strategy.md   — generated by [CS] Campaign Strategy
   ```

   **`scripts/README.md`**:
   ```
   # Scripts — On-Camera Scripts

   On-camera scripts for this campaign, generated by [GS] Generate Scripts.
   VSL scripts live in video/vsl/ — this folder is for short ad scripts only.
   ```

   **`landing-page/README.md`**:
   ```
   # Landing Page

   Campaign landing page — created and deployed by the [GL] and [DP] commands.
   The built/deployed output is in dist/. Source is the React/Vite project here.
   ```

7. **Update `campaigns.json` registry** — Add entry: `{ "campaign_id": "{slug}", "name": "{name}", "status": "draft", "created_at": "{ISO}", "updated_at": "{ISO}" }`. Increment `meta.total_campaigns`, set `meta.last_created`.

8. **Present summary:**

```
Campaign created: {campaign_id}
Name: {name}
Product: {product.name}
Audience: {icp_description}
Subdomain: {domain}
Template: {template}
Budget: ${daily_budget}/day

Files created:
  data/campaigns/{slug}/campaign.json
  data/campaigns/{slug}/creative.json
  data/campaigns/{slug}/marketing.json
  data/campaigns/{slug}/vsl.json

Folders created:
  data/campaigns/{slug}/video/raw/        ← DROP RAW VIDEO FILES HERE
  data/campaigns/{slug}/video/vsl/        ← VSL production pipeline
  data/campaigns/{slug}/video/ad-edit/    ← Short-form ad editing
  data/campaigns/{slug}/creatives/        ← Static image ads (auto-populated)
  data/campaigns/{slug}/competitor-assets/← Competitor creatives (auto-populated)
  data/campaigns/{slug}/reports/          ← Intelligence + strategy reports
  data/campaigns/{slug}/scripts/          ← On-camera scripts
  data/campaigns/{slug}/landing-page/     ← Landing page project

Status: draft
Next: Run [MR] to generate a market intelligence report.
```

9. **Optional — Configure Qualification Funnel:**

Ask:
> "Would you like to set up a qualification funnel for this campaign? Visitors answer 2–5 inline questions — if they qualify, a Cal.com booking calendar appears directly on the page. If not, you can show an alternative offer. (Recommended for high-ticket services.)"

- If **yes** → execute [CF] immediately for this campaign (load `configure-funnel.md` and run it)
- If **no** → note in summary: "Funnel: not configured — run [CF] to add later"

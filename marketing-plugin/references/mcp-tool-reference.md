# MCP Tool Reference

This plugin uses MCP servers in place of Python scripts for Meta, image/video generation, and music. This document maps the old scripts to their MCP equivalents.

---

## Meta Ads MCP — `https://mcp.facebook.com/ads`

Connected via OAuth. No token management required.

| Old Script | Meta MCP Tool | Notes |
|---|---|---|
| `fetch-meta-campaigns.py` | `get_campaigns` + `get_insights` | Pass `account_id` from `config.yaml → meta.ad_account_id` |
| `create-meta-campaign.py` (campaign) | `create_campaign` | Always creates PAUSED; requires `name`, `objective`, `budget` |
| `create-meta-campaign.py` (adset) | `create_adset` | Targeting spec from `campaign.json → audience` |
| `create-meta-campaign.py` (ads) | `create_ad` | Requires `creative_id` from prior upload |
| `create-meta-campaign.py --activate` | `resume_campaign` | Flips campaign PAUSED → ACTIVE |
| `upload-meta-creatives.py` (images) | `upload_ad_image` → `create_ad_creative` | Upload returns `image_hash`; create creative uses `object_story_spec` |
| `upload-meta-creatives.py` (videos) | Video upload endpoint → poll → `create_ad_creative` | Async — poll until `ready: true` |
| `pause-meta-ads.py` | `update_campaign` or ad-level status update | Use `status: PAUSED` per ad ID |
| `verify-apis.py` (Meta section) | `health_check` | Returns auth status; if connected, credentials are valid |

### Key parameters always needed
- `account_id` — from `config.yaml → meta.ad_account_id` (format: `act_XXXXXXXXX`)
- `page_id` — from `campaign.json → meta_campaign.page_id` or `config.yaml → meta.page_id`

### Advantage+ opt-out
When calling `create_ad_creative`, always include:
```json
"degrees_of_freedom_spec": {
  "creative_features_spec": {
    "standard_enhancements": { "enroll_status": "OPT_OUT" }
  }
}
```
This prevents Meta from auto-modifying ad copy and images.

### Data output
After `get_campaigns` + `get_insights` calls, save the transformed response to:
`data/campaigns/{campaign_id}/marketing.json`

Match the existing schema: campaigns → ad_sets → ads → daily_insights array.

---

## Higgsfield MCP — `https://mcp.higgsfield.ai`

Connected via OAuth. Gives access to 30+ generation models.

| Old Script | Higgsfield MCP Tool | Notes |
|---|---|---|
| `generate-ad-image.py` | `generate_image` or `generate_image_structured` | Use `nano-banana` or `soul` model; pass reference images as URLs |
| `generate-ad-video.py` (i2v) | `generate_video_from_image` | Image-to-video; Higgsfield handles Veo chaining for >8s automatically |
| `generate-ad-video.py` (t2v) | `generate_video` | Text-to-video; specify model: `veo3`, `kling3`, `seedance` etc. |

### UGC presets
Higgsfield has 9 curated UGC presets for video:
- `ugc` — standard UGC talking head style
- `unboxing` — product reveal style
- `product-review` — review-style testimonial
- `hyper-motion` — high-energy kinetic style
- `tv-spot` — polished broadcast-style
- `wild-card` — unexpected/pattern interrupt
- `talking-head` — with lip-sync (for dialogue-heavy scripts)
- `product-showcase` — product in environment
- `cinematic` — Cinema Studio mode

### Models reference
| Task | Recommended Model |
|---|---|
| UGC actor generation (image) | `nano-banana` or `soul` |
| UGC video (budget) | `kling3` or `seedance` |
| UGC video (high quality) | `veo3` |
| Talking head with lip-sync | `seedance` (native audio-video sync) |
| Animated graphics / i2v | `kling3` |

### File output
After generation, Higgsfield returns a URL. Download to the campaign directory:
- Images → `data/campaigns/{id}/creatives/{batch_id}/{filename}.png`
- Videos → `data/campaigns/{id}/video/ad-edit/renders/{filename}.mp4`

---

## fal-ai MCP (Platform-level — always available)

No configuration needed. Available as `mcp__fal-ai__*` tools.

| Old Script | fal-ai MCP Tool | Notes |
|---|---|---|
| `generate-ad-music.py` | `mcp__fal-ai__generate_music` | ACE-Step; pass vibe description and duration |
| `transcribe-ugc.py` (Whisper step) | `mcp__fal-ai__*` (Whisper endpoint) | FFmpeg audio extraction still runs via Bash first |

### Music output
Download the WAV URL returned by `generate_music` to:
`data/campaigns/{id}/video/ad-edit/music/{filename}.wav`

---

## Playwright MCP (Platform-level — always available)

Used for competitor landing page capture. No configuration needed.

| Use case | Playwright MCP Tools |
|---|---|
| Capture competitor landing page | `mcp__playwright__browser_navigate` → `mcp__playwright__browser_take_screenshot` |
| Extract page text/structure | `mcp__playwright__browser_snapshot` |

Save screenshots to:
`data/campaigns/{id}/competitor-assets/{page_id}/landing-page-{timestamp}.png`

---

## What still uses Python scripts

These capabilities still call Python scripts via the Bash tool (no MCP replacement):

| Script | Why kept |
|---|---|
| `fetch-ga4-analytics.py` | No GA4 MCP available |
| `scrape-competitor-ads.py` | Apify REST API (no Apify MCP) |
| `download-competitor-assets.py` | File download logic |
| `analyse-competitor-creatives.py` | 65-field extraction schema (fal-ai MCP vision) |
| `generate-landing-page.py` | Template substitution — no API needed |
| `generate-caption-pages.py` | Pure data transformation |
| `deploy-landing-page.py` | Cloudflare Pages via wrangler CLI |
| `setup-lead-webhook.py` | Cloudflare Workers deployment |
| `transcribe-ugc.py` | FFmpeg audio extraction (Whisper step → fal-ai MCP) |

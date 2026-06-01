---
name: competitor-scan
description: Full competitor intelligence pipeline — scrape Meta Ad Library, download creatives, capture landing pages via Playwright, analyse with Claude vision, and surface patterns and winning ad formats.
menu-code: CI
---

# Competitor Scan [CI]

Run the complete competitor intelligence pipeline in one pass. Scrapes the Meta Ad Library for all watchlist Page IDs, downloads creative assets, captures competitor landing pages via Playwright MCP, analyses them with Claude vision, and surfaces patterns, hooks, and winning formats.

## Process

1. **Load watchlist** — Read `marketing-plugin/data/campaigns/{active_campaign_id}/competitor-data.json` for all tracked Page IDs. If none, prompt: "No competitors on the watchlist yet. Run [WL] to add some."

2. **Scrape ads** — Run:
   ```bash
   python3 marketing-plugin/scripts/scrape-competitor-ads.py --campaign-id {active_campaign_id}
   ```
   Show progress: "Scraping {n} competitor pages..."

3. **Download assets** — For any ads with a `creative_url` but no `local_path`:
   ```bash
   python3 marketing-plugin/scripts/download-competitor-assets.py --campaign-id {active_campaign_id}
   ```

4. **Capture competitor landing pages** (optional — run when `creative_url` links include landing page URLs)

   For each unique landing page URL in `competitor-data.json`:
   ```
   Call Playwright MCP → mcp__playwright__browser_navigate (url: {landing_page_url})
   Call Playwright MCP → mcp__playwright__browser_take_screenshot
   ```

   Save screenshots to:
   `data/campaigns/{active_campaign_id}/competitor-assets/{page_id}/landing-page-{timestamp}.png`

   After capture, use `mcp__playwright__browser_snapshot` to extract page text and structure. Note:
   - Headline and sub-headline
   - Offer type (trial / demo / lead form / direct purchase)
   - Social proof elements visible
   - Form fields and funnel flow

   Write captured data back to the ad's entry in `competitor-data.json` under `landing_page_analysis`.

5. **Analyse creatives** — Run Claude vision analysis on downloaded assets:
   ```bash
   python3 marketing-plugin/scripts/analyse-competitor-creatives.py --campaign-id {active_campaign_id}
   ```
   Requires `ANTHROPIC_API_KEY` in `.env`.

6. **Update competitor-data.json** — All results merged automatically by scripts.

7. **Show summary:**
   ```
   Competitor Scan Complete

   Pages scanned:          {n}
   New ads found:          {n}
   Assets downloaded:      {n}
   Landing pages captured: {n}
   Analysed:               {n}

   Top patterns found:
   - {pattern 1 — hook type, visual style}
   - {pattern 2}
   - {pattern 3}

   Newest potential winners (>7 days active):
   - {ad summary} — {days_active} days — {page_name}
   - ...

   Run [TW] to see the full longevity leaderboard.
   Run [MR] to build a market report using this intelligence.
   ```

## Notes

- Scrape is incremental — only fetches new ads, never re-downloads existing ones
- If Apify quota is low, warn the user before running
- Creative analysis requires `ANTHROPIC_API_KEY` in `.env` (see `.env.example`)
- Landing page capture via Playwright MCP is platform-level — no config needed
- On any script failure, show the error and offer to retry individual steps

---
name: competitor-scan
description: Full competitor intelligence pipeline — scrape Meta Ad Library, download creatives, analyse with AI, surface patterns and winning ad formats.
menu-code: CI
---

# Competitor Scan [CI]

Run the complete competitor intelligence pipeline in one pass. Scrapes the Meta Ad Library for all watchlist Page IDs, downloads creative assets, analyses them with Gemini vision, and surfaces patterns, hooks, and winning formats.

## Process

1. **Load watchlist** — Read `marketing-plugin/data/campaigns/{active_campaign_id}/competitor-data.json` for all tracked Page IDs. If none, prompt: "No competitors on the watchlist yet. Run [WL] to add some."

2. **Scrape ads** — Run:
   ```
   run_script({ script: "marketing/scrape-competitor-ads", args: "{\"campaign-id\": \"{active_campaign_id}\", \"force\": false}" })
   ```
   Show progress: "Scraping {n} competitor pages..."

3. **Download assets** — For any ads with a `creative_url` but no `local_path`:
   ```
   run_script({ script: "marketing/download-competitor-assets", args: "{\"campaign-id\": \"{active_campaign_id}\"}" })
   ```

4. **Analyse creatives** — Run Gemini vision analysis on downloaded assets:
   ```
   run_script({ script: "marketing/analyse-competitor-creatives", args: "{\"campaign-id\": \"{active_campaign_id}\"}" })
   ```

5. **Update competitor-data.json** — All results merged automatically by scripts.

6. **Show summary:**
   ```
   Competitor Scan Complete

   Pages scanned:     {n}
   New ads found:     {n}
   Assets downloaded: {n}
   Analysed:          {n}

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
- On any script failure, show the error and offer to retry individual steps

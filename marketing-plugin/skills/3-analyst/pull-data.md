---
name: pull-data
description: Fetch the latest campaign performance data from Meta and GA4, merge into marketing-data.json, and show a data freshness summary.
menu-code: PD
---

# Pull Data [PD]

Fetch fresh performance data from both Meta and GA4 in one pass. Merges into `marketing.json` for analysis.

## Process

1. **Confirm date range** — Default: last 7 days. Ask if user wants a different range:
   ```
   Pulling data for: last 7 days ({from_date} → {to_date})
   Change range? [Enter to confirm / type a date range]
   ```

2. **Pull Meta campaigns via MCP:**
   ```
   Call Meta MCP → get_campaigns (account: {meta_ad_account_id}, date_range: {from} to {to})
   Call Meta MCP → get_insights (account: {meta_ad_account_id}, level: "ad", date_range: {from} to {to})
   ```
   Show: "Fetching Meta campaigns, ad sets, ads, and insights..."

   Save the full response data to `data/campaigns/{active_campaign_id}/marketing.json`.

3. **Pull GA4 analytics:**
   ```
   run_script({ script: "marketing/fetch-ga4-analytics", args: "{\"campaign-id\": \"{active_campaign_id}\", \"from-date\": \"{from}\", \"to-date\": \"{to}\", \"property\": \"landing\"}" })
   ```
   Show: "Fetching GA4 landing page data..."

4. **Show data freshness summary:**
   ```
   Data Updated — {timestamp}

   Meta:
     Campaigns:  {n} active
     Ad sets:    {n}
     Ads:        {n}
     Spend:      ${total} (last 7 days)
     Last event: {most_recent_ad_insight_date}

   GA4 (landing):
     Sessions:      {n}
     Conversions:   {n}
     Conv. rate:    {%}
     Last session:  {most_recent_date}

   data saved → marketing-plugin/data/campaigns/{active_campaign_id}/marketing.json
   ```

5. **Suggest next action:**
   - If this is a first pull: "Run [CS] for a campaign summary."
   - If spend > $0: "Run [PR] for a full performance review."
   - If conversion rate < 1%: "Low conversion rate — run [FO] to check the funnel."

## Notes

- Meta data has ~1 hour latency; GA4 has ~24–48h latency
- Incremental — only adds new data, never overwrites existing records
- If Meta MCP returns an auth error, reconnect via mcp.facebook.com/ads

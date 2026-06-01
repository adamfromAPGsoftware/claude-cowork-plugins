---
name: discover-accounts
description: Discover and list all ad accounts accessible with the current Meta access token
menu-code: DA
---

# Discover Accounts

Discover and list all Meta ad accounts accessible with the current access token.

## Process

1. **Discover accounts via Meta MCP:**
   ```
   Call Meta MCP → get_ad_accounts
   ```
   Returns all ad accounts accessible to the connected Meta Business account.

2. **List all discovered accounts:**

   ```
   Ad Accounts Found:
   
   #  | Account ID       | Name              | Status | Currency | Business
   ---|------------------|-------------------|--------|----------|----------
   1  | act_123456789    | {YOUR_AD_ACCOUNT}          | ACTIVE | AUD      | {YOUR_COMPANY_LEGAL}
   2  | act_987654321    | Client Campaigns  | ACTIVE | AUD      | {YOUR_COMPANY_LEGAL}
   ...
   ```

3. **Let user select which account to use:**
   - Ask: "Which account should I use for campaign data? Enter the number."
   - Confirm the selection

4. **Update marketing-data.json:**
   - Set `meta.meta_ad_account_id` to the selected account ID
   - Confirm: "Ad account set to {account_id} ({name}). Ready to pull campaigns."

5. **Update memory:**
   - Record the selected ad account ID and name in `index.md`

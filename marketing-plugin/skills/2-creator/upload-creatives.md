---
name: upload-creatives
description: Upload generated image and video creatives to Meta via MCP and store creative IDs
menu-code: UC
---

# Upload Creatives — Push Assets to Meta

Upload generated image and video creatives to Meta Ads Manager via Meta MCP and store the returned creative IDs back in creative.json.

## Process

1. **Resolve campaign context:**
   - If `{active_campaign}` is set from activation, confirm: "Uploading creatives for: **{active_campaign.name}**. Proceed?"
   - If `{active_campaign}` is null, load `marketing-plugin/data/campaigns.json`. Ask user to select one. Then load `data/campaigns/{id}/campaign.json`.

2. **Load creative batches** — Read `data/campaigns/{active_campaign_id}/creative.json`. All batches are already campaign-scoped. Show:
   ```
   Batches for {campaign_name}:
   {For each batch:}
   - {batch_id}: {angle_count} angles, {asset_count} assets ({uploaded_count} already uploaded)
   ```

3. **Find assets to upload** — Scan each batch for image and video files that don't yet have `meta_creative_id` set. List them:
   ```
   Assets to upload:
   {For each asset:}
   - {filename} ({format}, {type}) — {file_size}
   ```

4. **Upload** — For each asset without `meta_creative_id`:

   For images:
   ```
   Call Meta MCP → upload_ad_image (image file: {file_path})
   → returns image_hash
   Call Meta MCP → create_ad_creative (object_story_spec with image_hash, degrees_of_freedom_spec: OPT_OUT)
   → returns creative_id
   ```

   For videos:
   ```
   Call Meta MCP → (video upload endpoint) with video file: {file_path}
   → poll until processing complete
   Call Meta MCP → create_ad_creative (object_story_spec with video_id, degrees_of_freedom_spec: OPT_OUT)
   → returns creative_id
   ```

   **Advantage+ opt-out:** Always include `degrees_of_freedom_spec` set to OPT_OUT for `image_touchups` and `text_optimizations` when calling `create_ad_creative`. This prevents Meta from auto-modifying ad copy and images. If the MCP does not surface this field, note it as a manual fix in Ads Manager after upload (Edit Creative → Advantage+ Creative → turn off all enhancements).

5. **Store creative IDs** — Update `data/campaigns/{active_campaign_id}/creative.json` with the returned `meta_creative_id` for each asset.

6. **Log to api-log.md** — Record all upload operations.

7. **Present result:**
   ```
   {count} creatives uploaded to Meta. Creative IDs stored.

   {For each uploaded asset:}
   - {filename} -> creative_id: {meta_creative_id}

   Next: Run [CA] to create ads using these creatives, or [LC] for a full campaign launch.
   ```

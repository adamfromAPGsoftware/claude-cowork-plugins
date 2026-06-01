# Step 1: Init

## Input

Campaign video folder: `marketing-plugin/data/campaigns/{campaign_id}/video/`

## Actions

1. **Detect raw video** in `video/raw/` — expect one continuous 16:9 landscape recording (all scripts filmed back-to-back with 3s pauses)
2. **Detect edit instructions** in `video/ad-edit-instructions/` — one `{script_id}-edit-instructions.md` per script
3. **Load batch manifest** — `video/ad-edit-instructions/batch-edit-manifest.json` lists all scripts with paths and statuses
4. **Probe video metadata** — `ffprobe` for duration, resolution, codec, frame rate
5. **Create registry YAML** — save metadata to `video/ad-edit/registry.yaml`
6. **Generate 720p proxy** — `ffmpeg -vf scale=-2:720` for analysis speed. Save to `video/ad-edit/analysis/proxy.mp4`

## Validation

- Raw video must be 16:9 landscape (width > height)
- At least 1 edit instruction file must exist
- batch-edit-manifest.json must list matching script IDs

## Report

```
Ad Edit Init Complete

Raw video: {filename} ({duration}s, {resolution}, {codec})
Scripts detected: {count}
  - {script_id_1} ({duration_target}s)
  - {script_id_2} ({duration_target}s)
  - {script_id_3} ({duration_target}s)

Proxy generated: video/ad-edit/analysis/proxy.mp4
Next: Step 2 (Analysis)
```

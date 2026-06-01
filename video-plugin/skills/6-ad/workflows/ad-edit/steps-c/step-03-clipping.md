# Step 3: Clipping

## Input

- Audio analysis with silence detection: `video/ad-edit/analysis/audio-analysis.json`
- Refined transcript: `video/ad-edit/analysis/refined-transcript.json`
- Edit instructions with expected timing: `video/ad-edit-instructions/*.md`
- Raw video: `video/raw/{filename}`

## Actions

1. **Identify script boundaries** — Find 3s+ silences in audio analysis. These are the pauses between scripts.
   - Expected: N-1 silences for N scripts
   - Cross-reference with edit instructions timing estimates to confirm order

2. **Split recording** via FFmpeg — Cut at silence midpoints into per-script clips
   ```bash
   ffmpeg -i {raw_video} -ss {start} -to {end} -c copy video/ad-edit/clips/{script_id}-clipped.mp4
   ```

3. **Extract audio** per clip
   ```bash
   ffmpeg -i {clipped_video} -vn -acodec aac video/ad-edit/clips/{script_id}-clipped.m4a
   ```

4. **Remap transcript** — Map word-level timestamps from full recording to per-clip timelines
   - Offset all timestamps by clip start time
   - Output: `video/ad-edit/clips/{script_id}-transcript-remapped.json`

5. **Dead air removal** — Within each clip, remove any leading/trailing silence (keep 0.2s buffer)

## Output

Per script:
```
video/ad-edit/clips/
├── {script_id}-clipped.mp4
├── {script_id}-clipped.m4a
└── {script_id}-transcript-remapped.json
```

## Fallback

If fewer silences than expected:
- Present detected silences with timestamps
- Ask user to manually confirm script boundary timestamps
- Proceed with manual timestamps

## Report

```
Clipping Complete — {count} scripts extracted

| Script | Start | End | Duration | Words |
|--------|-------|-----|----------|-------|
| {id}   | {ts}  | {ts}| {dur}s   | {n}   |

Next: Step 4 (Storyboard)
```

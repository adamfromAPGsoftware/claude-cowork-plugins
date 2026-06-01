# Step 5: Assets

## Input

- Approved storyboards with MG segment references
- Edit instructions Section C (MG prompts) and Section H (asset checklist)

## Actions

1. **Collect MG prompts** — Gather all Hera prompts from edit instructions Section C across all scripts in the batch

2. **MG Review Gate** — Present consolidated table for user approval BEFORE any Hera dispatch:
   ```
   MG Generation Review — {batch_id}

   | # | Script | MG Name | Duration | Estimated Cost |
   |---|--------|---------|----------|----------------|
   | 1 | {id}   | {name}  | {N}s     | ~${cost}       |

   Total MGs: {count} | Estimated cost: ~${total}

   Approve all, adjust prompts, or skip specific MGs?
   ```

3. **After approval, dispatch to Hera Video API:**
   - All MGs at 16:9 aspect ratio (matching script prompt format)
   - Use `hera-motion-graphics.md` [HM] workflow for API dispatch
   - Poll completion in unified loop (5s intervals, max 600s per clip)

4. **Download and verify:**
   - Save MGs to `video/ad-edit/motion-graphics/{script_id}-mg-{NN}.mp4`
   - Verify each MG: correct duration, no artifacts, content matches prompt intent
   - Upscale if resolution below composition requirements

5. **No B-roll needed** — Filmed ads have no B-roll source material

## Output

```
video/ad-edit/motion-graphics/
├── {script_id_1}-mg-01.mp4
├── {script_id_1}-mg-02.mp4
├── {script_id_1}-mg-03.mp4
└── ...
```

## Report

```
Asset Generation Complete

| MG | Script | Duration | Status |
|----|--------|----------|--------|
| {name} | {script_id} | {N}s | OK / FAILED |

Total generated: {count}/{total}
Failed: {count} (will use speaker hold as fallback)

Next: Step 6 (Remotion Render)
```

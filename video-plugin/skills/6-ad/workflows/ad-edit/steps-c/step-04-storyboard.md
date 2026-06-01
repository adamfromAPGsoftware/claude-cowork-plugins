# Step 4: Storyboard

## Input

Per script:
- Clipped video: `video/ad-edit/clips/{script_id}-clipped.mp4`
- Remapped transcript: `video/ad-edit/clips/{script_id}-transcript-remapped.json`
- Edit instructions: `video/ad-edit-instructions/{script_id}-edit-instructions.md`

## Rules

Load before storyboarding:
1. `data/ad-edit-pacing-rules.md` (AE1–AE11)
2. `data/ad-edit-compliance-checklist.md`
3. `data/ad-edit-segment-patterns.md` (V1, V5)

## Actions (per script, sequential)

1. **Load edit instructions** — Parse sections B (script map), C (MG insertions)

2. **Map sections to timestamps** — Use remapped transcript to find the actual timestamp of each section boundary (Hook end, Beat 1 end, etc.) by matching trigger text words in the transcript

3. **Build segment sequence:**
   - **Hook:** V1 (speaker face must be visible — AE4)
   - **Body beats:** Alternate V1 (speaker) with V5 (split-screen with MG top, speaker bottom) at trigger text positions from Section C
   - **CTA:** V1 (speaker-direct — AE7)

4. **Generate SEGMENTS array** — Each segment:
   ```typescript
   {
     startFrame: number;
     durationInFrames: number;
     sourceFile: string;           // speaker clip path via staticFile()
     overlayFile: string | null;   // MG path for V5 splits, null for speaker
     visualType: 'speaker' | 'split-screen';
     pattern: 'V1' | 'V5';
     transitionSfx: '--' | 'click';  // 'click' triggers FlashTransition
     bounceIn?: boolean;              // true on first segment only
   }
   ```

   Rules:
   - First segment MUST have `bounceIn: true`
   - Set `transitionSfx: 'click'` on any segment where the visual type changes from the previous segment (speaker to split-screen or split-screen to speaker)
   - Set `transitionSfx: '--'` on segments where the visual type stays the same as the previous segment
   - V1 segments: `overlayFile: null`, `visualType: 'speaker'`
   - V5 segments: `overlayFile` set to MG path, `visualType: 'split-screen'`

5. **Validate pacing rules:**
   - AE1: No speaker-only segment > 5s
   - AE2: Min 3 layout changes per 15s window
   - AE3: MG coverage 40-70%
   - AE4: First segment shows speaker face
   - AE5: No segment > 6s (180 frames)
   - AE6: Min 2 MG segments
   - AE7: Final segment is V1
   - AE10: All hard cuts, continuous audio
   - AE11: Flash transitions on every visual type change (speaker to split or split to speaker)

6. **Validate compliance checklist** — All HARD gates must pass

7. **Present storyboard** for user approval:
   ```
   Storyboard: {script_id}

   | # | Time | Duration | Pattern | Visual Type | Transition | Notes |
   |---|------|----------|---------|-------------|------------|-------|
   | 1 | 0:00 | 1.5s | V1 | speaker | -- | bounceIn, face first |
   | 2 | 0:01.5 | 2.0s | V5 | split-screen | click | MG: mg-01.mp4 |
   | ... |

   Pacing: AE1 ✓ AE2 ✓ ... AE11 ✓
   Speaker: {N}s ({pct}%) | MG: {N}s ({pct}%)

   Approve or adjust?
   ```

## Output

`video/ad-edit/storyboards/{script_id}-storyboard.md`

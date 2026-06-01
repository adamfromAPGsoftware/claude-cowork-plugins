# Ad Edit Pacing Rules (AE1–AE11)

Enforcement rules for filmed Meta ad scripts (20-30s, 9:16 vertical). Pacing sits between SF (organic short-form) and VE (VSL) — balancing speaker trust with visual energy.

These rules complement the ad-edit compliance checklist in `ad-edit-compliance-checklist.md`.

---

## AE1: Speaker Max Hold

- **Maximum 5 seconds** of uninterrupted speaker-only footage (no MG overlay, no emphasis text)
- Speaker CAN hold longer if emphasis text overlay is active (V8 pattern)
- Between SF's 3s and VSL's 8s — ads need more speaker trust than organic, but can't hold as long as a 3-min VSL

**Gate:** HARD — any speaker-only segment > 5s without a visual overlay element
**Measurement:** Measure duration of each continuous speaker segment where only subtitles are visible
**Remediation:** Insert emphasis text overlay (V8) or cut to MG (V4) to break the hold

## AE2: Layout Change Frequency

- **Target:** 12-15 layout changes per minute (visual change every 4-5 seconds)
- **Minimum:** 10 layout changes per minute
- For a 25s ad, target ~5-6 total layout changes
- Slower than SF's frantic pace but enough to maintain scroll-stop energy

**Gate:** FAIL — any 15-second window with fewer than 3 layout changes
**Measurement:** Count all layout changes (speaker ↔ MG, speaker ↔ split, speaker ↔ emphasis text) per 15s window
**Remediation:** Add emphasis text overlay or MG cutaway to fill visual gaps

## AE3: MG Coverage

- **Target:** 50-60% of total duration covered by non-speaker visuals (V5 split-screen with MG)
- **Minimum:** 40%
- **Maximum:** 70%
- Speaker IS the trust signal — MGs reinforce data points, not replace the speaker

**Gate:** WARN — MG coverage below 40% or above 70%
**Measurement:** Sum duration of V5 segments, divide by total runtime
**Remediation:** If too low, add more V5 split-screen segments. If too high, extend speaker holds between MGs.

## AE4: Hook Visual

- **Target:** Speaker face visible in the first frame (critical for paid ad thumb-stop)
- **Primary pattern:** V1 speaker with emphasis text overlay (metric or hook number)
- **Alternate:** V5 split-screen with ROI/data MG top, speaker bottom
- **FORBIDDEN:** Full-screen MG or text-only hook (no face = no trust = no click)

**Gate:** HARD — first segment must contain visible speaker face
**Measurement:** Check first segment type — must be V1, V5, or V8 (all include speaker)
**Remediation:** Restructure hook to show speaker face with optional overlay

## AE5: Max Segment Duration

- **Maximum 6 seconds** (180 frames @ 30fps) for any single segment
- Longer than SF's 3s because ads allow speaker to build credibility
- Shorter than VSL's 8s pacing

**Gate:** HARD — any segment with durationInFrames > 180
**Measurement:** Check all segments in SEGMENTS array
**Remediation:** Split long segments by inserting MG cutaway or emphasis text overlay

## AE6: Min MG Insertions

- **Minimum 2 MG overlays** per ad (from script [MG:] markers)
- Scripts typically have 3-4 MG markers — this is a floor, not a target
- Every MG must visualize a specific data point from the script (not decorative)

**Gate:** HARD — fewer than 2 V4 or V5 segments in storyboard
**Measurement:** Count V4 and V5 segments
**Remediation:** Add MG from script markers that were skipped during storyboarding

## AE7: CTA Ending

- **Target:** Final 3-5 seconds must be speaker-direct (V1 or V8)
- Speaker delivers CTA to camera — "Link's in my bio. Book a free discovery call."
- Optional emphasis text overlay reinforcing the CTA
- **FORBIDDEN:** Full-screen CTA card or graphic in final segment (kills trust)

**Gate:** HARD — final segment must be V1 or V8 (speaker visible)
**Measurement:** Check last segment's visualType
**Remediation:** Restructure ending to show speaker with optional text overlay

## AE8: Background Music

- Looped at 10% volume with 0.5s fade-in and 1.0s fade-out
- Pre-mixed or added via Remotion `<Audio>` with `<Loop>`

**Gate:** HARD — every ad must have background music
**Measurement:** Verify background music audio element exists with correct volume and fade envelope
**Remediation:** Add looped background music track at 10% volume with fade-in/fade-out

## AE9: Tight Trim

- Clip must start within 0.1s before first speech word and end within 0.3s after last word
- No dead air at start or end

**Gate:** HARD — any dead air > 0.3s at start
**Measurement:** Compare clip start time to first word timestamp from transcript
**Remediation:** Trim clip start/end to remove dead air beyond tolerance

## AE10: Transition Style

- **100% hard cuts** — no dissolves, no zoom alternation, no wipes
- Audio continuous across ALL transitions — voiceover never pauses for a visual cut
- Same as both SF and VSL — hard cuts maintain energy

**Gate:** HARD — any non-hard-cut transition
**Measurement:** Verify all segment boundaries are hard cuts with continuous audio
**Remediation:** Replace with hard cut, ensure audio track has no gaps at transition points

## AE11: Flash Transitions

- 4-frame white flash (FlashTransition component) at every visual type change boundary (speaker to split-screen or split-screen to speaker)
- NOT between consecutive speaker segments

**Gate:** HARD — missing flash at type change
**Measurement:** Check transitionSfx='click' on segments following a type change
**Remediation:** Add transitionSfx='click' to any segment that follows a visual type change

---

## Section-Specific Targets (Typical 25s Ad)

| Section | Time | Duration | Speaker % | MG % | Key Elements |
|---------|------|----------|-----------|------|--------------|
| Hook | 0:00–0:03 | 3s | 50% | 50% | Face visible + emphasis text or V5 split with data MG |
| Body Beat 1 | 0:03–0:09 | 6s | 40% | 60% | MG data visualization (cost counter, before/after) |
| Body Beat 2 | 0:09–0:15 | 6s | 40% | 60% | MG pipeline/proof (agent flow, deliverable stack) |
| Body Beat 3 | 0:15–0:22 | 7s | 40% | 60% | MG ROI counter/scale multiplier |
| CTA | 0:22–0:25 | 3s | 100% | 0% | Speaker-direct + optional emphasis text overlay |

**Overall target:** 45% speaker / 55% MG+emphasis for a 25s ad.

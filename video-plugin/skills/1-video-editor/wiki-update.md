---
name: wiki-update
description: Record a correction to the video editor wiki — can be run standalone or inline during any workflow
menu-code: WU
---

# [WU] Wiki Update

## Purpose

Capture a correction made during an editing session and append it to the relevant wiki topic page. Prevents the same mistake from recurring in future sessions. Can be triggered by the user explicitly or called inline by any workflow when a correction is detected.

## Correction Entry Format

```markdown
### [YYYY-MM-DD] One-line description of what went wrong
**Fix:** The correct approach. 1-2 lines max.
**Applies to:** short-form | vsl | long-form | ad | all
```

## Execution

### Step 1: Identify the correction

Summarize:
- What went wrong (the initial incorrect output)
- What the correct approach is
- Which format(s) this applies to

### Step 2: Write discipline gate

Before writing, ask three questions:
1. **Worth remembering?** — Will this prevent a future mistake? If it's a one-off creative preference that won't generalize, skip it.
2. **Minimum tokens?** — Condense to one line problem + one line fix. No narrative.
3. **Which page?**

| Topic | Wiki page |
|-------|-----------|
| Remotion component code, props, render failures | `wiki/remotion-build.md` |
| Audio extraction, sync drift, loudness issues | `wiki/audio-sync.md` |
| Cut timing, overlay density, dead air, pacing gates | `wiki/pacing-timing.md` |
| Segment planning, MG cue placement, brief structure | `wiki/storyboard.md` |
| Hera vs Remotion template choices, animation timing | `wiki/motion-graphics.md` |
| FFmpeg flags, render quality, file naming, output | `wiki/rendering-output.md` |
| YouTube/TikTok/LinkedIn/Instagram format gotchas | `wiki/platform-specific.md` |

### Step 3: Append entry

Read the target wiki page. Prepend the new entry at the top (newest-first order), below the header comment.

### Step 4: Check for graduation

Scan the page. If the same underlying fix appears 3+ times (even with different wording):
- Prompt: "This fix has come up {n} times. Graduate it to `references/` as a permanent rule? [Y/N]"
- If Y: append to the relevant references file, add a row to `wiki/index.md` graduation log, condense the wiki entries to a single line with "(graduated)" suffix

### Step 5: Confirm and continue

```
Wiki updated: {page} — "{one-line description}"
{If graduation: → Graduated to {references file}}
```

If called inline during a workflow, immediately continue from where the workflow left off.

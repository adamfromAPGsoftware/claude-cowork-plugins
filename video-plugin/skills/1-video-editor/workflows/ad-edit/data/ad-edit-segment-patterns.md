# Ad Edit Segment Patterns

Segment patterns available for ad edit storyboards. Two active patterns: V1 (speaker) and V5 (split-screen).

---

## Available Patterns

### V1: Speaker

Centre-cropped from 16:9 landscape with 1.08x zoom and burned-in subtitles removed.

- **Template:** SubtleZoom
- **zoomFactor:** 1.08 (more aggressive than SF's 1.03)
- **objectPosition:** `'center 25%'` for face framing
- **bounceIn:** true on first segment only (12-frame snap: 1.35x to 1.0x)
- **Max duration:** 5s (AE1), 6s absolute (AE5)

### V5: Split Screen

MG top 50%, speaker bottom 50% with tech-grid background.

- **Template:** VerticalSplitScreen
- **variant:** `'split'` (50/50)
- **speakerPosition:** `'bottom'`
- **overlayPadding:** true
- **Overlay objectFit:** `'contain'` (NOT cover — shows full 16:9 MG)
- **Overlay background:** #111827 with blue grid pattern CSS
- **Speaker objectFit:** `'cover'` with objectPosition `'center 25%'`
- **skipFadeIn/skipFadeOut:** true (flash transitions handle cuts)
- **Duration:** 4-6s

---

## Excluded Patterns

| Pattern | Reason |
|---------|--------|
| V2, V3, V4 (full-screen MG) | Use V5 instead since MGs are 16:9 |
| V6, V7, V8 (emphasis text) | Removed |

---

## transitionSfx System

Segments can have `transitionSfx: 'click'` which triggers a FlashTransition (4-frame white flash) at the segment boundary. Set on segments that follow a visual type change (speaker to split or split to speaker).

---

## Typical 25-35s Ad Storyboard Example

```
S1: V1 (speaker, bounceIn)  0:00-0:05  Hook — face first
S2: V1 (speaker)            0:05-0:08  Pain setup
S3: V5 (split, click)       0:08-0:13  MG: data visualization
S4: V1 (speaker, click)     0:13-0:16  Speaker credibility
S5: V5 (split, click)       0:16-0:22  MG: solution pipeline
S6: V1 (speaker, click)     0:22-0:25  Speaker proof
S7: V5 (split, click)       0:25-0:30  MG: ROI counter
S8: V1 (speaker, click)     0:30-0:33  CTA — speaker direct
```

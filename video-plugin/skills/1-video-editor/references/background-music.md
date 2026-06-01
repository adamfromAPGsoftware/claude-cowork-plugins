# Background Music Library

**Canonical location:** `{project-root}/example-account-brand-plugin/context/brand/brand-assets/background-music/`

All tracks are pre-licensed for use across short-form, VSL, ad edits, and long-form videos.

## Available Tracks

| File | Style | Best for |
|------|-------|----------|
| `bg-corporate-tech-01.mp3` | Clean, modern corporate | VSL, long-form tutorials, product demos |
| `bg-corporate-tech-02.mp3` | Corporate with more drive | VSL, agency/SaaS content |
| `bg-driving-ambition-01.mp3` | Driving, aspirational | VSL proof sections, transformation narratives |
| `bg-upbeat-electronic-01.mp3` | Energetic electronic | Short-form, ad edits |
| `bg-uplifting-pop-01.mp3` | Uplifting, accessible | Short-form, broader audience content |
| `bg-high-energy-01.mp3` | High energy | Ad edits, hooks, fast-paced short-form |
| `bg-gentle-cinematic-01.mp3` | Soft, cinematic | Long-form intros, emotional proof moments |
| `bg-serene-ambient-01.mp3` | Ambient, minimal | Background-only, when voice clarity is priority |
| `bg-dreamy-chill-01.mp3` | Chill, lo-fi | Casual/educational content |

## Usage in Remotion

Always symlink (do not copy) the chosen track into `remotion/public/` as `background-music.mp3`:

```bash
ln -sf "{project-root}/example-account-brand-plugin/context/brand/brand-assets/background-music/bg-corporate-tech-01.mp3" \
  remotion/public/background-music.mp3
```

In `Root.tsx` the track is referenced via:
```tsx
<Audio src={staticFile('background-music.mp3')} volume={0.12} pauseWhenBuffering />
```

## VSL Default

Use `bg-corporate-tech-01.mp3` as the VSL default unless the content calls for something more emotive (proof-heavy → `bg-driving-ambition-01.mp3`) or energetic (hook-led fast-paced → `bg-upbeat-electronic-01.mp3`).

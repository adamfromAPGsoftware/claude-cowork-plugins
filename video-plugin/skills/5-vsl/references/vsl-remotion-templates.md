# VSL Remotion Template Library

**Location:** `video-plugin/workflows/vsl-edit/remotion-templates/`

Copy components into your VSL Remotion project's `src/components/` at project scaffold time. All components are designed at a 4K (2160px height) baseline and scale responsively via `useVideoConfig()`.

---

## VSLWordReveal.tsx

**Replaces:** `DynamicSubtitles.tsx`

Word-by-word kinetic subtitle system. Each word pops in individually at the exact moment it's spoken (driven by word-level DeepGram timestamps). Active word highlights green; spoken words stay white/dimmed; upcoming words are invisible.

**Data source:** `src/data/caption-pages.ts` (generated from `transcript/caption-pages.json`)

```tsx
<VSLWordReveal
  pages={captionPages}          // CaptionPage[] from caption-pages.ts
  accentColor="#72E032"         // Active word colour (default: green)
  fontSize={90}                 // px at 2160p baseline
  bottomOffset={180}            // px from bottom at 2160p baseline
/>
```

**Animation:** scale 0.7→1 + opacity 0→1 over 5 frames, `Easing.out(Easing.cubic)`. Page fade-out over 6 frames on exit.

---

## VSLPhrasePopup.tsx

**Replaces:** `EmphasisText.tsx`

Face-aware emphasis text. Each word stagger-pops in sequence (4 frames apart), then the group fades out cleanly. Positioned in `FACE_LAYOUT.safeSide` — never covers the speaker.

```tsx
// Always wrap in <Sequence>
<Sequence from={cue.from} durationInFrames={cue.durationInFrames}>
  <VSLPhrasePopup
    text="PAUSED FOR YOUR APPROVAL"
    highlightWords={['PAUSED']}
    position={FACE_LAYOUT.safeSide}   // 'left' | 'right'
    accentColor="#72E032"
    fontSize={130}
  />
</Sequence>
```

**Animation:** Per-word scale 0.75→1 + opacity 0→1 over 8 frames, `Easing.out(Easing.cubic)`. Group fade-out over 6 frames, `Easing.in(Easing.cubic)`.

---

## VSLStatBadge.tsx

**Replaces:** Simple stat Hera MGs (dark card with a number)

Dark card with green left-border accent. Spring entrance from below. Use for hard numbers and social proof stats.

```tsx
<Sequence from={s2f(25.0)} durationInFrames={s2f(5.0)} name="stat-agency-cost">
  <VSLStatBadge
    value="$5k–$10k/month"
    label="Marketing agency retainer"
    position="bottom-left"            // 'bottom-left' | 'bottom-right' | 'bottom-center'
    strikethrough={false}             // true = red strikethrough on value
  />
</Sequence>
```

**Animation:** Spring entrance (y: +80→0, damping 14, stiffness 120). All opacity/scale driven by spring.

**When to use vs Hera:** Use `VSLStatBadge` for simple number/label cards. Use Hera for complex animated graphics (animated counters, multi-element builds, brand-heavy visuals).

---

## VSLBulletReveal.tsx

**Replaces:** Skills-checklist Hera MG

Staggered bullet list. Items slide in from the side one-by-one. Use for checklist moments, feature lists, proof point stacks.

```tsx
<Sequence from={s2f(63.0)} durationInFrames={s2f(6.0)} name="checklist">
  <VSLBulletReveal
    items={[
      { text: 'Competitor research' },
      { text: 'Ad copy' },
      { text: 'Landing pages' },
      { text: 'Pixel tracking' },
      { text: 'Lead capture' },
    ]}
    headerText="Required specialist skills:"
    position={FACE_LAYOUT.safeSide}   // places list on safe side
    staggerFrames={12}                // frames between each item (default: 12)
  />
</Sequence>
```

**Animation:** Per-item spring slide-in (x: -60→0, damping 16, stiffness 100) staggered by `index * staggerFrames`.

---

## Face Layout

All components accept `position` derived from `FACE_LAYOUT.safeSide` in `theme.ts`.

```ts
// theme.ts
export const FACE_LAYOUT = {
  safeSide: 'left' as 'left' | 'right',  // opposite side from speaker face
  safeX: 80,                               // px from edge at 4K
  safeWidth: Math.round(3840 * 0.40),     // 40% of frame width
} as const;
```

Run `video-plugin/scripts/detect-face-layout.py` to auto-detect safe side from the proxy video.

---

## When to use Hera vs Remotion components

| Use Remotion template | Use Hera MG |
|---|---|
| Simple stat card (number + label) | Animated counter (number ticks up) |
| Staggered bullet list | Complex multi-element build with brand motion |
| Phrase popup / emphasis text | Full-screen brand graphic with logo |
| Word-reveal subtitles | Animated quote with typeface transitions |
| CTA end card | Dynamic screen recording B-roll |

Rule: if you can describe it as "text + a card background + an entrance animation" → Remotion. If it needs complex motion design, audio-reactive elements, or brand-heavy production → Hera.

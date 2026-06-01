# Step 6: Remotion Render

## Input

Per script:
- Approved storyboard: `video/ad-edit/storyboards/{script_id}-storyboard.md`
- MG assets: `video/ad-edit/motion-graphics/{script_id}-mg-*.mp4`
- SEGMENTS array from Step 4

## Architecture: Unified Multi-Composition Project

A single `remotion/` directory (not per-script scaffolds) houses all ad compositions. One Composition per ad script (e.g., `Ad200Hours`, `Ad5Audits`, `AdJuniorPM`). Shared components live alongside compositions.

```
remotion/
├── src/
│   ├── index.ts
│   ├── Root.tsx              (all compositions registered here)
│   ├── SubtleZoom.tsx        (V1 speaker)
│   ├── VerticalSplitScreen.tsx (V5 split-screen — modified from sidecar)
│   ├── FlashTransition.tsx   (click transition overlay)
│   ├── Caption.tsx           (no-op stub, required by SubtleZoom import)
│   └── BgMusic.tsx           (looping background music)
├── public/
│   ├── {script_id}-clipped.mp4    (720p proxy for studio preview)
│   ├── {script_id}-4k.mp4         (4K for final render)
│   ├── {script_id}-4k.m4a         (extracted audio)
│   ├── mg-01.mp4, mg-02.mp4, ...
│   └── background-music.mp3
├── package.json
└── tsconfig.json
```

## Actions (per script)

### 1. Source File Preparation

Cut tight-trimmed clips from raw 4K source:
```bash
ffmpeg -y -ss {trim_start} -to {trim_end} -i "raw/{file}.mp4" -c:v libx264 -crf 15 -preset medium -c:a aac -b:a 256k "{name}-4k.mp4"
```

Also cut proxy clips from 720p proxy for studio preview:
```bash
ffmpeg -y -ss {trim_start} -to {trim_end} -i "raw/{file}-720p.mp4" -c:v libx264 -crf 18 -preset fast -c:a aac -b:a 128k "{name}-clipped.mp4"
```

Extract audio separately:
```bash
ffmpeg -y -i "{name}-4k.mp4" -vn -c:a aac -b:a 256k "{name}-4k.m4a"
```

Trim points: 0.1s before first word, 0.3s after last word (from transcript data).

### 2. Copy Templates from Sidecar

Source templates from `_bmad/_memory/bmad-apg-vid-1-video-editor-sidecar/remotion-templates/`:

| Template | Sidecar Path | Notes |
|----------|-------------|-------|
| `SubtleZoom.tsx` | `remotion-templates/SubtleZoom.tsx` | Use as-is |
| `VerticalSplitScreen.tsx` | `remotion-templates/vertical/VerticalSplitScreen.tsx` | **Requires 2 modifications** (see below) |
| `FlashTransition.tsx` | `remotion-templates/vertical/FlashTransition.tsx` | Use as-is |
| `Caption.tsx` | `remotion-templates/Caption.tsx` | No-op stub, required by SubtleZoom import |

#### VerticalSplitScreen Modifications

Two changes needed from the sidecar template:

**1. Overlay zone `objectFit`** — change from `'cover'` to conditional:
```typescript
objectFit: topIsSpeaker ? 'cover' : 'contain'
```

**2. Overlay zone background** — change from `#F5F5F5` to tech-grid pattern:
```typescript
backgroundColor: '#111827',
backgroundImage: [
  'linear-gradient(rgba(59,130,246,0.08) 1px, transparent 1px)',
  'linear-gradient(90deg, rgba(59,130,246,0.08) 1px, transparent 1px)',
  'radial-gradient(ellipse at 50% 50%, rgba(59,130,246,0.06) 0%, transparent 70%)',
].join(', '),
backgroundSize: '40px 40px, 40px 40px, 100% 100%',
```

### 3. STUDIO_PREVIEW Toggle

Each composition uses a toggle to swap between proxy (fast studio preview) and 4K (final render):

```typescript
const STUDIO_PREVIEW = true; // false for final render
const speakerSource = STUDIO_PREVIEW
  ? staticFile('{name}-clipped.mp4')
  : staticFile('{name}-4k.mp4');
```

### 4. Root.tsx Pattern

Register one Composition per ad script. Each uses the shared `AdComp` component:

```tsx
const AdComp: React.FC<{audioSource: string; segments: Segment[]}> = ({audioSource, segments}) => {
  const clickFrames = segments
    .filter(s => s.transitionSfx === 'click')
    .map(s => s.startFrame);

  return (
    <div style={{position: 'relative', width: '100%', height: '100%', backgroundColor: '#000'}}>
      <Audio src={audioSource} pauseWhenBuffering />
      <BgMusic />
      {segments.map((seg, i) => (
        <Sequence
          key={i}
          from={seg.startFrame}
          durationInFrames={seg.durationInFrames}
          premountFor={30}
          name={`${seg.pattern}-${seg.visualType}`}
        >
          <SegRenderer seg={seg} />
        </Sequence>
      ))}
      {clickFrames.map(f => (
        <FlashTransition key={f} atFrame={f} />
      ))}
    </div>
  );
};
```

### 5. SegRenderer Pattern

Dispatches to the correct visual component based on segment data:

```tsx
const SegRenderer: React.FC<{seg: Segment}> = ({seg}) => {
  if (seg.pattern === 'V5' && seg.overlayFile) {
    return (
      <VerticalSplitScreen
        speakerSrc={seg.sourceFile}
        overlaySrc={seg.overlayFile}
        startFrame={0}
        durationInFrames={seg.durationInFrames}
        videoStartFrom={seg.startFrame}
        variant="split"
        speakerPosition="bottom"
        overlayPadding
        skipFadeIn
        skipFadeOut
      />
    );
  }
  return (
    <SubtleZoom
      src={seg.sourceFile}
      startFrame={0}
      durationInFrames={seg.durationInFrames}
      zoomFactor={1.08}
      videoStartFrom={seg.startFrame}
      bounceIn={seg.bounceIn ?? false}
      objectPosition="center 25%"
    />
  );
};
```

### 6. BgMusic Component

Looping background music with fade in/out:

```tsx
const BgMusic: React.FC = () => {
  const {fps, durationInFrames} = useVideoConfig();
  return (
    <Loop durationInFrames={durationInFrames}>
      <Audio
        src={staticFile('background-music.mp3')}
        volume={(f) => {
          const fadeInEnd = Math.round(0.5 * fps);
          const fadeOutStart = durationInFrames - Math.round(1.0 * fps);
          if (f < fadeInEnd) return interpolate(f, [0, fadeInEnd], [0, 0.10]);
          if (f > fadeOutStart) return interpolate(f, [fadeOutStart, durationInFrames], [0.10, 0]);
          return 0.10;
        }}
        pauseWhenBuffering
      />
    </Loop>
  );
};
```

### 7. QA Checklist

Before render, verify ALL Remotion hard rules:
- [ ] All `<OffthreadVideo>` have `muted` prop
- [ ] All `<OffthreadVideo>` have `objectFit: 'cover'`
- [ ] All `<OffthreadVideo>` and `<Audio>` have `pauseWhenBuffering`
- [ ] Exactly ONE speaker `<Audio>` element (plus BgMusic)
- [ ] All `<Sequence>` have `premountFor={30}`
- [ ] All `<Sequence>` have descriptive `name` prop
- [ ] Zero frame gaps between segments
- [ ] Composition is 1080x1920 @ 30fps
- [ ] `FlashTransition` rendered for every `click` transitionSfx segment
- [ ] `STUDIO_PREVIEW` set to `false` before final render

### 8. Render

```bash
npx remotion render src/index.ts {CompositionId} out/{name}-9x16.mp4 --codec h264 --crf 15 --concurrency=8
```

### 9. Post-Render

1. **Copy to creatives folder:**
   ```bash
   cp out/{name}-9x16.mp4 \
      data/campaigns/{campaign_id}/creatives/{batch_id}/{script_id}-9x16.mp4
   ```

2. **Update creative-data.json:**
   - Set `ad_scripts[].edited_video_path` to `data/campaigns/{campaign_id}/creatives/{batch_id}/{script_id}-9x16.mp4`
   - Set `ad_scripts[].status` to `"edited"`

## Package Dependencies

- `remotion` 4.0.446+
- `@remotion/cli`
- `@remotion/player`
- `@remotion/renderer`
- `@remotion/media-utils`
- `react`
- `react-dom`
- `typescript`

## Report

```
Remotion Render Complete — {batch_id}

| Script | Duration | Output | Status |
|--------|----------|--------|--------|
| {id}   | {N}s     | creatives/{batch_id}/{id}-9x16.mp4 | rendered |

Total rendered: {count}
Creative data updated: {count} ad_scripts entries

Next: Run [PC] to package all creatives (images + AI videos + filmed videos) for upload.
```

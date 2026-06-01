# Step 2: Analysis

## Input

720p proxy from Step 1: `video/ad-edit/analysis/proxy.mp4`

## Actions

1. **Audio Analysis (AA)** on full recording
   - `--content-type ad` (100ms buffer, detect 3s+ silences for script boundaries)
   - Output: `video/ad-edit/analysis/audio-analysis.json`

2. **Transcription (TR)** via DeepGram Nova-3
   - Word-level timestamps, speaker diarization off (single speaker)
   - Output: `video/ad-edit/analysis/transcript.json`

3. **Transcript Refinement**
   - Calibrate word timestamps against audio waveform peaks
   - Output: `video/ad-edit/analysis/refined-transcript.json`

4. No visual analysis needed — fully scripted content with section boundaries from edit instructions

## Output

```
video/ad-edit/analysis/
├── proxy.mp4
├── audio-analysis.json
├── transcript.json
└── refined-transcript.json
```

## Report

```
Analysis Complete

Audio: {total_duration}s, {speech_segments} speech regions, {silence_segments} silences detected
Transcript: {word_count} words, word-level timestamps refined
Silences > 3s: {count} (expected: {script_count - 1} inter-script pauses)

Next: Step 3 (Clipping)
```

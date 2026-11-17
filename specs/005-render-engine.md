# Specification: Render Engine

## Overview

The render engine composes the final vertical short using Remotion. It takes the clip manifest, source video, facecam regions, and transcript, and produces a rendered video composition that is then encoded by the export stage.

## Input

| Field | Type | Description | Source Stage |
|---|---|---|---|
| `clips_path` | string | Path to ranked clip manifest JSON | Highlight engine |
| `facecam_path` | string | Path to facecam regions JSON (optional) | Facecam detector |
| `transcript_path` | string | Path to transcript JSON | Transcription |
| `video_path` | string | Path to source video MP4 | Downloader |
| `options` | object | Render configuration | User config |

## Processing

### Step 1: Project Setup

The render engine creates a Remotion project with the following structure:

```text
renderer/
├── src/
│   ├── Root.tsx              # Root composition definition
│   ├── compositions/
│   │   ├── ShortComposition.tsx   # Main short composition
│   │   └── ClipSequence.tsx       # Individual clip with transitions
│   ├── components/
│   │   ├── GameplayLayer.tsx      # Source video display
│   │   ├── FacecamLayer.tsx       # Facecam overlay
│   │   ├── SubtitleLayer.tsx      # Animated caption rendering
│   │   ├── Transition.tsx         # Clip transition effects
│   │   └── AudioLayer.tsx         # Audio mixing
│   ├── hooks/
│   │   └── useTimeline.ts         # Timeline management
│   └── types.ts                   # TypeScript type definitions
├── input/
│   └── manifest.json              # Clip manifest (copied from highlight engine)
└── package.json
```

### Step 2: Component Composition

The composition is built as a React component tree:

```tsx
// Conceptual composition structure
<ShortComposition>
  {clips.map((clip, index) => (
    <ClipSequence key={index} clip={clip} index={index}>
      <GameplayLayer
        src={videoPath}
        start={clip.start}
        end={clip.end}
        layout="background"
      />
      {facecam.hasFacecam && (
        <FacecamLayer
          regions={facecam.regions}
          clipStart={clip.start}
          clipEnd={clip.end}
          displayRatio={0.4}
        />
      )}
      <SubtitleLayer
        transcript={transcript}
        clipStart={clip.start}
        clipEnd={clip.end}
      />
      <Transition type="crossfade" duration={300} />
    </ClipSequence>
  ))}
  <AudioLayer src={audioPath} clips={clips} />
</ShortComposition>
```

### Step 3: Clip Sequencing

1. Clips are sorted by LLM score (highest first)
2. Each clip becomes a Remotion `<Sequence>` with defined duration
3. Sequences are concatenated end-to-end
4. Transitions overlap between sequences (crossfade: 300ms default)
5. Total composition duration = sum(clip durations) - (count - 1) * transition_overlap

### Step 4: Timeline Management

The timeline is managed by Remotion's built-in sequencing:

- Each clip is wrapped in a `<Sequence>` with `fromInFrames` and `durationInFrames`
- Clip start times account for transition overlap
- Audio is crossfaded between clips (200ms linear ramp)

### Step 5: Frame Rendering

Remotion renders the composition frame by frame:

1. Each frame is a React component render at a specific time
2. The gameplay layer seeks to the correct time in the source video
3. The facecam layer looks up the facecam region for the current frame time
4. The subtitle layer determines which words are active at the current frame time
5. All layers are composited using CSS transforms and opacity

Remotion can render frames in parallel (configurable concurrency) for faster rendering.

## Output

| File | Format | Description |
|---|---|---|
| `frames/` | PNG sequence | Rendered frames (if frame mode) |
| `composition.mp4` | MP4 | Direct video output (if direct encode mode) |

## Configuration

| Parameter | Default | Description |
|---|---|---|
| `output_resolution` | 1080x1920 | Output video resolution (width x height) |
| `output_fps` | 30 | Output frame rate |
| `facecam_ratio` | 0.4 | Facecam proportion of output (0.0-1.0) |
| `transition_style` | crossfade | Transition type: `cut`, `crossfade`, `dip`, `slide`, `zoom` |
| `transition_duration` | 300 | Transition duration in milliseconds |
| `render_mode` | frames | Render mode: `frames` (PNG sequence) or `direct` (MP4) |
| `render_concurrency` | 4 | Number of parallel frame renders |
| `quality_preset` | high | Render quality: `draft`, `high`, `max` |
| `subtitle_enabled` | true | Enable subtitle rendering |
| `subtitle_style` | animated | Subtitle style: `animated`, `static`, `none` |

### Quality Presets

| Preset | Description | Speed |
|---|---|---|
| `draft` | Half resolution, no transitions, static subtitles | Fastest |
| `high` | Full resolution, transitions, animated subtitles | Default |
| `max` | Full resolution, all effects, highest quality settings | Slowest |

## Error Handling

| Error | Cause | Recovery |
|---|---|---|
| Render timeout | Composition too complex or system under load | Increase timeout, reduce clip count, or use `draft` quality |
| Out of memory | Too many frames in memory | Reduce concurrency, enable frame-by-frame writing |
| Missing input file | Previous stage failed | Log clear error referencing the missing artifact |
| FFmpeg encode failure | Invalid frame data or encoding parameters | Re-render with `frames` mode and encode separately |
| Remotion composition error | Invalid component state | Log component stack trace, fall back to simpler composition |

## Performance Considerations

- **Render speed:** Remotion rendering is CPU/GPU-bound. With 4 parallel renders, expect ~5-10 frames per second. A 30-second short at 30fps (900 frames) takes ~90-180 seconds to render.
- **GPU acceleration:** Remotion can use Chrome's GPU compositor for faster rendering. Enable with `--gl=angle` or `--gl=egl` flags.
- **Frame storage:** At 1080x1920, each PNG frame is ~2-4 MB. A 30-second short at 30fps produces ~2-3.5 GB of frames. Direct MP4 mode avoids this storage cost.
- **Memory:** Each parallel render consumes ~500 MB-1 GB of RAM. With concurrency=4, ensure 4+ GB of available RAM.

## Component Architecture

```text
Root.tsx
└── ShortComposition (1080x1920, totalDuration)
    ├── ClipSequence (clip 1)
    │   ├── GameplayLayer
    │   ├── FacecamLayer (optional)
    │   ├── SubtitleLayer
    │   └── Transition
    ├── ClipSequence (clip 2)
    │   ├── GameplayLayer
    │   ├── FacecamLayer (optional)
    │   ├── SubtitleLayer
    │   └── Transition
    └── AudioLayer
```

### Component Responsibilities

- **GameplayLayer:** Renders the source video segment scaled to fill the gameplay zone. Uses Remotion's `<OffthreadVideo>` for efficient frame access.
- **FacecamLayer:** Crops the facecam region from the source video and overlays it at the configured position and size. Uses `<Img>` with CSS transforms for the crop region.
- **SubtitleLayer:** Renders animated captions using absolute-positioned `<span>` elements with CSS transitions for word reveal and highlight.
- **Transition:** Wraps children with transition effects. Crossfade uses opacity animation. Slide uses CSS transform translateX.
- **AudioLayer:** Manages audio mixing and crossfading between clips. Uses Remotion's `<Audio>` component.

---

## See Also

- [Rendering Details](../docs/rendering.md)
- [Export Spec](006-export.md)
- [Facecam Detector Spec](004-facecam-detector.md)
- [Facecam Details](../docs/facecam.md)

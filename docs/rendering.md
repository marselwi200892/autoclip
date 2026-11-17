# Rendering

## Output Specification

| Property | Default | Configurable |
|---|---|---|
| Resolution | 1080x1920 (9:16) | Yes |
| Aspect Ratio | 9:16 | Fixed (vertical only) |
| Video Codec | H.264 | H.264, H.265 |
| Container | MP4 | MP4 only |
| Frame Rate | Matches source | Yes (30, 60 fps) |
| Video Bitrate | 12 Mbps | 8-16 Mbps |
| Audio Codec | AAC | AAC |
| Audio Bitrate | 192 kbps | 128-320 kbps |
| Audio Sample Rate | 48 kHz | 44.1, 48 kHz |
| Pixel Format | yuv420p | yuv420p, yuv422p, yuv444p |
| Color Range | tv (limited) | tv, pc |

## Layout System

The output 1080x1920 canvas is divided into three main zones:

```text
┌─────────────────────────┐
│                         │
│                         │
│    Gameplay Region      │  ← 60% of canvas
│    (scaled + centered)   ��
│                         │
│                         │
├─────────────────────────┤
│  Facecam Overlay        │  ← 40% of canvas (overlay on gameplay)
│                         │     positioned to avoid overlap with subtitles
├─────────────────────────┤
│    Subtitle Area        │  ← Bottom 15% of canvas
│  [active word] words    │     centered, safe-margined
│                         │
└─────────────────────────┘
```text

### Layout Modes

| Mode | Facecam % | Gameplay % | Description |
|---|---|---|---|
| **Standard** | 40% | 60% | Default — facecam overlays bottom portion of gameplay |
| **Picture-in-picture** | 25% | 75% | Facecam in a small corner box |
| **Full gameplay** | 0% | 100% | No facecam overlay |
| **Reaction focus** | 60% | 40% | Facecam takes majority of frame |

The layout mode can be set per-clip or globally. The system can switch modes mid-short (e.g., reaction focus for a funny moment, full gameplay for an action sequence).

## Composition Engine

The final video is composed using **Remotion**, a React-based framework for programmatic video creation. The composition is defined as a React component tree:

```text
<Composition>
  <Sequence>            ← Clip 1 (8-15s)
    <GameplayLayer>     ← Source video, scaled to 60% height
    <FacecamLayer>      ← Cropped facecam, overlaid
    <SubtitleLayer>     ← Animated captions
    <Transition>        ← Crossfade to next clip
  </Sequence>
  <Sequence>            ← Clip 2
    ...
  </Sequence>
  <Audio>               ← Source audio track, mixed
</Composition>
```text

### Timeline Management

- Each clip is a `<Sequence>` with a defined duration
- Sequences are concatenated end-to-end
- Transitions overlap between sequences (crossfade: 300ms default)
- The total composition duration is the sum of all clip durations minus transition overlaps

### Clip Sequencing

1. Clips are ordered by LLM score (highest first)
2. Transition effects are applied between clips
3. Audio is crossfaded between clips to avoid pops and clicks
4. The total output duration is trimmed to the target (default: 30s, max: 60s)

## Facecam Integration

The detected facecam region (see [facecam.md](facecam.md)) is:

1. **Cropped** from the source frame at the detected bounding box
2. **Scaled** to the target facecam display size
3. **Positioned** in the facecam zone of the layout
4. **Masked** with rounded corners (8px radius)
5. **Bordered** with a subtle 2px white stroke for separation from gameplay

If facecam detection fails for a particular clip, that clip uses full-gameplay layout mode.

## Subtitle Rendering

Subtitles are rendered as HTML/CSS overlays within Remotion:

- Each word is a separate `<span>` with its own opacity and color
- The active word is highlighted with a CSS transition
- Lines break at natural phrase boundaries
- A 3px black text shadow ensures readability over any background

See [subtitle.md](subtitle.md) for detailed subtitle specifications.

## Transition Effects

| Effect | Duration | Description |
|---|---|---|
| Cut | 0ms | Instant transition (no effect) |
| Crossfade | 300ms | Default — smooth opacity blend |
| Dip to black | 200ms | Fade to black, then fade in next clip |
| Slide left | 300ms | Next clip slides in from the right |
| Zoom out | 300ms | Current clip zooms out, next clip zooms in |

Transitions are configurable per clip or globally.

## Encoding Pipeline

After Remotion composes the frames, the final encoding is handled by FFmpeg:

```bash
# Conceptual encoding command
ffmpeg -i rendered_frames_%06d.png \
       -i mixed_audio.wav \
       -c:v libx264 \
       -preset medium \
       -crf 18 \
       -vf "scale=1080:1920:flags=lanczos" \
       -c:a aac \
       -b:a 192k \
       -pix_fmt yuv420p \
       output.mp4
```text

### Encoding Presets

| Preset | Quality | Speed | Use Case |
|---|---|---|---|
| `fast` | Good | Fast | Development, previews |
| `medium` | Better | Moderate | Default for final output |
| `slow` | Best | Slow | High-quality final output |

### Hardware Acceleration

When available, FFmpeg can use hardware encoders for faster encoding:

| Encoder | GPU | Speed vs Software |
|---|---|---|
| `h264_nvenc` | NVIDIA | ~4x faster |
| `hevc_nvenc` | NVIDIA | ~3x faster (H.265) |
| `h264_vaapi` | Intel/AMD | ~3x faster |
| `libx264` | CPU | Baseline (software) |

## Configuration

| Parameter | Default | Description |
|---|---|---|
| `output_resolution` | 1080x1920 | Output video resolution |
| `output_fps` | source | Output frame rate |
| `facecam_ratio` | 0.4 | Facecam proportion (0.0-1.0) |
| `transition_style` | crossfade | Transition between clips |
| `transition_duration` | 300 | Transition duration in ms |
| `codec` | h264 | Output video codec |
| `encoding_preset` | medium | FFmpeg encoding preset |
| `video_bitrate` | 12M | Output video bitrate |
| `audio_bitrate` | 192k | Output audio bitrate |
| `hardware_encoder` | auto | Hardware encoder preference |

---

## See Also

- [Render Engine Spec](../specs/005-render-engine.md)
- [Export Spec](../specs/006-export.md)
- [Subtitle Details](subtitle.md)
- [Facecam Details](facecam.md)

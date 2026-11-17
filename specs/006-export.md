# Specification: Export

## Overview

The export stage performs final FFmpeg encoding on the rendered composition. It takes the rendered frames (or direct video output from Remotion), applies final encoding parameters, and produces the platform-optimized output MP4 file.

## Input

| Field | Type | Description | Source Stage |
|---|---|---|---|
| `frames_dir` | string | Path to rendered frame PNGs (if frame mode) | Render engine |
| `composition_path` | string | Path to Remotion direct output (if direct mode) | Render engine |
| `audio_path` | string | Path to mixed audio WAV file | Render engine |
| `metadata_path` | string | Path to source metadata JSON | Downloader |
| `options` | object | Export configuration | User config |

## Processing

### Step 1: Frame Assembly (if frame mode)

If the render engine produced individual frames (PNG sequence), the export stage assembles them into a video stream:

```bash
ffmpeg -framerate 30 \
  -i frames/frame_%06d.png \
  -c:v libx264 \
  -preset medium \
  -crf 18 \
  -vf "format=yuv420p" \
  -pix_fmt yuv420p \
  video_stream.mp4
```

### Step 2: Audio Mixing

The audio is mixed into the final video:

```bash
ffmpeg -i video_stream.mp4 \
  -i audio.wav \
  -c:v copy \
  -c:a aac \
  -b:a 192k \
  -shortest \
  output_with_audio.mp4
```

### Step 3: Final Encoding

The final encoding pass applies platform-optimized settings:

```bash
ffmpeg -i output_with_audio.mp4 \
  -c:v libx264 \
  -preset medium \
  -crf 18 \
  -profile:v high \
  -level 4.2 \
  -b:v 12M \
  -maxrate 16M \
  -bufsize 24M \
  -c:a aac \
  -b:a 192k \
  -ar 48000 \
  -pix_fmt yuv420p \
  -color_range tv \
  -colorspace bt709 \
  -color_primaries bt709 \
  -color_trc bt709 \
  -movflags +faststart \
  -metadata title="Clip Title" \
  -metadata artist="Channel Name" \
  output.mp4
```

### Step 4: Sidecar File Generation (optional)

Alongside the MP4, the export stage can generate:

- **SRT subtitle file:** Extracted from the transcript, timed to the output composition
- **Thumbnail image:** A key frame from the output video
- **Metadata JSON:** Processing metadata (duration, clip sources, scores)

## Output

| File | Format | Description |
|---|---|---|
| `output.mp4` | MP4 | Final encoded short |
| `output.srt` | SRT | Subtitle file (optional) |
| `thumbnail.jpg` | JPEG | Output thumbnail (optional) |
| `output_metadata.json` | JSON | Processing metadata (optional) |

## Configuration

| Parameter | Default | Description |
|---|---|---|
| `codec` | h264 | Video codec: `h264`, `h265` |
| `encoding_preset` | medium | FFmpeg preset: `fast`, `medium`, `slow` |
| `crf` | 18 | Constant Rate Factor (0-51, lower = higher quality) |
| `video_bitrate` | 12M | Target video bitrate (ignored in CRF mode) |
| `max_bitrate` | 16M | Maximum video bitrate |
| `audio_bitrate` | 192k | Audio bitrate |
| `audio_sample_rate` | 48000 | Audio sample rate in Hz |
| `hardware_encoder` | auto | Hardware encoder: `auto`, `nvenc`, `vaapi`, `software` |
| `pixel_format` | yuv420p | Pixel format |
| `color_range` | tv | Color range: `tv` (limited) or `pc` (full) |
| `faststart` | true | Enable moov atom at beginning for streaming |
| `generate_subtitles` | true | Generate sidecar SRT subtitle file |
| `generate_thumbnail` | true | Generate thumbnail from output |
| `platform_target` | auto | Optimize for specific platform |

### Platform Optimization Presets

| Platform | Codec | Bitrate | Profile | Notes |
|---|---|---|---|---|
| **YouTube Shorts** | H.264 | 12-16 Mbps | high 4.2 | Standard settings, faststart enabled |
| **TikTok** | H.264 | 8-12 Mbps | high 4.0 | Lower bitrate for mobile download |
| **Instagram Reels** | H.265 | 8-10 Mbps | main 4.0 | Prefers H.265 for better quality at lower bitrate |
| **Generic** | H.264 | 12 Mbps | high 4.2 | Balanced settings for all platforms |

### Hardware Encoding

When hardware acceleration is available, the encoder is automatically selected:

| Encoder | Flag | GPU | Notes |
|---|---|---|---|
| `h264_nvenc` | `-c:v h264_nvenc` | NVIDIA | ~4x faster than software, slightly lower quality per bitrate |
| `hevc_nvenc` | `-c:v hevc_nvenc` | NVIDIA | H.265 encoding, ~3x faster |
| `h264_vaapi` | `-c:v h264_vaapi` | Intel/AMD | ~3x faster, quality depends on driver |
| `libx264` | `-c:v libx264` | CPU | Software baseline, highest quality |

Hardware encoding typically uses `-cq` (constant quality) instead of `-crf`:

```bash
# NVIDIA NVENC example
ffmpeg -i input.mp4 \
  -c:v h264_nvenc \
  -preset p7 \
  -cq 18 \
  -b:v 12M \
  -c:a aac \
  output.mp4
```

## Error Handling

| Error | Cause | Recovery |
|---|---|---|
| Encoder not found | FFmpeg missing required codec | Fall back to software encoder (`libx264`) |
| Hardware encoder unavailable | GPU driver issue or incompatible GPU | Fall back to software encoder |
| Output file corrupted | Insufficient disk space or I/O error | Check disk space, retry with cleanup |
| Frame mismatch | Frame count doesn't match audio duration | Pad or trim audio to match frame count |
| Invalid pixel format | Unsupported format for selected codec | Fall back to `yuv420p` |

## Performance Considerations

- **Encoding speed:** Software encoding (libx264) at `medium` preset processes ~30-50 fps on a modern CPU. A 30-second short takes ~1 second of encoding time. Hardware encoding (NVENC) processes ~150-200 fps.
- **CRF vs bitrate:** CRF mode produces consistent quality with variable file size. Bitrate mode produces predictable file sizes. CRF 18 is visually lossless for most content.
- **faststart:** Enabling `-movflags +faststart` moves the moov atom to the beginning of the file. This allows streaming playback without downloading the entire file first. Adds ~1-2 seconds to encoding time.
- **Two-pass encoding:** For precise bitrate targeting, enable two-pass encoding. This doubles encoding time but produces more consistent bitrate distribution.

## Platform Optimization

Each platform has specific requirements for optimal playback:

| Platform | Max Duration | Recommended Codec | Max Bitrate | Audio | Orientation |
|---|---|---|---|---|---|
| YouTube Shorts | 60s | H.264 | 16 Mbps | AAC 192k | 9:16 |
| TikTok | 60s (up to 10 min) | H.264 | 12 Mbps | AAC 128k | 9:16 |
| Instagram Reels | 90s | H.265 | 10 Mbps | AAC 128k | 9:16 |

The export stage applies platform-specific optimizations when `platform_target` is set. In `auto` mode, it applies YouTube Shorts defaults (highest quality).

---

## See Also

- [Rendering Details](../docs/rendering.md)
- [Render Engine Spec](005-render-engine.md)
- [Architecture](../ARCHITECTURE.md)

# Product Requirements Document — AutoClip AI

## Product Goal

AutoClip AI converts long gaming videos (VODs, streams, recorded gameplay) into engaging vertical 9:16 shorts ready for YouTube Shorts, TikTok, and Instagram Reels. The system automates the entire process — downloading source video, detecting highlight moments, compositing facecam and gameplay, adding animated subtitles, and encoding platform-optimized output — with minimal user input.

The core value proposition: turn a 2-hour gaming VOD into a polished 30-second short in one command, without manual editing.

## Target Users

- **Gaming Streamers** — Content creators who stream on Twitch/YouTube and want to repurpose their VODs into short-form content without spending hours editing
- **Esports Content Teams** — Teams that produce highlight reels from competitive matches and need consistent, automated output
- **Clip Channel Operators** — Channels that aggregate gaming clips across multiple creators and need bulk processing
- **Social Media Managers** — Gaming brand managers who need a steady pipeline of platform-optimized short-form content

## Input Specification

| Parameter | Requirement |
|---|---|
| Source | Public YouTube URL (single video or playlist) |
| Video Format | Any format supported by yt-dlp (MP4, WebM, MKV, etc.) |
| Max Input Duration | No hard limit (tested up to 8-hour VODs) |
| Recommended Min Duration | 30 minutes (shorter videos may not yield enough highlights) |
| Aspect Ratio | Any (landscape 16:9 expected; ultrawide and vertical supported) |
| Audio | At least one audio track with spoken commentary |

## Output Specification

| Parameter | Requirement |
|---|---|
| Resolution | 1080x1920 (9:16 vertical) |
| Duration | 20-60 seconds (configurable) |
| Codec | H.264 (primary), H.265 (optional) |
| Container | MP4 |
| Frame Rate | Matches source (30 or 60 fps typical) |
| Video Bitrate | 8-16 Mbps (configurable) |
| Audio Codec | AAC, 192 kbps, 48 kHz |
| Subtitles | Burned-in animated captions (optional SRT export) |
| Layout | 40% facecam / 60% gameplay (configurable ratio) |
| Orientation | Vertical only |

## Functional Requirements

1. **Download Video** — Download a YouTube video and its metadata (title, description, chapters, thumbnails) using yt-dlp with configurable format selection and quality settings
2. **Extract Audio** — Extract and preprocess the audio track (16 kHz mono WAV) for transcription
3. **Transcribe Speech** — Generate word-level transcript with speaker diarization using WhisperX, supporting Indonesian and English (including code-switching)
4. **Detect Scenes** — Analyze video frames with PySceneDetect to identify scene boundaries for intelligent clip segmentation
5. **Detect Facecam** — Locate and track webcam regions frame-by-frame using MediaPipe or YOLO, handling occlusions and scene transitions
6. **Rank Highlights** — Generate candidate clips from the intersection of scenes, audio events, and transcript signals, then score them using an LLM to select the most engaging moments
7. **Compose Short** — Assemble the final vertical video using Remotion: layer gameplay footage, facecam overlay, animated captions, and transitions
8. **Encode Output** — Encode the final composition with FFmpeg using platform-optimized settings, then write the output MP4 and optional sidecar files (SRT, metadata JSON)

## Non-Functional Requirements

| Requirement | Target |
|---|---|
| Processing Speed | < 30 minutes for a 2-hour VOD on recommended hardware |
| GPU Memory | < 12 GB VRAM for full pipeline (WhisperX large-v3 ~10 GB) |
| CPU-Only Mode | Supported with reduced model sizes and longer processing times |
| Idempotency | Re-running with same inputs and cache produces identical output |
| Extensibility | New AI providers and detection models can be added via interface implementation |
| Error Recovery | Partial failures (e.g., facecam not found) produce degraded output, not failure |
| Output Quality | No visible artifacts, subtitle text readable on mobile, smooth transitions |

## Constraints

- **Speech-to-text must run locally** — No cloud speech API dependency. WhisperX is the only supported transcription engine
- **Offline mode** — The pipeline must function without internet after the download step (when using Ollama for LLM ranking)
- **Vertical output only** — The system produces 9:16 shorts; landscape output is not supported
- **No watermarking** — The system does not add branding or watermarks to output videos
- **Bilingual support** — Must handle Indonesian and English content, including code-switching within a single sentence
- **Clean architecture** — Backend logic in Go, AI pipeline in Python, renderer in TypeScript/Remotion, each independently testable

## Success Metrics

| Metric | Target |
|---|---|
| Processing Success Rate | > 95% of jobs complete without manual intervention |
| Average Processing Time | < 30 min per 2-hour VOD on RTX 4090 |
| Clip Share Rate | > 80% of generated shorts are shareable without re-editing |
| Output Quality Score | > 4/5 in user evaluation (subtitle readability, clip selection, transitions) |

---

## See Also

- [Architecture Overview](ARCHITECTURE.md)
- [Installation Guide](INSTALL.md)
- [Cost Analysis](COST.md)
- [Pipeline Walkthrough](docs/pipeline.md)
- [Rendering Details](docs/rendering.md)
- [Subtitle Specification](docs/subtitle.md)

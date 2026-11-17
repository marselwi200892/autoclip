# Development Roadmap

## Current Status

The project is in **pre-MVP** phase. The architecture and pipeline design are defined, and implementation is underway for the core stages: download, transcription, and scene detection.

## Version Roadmap

| Version | Theme | Key Features | Status |
|---|---|---|---|
| **MVP** | Core Pipeline | Download, transcription, subtitles, basic clip output | In development |
| **v2.0** | Detection | Silence removal, scene-aware clipping, facecam detection | Planned |
| **v3.0** | Intelligence | LLM highlight ranking, multi-signal scoring, configurable sensitivity | Planned |
| **v4.0** | Composition | Remotion rendering, animated captions, facecam overlay, transitions | Planned |
| **v5.0** | Automation | Batch processing, auto-upload, analytics | Future |
| **v6.0** | Platform | Web UI, custom templates, community features | Future |

## Phase Details

### MVP — Core Pipeline

The MVP establishes the fundamental pipeline: download a video, transcribe it, and produce a basic vertical short with static subtitles. No highlight detection — the user specifies the time range.

- YouTube download with yt-dlp
- Audio extraction via FFmpeg
- WhisperX transcription with word-level timestamps
- Basic subtitle rendering (static, non-animated)
- FFmpeg encoding to 1080x1920 MP4

**Key technical challenges:** GPU memory management for WhisperX, subtitle timing accuracy, format compatibility.

### v2.0 — Detection

Adds scene awareness and facecam tracking to improve clip quality and layout.

- PySceneDetect integration for scene boundary detection
- Auto-Editor silence removal and motion detection
- MediaPipe/YOLO facecam detection and tracking
- Intelligent clip boundary alignment (snap to scene cuts)

**Key technical challenges:** Frame sampling strategy for facecam detection, cross-scene facecam tracking, performance optimization for long videos.

### v3.0 — Intelligence

Introduces LLM-based highlight ranking to automatically select the most engaging clips.

- Multi-signal candidate generation (transcript, audio energy, scene changes, facecam)
- LLM prompt design and scoring rubric
- Provider abstraction layer (Gemini, OpenAI, Claude, DeepSeek, OpenRouter, Ollama)
- Configurable highlight sensitivity and clip parameters

**Key technical challenges:** Prompt engineering for consistent scoring, candidate clip overlap handling, fallback strategies for LLM failures.

### v4.0 — Composition

Delivers production-quality output with Remotion-based rendering.

- Animated word-by-word subtitle reveal
- Facecam overlay compositing (default 40% / 60% layout)
- Smooth scene transitions (crossfade, cut)
- Configurable layout presets
- Hardware-accelerated encoding (NVENC, VAAPI)

**Key technical challenges:** Remotion render performance, subtitle animation timing, layout responsiveness for different facecam sizes.

### v5.0 — Automation

Scales the system for regular content production.

- Batch processing queue (process multiple VODs sequentially)
- Auto-upload to YouTube Shorts, TikTok, Instagram Reels via API
- Thumbnail generation from key frames
- Hashtag and title suggestion
- Processing analytics dashboard

**Key technical challenges:** Platform API integration and rate limits, batch job scheduling, error recovery for upload failures.

### v6.0 — Platform

Expands the system into a full content management platform.

- Web UI for job submission, preview, and management
- Custom output templates (layouts, styles, transitions)
- Live chat highlight detection (Twitch/YouTube chat integration)
- Meme sound effect overlay
- Multi-language support expansion
- Community template marketplace

**Key technical challenges:** Real-time chat processing, template system design, web-based video preview.

## Future Features

See [docs/future-features.md](docs/future-features.md) for a detailed catalog of planned features with priority and complexity estimates.

---

## See Also

- [Future Features Detail](docs/future-features.md)
- [Technical Specifications](specs/)
- [Product Requirements](PRD.md)

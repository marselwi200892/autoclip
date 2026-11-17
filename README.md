# AutoClip AI

AI-powered application that converts long gaming videos into engaging vertical shorts for YouTube Shorts, TikTok, and Instagram Reels.

## What is AutoClip AI?

Gaming streamers produce hours of VOD content, but short-form vertical video is where audience growth happens. AutoClip AI automates the entire pipeline — from downloading a YouTube VOD to producing a ready-to-upload 1080x1920 short — so creators can focus on playing rather than editing.

Designed for variety streamers, esports content teams, and clip channel operators who need a reliable, automated way to repurpose long-form gaming content into platform-optimized shorts.

## Key Features

- **YouTube Download** — Downloads video, audio, and metadata via yt-dlp with format selection and resume support
- **WhisperX Transcription** — Word-level speech-to-text with speaker diarization, optimized for bilingual (Indonesian/English) content
- **Scene Detection** — Identifies scene boundaries using PySceneDetect for intelligent clip segmentation
- **Facecam Tracking** — Detects and tracks webcam regions using MediaPipe or YOLO, handles occlusion and scene transitions
- **LLM-Powered Highlight Ranking** — Scores clips using transcript sentiment, audio energy, laughter, screams, and other engagement signals
- **Remotion Composition** — Composes the final vertical video with animated captions, facecam overlay, and smooth transitions
- **FFmpeg Encoding** — Produces platform-optimized H.264/H.265 output with configurable quality presets
- **Provider Abstraction** — Supports Gemini, OpenAI, Claude, DeepSeek, OpenRouter, and Ollama for highlight ranking

## Quick Start

```bash
# Clone the repository
git clone https://github.com/your-org/autoclip-ai.git
cd autoclip-ai

# Copy and configure environment
cp .env.example .env
# Edit .env — set LLM_PROVIDER and API keys

# Install dependencies
pip install -r requirements.txt
npm install
go mod download

# Process a video
go run cmd/autoclip/main.go --url "https://youtube.com/watch?v=EXAMPLE"
```

See [INSTALL.md](INSTALL.md) for detailed setup instructions.

## Project Structure

```text
autoclip-ai/
├── cmd/autoclip/           # Go CLI entrypoint
│   └── main.go             # CLI with cobra, pipeline invocation
├── internal/
│   ├── api/                # HTTP/gRPC API handlers (web UI)
│   ├── config/             # Environment-based configuration loader
│   ├── orchestrator/       # Pipeline state machine and stage dispatch
│   └── models/             # Domain types (Job, Clip, Transcript, etc.)
├── python/
│   ├── requirements.txt    # Python dependencies
│   ├── transcription/      # WhisperX word-level transcription
│   │   └── transcribe.py
│   ├── detection/          # Scene + facecam detection workers
│   │   ├── detect_scenes.py
│   │   └── detect_facecam.py
│   └── ranking/            # LLM-based highlight scoring
│       └── rank_clips.py
├── renderer/               # Remotion video composition project
│   ├── package.json
│   ├── tsconfig.json
│   └── src/
│       ├── Root.tsx                    # Remotion entry point
│       ├── types.ts                    # TypeScript type definitions
│       ├── compositions/
│       │   └── ShortComposition.tsx    # Main short composition
│       ├── components/
│       │   ├── GameplayLayer.tsx       # Source video display
│       │   ├── FacecamLayer.tsx        # Facecam overlay
│       │   └── SubtitleLayer.tsx       # Animated captions
│       └── hooks/
│           └── useTimeline.ts          # Timeline management
├── docs/                   # Documentation
│   ├── ai-models.md        # Model inventory and benchmarks
│   ├── ai-providers.md     # LLM provider configuration
│   ├── pipeline.md         # Pipeline walkthrough
│   ├── rendering.md        # Output composition details
│   └── ...                 # Additional topic docs
├── specs/                  # Technical specifications
│   ├── 001-downloader.md
│   ├── 002-transcription.md
│   └── ...                 # One per pipeline stage
├── PRD.md                  # Product requirements
├── ARCHITECTURE.md         # System architecture
└── INSTALL.md              # Setup guide
```

## Documentation Index

| Document | Description |
|---|---|
| [PRD.md](PRD.md) | Product requirements, target users, input/output specs |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System architecture, pipeline stages, technology decisions |
| [INSTALL.md](INSTALL.md) | Installation guide, prerequisites, troubleshooting |
| [COST.md](COST.md) | Cost breakdown: free components, LLM pricing, GPU estimates |
| [ROADMAP.md](ROADMAP.md) | Development roadmap, version plans, future features |
| [requirements.md](requirements.md) | System requirements, dependency tables, hardware specs |
| [docs/pipeline.md](docs/pipeline.md) | End-to-end pipeline walkthrough with configuration reference |
| [docs/ai-models.md](docs/ai-models.md) | Model inventory: speech, face, OCR, LLM |
| [docs/ai-providers.md](docs/ai-providers.md) | Provider abstraction layer and comparison |
| [docs/highlight-detection.md](docs/highlight-detection.md) | Engagement signals, scoring, and quality tuning |
| [docs/facecam.md](docs/facecam.md) | Facecam detection methods and crop strategy |
| [docs/subtitle.md](docs/subtitle.md) | Subtitle styling, animation, and multi-language support |
| [docs/rendering.md](docs/rendering.md) | Output composition, layout, encoding |
| [docs/open-source.md](docs/open-source.md) | Open source dependencies and licenses |
| [docs/future-features.md](docs/future-features.md) | Planned features and priority assessment |
| [specs/001-downloader.md](specs/001-downloader.md) | Download stage specification |
| [specs/002-transcription.md](specs/002-transcription.md) | Transcription stage specification |
| [specs/003-highlight-engine.md](specs/003-highlight-engine.md) | Highlight engine specification |
| [specs/004-facecam-detector.md](specs/004-facecam-detector.md) | Facecam detector specification |
| [specs/005-render-engine.md](specs/005-render-engine.md) | Render engine specification |
| [specs/006-export.md](specs/006-export.md) | Export stage specification |

## Tech Stack

| Component | Technology | Role |
|---|---|---|
| Backend | Go | Pipeline orchestration, CLI, API |
| Frontend | Next.js | Web UI for job management and preview |
| Renderer | Remotion | React-based video composition |
| Video Processing | FFmpeg | Audio extraction, encoding, transcoding |
| Speech-to-Text | WhisperX | Word-level transcription with diarization |
| Scene Detection | PySceneDetect | Content-aware scene boundary detection |
| Face Detection | MediaPipe / YOLO | Webcam region tracking |
| OCR | PaddleOCR | On-screen text detection |
| Downloader | yt-dlp | YouTube video and metadata download |
| LLM Providers | Gemini / OpenAI / Claude / DeepSeek / Ollama | Highlight clip ranking |

## License

This project is licensed under the MIT License. See the LICENSE file for details.

---

## See Also

- [Product Requirements](PRD.md)
- [Architecture Overview](ARCHITECTURE.md)
- [Installation Guide](INSTALL.md)
- [Cost Analysis](COST.md)
- [Development Roadmap](ROADMAP.md)

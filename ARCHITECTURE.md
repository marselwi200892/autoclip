# Architecture

## System Overview

AutoClip AI follows a three-layer architecture with a clean separation of concerns:

- **Go Backend** — Pipeline orchestration, CLI, configuration, and API layer
- **Python Workers** — AI/ML pipeline stages (transcription, detection, ranking)
- **Node.js Renderer** — Remotion-based video composition and encoding

Data flows left to right through the pipeline, with the Go orchestrator managing each stage's lifecycle, collecting results as JSON artifacts, and feeding the final manifest to the renderer.

```mermaid
flowchart LR
    A["YouTube URL"] --> B["yt-dlp\nDownloader"]
    B --> C["FFmpeg\nAudio Extract"]
    C --> D["WhisperX\nTranscription"]
    B --> E["PySceneDetect\nScene Detection"]
    B --> F["Auto-Editor\nSilence Detection"]
    B --> G["MediaPipe / YOLO\nFacecam Detection"]
    D --> H["LLM\nHighlight Ranker"]
    E --> H
    F --> H
    G --> H
    H --> I["Remotion\nComposer"]
    I --> J["FFmpeg\nEncode"]
    J --> K["1080x1920\nMP4 Output"]
```

## Pipeline Stages

### Stage 1: Downloader

Downloads the source video and metadata from YouTube using yt-dlp.

- **Input:** YouTube URL
- **Processing:** Format selection (best quality available), metadata extraction (title, description, duration, chapters, thumbnails), rate limiting
- **Output:** MP4 video file, JSON metadata file, thumbnail image
- **Consumer:** All subsequent stages

### Stage 2: Audio Extraction

Extracts and preprocesses the audio track for transcription.

- **Input:** Source video file
- **Processing:** FFmpeg audio extraction, resampling to 16 kHz mono WAV
- **Output:** WAV audio file
- **Consumer:** WhisperX transcription

### Stage 3: Transcription

Generates word-level transcript with speaker diarization.

- **Input:** Audio WAV file
- **Processing:** WhisperX model inference, word-level timestamp alignment, optional speaker diarization, language detection (auto or forced)
- **Output:** JSON transcript with segments, words, timestamps, speakers
- **Consumer:** Highlight ranking

### Stage 4: Scene Detection

Identifies scene boundaries for intelligent clip segmentation.

- **Input:** Source video file
- **Processing:** PySceneDetect content-aware detection (adaptive threshold or content-based)
- **Output:** JSON scene list with start/end timestamps
- **Consumer:** Highlight ranking

### Stage 5: Silence Detection

Detects periods of silence or low audio energy.

- **Input:** Audio WAV file or source video
- **Processing:** Auto-Editor silence detection, configurable threshold and minimum silence duration
- **Output:** JSON silence intervals
- **Consumer:** Highlight ranking (used to avoid cutting mid-sentence)

### Stage 6: Facecam Detection

Locates and tracks webcam regions across video frames.

- **Input:** Source video file
- **Processing:** Frame sampling (every N frames), MediaPipe face detection or YOLO person detection, cross-frame tracking with smoothing, region refinement
- **Output:** JSON facecam regions per frame or per scene
- **Consumer:** Remotion composition

### Stage 7: Highlight Ranking

Generates candidate clips and scores them using an LLM.

- **Input:** Transcript JSON, scene list, audio energy data, facecam presence
- **Processing:** Sliding window candidate generation, feature extraction (transcript text, audio energy, facecam presence, duration), LLM prompt construction, score parsing and normalization
- **Output:** Ranked clip list with scores, timestamps, and reasons
- **Consumer:** Remotion composition

### Stage 8: Composition & Render

Assembles the final vertical video.

- **Input:** Ranked clip manifest, facecam regions, transcript, original video
- **Processing:** Remotion component composition (gameplay layer, facecam overlay, animated subtitles, transitions), frame rendering, FFmpeg encoding
- **Output:** 1080x1920 MP4 file
- **Consumer:** User / upload pipeline

## Component Interaction

The Go orchestrator manages the pipeline as follows:

1. Parse user input (URL, configuration) and validate
2. Dispatch download job — collects video + metadata
3. Dispatch independent analysis jobs in parallel (transcription, scene detection, silence detection, facecam detection)
4. Collect analysis results as JSON artifacts in a working directory
5. Run highlight ranking — combines all analysis results into a clip manifest
6. Invoke Remotion renderer with the clip manifest
7. Run final FFmpeg encoding pass
8. Return output file path and metadata

Each Python worker is invoked as a subprocess with JSON input/output. The Go backend passes file paths and configuration, and reads the results from stdout or a results file. This keeps the Python layer stateless and independently testable.

## Data Flow

```text
Source Video (MP4)
├── FFmpeg → Audio (WAV) → WhisperX → Transcript (JSON)
├── PySceneDetect → Scenes (JSON)
├── Auto-Editor → Silences (JSON)
├── MediaPipe/YOLO → Facecam Regions (JSON)
└── (source video passed through for composition)

Transcript + Scenes + Silences + Facecam → LLM → Clip Manifest (JSON)
Clip Manifest + Source Video + Facecam Regions → Remotion → Frames
Frames + Audio → FFmpeg → Output (1080x1920 MP4)
```

## Directory Layout

```text
autoclip-ai/
├── cmd/autoclip/          # Go main entrypoint — CLI and job runner
├── internal/
│   ├── api/               # HTTP/gRPC handlers for web UI
│   ├── config/            # Environment and file-based configuration
│   ├── orchestrator/      # Pipeline state machine and job dispatch
│   └── models/            # Domain types (Clip, Transcript, Scene, etc.)
├── python/
│   ├── transcription/     # WhisperX integration
│   ├── detection/         # Scene + facecam detection workers
│   └── ranking/           # LLM-based highlight scoring
├── renderer/              # Next.js + Remotion project
│   ├── src/
│   │   ├── compositions/  # Remotion composition components
│   │   └── components/    # Shared React components (captions, overlays)
│   └── package.json
├── docs/                  # Documentation
├── specs/                 # Technical specifications
└── output/                # Generated shorts (gitignored)
```

## Technology Decisions

| Technology | Choice Rationale |
|---|---|
| **Go** | Fast compile times, excellent concurrency for pipeline orchestration, single binary deployment |
| **WhisperX** | Local inference (no cloud dependency), word-level timestamps, speaker diarization, strong Indonesian/English support |
| **Remotion** | Programmatic video composition with React, frame-perfect control, GPU-accelerated rendering |
| **FFmpeg** | Industry-standard video processing, hardware encoding support (NVENC, VAAPI), ubiquitous |
| **PySceneDetect** | Content-aware scene detection, configurable thresholds, fast CPU-based analysis |
| **MediaPipe + YOLO** | MediaPipe for fast CPU face detection, YOLO fallback for accuracy when GPU available |
| **yt-dlp** | Active development, YouTube feature parity, playlist support, format selection |
| **Abstract LLM Provider** | Decouples highlight ranking from specific AI vendors, enables cost optimization and offline use |

## Extensibility Points

- **New AI Provider:** Implement the provider interface (`internal/models/provider.go`) with a new package under `internal/` — no pipeline code changes needed
- **New Detection Model:** Add a new Python worker under `python/detection/` and register it in the Go orchestrator's stage list
- **New Output Format:** Add a new Remotion composition or FFmpeg encoding profile — the clip manifest is format-agnostic
- **New Platform Target:** Add platform-specific encoding presets in the export stage (see [specs/006-export.md](specs/006-export.md))

---

## See Also

- [Pipeline Walkthrough](docs/pipeline.md)
- [Downloader Spec](specs/001-downloader.md)
- [Transcription Spec](specs/002-transcription.md)
- [Highlight Engine Spec](specs/003-highlight-engine.md)
- [Facecam Detector Spec](specs/004-facecam-detector.md)
- [Render Engine Spec](specs/005-render-engine.md)
- [Export Spec](specs/006-export.md)

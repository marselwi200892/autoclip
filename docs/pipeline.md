# Processing Pipeline

## Overview

The AutoClip AI pipeline transforms a YouTube VOD into a polished vertical short through a series of processing stages. Each stage produces structured JSON artifacts that feed into subsequent stages. The Go orchestrator manages the lifecycle, parallelism, and error recovery for all stages.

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

## Stage Descriptions

### 1. Downloader

Downloads the source video and metadata from YouTube.

- **Input:** YouTube URL
- **Processing:** yt-dlp selects the best available format (video + audio), downloads the file, and extracts metadata (title, description, duration, chapters, thumbnails). Supports playlist expansion, rate limiting, and resume on interrupted downloads.
- **Progress:** Download progress (percentage, speed, ETA, file size) is shown in real-time in the terminal output during this stage.
- **Output:** MP4 video file at `{job_id}/source.mp4`, metadata JSON at `{job_id}/metadata.json`, thumbnail at `{job_id}/thumbnail.jpg`
- **Configuration:** Preferred format, max resolution, output directory, cookie file for authenticated content, rate limit

### 2. Audio Extraction

Extracts and preprocesses the audio track for transcription.

- **Input:** Source MP4 file
- **Processing:** FFmpeg extracts the audio stream, resamples to 16 kHz mono WAV, normalizes volume. The audio file is saved alongside the source video in the job working directory.
- **Output:** 16 kHz mono WAV file at `{job_id}/audio.wav`
- **Configuration:** Sample rate (default 16000), channels (default 1), volume normalization

### 3. Transcription

Generates a word-level transcript with speaker diarization.

- **Input:** Audio WAV file
- **Processing:** WhisperX loads the specified model (large-v3 by default), transcribes the audio with automatic language detection, aligns words to precise timestamps using a forced alignment model, and optionally performs speaker diarization to label who spoke when.
- **Output:** JSON transcript with segments, words, timestamps, speaker labels at `{job_id}/transcript.json`
- **Configuration:** Model size, language (auto or forced), compute type (float16/int8), batch size, diarization toggle

### 4. Scene Detection

Identifies scene boundaries in the video.

- **Input:** Source MP4 file
- **Processing:** PySceneDetect analyzes video frames using content-aware detection (adaptive threshold or content-based algorithms) to identify cuts and transitions between scenes.
- **Output:** JSON scene list with start/end timestamps at `{job_id}/scenes.json`
- **Configuration:** Detection algorithm, threshold, minimum scene length

### 5. Silence Detection

Detects periods of silence or low audio energy.

- **Input:** Audio WAV file or source video
- **Processing:** Auto-Editor scans the audio track for silence periods based on configurable threshold and minimum duration. These are used to avoid clipping mid-sentence during highlight generation.
- **Output:** JSON silence intervals at `{job_id}/silences.json`
- **Configuration:** Silence threshold, minimum silence duration

### 6. Facecam Detection

Locates and tracks webcam regions across video frames.

- **Input:** Source MP4 file
- **Processing:** Frames are sampled at a configurable interval (every N frames). Each sample is analyzed with MediaPipe (CPU, fast) or YOLO (GPU, accurate) to detect faces. Detected regions are tracked across frames with smoothing to produce stable bounding boxes. Regions are refined to handle occlusion, scene transitions, and multiple faces.
- **Output:** JSON facecam regions per frame or per scene at `{job_id}/facecam.json`
- **Configuration:** Detection model (MediaPipe/YOLO), sample rate, confidence threshold, smoothing window, minimum region size

### 7. Highlight Ranking

Generates and scores candidate clips using LLM analysis.

- **Input:** Transcript JSON, scene list, audio energy data, facecam presence data
- **Processing:** The system generates candidate clips using a sliding window over scenes, focusing on areas with high audio energy, laughter, screams, or other engagement signals. Each candidate is scored by an LLM using a structured prompt that evaluates transcript content, audio energy, facecam presence, and other factors. Scores are normalized, and the top clips are selected for the final short.
- **Output:** Ranked clip list with scores, timestamps, and reasons at `{job_id}/clips.json`
- **Configuration:** Candidate window size, overlap, min/max clip duration, LLM model, temperature, scoring rubric, number of top clips

### 8. Composition & Render

Assembles the final vertical short.

- **Input:** Ranked clip manifest, facecam regions, transcript, source video
- **Processing:** Remotion composes the final video using React components. Gameplay footage is scaled and positioned in the 60% background area. Facecam is cropped and overlaid in the 40% region. Animated subtitles are rendered word-by-word with timing from the transcript. Scene transitions are applied between clips. The final composition is rendered as an image sequence or directly encoded via FFmpeg.
- **Output:** 1080x1920 MP4 file at `{job_id}/output.mp4`, optional SRT subtitle file
- **Configuration:** Output resolution, frame rate, facecam ratio, transition style, encoding preset, bitrate

## Configuration Reference

| Parameter | Default | Description |
|---|---|---|
| `output_duration` | 30s | Target duration of the output short |
| `min_clip_length` | 8s | Minimum length of a highlight clip |
| `max_clip_length` | 15s | Maximum length of a highlight clip |
| `facecam_ratio` | 0.4 | Proportion of screen for facecam (0.0-1.0) |
| `subtitle_style` | animated | Subtitle rendering mode (static/animated/none) |
| `llm_provider` | gemini | LLM provider for highlight ranking |
| `whisper_model` | large-v3 | WhisperX model size |
| `output_resolution` | 1080x1920 | Output video resolution |
| `frame_rate` | source | Output frame rate (matches source by default) |
| `codec` | h264 | Output video codec (h264/h265) |
| `bitrate` | 12M | Output video bitrate |

## Error Handling

- **Stage failure:** If a stage fails, the Go orchestrator logs the error and, depending on the stage, may continue with degraded output. For example, facecam detection failure results in a gameplay-only short rather than a pipeline failure.
- **Retry logic:** Transient failures (network timeouts, GPU OOM) trigger automatic retries with backoff (up to 3 retries).
- **Partial output:** The orchestrator preserves intermediate artifacts from completed stages, allowing partial recovery and debugging.

## Caching

Intermediate results are cached in the job working directory. If a job is re-run with the same source video and configuration, completed stages are skipped and cached results are reused. This is particularly useful when iterating on highlight parameters — transcript and scene detection results are reused across runs.

---

## See Also

- [Architecture Overview](../ARCHITECTURE.md)
- [Downloader Spec](../specs/001-downloader.md)
- [Transcription Spec](../specs/002-transcription.md)
- [Highlight Engine Spec](../specs/003-highlight-engine.md)
- [Facecam Detector Spec](../specs/004-facecam-detector.md)
- [Render Engine Spec](../specs/005-render-engine.md)
- [Export Spec](../specs/006-export.md)

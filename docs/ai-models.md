# AI Models

## Model Inventory

| Model | Purpose | Type | Size | VRAM | Notes |
|---|---|---|---|---|---|
| WhisperX large-v3 | Speech transcription | Transformer (encoder-decoder) | ~6 GB | ~10 GB | Default model, best accuracy |
| WhisperX medium | Speech transcription | Transformer (encoder-decoder) | ~3 GB | ~5 GB | Good quality, lower VRAM |
| WhisperX small | Speech transcription | Transformer (encoder-decoder) | ~1.5 GB | ~2.5 GB | Fast, reduced accuracy |
| YOLOv8n-face | Face detection | CNN | ~6 MB | ~1 GB | GPU-accelerated face detection |
| MediaPipe Face Detection | Face detection | Lightweight CNN | ~5 MB | CPU only | Fast CPU inference |
| PaddleOCR | OCR | CNN + Transformer | ~15 MB | ~2 GB | On-screen text detection |
| Gemini 2.0 Flash | LLM ranking | Transformer (proprietary) | N/A (API) | N/A | Default LLM, free tier available |
| GPT-4o-mini | LLM ranking | Transformer (proprietary) | N/A (API) | N/A | Cost-effective OpenAI option |
| Claude 3 Haiku | LLM ranking | Transformer (proprietary) | N/A (API) | N/A | Fast, structured output |
| DeepSeek-V2 | LLM ranking | Transformer (proprietary) | N/A (API) | N/A | Strong bilingual support |
| Llama 3.2 (via Ollama) | LLM ranking | Transformer (open) | ~8 GB | ~8 GB | Fully local, no API costs |

## Speech Recognition

**WhisperX** is the transcription engine. It extends OpenAI Whisper with:

- **Word-level timestamps** — Precise timing for subtitle alignment
- **Speaker diarization** — Identifies who speaks when (requires additional compute)
- **Forced alignment** — Corrects Whisper's approximate timestamps using a separate alignment model
- **Language detection** — Auto-detects the spoken language, supports forced language mode

**Language support:** WhisperX excels at Indonesian and English, including code-switching (mixing both languages in a single sentence). It supports 99+ languages for detection but accuracy is best for English and Indonesian.

**Model size tradeoffs:**
| Model | Accuracy (WER) | VRAM | Speed (relative) |
|---|---|---|---|
| large-v3 | ~9% WER | ~10 GB | 1x (baseline) |
| medium | ~11% WER | ~5 GB | ~1.5x |
| small | ~15% WER | ~2.5 GB | ~2.5x |

*Word Error Rate (WER) on clean commentary audio. Gaming audio with background noise, music, and sound effects may have higher WER.*

## Face Detection

Two detection methods are supported, with automatic fallback:

**MediaPipe Face Detection:**

- CPU-based, lightweight
- Detects faces in under 10ms per frame on modern CPUs
- Good for basic facecam detection
- Less accurate with occlusions, extreme angles, or small faces

**YOLOv8n-face:**

- GPU-accelerated (CUDA)
- More accurate, especially for small or partially occluded faces
- ~5ms per frame on RTX 4090
- Higher VRAM usage (~1 GB)

The system defaults to MediaPipe for speed and falls back to YOLO when higher accuracy is needed (configurable).

## Optical Character Recognition

**PaddleOCR** detects on-screen text in video frames — scoreboards, chat overlays, UI elements, and subtitles already present in the source video. This is an optional stage that provides additional context for highlight ranking (e.g., detecting a "Victory" overlay or a chat donation notification).

- Supports multiple languages (English, Indonesian, Chinese)
- Can be disabled for performance
- Used only for highlight context, not for output subtitle generation

## LLM Models

LLMs are used exclusively for highlight ranking. See [AI Providers](ai-providers.md) for provider-specific details and configuration.

The LLM evaluates candidate clips using:

- Transcript text and sentiment
- Audio energy levels and events (laughter, screams)
- Scene change frequency
- Facecam presence and activity
- Context from surrounding segments

## Model Download and Caching

Models are downloaded on first use and cached locally:

| Model | Cache Location | Download Size | First-Run Time |
|---|---|---|---|
| WhisperX large-v3 | `~/.cache/whisper/` | ~6 GB | ~5-10 min (100 Mbps) |
| WhisperX alignment model | `~/.cache/torch/` | ~2 GB | ~2-3 min |
| YOLOv8n-face | `~/.cache/ultralytics/` | ~6 MB | ~10s |
| MediaPipe models | `~/.cache/mediapipe/` | ~5 MB | ~10s |
| PaddleOCR models | `~/.paddleocr/` | ~15 MB | ~30s |

Models are cached indefinitely. To force a re-download, delete the cache directory for the specific model.

## Performance Benchmarks

Inference times on different hardware (approximate, per minute of video):

| Task | RTX 4090 | RTX 3090 | CPU-only (16 cores) |
|---|---|---|---|
| WhisperX large-v3 | 0.5x realtime | 0.7x realtime | 8x realtime |
| WhisperX medium | 0.3x realtime | 0.4x realtime | 4x realtime |
| Scene detection | 0.05x realtime | 0.05x realtime | 0.1x realtime |
| Facecam (MediaPipe) | 0.2x realtime | 0.2x realtime | 0.5x realtime |
| Facecam (YOLO) | 0.1x realtime | 0.15x realtime | N/A |
| LLM inference | N/A (API call) | N/A (API call) | ~1-3s per clip (via Ollama) |

---

## See Also

- [AI Providers](ai-providers.md)
- [Highlight Detection](highlight-detection.md)
- [Installation Guide](../INSTALL.md)
- [Cost Analysis](../COST.md)

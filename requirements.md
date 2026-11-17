# System Requirements and Dependencies

## System Requirements

| Requirement | Minimum | Recommended |
|---|---|---|
| Operating System | Linux (Ubuntu 22.04+), macOS 14+, Windows 11 (WSL2) | Linux (Ubuntu 24.04) |
| RAM | 16 GB | 32 GB |
| GPU | NVIDIA GPU, 8 GB VRAM, CUDA 12+ | NVIDIA RTX 4090, 24 GB VRAM |
| CPU | 4 cores | 8+ cores |
| Disk Space | 20 GB free (for models + scratch) | 50 GB+ (SSD preferred) |
| Internet | Required for download + LLM API calls | Broadband (100+ Mbps) |

> **Note:** CPU-only mode is supported with reduced model sizes and significantly longer processing times. GPU acceleration is strongly recommended for WhisperX transcription.

## Runtime Dependencies

| Dependency | Version | Role | Install Method |
|---|---|---|---|
| Python | 3.11+ | AI/ML pipeline workers | [python.org](https://python.org) or system package |
| Go | 1.25+ | Backend orchestrator, CLI | [go.dev](https://go.dev/dl/) or `go install` |
| Node.js | 22 LTS | Remotion renderer | [nodejs.org](https://nodejs.org) or nvm |
| FFmpeg | 6.0+ | Audio extraction, encoding | System package or [ffmpeg.org](https://ffmpeg.org) |
| CUDA | 12.x | GPU acceleration (optional) | [developer.nvidia.com](https://developer.nvidia.com/cuda-downloads) |
| cuDNN | 8.9+ | GPU-accelerated model inference (optional) | [developer.nvidia.com](https://developer.nvidia.com/cudnn) |

## Python Dependencies

| Package | Purpose | Install Source |
|---|---|---|
| whisperx | Word-level speech transcription with diarization | PyPI |
| torch | PyTorch backend for WhisperX | PyPI (CUDA or CPU variant) |
| torchaudio | Audio processing for PyTorch | PyPI |
| scenedetect (PySceneDetect) | Content-aware scene boundary detection | PyPI |
| auto-editor | Silence and motion detection | PyPI |
| mediapipe | CPU-optimized face detection | PyPI |
| ultralytics | YOLO model inference (face/person detection) | PyPI |
| paddleocr | On-screen text detection (optional) | PyPI |
| yt-dlp | YouTube video download | PyPI |
| numpy | Numerical computation | PyPI |
| opencv-python | Video frame manipulation | PyPI |
| soundfile | Audio file I/O | PyPI |

## Node Dependencies

| Package | Purpose |
|---|---|
| remotion | Video composition framework |
| @remotion/renderer | Headless frame rendering |
| @remotion/player | In-browser preview player |
| sharp | Image processing (thumbnails, overlays) |
| typescript | Type-safe component development |

## Go Dependencies

| Package | Purpose |
|---|---|
| github.com/spf13/cobra | CLI command framework |
| github.com/gin-gonic/gin | HTTP API server (optional, for web UI) |
| gopkg.in/yaml.v3 | Configuration file parsing |
| github.com/joho/godotenv | Environment file loading |

## Hardware Requirements

### GPU-Accelerated (Recommended)

| Component | VRAM Required | Processing Time (2hr VOD) |
|---|---|---|
| NVIDIA RTX 4090 (24 GB) | ~10 GB (WhisperX large-v3) | ~15 min |
| NVIDIA RTX 4080 (16 GB) | ~10 GB | ~20 min |
| NVIDIA RTX 3090 (24 GB) | ~10 GB | ~18 min |
| NVIDIA RTX 4070 (12 GB) | ~10 GB | ~25 min |

### CPU-Only

CPU-only processing uses WhisperX medium or small models. Processing time increases significantly (2-4 hours for a 2-hour VOD depending on CPU cores and clock speed).

### Storage

- **WhisperX models:** ~6 GB (large-v3), ~3 GB (medium), ~1.5 GB (small)
- **Intermediate files per job:** 5-15 GB (source video + extracted audio + working files)
- **Output per short:** ~50-100 MB per 30-second 1080x1920 clip

## Network Requirements

| Phase | Connection Required | Bandwidth |
|---|---|---|
| YouTube download | Yes | 100+ Mbps recommended for large VODs |
| LLM API calls | Yes (optional with Ollama) | Low (text only, < 1 MB per job) |
| Model download | Yes (first run only) | ~6 GB for WhisperX large-v3 |
| Offline mode | No (after download + model cache) | N/A |

## Verification Commands

Run these commands to verify your environment is ready:

```bash
# Python
python3 --version
# Expected: Python 3.11.x or higher

# Go
go version
# Expected: go 1.25.x or higher

# Node.js
node --version
# Expected: v22.x.x

# FFmpeg
ffmpeg -version
# Expected: ffmpeg version 6.x or higher

# CUDA (if GPU available)
nvidia-smi
# Expected: CUDA Version: 12.x
```

---

## See Also

- [Installation Guide](INSTALL.md)
- [Open Source Components](docs/open-source.md)
- [AI Models](docs/ai-models.md)

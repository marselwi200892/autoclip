# Open Source Components

## Philosophy

AutoClip AI is built entirely on open source software. Every component — from the video processing pipeline to the AI models — is freely available, modifiable, and auditable. We believe that video editing automation should be accessible to everyone, not locked behind proprietary cloud services.

## Dependency Table

| Project | License | Role | Website |
|---|---|---|---|
| **WhisperX** | MIT | Word-level speech transcription with diarization | [github.com/m-bain/whisperX](https://github.com/m-bain/whisperX) |
| **Whisper** | MIT | Base speech recognition model | [github.com/openai/whisper](https://github.com/openai/whisper) |
| **PySceneDetect** | BSD-2-Clause | Content-aware scene boundary detection | [github.com/Breakthrough/PySceneDetect](https://github.com/Breakthrough/PySceneDetect) |
| **Auto-Editor** | MIT | Automatic silence and motion detection | [github.com/WyattBlue/auto-editor](https://github.com/WyattBlue/auto-editor) |
| **FFmpeg** | LGPL/GPL | Video/audio processing and encoding | [ffmpeg.org](https://ffmpeg.org) |
| **Remotion** | MIT / Remotion License | Programmatic video composition with React | [remotion.dev](https://remotion.dev) |
| **yt-dlp** | Unlicense | YouTube video and metadata download | [github.com/yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) |
| **MediaPipe** | Apache 2.0 | CPU-optimized face and landmark detection | [github.com/google/mediapipe](https://github.com/google/mediapipe) |
| **YOLOv8** | AGPL 3.0 | GPU-accelerated face/person detection | [github.com/ultralytics/ultralytics](https://github.com/ultralytics/ultralytics) |
| **PaddleOCR** | Apache 2.0 | On-screen text detection and recognition | [github.com/PaddlePaddle/PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) |
| **PyTorch** | BSD-style | Deep learning framework for model inference | [pytorch.org](https://pytorch.org) |
| **Go** | BSD-style | Backend orchestrator and CLI | [go.dev](https://go.dev) |
| **Next.js** | MIT | Frontend framework for web UI | [nextjs.org](https://nextjs.org) |

## License Compatibility Notes

### YOLOv8 (AGPL 3.0)

YOLOv8 is licensed under AGPL 3.0, which has specific requirements for distribution:

- If you use YOLOv8 as part of a service you provide over a network, you must make the source code of your service available to users
- This applies only if you distribute or provide network access to the software
- **Mitigation:** The system defaults to MediaPipe (Apache 2.0) for face detection. YOLO is used only as an optional fallback. If the AGPL license is a concern, disable YOLO by setting `FACECAM_DETECTOR=mediapipe` in your configuration
- See [facecam.md](facecam.md) for detection method configuration

### FFmpeg (LGPL/GPL)

FFmpeg's license depends on how it's built and linked:

- **LGPL:** If you use FFmpeg as a separate process (subprocess call), which is how AutoClip AI invokes it — no GPL restrictions apply to your code
- **GPL:** If you statically link against FFmpeg libraries, the GPL applies to your entire binary
- AutoClip AI calls FFmpeg via subprocess, so the LGPL exception applies

### Remotion (MIT / Remotion License)

Remotion is MIT-licensed for non-commercial use and small-scale projects. For commercial SaaS usage, a [Remotion license](https://remotion.dev/license) is required. See the Remotion website for current licensing terms.

## Contribution Guide

Contributions are welcome! When contributing code or documentation:

1. Follow the conventions in [CLAUDE.md](../CLAUDE.md): clean architecture, Go backend, Next.js frontend, Remotion renderer, FFmpeg video, WhisperX speech
2. Write tests for new functionality
3. Update documentation when changing behavior
4. Use conventional commits for clear history

## Attribution

When redistributing AutoClip AI or using it in a project, please include attribution for the open source components listed above. Each component's license may require specific attribution text — see the individual project repositories for details.

---

## See Also

- [System Requirements](../requirements.md)
- [Installation Guide](../INSTALL.md)

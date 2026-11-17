# Cost Analysis

## Overview

AutoClip AI is designed for cost efficiency. All heavy processing runs locally on your hardware. The only variable cost is LLM API calls for highlight ranking — and even that can be eliminated by using Ollama with a local model.

## Zero-Cost Components

| Component | Cost | Notes |
|---|---|---|
| FFmpeg | Free | LGPL/GPL licensed, no usage restrictions |
| yt-dlp | Free | Unlicense, active community development |
| WhisperX | Free | MIT license, local GPU/CPU inference |
| PySceneDetect | Free | BSD license |
| MediaPipe | Free | Apache 2.0 license |
| YOLOv8 | Free | AGPL 3.0 (see license notes) |
| PyTorch | Free | BSD-style license |
| Remotion | Free | MIT license for non-commercial; commercial license required for SaaS |
| PaddleOCR | Free | Apache 2.0 license |
| Auto-Editor | Free | MIT license |

## Variable Costs: LLM Providers

The LLM is called only for highlight ranking — typically processing 5,000-15,000 input tokens per candidate clip and generating ~100 output tokens per clip. For a 2-hour VOD with ~20 candidate clips, the total token usage is approximately 200K-300K input tokens and 2K-4K output tokens.

| Provider | Model | Cost per 1M Input Tokens | Est. Cost per 2hr VOD | Notes |
|---|---|---|---|---|
| **Gemini** | gemini-2.0-flash | Free (within tier) | $0.00 | Free tier: 60 requests/min, 1,500 requests/day |
| **OpenAI** | gpt-4o-mini | $0.15 | ~$0.03-0.05 | Best cost-performance ratio |
| **Claude** | claude-3-haiku | $0.25 | ~$0.05-0.08 | Fast, strong on structured output |
| **DeepSeek** | deepseek-v2 | $0.14 | ~$0.03-0.04 | Competitive pricing, strong bilingual support |
| **OpenRouter** | (varies) | (varies) | $0.03-0.10 | Unified API with model fallback routing |
| **Ollama** | llama3.2 (local) | $0.00 | $0.00 | Fully local, no API costs, requires GPU |

> **Recommendation:** Use Gemini for development and testing (free tier). For production, benchmark gpt-4o-mini vs DeepSeek for quality/cost tradeoff. For fully offline operation, use Ollama.

## GPU Electricity Cost

Processing a 2-hour VOD takes approximately 15-25 minutes on an NVIDIA RTX 4090 (450W TDP):

| GPU | Power Draw | Processing Time (2hr VOD) | Est. Electricity Cost |
|---|---|---|---|
| RTX 4090 | ~400W (under load) | ~15 min | ~$0.01-0.03 |
| RTX 4080 | ~300W | ~20 min | ~$0.01-0.02 |
| RTX 3090 | ~350W | ~18 min | ~$0.01-0.03 |
| CPU-only | ~150W (system) | ~2-4 hrs | ~$0.05-0.15 |

*Electricity cost assumes $0.12/kWh (US average). Actual costs vary by region.*

## Storage Costs

| Item | Size per Job | Notes |
|---|---|---|
| WhisperX large-v3 model | ~6 GB | Downloaded once, cached |
| Source video (2hr 1080p) | ~5-10 GB | Deleted after processing (configurable) |
| Intermediate artifacts | ~2-5 GB | Transcripts, scene data, facecam data |
| Final output (30s short) | ~50-100 MB | Kept in output directory |
| **Total scratch space** | **~10-20 GB** | Per concurrent job |

Storage costs are negligible (on the order of $0.001 per job for SSD storage).

## Cost Optimization Tips

1. **Use Gemini free tier for development** — No API costs while iterating on configuration and pipeline settings
2. **Switch to Ollama for production at scale** — Eliminates per-variable API costs after the initial GPU investment
3. **Reduce WhisperX model size** — Use `WHISPER_MODEL=medium` instead of `large-v3`. Saves ~4 GB VRAM and reduces inference time by ~40% with minimal quality loss for clear commentary
4. **Tune candidate clip count** — Reduce the number of candidate clips evaluated by the LLM. Fewer candidates = fewer tokens = lower cost
5. **Enable intermediate caching** — Reuse transcript and scene detection results across runs with different highlight parameters

## Monthly Cost Comparison

Estimated monthly costs for different usage tiers (assuming 2-hour VODs, GPU already owned):

| Tier | Videos/Month | LLM Provider | API Cost | Electricity | Storage | **Total** |
|---|---|---|---|---|---|---|
| Hobbyist | 10 | Gemini (free) | $0.00 | $0.20 | $0.01 | **~$0.21** |
| Hobbyist | 10 | gpt-4o-mini | $0.40 | $0.20 | $0.01 | **~$0.61** |
| Creator | 50 | Gemini (free) | $0.00 | $1.00 | $0.05 | **~$1.05** |
| Creator | 50 | gpt-4o-mini | $2.00 | $1.00 | $0.05 | **~$3.05** |
| Pro | 200 | gpt-4o-mini | $8.00 | $4.00 | $0.20 | **~$12.20** |
| Pro | 200 | Ollama (local) | $0.00 | $4.00 | $0.20 | **~$4.20** |

---

## See Also

- [AI Providers](docs/ai-providers.md)
- [AI Models](docs/ai-models.md)
- [Environment Configuration](.env.example)

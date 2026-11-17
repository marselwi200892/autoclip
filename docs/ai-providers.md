# AI Providers

## Provider Abstraction Layer

AutoClip AI decouples highlight ranking from any specific AI vendor through a provider abstraction layer. The Go backend defines a `Ranker` interface that each provider implements. This allows you to switch providers by changing a single configuration variable — no pipeline code changes needed.

```go
// Provider interface (conceptual)
type Ranker interface {
    RankClips(ctx context.Context, candidates []Clip) ([]ScoredClip, error)
    Name() string
}
```

Each provider receives the same input (candidate clips with transcript, audio energy, and other signals) and returns scored clips. The abstraction handles API authentication, request formatting, response parsing, and error handling internally.

## Supported Providers

### Gemini (Default)

**Provider value:** `gemini`

The default provider. Gemini 2.0 Flash offers excellent speed, quality, and a generous free tier.

| Setting | Value |
|---|---|
| Default model | `gemini-2.0-flash` |
| Free tier | 60 requests/min, 1,500 requests/day |
| Pricing (paid) | $0.10/1M input tokens, $0.40/1M output tokens |
| Latency | Low (~1-2s per clip) |

**Configuration:**

```bash
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_key_here
```

> **Note:** Use `gemini-2.0-flash-lite` for faster, cheaper inference if quality remains acceptable.

### OpenAI

**Provider value:** `openai`

OpenAI provides multiple models at different price points. GPT-4o-mini offers the best cost-performance ratio for highlight ranking.

| Setting | Value |
|---|---|
| Recommended model | `gpt-4o-mini` |
| Alternative model | `gpt-4o` (higher quality, higher cost) |
| Pricing (gpt-4o-mini) | $0.15/1M input tokens, $0.60/1M output tokens |
| Latency | Medium (~2-4s per clip) |

**Configuration:**

```bash
LLM_PROVIDER=openai
OPENAI_API_KEY=your_key_here
```

### Claude

**Provider value:** `anthropic`

Claude excels at following structured output formats, making it reliable for parsing the scoring rubric.

| Setting | Value |
|---|---|
| Recommended model | `claude-3-haiku-20240307` |
| Alternative model | `claude-3-sonnet-20240229` (higher quality) |
| Pricing (Haiku) | $0.25/1M input tokens, $1.25/1M output tokens |
| Latency | Low (~1-2s per clip) |

**Configuration:**

```bash
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=your_key_here
```

### DeepSeek

**Provider value:** `deepseek`

DeepSeek offers competitive pricing and strong bilingual support, making it well-suited for Indonesian/English content.

| Setting | Value |
|---|---|
| Recommended model | `deepseek-chat` |
| Pricing | $0.14/1M input tokens, $0.28/1M output tokens |
| Latency | Medium (~2-3s per clip) |

**Configuration:**

```bash
LLM_PROVIDER=deepseek
DEEPSEEK_API_KEY=your_key_here
```

### OpenRouter

**Provider value:** `openrouter`

OpenRouter provides a unified API to multiple providers with automatic fallback and model routing. Useful for redundancy and cost optimization.

| Setting | Value |
|---|---|
| Default model | `auto` (routes to best available) |
| Pricing | Varies by model (typically lowest-cost route) |
| Latency | Varies |

**Configuration:**

```bash
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=your_key_here
# Optional: specify a model
# OPENROUTER_MODEL=openai/gpt-4o-mini
```

### API88

**Provider value:** `api88`

API88 provides OpenAI-compatible API endpoints with competitive pricing. Since it's fully OpenAI-compatible, it uses the same `openai` Python SDK with a custom base URL.

| Setting | Value |
|---|---|
| Default model | `gpt-4o-mini` (configurable) |
| Pricing | Competitive (check API88 website) |
| Latency | Medium (~2-4s per clip) |
| Compatibility | OpenAI SDK, drop-in replacement |

**Configuration:**

```bash
LLM_PROVIDER=api88
API88_API_KEY=your_key_here
# Optional: custom endpoint and model
# API88_BASE_URL=https://api.api88.com/v1
# API88_MODEL=gpt-4o-mini
```

> **Note:** API88 uses the OpenAI SDK under the hood with a different `base_url`. Any model available through API88 can be specified via `API88_MODEL`.

### Ollama (Local)

**Provider value:** `ollama`

Fully local LLM inference with no API costs. Requires a GPU for reasonable performance.

| Setting | Value |
|---|---|
| Recommended model | `llama3.2` (8B) |
| Alternative models | `mistral`, `qwen2.5`, `phi3` |
| Pricing | Free (local) |
| Latency | Variable (~1-5s per clip on GPU) |

**Configuration:**

```bash
LLM_PROVIDER=ollama
# Optional: specify host and model
# OLLAMA_HOST=http://localhost:11434
# OLLAMA_MODEL=llama3.2
```

## Configuration Reference

| Variable | Required | Default | Allowed Values |
|---|---|---|---|
| `LLM_PROVIDER` | Yes | `gemini` | `gemini`, `openai`, `anthropic`, `deepseek`, `openrouter`, `ollama` |
| `OPENAI_API_KEY` | If provider=openai | — | OpenAI API key string |
| `ANTHROPIC_API_KEY` | If provider=anthropic | — | Anthropic API key string |
| `GEMINI_API_KEY` | If provider=gemini | — | Google AI Studio API key string |
| `OPENROUTER_API_KEY` | If provider=openrouter | — | OpenRouter API key string |
| `DEEPSEEK_API_KEY` | If provider=deepseek | — | DeepSeek API key string |
| `API88_API_KEY` | If provider=api88 | — | API88 API key string |
| `API88_BASE_URL` | If provider=api88 | `https://api.api88.com/v1` | API88 API endpoint |
| `API88_MODEL` | If provider=api88 | `gpt-4o-mini` | Model name on API88 |
| `OLLAMA_HOST` | If provider=ollama | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_MODEL` | If provider=ollama | `llama3.2` | Any model available in Ollama |
| `LLM_TEMPERATURE` | No | `0.3` | 0.0-1.0 (lower = more deterministic) |
| `LLM_MAX_TOKENS` | No | `1024` | Maximum output tokens per request |

## Fallback Chain

When a provider fails (network error, rate limit, API outage), the system can automatically fall back to a secondary provider:

1. **Primary provider** — As configured in `LLM_PROVIDER`
2. **Fallback provider** — Configured via `LLM_FALLBACK_PROVIDER` (optional)
3. **Local fallback** — If no fallback provider is configured and the primary fails, the system uses a deterministic scoring heuristic based on audio energy and transcript length (no LLM required)

This ensures that highlight ranking degrades gracefully rather than failing outright.

## Prompt Engineering

The highlight ranking prompt follows a structured template. It receives:

- **System message:** Defines the scoring rubric (1-10 scale based on engagement signals)
- **User message:** Contains the candidate clip data — transcript text, audio energy level, facecam presence, scene context, and surrounding segment summaries

Example structure:

```text
System: You are a gaming highlight detector. Score each clip on a scale of 1-10 based on:
1. Transcript excitement (shouting, laughter, rage, funny dialogue)
2. Audio energy peaks
3. Facecam reaction intensity
4. Contextual importance (boss fight, clutch moment, killstreak)
5. Natural start/end boundaries

Return scores as JSON array: [{"clip_id": int, "score": int, "reason": string}]

User: Clip 1 transcript: "OH MY GOD DID YOU SEE THAT?"
Audio energy: 0.92
Facecam: active
Context: Final kill in a competitive match
```

The prompt is designed to produce structured JSON output that the Go backend can parse reliably.

## Provider Comparison

| Provider | Latency | Cost | Quality | Privacy | Rate Limits |
|---|---|---|---|---|---|
| Gemini | Low | Free tier / Low | High | Cloud API | 60 req/min (free) |
| OpenAI | Medium | Medium | High | Cloud API | 500 req/min (Tier 1) |
| Claude | Low | Medium | High | Cloud API | 50 req/min (Tier 1) |
| DeepSeek | Medium | Low | Medium-High | Cloud API | 500 req/min |
| OpenRouter | Varies | Varies | Varies | Cloud API | Varies by provider |
| API88 | Medium | Low-Medium | High | Cloud API | Varies |
| Ollama | Medium (local) | Free | Medium | Fully local | Unlimited |

---

## See Also

- [AI Models](ai-models.md)
- [Highlight Detection](highlight-detection.md)
- [Cost Analysis](../COST.md)
- [Environment Configuration](../.env.example)

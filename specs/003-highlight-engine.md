# Specification: Highlight Engine

## Overview

The highlight engine generates candidate clips from the source video and scores them using an LLM to select the most engaging moments. It combines multiple signals — transcript content, audio energy, scene changes, and facecam presence — into a structured scoring pipeline.

## Input

| Field | Type | Description | Source Stage |
|---|---|---|---|
| `transcript_path` | string | Path to transcript JSON | Transcription |
| `scenes_path` | string | Path to scene list JSON | Scene detection |
| `silences_path` | string | Path to silence intervals JSON | Silence detection |
| `audio_energy_path` | string | Path to audio energy data JSON | Audio analysis |
| `facecam_path` | string | Path to facecam regions JSON (optional) | Facecam detection |
| `options` | object | Highlight configuration | User config |

## Processing

### Step 1: Candidate Generation

The system generates candidate clips using a multi-strategy approach:

1. **Scene-based candidates:** For each scene longer than the minimum clip duration, create a candidate. Overlap adjacent scenes by the configured overlap duration.
2. **Audio-peak candidates:** Identify timestamps where audio energy exceeds the configured threshold. Create candidates centered on these peaks.
3. **Transcript-signal candidates:** Scan the transcript for signal words and phrases (exclamations, laughter markers, rage indicators). Create candidates centered on these signals.

All candidates are deduplicated (overlapping candidates are merged) and filtered (candidates must meet minimum and maximum duration requirements). The final candidate pool typically contains 20-50 candidates for a 2-hour VOD.

### Step 2: Feature Extraction

For each candidate clip, the system extracts:

| Feature | Source | Description |
|---|---|---|
| Transcript text | WhisperX | Full transcript within the candidate window |
| Audio energy avg | librosa/FFmpeg | Mean audio energy in the window |
| Audio energy peak | librosa/FFmpeg | Peak audio energy in the window |
| Scene change count | PySceneDetect | Number of scene boundaries in the window |
| Facecam presence | MediaPipe/YOLO | Whether facecam was detected (boolean) |
| Facecam activity | MediaPipe/YOLO | Face movement/expression change metric |
| Laughter score | Audio analysis | Likelihood of laughter (0-1) |
| Scream/shout score | Audio analysis | Likelihood of screaming (0-1) |
| Context before | Transcript | 10 seconds of transcript before the candidate |
| Context after | Transcript | 10 seconds of transcript after the candidate |

### Step 3: LLM Scoring

Each candidate is scored by the configured LLM provider using a structured prompt:

**System prompt:**

```text
You are a gaming highlight detector. Your task is to score short video clips
from a gaming stream on a scale of 1-10 based on how engaging they would be
as a short-form vertical video.

Scoring criteria:
- 10: Viral moment — extreme reaction, clutch play, hilarious moment
- 8-9: Highly engaging — strong reaction, funny dialogue, impressive gameplay
- 6-7: Good clip — interesting but not exceptional
- 4-5: Average — filler content, nothing special
- 1-3: Low energy — quiet, boring, or repetitive

Consider:
1. Transcript excitement (shouting, laughter, rage, funny dialogue)
2. Audio energy (volume spikes, sudden changes)
3. Facecam reaction (visible response, movement)
4. Contextual importance (boss fight, clutch, killstreak, match point)
5. Natural clip boundaries (does the clip have a clear start/end?)

Return a JSON array with scores and brief reasons.
```

**Per-candidate user message:**

```text
Clip {id}: {start_time}-{end_time}s
Transcript: "{transcript_text}"
Audio energy: {avg_energy} (peak: {peak_energy})
Facecam: {active/inactive}
Laughter score: {0-1}
Scream score: {0-1}
Scene changes: {count}
Context before: "{context_text}"
Context after: "{context_text}"
```

**Expected response:**

```json
[
  {"clip_id": 1, "score": 8, "reason": "Loud laughter + excited commentary during clutch play"},
  {"clip_id": 2, "score": 3, "reason": "Quiet lull, minimal audio energy, no facecam reaction"}
]
```

### Step 4: Score Normalization and Selection

1. Raw LLM scores are normalized to a 0-1 range across all candidates
2. Candidates with normalized scores below the sensitivity threshold are discarded
3. The top N candidates (configurable) are selected
4. Selected clips are sorted by timestamp (chronological order in the output short)
5. Overlapping clips are trimmed to avoid repetition

## Output

| File | Format | Description |
|---|---|---|
| `clips.json` | JSON | Ranked clip list with scores, timestamps, and reasons |

### Clips Schema

```json
{
  "clips": [
    {
      "rank": 1,
      "score": 0.92,
      "start": 1234.5,
      "end": 1245.0,
      "duration": 10.5,
      "reason": "Loud laughter + excited commentary during clutch play",
      "signals": {
        "transcript_score": 0.85,
        "audio_energy": 0.92,
        "facecam_active": true,
        "laughter_score": 0.78,
        "scream_score": 0.12,
        "scene_changes": 2
      },
      "transcript": "OH MY GOD I CAN'T BELIEVE THAT WORKED!"
    }
  ],
  "total_candidates": 35,
  "total_selected": 3,
  "llm_provider": "gemini",
  "llm_model": "gemini-2.0-flash"
}
```

## Configuration

| Parameter | Default | Description |
|---|---|---|
| `min_clip_duration` | 8 | Minimum highlight clip duration in seconds |
| `max_clip_duration` | 15 | Maximum highlight clip duration in seconds |
| `clips_per_video` | 3 | Number of highlight clips to select |
| `highlight_sensitivity` | 0.7 | Score threshold (0-1) for candidate selection |
| `candidate_overlap` | 2 | Overlap between sliding window candidates in seconds |
| `llm_temperature` | 0.3 | LLM temperature for scoring (lower = more consistent) |
| `llm_provider` | gemini | LLM provider for scoring |
| `audio_energy_threshold` | 0.5 | Minimum audio energy for peak-based candidates |
| `enable_audio_peaks` | true | Generate candidates from audio energy peaks |
| `enable_transcript_signals` | true | Generate candidates from transcript signals |
| `max_candidates` | 50 | Maximum number of candidates to score |

## Error Handling

| Error | Cause | Recovery |
|---|---|---|
| LLM API failure | Network error, rate limit, or outage | Retry up to 3 times. If still failing, use heuristic scoring (audio energy + transcript length) |
| Empty candidate pool | No clips met minimum criteria | Relax thresholds and retry, or return error |
| Malformed LLM response | LLM returned non-JSON output | Retry with more explicit format instructions. On repeated failure, use heuristic scoring |
| No transcript available | Transcription stage failed | Skip highlight ranking, return error |
| All candidates low-scored | Boring content or incorrect configuration | Lower sensitivity threshold, log warning |

## Performance Considerations

- **LLM latency:** Each candidate requires an LLM API call. For 20-50 candidates at 1-3 seconds per call, total LLM time is 20-150 seconds.
- **Batching:** The system can batch multiple candidates into a single LLM call to reduce latency (configurable).
- **Caching:** LLM results are cached per candidate (keyed by transcript text hash + configuration). Re-running with the same input returns cached scores instantly.
- **Heuristic fallback:** When using Ollama locally, inference may be slower. The heuristic scoring fallback (based on audio energy + transcript length + laughter detection) can be used for rapid prototyping.

## Prompt Template

The complete prompt template used for highlight scoring:

```text
System: You are a gaming highlight detector. Score each clip on a scale of
1-10. Return results as a JSON array. Criteria:
1. Transcript excitement (shouting, laughter, rage, funny dialogue) — weight: high
2. Audio energy (volume spikes, sudden changes) — weight: medium
3. Facecam reaction (visible response, movement) — weight: medium
4. Contextual importance (boss fight, clutch, killstreak, match point) — weight: high
5. Natural clip boundaries (clear start/end) — weight: low

Return: [{"clip_id": int, "score": int, "reason": string}]

User: Clip 1: 1234-1245s
Transcript: "OH MY GOD I CAN'T BELIEVE THAT WORKED!"
Audio energy: 0.92 (peak: 0.98)
Facecam: active
Laughter: 0.78 | Scream: 0.12
Scene changes: 2
Before: "Okay I'm going to try this risky play..."
After: "That was insane, let's see the replay"
```

---

## See Also

- [Highlight Detection](../docs/highlight-detection.md)
- [AI Providers](../docs/ai-providers.md)
- [AI Models](../docs/ai-models.md)
- [Pipeline Overview](../docs/pipeline.md)

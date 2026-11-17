# Highlight Detection

## What Makes a Highlight?

In gaming content, highlight moments share common characteristics: spikes in audio energy, emotional commentary, dramatic in-game events, and strong viewer reactions. AutoClip AI detects these signals and combines them to identify the most engaging 20-60 second segments from a long VOD.

The system uses a multi-signal approach — no single factor determines a highlight. Instead, it evaluates clips across multiple dimensions and uses an LLM to weigh them contextually.

## Detection Signals

| Signal | Source | Description |
|---|---|---|
| Transcript sentiment | WhisperX | Excitement words, laughter markers, rage indicators, funny dialogue |
| Audio energy | FFmpeg / librosa | Volume peaks and valleys, sudden energy spikes |
| Laughter detection | Audio analysis | Frequency patterns matching laughter |
| Scream/shout detection | Audio analysis | High-amplitude, high-frequency bursts |
| Jumpscare/startle | Audio analysis | Sudden silence followed by loud burst |
| Scene change frequency | PySceneDetect | Rapid cuts may indicate action sequences |
| Facecam activity | MediaPipe/YOLO | Sudden movements, expressions, reactions |
| Dialogue patterns | WhisperX | Call-and-response, rhetorical questions, punchlines |
| Silence/pause detection | Auto-Editor | Dramatic pauses before big moments |

```mermaid
flowchart LR
    A["Transcript\nText"] --> D["Feature\nExtraction"]
    B["Audio\nEnergy"] --> D
    C["Scene\nData"] --> D
    D --> E["Candidate\nClips"]
    E --> F["LLM\nScoring"]
    F --> G["Ranked\nClips"]
```

## Scoring Pipeline

1. **Candidate Generation:** The system uses a sliding window over scene boundaries to generate candidate clips. Windows focus on areas with high signal density — transcript spikes, audio peaks, and scene transitions. Each candidate is 8-15 seconds long with configurable overlap.

2. **Feature Extraction:** For each candidate, the system extracts:
   - Full transcript text within the window
   - Average and peak audio energy
   - Presence of laughter, screams, or other audio events
   - Facecam activity level
   - Scene change count
   - Surrounding context (10 seconds before and after)

3. **LLM Scoring:** Each candidate is sent to the configured LLM provider with a structured prompt. The LLM returns a score (1-10) and a reason. See [AI Providers](ai-providers.md) for prompt details.

4. **Score Normalization:** Raw LLM scores are normalized across all candidates to produce a final ranking. The top N clips (configurable) are selected for the output short.

5. **Clip Refinement:** Selected clips are adjusted to align with scene boundaries and avoid cutting mid-sentence. Transitions are added between clips.

## LLM Ranking

The LLM evaluates each candidate clip on a 1-10 scale based on:

- **Transcript excitement** (weight: high) — Shouting, laughter, rage, funny dialogue, dramatic statements
- **Audio energy** (weight: medium) — Volume spikes, sudden changes, sustained energy
- **Facecam reaction** (weight: medium) — Visible reaction, movement, expression changes
- **Contextual importance** (weight: high) — Boss fights, clutch moments, killstreaks, match points, comedic timing
- **Clip boundaries** (weight: low) — Whether the clip has natural start/end points

The scoring rubric is designed to favor moments that combine multiple signals — a funny comment during a clutch play with a visible facecam reaction scores higher than a loud moment with no context.

## Configuration Parameters

| Parameter | Default | Description |
|---|---|---|
| `highlight_sensitivity` | 0.7 | Threshold (0-1) for considering a clip a potential highlight |
| `min_clip_duration` | 8s | Minimum highlight clip length |
| `max_clip_duration` | 15s | Maximum highlight clip length |
| `clips_per_video` | 3 | Number of highlight clips to include in the output short |
| `candidate_overlap` | 2s | Overlap between sliding window candidates |
| `llm_temperature` | 0.3 | LLM scoring temperature (lower = more consistent) |
| `audio_energy_weight` | 1.0 | Audio energy signal weight |
| `transcript_weight` | 1.0 | Transcript sentiment signal weight |
| `facecam_weight` | 0.8 | Facecam activity signal weight |

## Quality Tuning

Different game genres produce different highlight patterns. The system can be tuned per genre:

**FPS Games (Call of Duty, Valorant, Apex Legends):**

- Higher weight on audio energy (gunfire, explosions)
- Shorter clip durations (action is fast-paced)
- Lower sensitivity for transcript (in-game comms may be tactical, not emotional)

**Horror Games (Resident Evil, Phasmophobia):**

- Higher weight on jumpscare/startle detection
- Higher weight on silence-to-loud transitions
- Longer clip durations (tension building)

**RPG/Story Games (Baldur's Gate 3, Witcher):**

- Higher weight on transcript sentiment and dialogue
- Lower weight on audio energy
- Longer clip durations for story moments

**Esports/Competitive:**

- Higher weight on contextual importance (match point, final kill)
- Medium weight on audio energy (crowd noise, caster excitement)
- Multiple short clips for highlight reels

**Variety/Comedy (Windah Basudara-style):**

- High weight on transcript sentiment and funny dialogue
- High weight on facecam reactions
- Medium weight on audio energy
- Mix of clip lengths for pacing variety

---

## See Also

- [AI Models](ai-models.md)
- [AI Providers](ai-providers.md)
- [Highlight Engine Spec](../specs/003-highlight-engine.md)
- [Pipeline Overview](pipeline.md)

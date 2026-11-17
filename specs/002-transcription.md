# Specification: Transcription

## Overview

The transcription stage uses WhisperX to convert the extracted audio into a word-level transcript with precise timestamps and optional speaker diarization. This transcript is the primary input for highlight ranking and subtitle generation.

## Input

| Field | Type | Description | Source Stage |
|---|---|---|---|
| `audio_path` | string | Path to 16 kHz mono WAV file | Audio extraction |
| `options` | object | Transcription configuration | User config |

## Processing

The transcription worker loads the WhisperX model and processes the audio:

1. **Audio preprocessing:** The audio is already resampled to 16 kHz mono by the audio extraction stage. WhisperX may further normalize the audio level.

2. **Model loading:** Load the configured WhisperX model (large-v3 by default). Models are cached locally after the first download (~6 GB for large-v3).

3. **Language detection:** WhisperX auto-detects the spoken language. If the user specifies a language, it is forced (saves ~5% inference time).

4. **Transcription:** The audio is transcribed in batches. WhisperX uses a VAD (Voice Activity Detection) filter to skip silent segments, improving speed.

5. **Word alignment:** A separate forced alignment model (wav2vec2-based) refines Whisper's approximate timestamps to word-level precision. This is critical for subtitle animation timing.

6. **Speaker diarization (optional):** If enabled, the system uses a speaker diarization pipeline to assign speaker labels to each segment. This adds ~30% to processing time.

```python
# Conceptual transcription flow
import whisperx

model = whisperx.load_model("large-v3", device="cuda")
audio = whisperx.load_audio("audio.wav")
result = model.transcribe(audio, batch_size=16)

# Align words to precise timestamps
align_model = whisperx.load_align_model(language_code=result["language"])
result = whisperx.align(
    result["segments"],
    align_model,
    align_metadata,
    audio,
    device="cuda"
)

# Optional: diarize
diarize_model = whisperx.DiarizationPipeline(device="cuda")
result = diarize_model(result)
```

## Output

| File | Format | Description |
|---|---|---|
| `transcript.json` | JSON | Full transcript with segments, words, timestamps, speakers |

### Transcript Schema

```json
{
  "language": "id",
  "duration": 7423.0,
  "segments": [
    {
      "start": 0.0,
      "end": 4.5,
      "text": "Halo semuanya, welcome back to the stream!",
      "speaker": "SPEAKER_00",
      "words": [
        {"word": "Halo", "start": 0.0, "end": 0.5, "probability": 0.98},
        {"word": "semuanya", "start": 0.6, "end": 1.2, "probability": 0.95},
        {"word": "welcome", "start": 1.8, "end": 2.1, "probability": 0.97},
        {"word": "back", "start": 2.2, "end": 2.5, "probability": 0.96},
        {"word": "to", "start": 2.6, "end": 2.8, "probability": 0.99},
        {"word": "the", "start": 2.9, "end": 3.1, "probability": 0.98},
        {"word": "stream", "start": 3.2, "end": 4.5, "probability": 0.97}
      ]
    }
  ],
  "word_count": 45000,
  "speakers": ["SPEAKER_00", "SPEAKER_01"]
}
```

## Configuration

| Parameter | Default | Description |
|---|---|---|
| `whisper_model` | large-v3 | Model size: `large-v3`, `medium`, `small`, `base`, `tiny` |
| `language` | auto | Force a language code (`id`, `en`) or auto-detect |
| `compute_type` | float16 | Precision: `float16` (GPU), `int8` (quantized), `float32` (CPU) |
| `batch_size` | 16 | Inference batch size (higher = faster, more VRAM) |
| `diarize` | false | Enable speaker diarization |
| `vad_filter` | true | Filter out non-speech segments before transcription |
| `align_words` | true | Run forced alignment for word-level timestamps |

## Error Handling

| Error | Cause | Recovery |
|---|---|---|
| CUDA out of memory | Model too large for GPU VRAM | Fall back to smaller model or CPU |
| Model download failure | Network issue or disk full | Retry, check disk space (~6 GB free for large-v3) |
| Audio file corrupt | Invalid WAV format | Re-run audio extraction stage |
| Empty transcript | No speech detected in audio | Log warning, skip highlight ranking |
| Language detection failed | Very short or noisy audio | Default to English, allow user override |

## Performance Considerations

- **GPU memory:** WhisperX large-v3 requires ~10 GB VRAM with batch_size=16. Reduce to medium model or batch_size=4 for GPUs with 8 GB or less.
- **Processing time:** On an RTX 4090, a 2-hour audio file processes in ~30-60 minutes (0.25-0.5x realtime). CPU-only is ~8x realtime.
- **Diarization overhead:** Speaker diarization adds ~30% to processing time and requires additional VRAM.
- **Batch size tuning:** Larger batch sizes use more VRAM but process faster. Default batch_size=16 is a good balance for 24 GB GPUs.

## Data Schema

### Input

```json
{
  "audio_path": "/tmp/autoclip/job-001/source.wav",
  "options": {
    "model": "large-v3",
    "language": "auto",
    "batch_size": 16,
    "diarize": false,
    "vad_filter": true
  }
}
```

### Output (consumer-facing)

```json
{
  "transcript_path": "/tmp/autoclip/job-001/transcript.json",
  "language": "id",
  "duration": 7423.0,
  "word_count": 45000,
  "speaker_count": 2,
  "model": "large-v3"
}
```

---

## See Also

- [Pipeline Overview](../docs/pipeline.md)
- [Subtitle Specification](../docs/subtitle.md)
- [AI Models](../docs/ai-models.md)
- [Highlight Engine Spec](003-highlight-engine.md)

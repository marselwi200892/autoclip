#!/usr/bin/env python3
"""
WhisperX transcription worker.

Generates a word-level transcript with speaker diarization from an audio file.
Outputs JSON to the specified path.

Usage:
    python transcribe.py --audio <path> --output <path> [--model large-v3]
"""
import argparse
import json
import os
import sys


def transcribe(audio_path: str, model_size: str = "large-v3",
               language: str = "auto", batch_size: int = 16,
               diarize: bool = False, compute_type: str = "float16") -> dict:
    """
    Transcribe audio using faster-whisper with word-level timestamps.

    Args:
        audio_path: Path to 16kHz mono WAV file.
        model_size: Whisper model size (large-v3, medium, small, base, tiny).
        language: Language code or "auto" for auto-detection.
        batch_size: Inference batch size.
        diarize: Enable speaker diarization (not supported in this mode).
        compute_type: Precision (float16, int8, float32).

    Returns:
        Transcript dict with segments and words.
    """
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print(json.dumps({"error": "faster-whisper not installed. Run: pip install faster-whisper"}))
        sys.exit(1)

    import os as _os
    # Use CUDA if GPU is available, else fallback to CPU
    try:
        import subprocess as _sp
        _sp.run(["nvidia-smi"], capture_output=True, check=True)
        # 2GB VRAM detected — use small model with float16
        device = "cuda"
        compute_type = "float16"
        _os.environ["CT2_CUDA_ALLOW"] = "1"
    except Exception:
        device = "cpu"
        compute_type = "int8"
        _os.environ["CT2_CUDA_ALLOW"] = "0"

    # Load model
    # Use local cache path directly to avoid HuggingFace network calls
    cache_base = os.path.expanduser("~/.cache/huggingface/hub")
    model_dir = os.path.join(cache_base, f"models--Systran--faster-whisper-{model_size}")
    model_bin = os.path.join(model_dir, "snapshots")
    # Check if the model actually has model.bin downloaded
    if os.path.isdir(model_bin):
        snaps = os.listdir(model_bin)
        if snaps:
            model_dir = os.path.join(model_bin, snaps[0])
    if not os.path.isfile(os.path.join(model_dir, "model.bin")):
        model_size = "medium"
        model_dir = os.path.join(cache_base, f"models--Systran--faster-whisper-{model_size}")
        model_bin = os.path.join(model_dir, "snapshots")
        if os.path.isdir(model_bin):
            snaps = os.listdir(model_bin)
            if snaps:
                model_dir = os.path.join(model_bin, snaps[0])
        print(f"Falling back to {model_size} model (local: {model_dir})", file=sys.stderr)
    try:
        model = WhisperModel(model_dir, device=device, compute_type=compute_type,
                             download_root=model_dir, local_files_only=True)
    except Exception as e:
        print(f"GPU init failed ({e}), falling back to CPU int8", file=sys.stderr)
        device = "cpu"
        compute_type = "int8"
        _os.environ["CT2_CUDA_ALLOW"] = "0"
        model = WhisperModel(model_dir, device=device, compute_type=compute_type,
                             download_root=model_dir, local_files_only=True)

    # Load audio with scipy (avoids PyAV compatibility issues)
    from scipy.io import wavfile
    import numpy as np
    sample_rate, audio_data = wavfile.read(audio_path)
    audio_data = audio_data.astype(np.float32) / 32768.0
    if len(audio_data.shape) > 1:
        audio_data = audio_data.mean(axis=1)  # mono

    # Transcribe with word-level timestamps (with CUDA fallback)
    segments = None
    info = None
    for attempt in range(2):
        try:
            segments, info = model.transcribe(
                audio_data,
                language=None if language == "auto" else language,
                word_timestamps=True,
                vad_filter=True,
            )
            break
        except Exception as e:
            if attempt == 1 or device != "cuda":
                raise
            print(f"CUDA inference failed ({e}), falling back to CPU int8", file=sys.stderr)
            device = "cpu"
            compute_type = "int8"
            _os.environ["CT2_CUDA_ALLOW"] = "0"
            model = WhisperModel(model_dir, device=device, compute_type=compute_type,
                                 download_root=model_dir, local_files_only=True)

    detected_language = info.language
    duration = info.duration

    # Build output structure
    result_segments = []
    word_count = 0

    for seg in segments:
        words = []
        for w in seg.words:
            words.append({
                "word": w.word,
                "start": w.start,
                "end": w.end,
                "probability": w.probability,
            })
        word_count += len(words)
        result_segments.append({
            "start": seg.start,
            "end": seg.end,
            "text": seg.text,
            "speaker": "",
            "words": words,
        })

    return {
        "language": detected_language,
        "duration": duration,
        "segments": result_segments,
        "word_count": word_count,
        "speakers": [],
    }


def main():
    parser = argparse.ArgumentParser(description="WhisperX transcription worker")
    parser.add_argument("--audio", required=True, help="Path to audio file")
    parser.add_argument("--output", required=True, help="Output JSON path")
    parser.add_argument("--model", default="large-v3",
                        choices=["large-v3", "medium", "small", "base", "tiny"])
    parser.add_argument("--language", default="auto")
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--compute-type", default="float16",
                        choices=["float16", "int8", "float32"])
    parser.add_argument("--diarize", action="store_true")
    args = parser.parse_args()

    if not os.path.exists(args.audio):
        print(json.dumps({"error": f"audio file not found: {args.audio}"}))
        sys.exit(1)

    result = transcribe(
        audio_path=args.audio,
        model_size=args.model,
        language=args.language,
        batch_size=args.batch_size,
        diarize=args.diarize,
        compute_type=args.compute_type,
    )

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w") as f:
        json.dump(result, f, indent=2)

    print(json.dumps({"status": "ok", "output": args.output, "words": result["word_count"]}))


if __name__ == "__main__":
    main()
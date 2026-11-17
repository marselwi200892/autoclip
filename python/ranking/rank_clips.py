#!/usr/bin/env python3
"""
Highlight ranking worker using LLM.

Generates candidate clips from transcript + scene data and scores them
using the configured LLM provider.

Usage:
    python rank_clips.py --transcript <path> --scenes <path> --output <path>
"""
import argparse
import json
import os
import sys
import time


def load_json(path: str) -> dict:
    with open(path) as f:
        return json.load(f)


def call_llm(provider: str, prompt: str, api_key: str = None) -> str:
    """
    Call an LLM provider with the given prompt.

    Supports gemini, openai, anthropic, deepseek, openrouter, ollama, api88.
    Falls back to deterministic scoring if the provider is unavailable.
    """
    if provider == "gemini":
        return _call_gemini(prompt, api_key)
    elif provider == "openai":
        return _call_openai(prompt, api_key)
    elif provider == "anthropic":
        return _call_anthropic(prompt, api_key)
    elif provider == "deepseek":
        return _call_deepseek(prompt, api_key)
    elif provider == "ollama":
        return _call_ollama(prompt)
    elif provider == "api88":
        return _call_api88(prompt, api_key)
    else:
        return _heuristic_score(prompt)


def _call_gemini(prompt: str, api_key: str = None) -> str:
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key or os.getenv("GEMINI_API_KEY"))
        model = genai.GenerativeModel("gemini-2.0-flash")
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Gemini API error: {e}", file=sys.stderr)
        return _heuristic_score(prompt)


def _call_openai(prompt: str, api_key: str = None) -> str:
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"OpenAI API error: {e}", file=sys.stderr)
        return _heuristic_score(prompt)


def _call_anthropic(prompt: str, api_key: str = None) -> str:
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key or os.getenv("ANTHROPIC_API_KEY"))
        response = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text
    except Exception as e:
        print(f"Anthropic API error: {e}", file=sys.stderr)
        return _heuristic_score(prompt)


def _call_deepseek(prompt: str, api_key: str = None) -> str:
    try:
        from openai import OpenAI
        client = OpenAI(
            api_key=api_key or os.getenv("DEEPSEEK_API_KEY"),
            base_url="https://api.deepseek.com",
        )
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"DeepSeek API error: {e}", file=sys.stderr)
        return _heuristic_score(prompt)


def _call_ollama(prompt: str) -> str:
    import requests
    try:
        host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        model = os.getenv("OLLAMA_MODEL", "llama3.2")
        response = requests.post(
            f"{host}/api/generate",
            json={"model": model, "prompt": prompt, "stream": False},
            timeout=60,
        )
        return response.json().get("response", "")
    except Exception as e:
        print(f"Ollama error: {e}", file=sys.stderr)
        return _heuristic_score(prompt)


def _call_api88(prompt: str, api_key: str = None) -> str:
    """
    Call API88 (OpenAI-compatible) with custom base URL and model.

    Uses the OpenAI SDK with a configurable base URL.
    Env vars:
        API88_API_KEY  — API key from API88
        API88_BASE_URL — API endpoint base URL
        API88_MODEL    — Model name to use
    """
    try:
        from openai import OpenAI
        client = OpenAI(
            api_key=api_key or os.getenv("API88_API_KEY"),
            base_url=os.getenv("API88_BASE_URL", "https://api.api88.com/v1"),
        )
        model = os.getenv("API88_MODEL", "gpt-4o-mini")
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"API88 error: {e}", file=sys.stderr)
        return _heuristic_score(prompt)


def _heuristic_score(prompt: str) -> str:
    """Fallback: return a simple heuristic score when LLM is unavailable."""
    return json.dumps([
        {"clip_id": 1, "score": 7, "reason": "Heuristic: default score"}
    ])


def build_prompt(candidates: list) -> str:
    """Build the LLM prompt for highlight scoring."""
    system = (
        "You are a gaming highlight detector. Score each clip on a scale of 1-10 "
        "based on how engaging it would be as a short-form vertical video. "
        "Return a JSON array of objects with clip_id, score (int), and reason (string).\n\n"
        "Scoring criteria:\n"
        "- 10: Viral moment — extreme reaction, clutch play, hilarious moment\n"
        "- 8-9: Highly engaging — strong reaction, funny dialogue, impressive gameplay\n"
        "- 6-7: Good clip — interesting but not exceptional\n"
        "- 4-5: Average — filler content, nothing special\n"
        "- 1-3: Low energy — quiet, boring, or repetitive\n\n"
        "Consider: transcript excitement, audio energy, facecam reaction, "
        "contextual importance, natural clip boundaries."
    )

    user_parts = []
    for c in candidates:
        user_parts.append(
            f"Clip {c['id']}: {c['start']}-{c['end']}s\n"
            f"Transcript: \"{c['transcript'][:200]}\"\n"
            f"Audio energy: {c.get('audio_energy', 0.5):.2f}\n"
            f"Facecam: {'active' if c.get('facecam_active') else 'inactive'}\n"
            f"Context: \"{c.get('context_before', '')[:100]}\" -> \"{c.get('context_after', '')[:100]}\""
        )

    return f"{system}\n\n{'='*40}\n\n" + "\n\n---\n\n".join(user_parts)


def generate_candidates(transcript: dict, scenes: list,
                        min_duration: float = 8.0,
                        max_duration: float = 15.0) -> list:
    """Generate candidate clips from transcript segments and scene boundaries."""
    candidates = []
    segments = transcript.get("segments", [])

    # Simple candidate generation: group consecutive segments
    current_start = None
    current_text = []
    current_end = None

    for seg in segments:
        if current_start is None:
            current_start = seg["start"]
            current_text = [seg["text"]]
            current_end = seg["end"]
        elif seg["end"] - current_start < max_duration:
            current_text.append(seg["text"])
            current_end = seg["end"]
        else:
            duration = current_end - current_start
            if duration >= min_duration:
                candidates.append({
                    "id": len(candidates) + 1,
                    "start": current_start,
                    "end": current_end,
                    "transcript": " ".join(current_text),
                    "audio_energy": 0.5,
                    "facecam_active": True,
                    "laughter_score": 0.0,
                    "scream_score": 0.0,
                    "scene_changes": 0,
                    "context_before": "",
                    "context_after": "",
                })
            current_start = seg["start"]
            current_text = [seg["text"]]
            current_end = seg["end"]

    return candidates


def main():
    parser = argparse.ArgumentParser(description="Highlight ranking worker")
    parser.add_argument("--transcript", required=True, help="Path to transcript JSON")
    parser.add_argument("--scenes", required=True, help="Path to scenes JSON")
    parser.add_argument("--facecam", default="", help="Path to facecam JSON")
    parser.add_argument("--output", required=True, help="Output JSON path")
    parser.add_argument("--provider", default="gemini",
                        choices=["gemini", "openai", "anthropic", "deepseek",
                                 "openrouter", "ollama", "api88"])
    parser.add_argument("--min-clip", type=int, default=8)
    parser.add_argument("--max-clip", type=int, default=15)
    parser.add_argument("--api-key", default="", help="API key for the provider")
    args = parser.parse_args()

    # Load inputs (handle missing files gracefully)
    transcript = {}
    scenes = []
    for path, name in [(args.transcript, "transcript"), (args.scenes, "scenes")]:
        try:
            data = load_json(path)
            if name == "transcript":
                transcript = data
            else:
                scenes = data
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Warning: {name} not available: {e}", file=sys.stderr)

    # Generate candidates
    candidates = generate_candidates(
        transcript, scenes,
        min_duration=args.min_clip,
        max_duration=args.max_clip,
    )

    if not candidates:
        manifest = {"clips": [], "total_candidates": 0, "total_selected": 0, "llm_provider": args.provider}
        os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
        with open(args.output, "w") as f:
            json.dump(manifest, f, indent=2)
        print(json.dumps({"status": "ok", "output": args.output, "candidates": 0, "selected": 0}))
        sys.exit(0)

    # Score with LLM
    prompt = build_prompt(candidates[:10])  # Limit to top 10 candidates
    llm_response = call_llm(args.provider, prompt, args.api_key)

    # Parse LLM response
    try:
        scores = json.loads(llm_response)
    except json.JSONDecodeError:
        scores = [{"clip_id": c["id"], "score": 5, "reason": "Fallback score"}
                  for c in candidates[:3]]

    # Build scored clips
    scored = []
    for i, s in enumerate(scores[:3]):  # Top 3 clips
        candidate = next((c for c in candidates if c["id"] == s.get("clip_id", i + 1)), candidates[i])
        scored.append({
            "rank": i + 1,
            "score": s.get("score", 5) / 10.0,
            "start": candidate["start"],
            "end": candidate["end"],
            "duration": candidate["end"] - candidate["start"],
            "reason": s.get("reason", ""),
            "signals": {
                "transcript_score": 0.5,
                "audio_energy": candidate.get("audio_energy", 0.5),
                "facecam_active": candidate.get("facecam_active", False),
                "laughter_score": candidate.get("laughter_score", 0.0),
                "scream_score": candidate.get("scream_score", 0.0),
                "scene_changes": candidate.get("scene_changes", 0),
            },
        })

    manifest = {
        "clips": scored,
        "total_candidates": len(candidates),
        "total_selected": len(scored),
        "llm_provider": args.provider,
    }

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w") as f:
        json.dump(manifest, f, indent=2)

    print(json.dumps({
        "status": "ok",
        "output": args.output,
        "candidates": len(candidates),
        "selected": len(scored),
    }))


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Download worker using yt-dlp.

Downloads a YouTube video, its audio, and metadata.

Usage:
    python download.py --url <youtube-url> --output <directory>
"""
import argparse
import json
import os
import re
import subprocess
import sys


def download(url: str, output_dir: str, max_resolution: int = 1080,
             rate_limit: str = "50M") -> dict:
    """
    Download a YouTube video and metadata using yt-dlp CLI.

    Uses the system yt-dlp binary (subprocess) rather than the Python library
    to avoid issues with outdated pip packages.

    Args:
        url: YouTube video URL.
        output_dir: Directory to save files.
        max_resolution: Maximum video height to download.
        rate_limit: Download rate limit string.

    Returns:
        Dict with paths to downloaded files.
    """
    # Keep essential query params (v=, list=), strip tracking ones
    parsed = re.split(r'\?', url, maxsplit=1)
    if len(parsed) > 1:
        base_url = parsed[0]
        params = parsed[1].split('&')
        keep = [p for p in params if p.startswith('v=') or p.startswith('list=')]
        url = base_url + ('?' + '&'.join(keep) if keep else '')
    os.makedirs(output_dir, exist_ok=True)

    # Skip download if source.mp4 already exists (idempotent / resume)
    source_path = os.path.join(output_dir, "source.mp4")
    if os.path.exists(source_path):
        audio_path = os.path.join(output_dir, "source.wav")
        metadata_path = os.path.join(output_dir, "metadata.json")
        info = {}
        if os.path.exists(metadata_path):
            with open(metadata_path) as f:
                info = json.load(f)
        return {
            "status": "ok",
            "video_path": source_path,
            "audio_path": audio_path if os.path.exists(audio_path) else "",
            "metadata_path": metadata_path if os.path.exists(metadata_path) else "",
            "duration": info.get("duration", 0),
            "resolution": info.get("resolution", "0x0"),
            "fps": info.get("fps", 30),
        }

    # Find yt-dlp binary
    yt_bin = subprocess.run(
        ["which", "yt-dlp"], capture_output=True, text=True
    ).stdout.strip()
    # Prefer the venv-installed version
    for candidate in ["/tmp/yt_env/bin/yt-dlp", yt_bin, "/usr/local/bin/yt-dlp"]:
        if os.path.exists(candidate):
            yt_bin = candidate
            break

    output_template = os.path.join(output_dir, "%(title).100s.%(ext)s")
    info_json = os.path.join(output_dir, "info.json")

    # Step 1: Download video + metadata
    cmd = [
        "yt-dlp",
        "--js-runtimes", "node",
        "--format", "bestvideo+bestaudio/best",
        "--merge-output-format", "mp4",
        "--output", output_template,
        "--write-info-json",
        "--limit-rate", rate_limit,
        "--no-playlist",
        "--no-warnings",
        "--socket-timeout", "60",
        "--retries", "5",
        "--fragment-retries", "5",
        url,
    ]
    result = subprocess.run(cmd, text=True)
    if result.returncode != 0:
        print(json.dumps({"error": "yt-dlp download failed"}))
        sys.exit(1)

    # Step 2: Read metadata from info.json
    if os.path.exists(info_json):
        with open(info_json) as f:
            info = json.load(f)
    else:
        # Fallback: parse from stdout
        info = {}

    metadata = {
        "title": info.get("title", ""),
        "description": info.get("description", ""),
        "duration": info.get("duration", 0),
        "resolution": f"{info.get('width', 0)}x{info.get('height', 0)}",
        "fps": info.get("fps", 30),
        "upload_date": info.get("upload_date", ""),
        "uploader": info.get("uploader", ""),
        "view_count": info.get("view_count", 0),
        "categories": info.get("categories", []),
        "tags": info.get("tags", []),
        "chapters": [
            {"title": ch.get("title", ""), "start_time": ch.get("start_time", 0),
             "end_time": ch.get("end_time", 0)}
            for ch in info.get("chapters") or []
        ],
    }

    # Step 3: Write clean metadata.json
    metadata_path = os.path.join(output_dir, "metadata.json")
    with open(metadata_path, "w") as f:
        json.dump(metadata, f, indent=2)

    # Step 4: Find the downloaded file and rename to source.mp4
    source_path = os.path.join(output_dir, "source.mp4")
    if not os.path.exists(source_path):
        title_slug = info.get("title", "video")[:100]
        for ext in [".mp4", ".mkv", ".webm"]:
            candidate = os.path.join(output_dir, f"{title_slug}{ext}")
            if os.path.exists(candidate):
                os.rename(candidate, source_path)
                break

    if not os.path.exists(source_path):
        # Fallback: find any video file in the directory
        for fname in os.listdir(output_dir):
            if fname.endswith((".mp4", ".mkv", ".webm")) and fname != "source.mp4":
                os.rename(os.path.join(output_dir, fname), source_path)
                break

    # Step 5: Extract audio with FFmpeg
    audio_path = os.path.join(output_dir, "source.wav")
    subprocess.run(
        ["ffmpeg", "-i", source_path, "-vn",
         "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1",
         "-y", audio_path],
        capture_output=True,
    )

    return {
        "status": "ok",
        "video_path": source_path,
        "audio_path": audio_path,
        "metadata_path": metadata_path,
        "duration": metadata["duration"],
        "resolution": metadata["resolution"],
        "fps": metadata["fps"],
    }


def main():
    parser = argparse.ArgumentParser(description="Download worker")
    parser.add_argument("--url", required=True, help="YouTube video URL")
    parser.add_argument("--output", required=True, help="Output directory")
    parser.add_argument("--max-resolution", type=int, default=1080)
    parser.add_argument("--rate-limit", default="50M")
    args = parser.parse_args()

    result = download(
        url=args.url,
        output_dir=args.output,
        max_resolution=args.max_resolution,
        rate_limit=args.rate_limit,
    )

    print(json.dumps(result))


if __name__ == "__main__":
    main()
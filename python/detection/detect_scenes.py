#!/usr/bin/env python3
"""
Scene detection worker using PySceneDetect.

Detects scene boundaries in a video file and outputs them as JSON.

Usage:
    python detect_scenes.py --video <path> --output <path>
"""
import argparse
import json
import os
import sys


def detect_scenes(video_path: str, threshold: float = 30.0,
                  min_scene_len: float = 1.0) -> list:
    """
    Detect scene boundaries using PySceneDetect.

    Args:
        video_path: Path to video file.
        threshold: Content detection threshold (lower = more sensitive).
        min_scene_len: Minimum scene length in seconds.

    Returns:
        List of scene dicts with start_time and end_time.
    """
    try:
        from scenedetect import open_video, SceneManager
        from scenedetect.detectors import ContentDetector
        from scenedetect.backends.opencv import VideoStreamCv2
    except ImportError:
        print(json.dumps({"error": "scenedetect not installed. Run: pip install scenedetect"}))
        sys.exit(1)

    video = open_video(video_path, backend=VideoStreamCv2)
    scene_manager = SceneManager()
    scene_manager.add_detector(ContentDetector(threshold=threshold))

    scene_manager.detect_scenes(video)
    scene_list = scene_manager.get_scene_list()

    scenes = []
    for i, (start, end) in enumerate(scene_list):
        scenes.append({
            "index": i,
            "start_time": start.get_seconds(),
            "end_time": end.get_seconds(),
        })

    return scenes


def main():
    parser = argparse.ArgumentParser(description="Scene detection worker")
    parser.add_argument("--video", required=True, help="Path to video file")
    parser.add_argument("--output", required=True, help="Output JSON path")
    parser.add_argument("--threshold", type=float, default=30.0,
                        help="Detection threshold (lower = more sensitive)")
    parser.add_argument("--min-scene-len", type=float, default=1.0,
                        help="Minimum scene length in seconds")
    args = parser.parse_args()

    if not os.path.exists(args.video):
        print(json.dumps({"error": f"video file not found: {args.video}"}))
        sys.exit(1)

    scenes = detect_scenes(
        video_path=args.video,
        threshold=args.threshold,
        min_scene_len=args.min_scene_len,
    )

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w") as f:
        json.dump(scenes, f, indent=2)

    print(json.dumps({"status": "ok", "output": args.output, "scenes": len(scenes)}))


if __name__ == "__main__":
    main()
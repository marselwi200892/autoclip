#!/usr/bin/env python3
"""
Facecam detection worker using MediaPipe or YOLO.

Detects and tracks webcam regions across video frames.

Usage:
    python detect_facecam.py --video <path> --output <path> [--detector mediapipe]
"""
import argparse
import json
import os
import sys


def detect_facecam_mediapipe(video_path: str, confidence: float = 0.7,
                              sample_rate: int = 30) -> dict:
    """Detect face regions using MediaPipe solutions API (CPU, fast)."""
    try:
        import mediapipe as mp
        import cv2
        from mediapipe.python.solutions.face_detection import FaceDetection
    except ImportError:
        print(json.dumps({"error": "mediapipe or opencv-python not installed"}))
        sys.exit(1)

    mp_face_detection = FaceDetection(
        model_selection=1, min_detection_confidence=confidence
    )

    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    per_frame = []
    frame_idx = 0
    total_detected = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_idx % sample_rate == 0:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = mp_face_detection.process(rgb)

            if results.detections:
                total_detected += 1
                det = results.detections[0]
                bbox = det.location_data.relative_bounding_box
                x = int(bbox.xmin * frame_width)
                y = int(bbox.ymin * frame_height)
                w = int(bbox.width * frame_width)
                h = int(bbox.height * frame_height)
                per_frame.append({
                    "frame": frame_idx,
                    "x": x, "y": y, "w": w, "h": h,
                    "confidence": det.score[0],
                })

        frame_idx += 1

    cap.release()

    # Build per-scene regions (simplified: single region for whole video)
    regions = []
    if per_frame:
        avg_x = sum(f["x"] for f in per_frame) // len(per_frame)
        avg_y = sum(f["y"] for f in per_frame) // len(per_frame)
        avg_w = sum(f["w"] for f in per_frame) // len(per_frame)
        avg_h = sum(f["h"] for f in per_frame) // len(per_frame)
        avg_conf = sum(f["confidence"] for f in per_frame) / len(per_frame)
        duration = total_frames / fps if fps > 0 else 0
        regions.append({
            "scene_index": 0,
            "start_frame": 0,
            "end_frame": total_frames,
            "start_time": 0.0,
            "end_time": duration,
            "x": avg_x, "y": avg_y, "width": avg_w, "height": avg_h,
            "confidence": avg_conf,
        })

    return {
        "detection_method": "mediapipe",
        "total_frames_analyzed": total_frames // sample_rate,
        "confidence": sum(f["confidence"] for f in per_frame) / len(per_frame) if per_frame else 0,
        "has_facecam": len(per_frame) > 0,
        "facecam_coverage": total_detected / max(total_frames // sample_rate, 1),
        "regions": regions,
        "per_frame": per_frame,
    }


def detect_facecam_yolo(video_path: str, confidence: float = 0.5) -> dict:
    """Detect face regions using YOLOv8n-face (GPU, accurate)."""
    try:
        from ultralytics import YOLO
        import cv2
    except ImportError:
        print(json.dumps({"error": "ultralytics not installed. Run: pip install ultralytics"}))
        sys.exit(1)

    model = YOLO("yolov8n-face.pt")
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    per_frame = []
    frame_idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_idx % 30 == 0:
            results = model(frame, conf=confidence, verbose=False)
            if results and results[0].boxes:
                box = results[0].boxes.xywh[0].tolist()
                x, y, w, h = box
                per_frame.append({
                    "frame": frame_idx,
                    "x": int(x - w / 2), "y": int(y - h / 2),
                    "w": int(w), "h": int(h),
                    "confidence": float(results[0].boxes.conf[0]),
                })

        frame_idx += 1

    cap.release()

    regions = []
    if per_frame:
        avg_x = sum(f["x"] for f in per_frame) // len(per_frame)
        avg_y = sum(f["y"] for f in per_frame) // len(per_frame)
        avg_w = sum(f["w"] for f in per_frame) // len(per_frame)
        avg_h = sum(f["h"] for f in per_frame) // len(per_frame)
        avg_conf = sum(f["confidence"] for f in per_frame) / len(per_frame)
        duration = total_frames / fps if fps > 0 else 0
        regions.append({
            "scene_index": 0,
            "start_frame": 0,
            "end_frame": total_frames,
            "start_time": 0.0,
            "end_time": duration,
            "x": avg_x, "y": avg_y, "width": avg_w, "height": avg_h,
            "confidence": avg_conf,
        })

    return {
        "detection_method": "yolo",
        "total_frames_analyzed": total_frames // 30,
        "confidence": avg_conf if per_frame else 0,
        "has_facecam": len(per_frame) > 0,
        "facecam_coverage": len(per_frame) / max(total_frames // 30, 1),
        "regions": regions,
        "per_frame": per_frame,
    }


def main():
    parser = argparse.ArgumentParser(description="Facecam detection worker")
    parser.add_argument("--video", required=True, help="Path to video file")
    parser.add_argument("--output", required=True, help="Output JSON path")
    parser.add_argument("--detector", default="mediapipe",
                        choices=["mediapipe", "yolo"])
    parser.add_argument("--confidence", type=float, default=0.7)
    parser.add_argument("--sample-rate", type=int, default=30)
    args = parser.parse_args()

    if not os.path.exists(args.video):
        print(json.dumps({"error": f"video file not found: {args.video}"}))
        sys.exit(1)

    if args.detector == "mediapipe":
        result = detect_facecam_mediapipe(
            args.video, args.confidence, args.sample_rate
        )
    else:
        result = detect_facecam_yolo(args.video, args.confidence)

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w") as f:
        json.dump(result, f, indent=2)

    print(json.dumps({
        "status": "ok",
        "output": args.output,
        "has_facecam": result["has_facecam"],
        "method": args.detector,
    }))


if __name__ == "__main__":
    main()
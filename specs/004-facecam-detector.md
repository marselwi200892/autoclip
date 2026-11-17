# Specification: Facecam Detector

## Overview

The facecam detector locates and tracks the webcam/facecam region across video frames. It identifies where the streamer's face appears in the frame and produces stable bounding boxes that the render engine uses to crop and overlay the facecam in the output short.

## Input

| Field | Type | Description | Source Stage |
|---|---|---|---|
| `video_path` | string | Path to source video MP4 | Downloader |
| `scenes_path` | string | Path to scene boundaries JSON (optional) | Scene detection |
| `options` | object | Detection configuration | User config |

## Processing

### Step 1: Frame Sampling

Rather than analyzing every frame, the detector samples frames at a configurable interval (default: every 30 frames = ~1 sample/second at 30fps). This reduces processing time by 30x while maintaining sufficient accuracy for facecam tracking.

### Step 2: Face Detection

Each sample frame is analyzed using the configured detection method:

**MediaPipe (default):**

```python
import mediapipe as mp

mp_face_detection = mp.solutions.face_detection.FaceDetection(
    model_selection=1,  # 0=short range, 1=full range
    min_detection_confidence=0.7
)

results = mp_face_detection.process(frame_rgb)
if results.detections:
    for detection in results.detections:
        bbox = detection.location_data.relative_bounding_box
        # Convert to absolute coordinates
        x = int(bbox.xmin * frame_width)
        y = int(bbox.ymin * frame_height)
        w = int(bbox.width * frame_width)
        h = int(bbox.height * frame_height)
```

**YOLOv8n-face (fallback):**

```python
from ultralytics import YOLO

model = YOLO("yolov8n-face.pt")
results = model(frame, conf=0.5)
for r in results:
    for box in r.boxes:
        x, y, w, h = box.xywh[0].tolist()
```

### Step 3: Cross-Frame Tracking

Detected face positions are tracked across frames using a Kalman filter:

1. **Initialize:** On first detection, initialize a tracker with the detected bounding box
2. **Predict:** For frames where no detection is made (between samples), predict the face position using the Kalman filter
3. **Update:** When a new detection arrives, update the filter state
4. **Smooth:** Apply a moving average (default: 5 samples) to produce stable bounding boxes — this prevents jittery crops from frame-to-frame detection noise

### Step 4: Scene Transition Handling

When a scene boundary is detected (from PySceneDetect), the tracker resets:

1. The smoothing window is cleared
2. Detection confidence is temporarily lowered (the face may be in a different position in the new scene)
3. Once the face is re-detected with high confidence for 3 consecutive samples, the tracker resumes normal operation

### Step 5: Region Refinement

The detected face bounding box is expanded to capture the full facecam region:

- Add configurable margin (default: 20% of face width on each side)
- Clamp to video frame boundaries
- Enforce minimum and maximum crop sizes
- Maintain aspect ratio (typically 1:1 for facecams)

## Output

| File | Format | Description |
|---|---|---|
| `facecam.json` | JSON | Facecam regions per frame or per scene |

### Facecam Schema

```json
{
  "detection_method": "mediapipe",
  "total_frames_analyzed": 240,
  "confidence": 0.92,
  "regions": [
    {
      "scene_index": 0,
      "start_frame": 0,
      "end_frame": 4500,
      "start_time": 0.0,
      "end_time": 150.0,
      "x": 1600,
      "y": 50,
      "width": 480,
      "height": 480,
      "confidence": 0.95
    }
  ],
  "per_frame": [
    {"frame": 0, "x": 1600, "y": 50, "w": 480, "h": 480, "confidence": 0.95},
    {"frame": 30, "x": 1602, "y": 52, "w": 478, "h": 478, "confidence": 0.94}
  ]
}
```

The `regions` array contains stable regions per scene (preferred for most use cases). The `per_frame` array contains individual frame detections (more detailed, larger file).

## Configuration

| Parameter | Default | Description |
|---|---|---|
| `facecam_detector` | mediapipe | Detection model: `mediapipe` or `yolo` |
| `facecam_confidence` | 0.7 | Minimum detection confidence (0-1) |
| `facecam_sample_rate` | 30 | Frames between detection samples |
| `facecam_smoothing` | 5 | Number of samples for moving average |
| `facecam_margin` | 0.2 | Extra margin around face (fraction of face width) |
| `facecam_min_size` | 100 | Minimum facecam region size in pixels |
| `facecam_max_size` | 800 | Maximum facecam region size in pixels |
| `facecam_reset_on_scene` | true | Reset tracker on scene boundaries |

## Error Handling

| Error | Cause | Recovery |
|---|---|---|
| No face detected | No visible face in frame | Use full-gameplay layout for affected segments |
| Multiple faces detected | Multiple people on camera | Select the largest/highest-confidence face |
| Partial occlusion | Face partially hidden | Keep last known position with reduced confidence |
| Scene transition | Camera angle changed | Reset tracker, re-detect from scratch |
| Detection confidence low | Poor lighting, extreme angle | Fall back from MediaPipe to YOLO if available |

## Performance Considerations

- **Frame sampling:** Sampling every 30 frames reduces processing by 30x. For faster detection, increase the sample rate (lower = more frequent). For faster processing, decrease (higher = less frequent).
- **MediaPipe vs YOLO:** MediaPipe runs on CPU in ~5-10ms per frame. YOLO runs on GPU in ~3-5ms but requires CUDA. MediaPipe is sufficient for standard facecam layouts.
- **Resolution scaling:** For very high-resolution source video (4K), downscale frames by 2x before detection to improve speed. The bounding box coordinates are scaled back to original resolution.
- **Memory:** Facecam data per frame can be large for long videos (~2 MB per 10,000 frames). The per-scene output format is preferred for storage efficiency.

## Data Schema

### Input

```json
{
  "video_path": "/tmp/autoclip/job-001/source.mp4",
  "scenes_path": "/tmp/autoclip/job-001/scenes.json",
  "options": {
    "detector": "mediapipe",
    "confidence": 0.7,
    "sample_rate": 30,
    "margin": 0.2
  }
}
```

### Output (consumer-facing)

```json
{
  "facecam_path": "/tmp/autoclip/job-001/facecam.json",
  "detection_method": "mediapipe",
  "has_facecam": true,
  "facecam_confidence": 0.92,
  "facecam_coverage": 0.85,
  "regions": [
    {"start": 0.0, "end": 150.0, "x": 1600, "y": 50, "w": 480, "h": 480}
  ]
}
```

---

## See Also

- [Facecam Details](../docs/facecam.md)
- [Render Engine Spec](005-render-engine.md)
- [AI Models](../docs/ai-models.md)

# Facecam Detection

## Overview

Facecam (webcam overlay) is a staple of gaming content — the streamer's face provides connection, reaction, and personality. AutoClip AI detects the facecam region in the source video and uses it to create the 40% facecam / 60% gameplay layout in the output short.

The detection system uses a hybrid approach: fast CPU-based detection with MediaPipe as the primary method, with GPU-accelerated YOLO as a fallback for higher accuracy.

## Detection Methods

### MediaPipe Face Detection

**Default method.** MediaPipe's face detection model runs on CPU with minimal resource usage.

- **Speed:** ~5-10ms per frame on modern CPU
- **Accuracy:** Good for frontal and near-frontal faces at moderate sizes
- **Limitations:** Struggles with extreme angles, heavy occlusion, very small faces, and multiple faces close together
- **Best for:** Standard facecam layouts (top-right corner, 480x480 region)

MediaPipe returns up to 6 face detections per frame, each with a bounding box and confidence score. The system selects the detection with the highest confidence that falls within the expected facecam region (typically the top or bottom third of the frame).

### YOLOv8n-face (Fallback)

**GPU-accelerated fallback.** YOLOv8 fine-tuned for face detection provides higher accuracy at the cost of GPU memory.

- **Speed:** ~3-5ms per frame on RTX 4090
- **Accuracy:** Excellent — handles occlusions, extreme angles, small faces
- **Limitations:** Requires GPU, higher VRAM usage (~1 GB)
- **Best for:** Complex layouts, multiple faces, non-standard facecam positions

The system selects YOLO when MediaPipe confidence falls below the threshold for more than 10 consecutive frames.

## Tracking Algorithm

Facecam detection is not performed on every frame — that would be computationally expensive. Instead, the system uses a smart sampling strategy:

1. **Sample every N frames** (default: N=30, ~1 sample per second at 30fps)
2. **Detect face** in each sample frame
3. **Smooth across samples** — Apply a moving average filter to produce stable bounding boxes
4. **Handle scene transitions** — When PySceneDetect identifies a scene change, reset the smoothing window and re-detect from scratch
5. **Handle occlusion** — If face is not detected for 3+ consecutive samples, assume the facecam is still present but the streamer looked away. Keep the last known position with a reduced confidence flag
6. **Recovery** — When face is re-detected, gradually blend back to the new position

The output is a set of facecam regions per scene, not per frame. This reduces data size and simplifies downstream processing.

## Crop Strategy

Once the facecam region is detected, the system crops it for the vertical short layout:

1. **Extract** the facecam region from the source frame
2. **Scale** to the target facecam display size (default: ~40% of output width)
3. **Position** in the designated facecam area (default: overlay on the right side or bottom-right)
4. **Apply safe margins** — Ensure the facecam doesn't overlap subtitles or critical gameplay areas

### Layout Modes

| Mode | Description | Use Case |
|---|---|---|
| **Side overlay** | Facecam overlays the right 40% of the gameplay | Standard gaming shorts |
| **Picture-in-picture** | Facecam in a small box in the corner | Minimalist layout |
| **Full gameplay** | No facecam | No facecam detected or disabled |
| **Facecam only** | Facecam fills the full frame | Reaction-heavy moments |

## Dynamic Resizing

Facecam regions vary in size and position depending on the streamer's setup:

- **Standard:** 480x480 or 640x480 in a corner of the frame
- **Full-frame:** Some streamers use a borderless facecam that takes up 1/4 of the screen
- **Vertical facecam:** Some mobile streamers use a tall, narrow facecam region

The detection system normalizes these to a consistent bounding box by:

1. Detecting the face (not the full overlay border)
2. Adding a configurable margin around the detected face
3. Maintaining aspect ratio during scaling
4. Capping minimum and maximum crop sizes

## Configuration

| Parameter | Default | Description |
|---|---|---|
| `facecam_detector` | mediapipe | Detection model (`mediapipe` or `yolo`) |
| `facecam_confidence` | 0.7 | Minimum detection confidence (0-1) |
| `facecam_sample_rate` | 30 | Frames between detection samples |
| `facecam_smoothing` | 5 | Number of samples for moving average smoothing |
| `facecam_margin` | 0.2 | Extra margin around detected face (fraction of face width) |
| `facecam_min_size` | 100 | Minimum facecam region size in pixels |
| `facecam_max_size` | 800 | Maximum facecam region size in pixels |
| `facecam_display_ratio` | 0.4 | Facecam proportion in output (0.0-1.0) |

---

## See Also

- [Facecam Detector Spec](../specs/004-facecam-detector.md)
- [Rendering Details](rendering.md)
- [AI Models](ai-models.md)

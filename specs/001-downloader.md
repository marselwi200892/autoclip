# Specification: Downloader

## Overview

The downloader stage wraps yt-dlp to download a YouTube video, its audio track, and associated metadata. It is the first stage in the pipeline and provides the source material for all subsequent stages.

## Input

| Field | Type | Description |
|---|---|---|
| `url` | string | YouTube video or playlist URL |
| `output_dir` | string | Working directory for this job |
| `options` | object | Download configuration (format, quality, rate limits) |

## Processing

The downloader invokes yt-dlp with the following strategy:

1. **Format selection:** Download the best available combination of video and audio. If a combined stream is available (e.g., YouTube's "high-quality" MP4 with embedded audio), download it directly. Otherwise, download the best video-only and audio-only streams and merge with FFmpeg.

2. **Metadata extraction:** Download video metadata including:
   - Title, description, upload date, duration
   - Chapter markers (if available)
   - Thumbnail(s) at multiple resolutions
   - Available subtitles/closed captions

3. **Rate limiting:** Apply user-configured rate limits to avoid saturating the network connection and to comply with YouTube's rate guidelines.

4. **Resume support:** If a partial download exists in the output directory, yt-dlp resumes from where it left off.

5. **Playlist handling:** If a playlist URL is provided, each video is downloaded sequentially. The orchestrator creates a job per video.

```bash
# Conceptual download command
yt-dlp \
  --format "bestvideo[height<=?1080]+bestaudio/best[height<=?1080]" \
  --merge-output-format mp4 \
  --output "{output_dir}/source.%(ext)s" \
  --write-info-json \
  --write-thumbnail \
  --limit-rate 50M \
  --no-playlist \
  "{url}"
```

## Output

| File | Format | Description |
|---|---|---|
| `source.mp4` | MP4 | Downloaded video file |
| `metadata.json` | JSON | Video metadata (see schema below) |
| `thumbnail.jpg` | JPEG | Video thumbnail (highest resolution available) |
| `source.wav` | WAV | Extracted audio (processed by next stage) |

### Metadata Schema

```json
{
  "title": "Stream Title - Game Gameplay Part 1",
  "description": "Full description text...",
  "duration": 7423,
  "upload_date": "2024-01-15",
  "resolution": "1920x1080",
  "fps": 60,
  "thumbnail_url": "https://i.ytimg.com/vi/.../maxresdefault.jpg",
  "chapters": [
    {"title": "Intro", "start_time": 0, "end_time": 120},
    {"title": "Game Start", "start_time": 120, "end_time": 3600}
  ],
  "uploader": "ChannelName",
  "view_count": 150000,
  "categories": ["Gaming"],
  "tags": ["gameplay", "funny", "highlights"]
}
```

## Configuration

| Parameter | Default | Description |
|---|---|---|
| `download_format` | best | yt-dlp format selection string |
| `max_resolution` | 1080 | Maximum video height to download |
| `rate_limit` | 50M | Download rate limit (e.g., 50M = 50 MB/s) |
| `output_dir` | ./output | Base directory for downloaded files |
| `cookie_file` | — | Path to browser cookies file for authenticated downloads |
| `playlist_mode` | single | `single` or `playlist` |
| `download_thumbnail` | true | Download thumbnail image |

## Error Handling

| Error | Cause | Recovery |
|---|---|---|
| Network timeout | Unstable connection | Retry up to 3 times with exponential backoff |
| Age-restricted content | YouTube age gate | Require cookie file with authenticated account |
| Video unavailable | Deleted or private | Log warning, skip to next video |
| Rate limited | Too many requests | Back off and retry after 60 seconds |
| Partial download | Interrupted connection | Resume from existing partial file |
| Format not found | Requested quality not available | Fall back to next available format |

## Performance Considerations

- **Network-bound:** Download speed is limited by the user's internet connection and YouTube's rate limiting
- **Disk I/O:** Large VODs (10-20 GB for 2-hour 1080p) require sufficient disk space and fast write speeds (SSD recommended)
- **Concurrent downloads:** yt-dlp supports downloading multiple segments in parallel (`--downloader aria2c` for faster downloads)
- **Storage:** The downloaded file is the largest intermediate artifact — plan for 10-20 GB per job

## Data Schema

### Input

```json
{
  "url": "https://youtube.com/watch?v=...",
  "output_dir": "/tmp/autoclip/job-001",
  "options": {
    "format": "bestvideo[height<=1080]+bestaudio/best[height<=1080]",
    "rate_limit": "50M",
    "download_thumbnail": true
  }
}
```

### Output (consumer-facing manifest)

```json
{
  "video_path": "/tmp/autoclip/job-001/source.mp4",
  "audio_path": "/tmp/autoclip/job-001/source.wav",
  "metadata_path": "/tmp/autoclip/job-001/metadata.json",
  "thumbnail_path": "/tmp/autoclip/job-001/thumbnail.jpg",
  "duration": 7423.0,
  "resolution": {"width": 1920, "height": 1080},
  "fps": 60.0
}
```

---

## See Also

- [Pipeline Overview](../docs/pipeline.md)
- [Transcription Spec](002-transcription.md)
- [Architecture](../ARCHITECTURE.md)

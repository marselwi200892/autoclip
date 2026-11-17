# Subtitles

## Overview

Subtitles in AutoClip AI are designed for mobile-first consumption: large, bold, and readable on a small screen. The system generates animated captions synchronized to speech using WhisperX word-level timestamps, with an active-word highlight effect that guides the viewer's eye.

The subtitle philosophy: every word should be readable at a glance, even during fast-paced action sequences.

## Transcription Source

Subtitles are generated from the WhisperX transcript, which provides:

- **Word-level timestamps** — Precise start and end times for every spoken word
- **Speaker labels** — Optional diarization to differentiate speakers
- **Confidence scores** — Per-word confidence for handling uncertain transcriptions

See [specs/002-transcription.md](../specs/002-transcription.md) for transcription details.

## Styling

| Property | Default | Description |
|---|---|---|
| Font family | `Inter` / system sans-serif | Bold sans-serif for readability |
| Font weight | 700 (bold) | Heavy weight for contrast against gameplay |
| Font size | 48-64px (relative to 1080p) | Scales with output resolution |
| Max lines | 2 | Prevents subtitle from covering too much of the frame |
| Active word color | `#FFD700` (gold) | Highlights the currently spoken word |
| Inactive word color | `#FFFFFF` (white) | Other words in the current phrase |
| Outline/shadow | 3px black outline | Ensures readability over any background |
| Background | None (transparent) | No pill/box — outline provides contrast |
| Line break rule | Natural phrase boundary | Prevents orphan words on a single line |
| Safe margins | 60px from edges, 80px from bottom | Avoids notches, rounded corners, subtitles overlap |
| Alignment | Center | Centered horizontally, bottom third of frame |

### Color Scheme

The default color scheme works over any gameplay background:

- **Active word:** Gold (`#FFD700`) with 3px black text shadow
- **Inactive words:** White (`#FFFFFF`) with 3px black text shadow
- **Highlighted word:** Scale up to 110% + color transition for emphasis

All colors are configurable through the rendering configuration.

## Animation

Subtitles animate word-by-word to match the speaker's cadence:

1. **Phrase grouping:** Words are grouped into phrases (2-5 words per group) based on natural speech pauses and punctuation
2. **Phrase display:** Each phrase appears as a line, up to 2 lines at a time
3. **Word reveal:** Within each phrase, words reveal one at a time with a smooth opacity transition (150ms ease-in)
4. **Active word highlight:** The currently spoken word is highlighted in gold and slightly scaled up
5. **Phrase transition:** When a new phrase starts, the old phrase fades out (100ms) and the new one fades in (150ms)

### Timing

- Words are revealed exactly at their WhisperX timestamp
- If word timestamps are too close together (< 80ms), the system groups them into a single reveal
- Line breaks occur at natural phrase boundaries (pauses, punctuation, conjunctions)
- If a phrase exceeds the max line length, it's split at the nearest natural boundary

### Easing

| Animation | Duration | Easing |
|---|---|---|
| Word reveal | 150ms | ease-out |
| Word highlight | 100ms | ease-in-out |
| Phrase fade out | 100ms | ease-in |
| Phrase fade in | 150ms | ease-out |
| Scale up (active) | 100ms | ease-out |

## Multi-Language Support

WhisperX supports 99+ languages. The subtitle system handles:

- **Indonesian:** Proper diacritics, standard capitalization
- **English:** Standard formatting
- **Code-switching:** Mixed Indonesian-English is common in gaming content (e.g., "Gua kill dia tadi — that was insane!"). The system preserves the original language mix without forcing a single language
- **Unicode:** Full Unicode support for CJK characters, accented Latin, and special symbols
- **Bidirectional text:** RTL languages are supported but may require additional configuration

Language is auto-detected by WhisperX and passed to the subtitle renderer for font and layout decisions.

## PaddleOCR Integration

PaddleOCR (optional) detects on-screen text in the source video — scoreboards, chat overlays, UI elements, and existing subtitles. This information is used to:

1. **Avoid subtitle overlap** — Ensure generated subtitles don't cover existing on-screen text
2. **Context for highlights** — On-screen text events ("Victory!", "1v5 clutch") provide additional highlight context
3. **Style alignment** — Detect the style of existing subtitles to match or contrast intentionally

PaddleOCR is disabled by default. Enable it by setting `PADDLEOCR_ENABLED=true` in `.env`.

## Configuration

| Parameter | Default | Description |
|---|---|---|
| `subtitle_enabled` | true | Enable subtitle generation |
| `subtitle_style` | animated | Subtitle style (`animated`, `static`, `none`) |
| `subtitle_font` | Inter | Font family for subtitles |
| `subtitle_size` | 56 | Font size in pixels (at 1080p) |
| `subtitle_color` | #FFFFFF | Inactive word color |
| `subtitle_active_color` | #FFD700 | Active word highlight color |
| `subtitle_outline_width` | 3 | Text outline/shadow width in pixels |
| `subtitle_max_lines` | 2 | Maximum subtitle lines |
| `subtitle_bottom_margin` | 80 | Bottom margin in pixels |
| `subtitle_animation_enabled` | true | Enable word-by-word animation |
| `subtitle_language` | auto | Force a specific language |

---

## See Also

- [Transcription Spec](../specs/002-transcription.md)
- [Rendering Details](rendering.md)
- [AI Models](ai-models.md)

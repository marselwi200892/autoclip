# Installation Guide

## Prerequisites

Before installing, ensure your system meets these requirements (see [requirements.md](requirements.md) for full details):

- [ ] **Git** — for cloning the repository
- [ ] **Go 1.25+** — for the backend orchestrator
- [ ] **Python 3.11+** — for AI/ML pipeline workers
- [ ] **Node.js 22 LTS** — for the Remotion renderer
- [ ] **FFmpeg 6.0+** — for audio extraction and encoding
- [ ] **CUDA 12+** (optional, recommended) — for GPU acceleration
- [ ] **NVIDIA GPU with 8+ GB VRAM** (optional, recommended)

## Step 1: Clone the Repository

```bash
git clone https://github.com/your-org/autoclip-ai.git
cd autoclip-ai
```

## Step 2: Python Environment Setup

Create a virtual environment and install Python dependencies:

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python packages
pip install --upgrade pip
pip install -r requirements.txt

# Verify WhisperX model download (will download ~6 GB on first run)
python -c "import whisperx; print('WhisperX ready')"
```

> **Tip:** If you have a GPU, install PyTorch with CUDA support first:
> `pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu124`

## Step 3: Node.js Setup

Install Node dependencies for the Remotion renderer:

```bash
cd renderer
npm install
cd ..

# Verify Remotion is available
npx remotion --version
```

## Step 4: Go Setup

Build the Go backend and verify:

```bash
go mod download
go build ./cmd/autoclip/

# Verify
./autoclip --help
```

## Step 5: Configuration

Copy the environment template and configure your settings:

```bash
cp .env.example .env
```

Edit `.env` with your preferred editor. At minimum, set:

```bash
# Choose your LLM provider (gemini recommended for free tier)
LLM_PROVIDER=gemini

# Set your API key for the chosen provider
GEMINI_API_KEY=your_key_here
```

See [AI Providers](docs/ai-providers.md) for detailed configuration options.

## Step 6: Verify Installation

Run a smoke test with a short test video:

```bash
# Process a 5-minute test video
go run cmd/autoclip/main.go --url "https://youtube.com/watch?v=TEST_VIDEO" \
  --max-duration 30 \
  --output ./output/test-short.mp4
```

If the command completes and produces an MP4 file in `./output/`, your installation is ready.

## Troubleshooting

| Problem | Likely Cause | Solution |
|---|---|---|
| `CUDA out of memory` | WhisperX large-v3 requires ~10 GB VRAM | Use a smaller model: `WHISPER_MODEL=medium` in `.env` |
| `ffmpeg: command not found` | FFmpeg not installed | Install via system package manager: `sudo apt install ffmpeg` (Linux) or `brew install ffmpeg` (macOS) |
| `WhisperX model download failed` | Network issue or disk space | Ensure 10+ GB free disk, check network connectivity, retry |
| `Python version mismatch` | Wrong Python version | Verify with `python3 --version`, install Python 3.11+ |
| `Node version mismatch` | Wrong Node version | Use nvm: `nvm install 22 && nvm use 22` |
| `yt-dlp: Unable to extract video data` | YouTube changed their API | Update yt-dlp: `pip install -U yt-dlp` |
| `LLM API error` | Invalid API key or rate limit | Check your API key in `.env`, verify provider status |
| `Remotion render failed` | Missing dependencies | Run `npx remotion compositions` to verify Remotion setup |

## Optional Components

### GPU Acceleration (Linux)

```bash
# Install CUDA 12.x
wget https://developer.download.nvidia.com/compute/cuda/12.4.0/local_installers/cuda_12.4.0_550.54.14_linux.run
sudo sh cuda_12.4.0_550.54.14_linux.run

# Verify
nvidia-smi
# Expected: CUDA Version: 12.x
```

### Ollama (Fully Local LLM)

```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull a model
ollama pull llama3.2

# Configure .env
# LLM_PROVIDER=ollama
# OLLAMA_MODEL=llama3.2
```

### PaddleOCR (On-Screen Text Detection)

```bash
pip install paddlepaddle-gpu paddleocr
```

PaddleOCR is optional and used only for detecting on-screen text (scoreboards, chat overlays) to provide additional context for highlight ranking.

---

## See Also

- [System Requirements](requirements.md)
- [AI Providers Configuration](docs/ai-providers.md)
- [Open Source Components](docs/open-source.md)
- [Environment Configuration](.env.example)

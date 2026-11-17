package orchestrator

import (
	"context"
	"encoding/json"
	"fmt"
	"log"
	"os"
	"os/exec"
	"path/filepath"
	"strings"

	"github.com/your-org/autoclip-ai/internal/config"
	"github.com/your-org/autoclip-ai/internal/models"
)

// projectRoot is resolved once at startup — the directory containing go.mod.
var projectRoot string

func init() {
	wd, err := os.Getwd()
	if err == nil {
		projectRoot = wd
	}
}

// Pipeline orchestrates the video processing stages.
type Pipeline struct {
	cfg   *config.Config
	jobID string
	dir   string // working directory for this job
}

// New creates a new pipeline instance with a job ID-based working directory.
func New(cfg *config.Config, jobID string) *Pipeline {
	dir := filepath.Join(cfg.WorkDir, jobID)
	return &Pipeline{cfg: cfg, jobID: jobID, dir: dir}
}

// NewWithDir creates a pipeline using an explicit working directory.
func NewWithDir(cfg *config.Config, dir string) *Pipeline {
	return &Pipeline{cfg: cfg, jobID: dir, dir: dir}
}

// Run executes the full pipeline for a given YouTube URL.
func (p *Pipeline) Run(ctx context.Context, url string) (*models.ProcessingResult, error) {
	source := url
	if source == "" {
		source = "local file"
	}
	log.Printf("[pipeline %s] starting job for %s", p.jobID, source)

	if err := os.MkdirAll(p.dir, 0755); err != nil {
		return nil, fmt.Errorf("create work dir: %w", err)
	}

	result := &models.ProcessingResult{
		VideoPath:    filepath.Join(p.dir, "source.mp4"),
		AudioPath:    filepath.Join(p.dir, "source.wav"),
		MetadataPath: filepath.Join(p.dir, "metadata.json"),
		OutputPath:   filepath.Join(p.dir, "output.mp4"),
	}

	// Stage 1: Download (skip if video already exists or no URL — local file)
	if url == "" {
		log.Println("[pipeline] stage 1: download (local file — skipping)")
	} else if _, err := os.Stat(result.VideoPath); err == nil {
		log.Println("[pipeline] stage 1: download (cached — skipping)")
	} else {
		log.Println("[pipeline] stage 1: download")
		if err := p.runPython(ctx, "python/detection/download.py",
			"--url", url,
			"--output", p.dir,
		); err != nil {
			return nil, fmt.Errorf("download failed: %w", err)
		}
	}

	// Stage 2: Audio extraction
	log.Println("[pipeline] stage 2: audio extraction")
	if err := p.extractAudio(ctx, result.VideoPath, result.AudioPath); err != nil {
		return nil, fmt.Errorf("audio extraction failed: %w", err)
	}

	// Transcode to H.264 if needed (AV1 not supported by OpenCV/PySceneDetect)
	transcodedPath := filepath.Join(p.dir, "source_transcoded.mp4")
	if err := p.transcodeIfNeeded(ctx, result.VideoPath, transcodedPath); err != nil {
		log.Printf("[pipeline] warning: transcoding failed (will try original): %v", err)
	}
	analysisVideo := result.VideoPath
	if _, err := os.Stat(transcodedPath); err == nil {
		analysisVideo = transcodedPath
	}

	// Stage 3-6: Parallel analysis
	log.Println("[pipeline] stage 3-6: parallel analysis")
	type analysisResult struct {
		name string
		err  error
	}

	analysisCh := make(chan analysisResult, 4)
	go func() {
		err := p.runPython(ctx, "python/transcription/transcribe.py",
			"--audio", result.AudioPath,
			"--output", filepath.Join(p.dir, "transcript.json"),
			"--model", p.cfg.WhisperModel,
		)
		analysisCh <- analysisResult{"transcription", err}
	}()
	go func() {
		err := p.runPython(ctx, "python/detection/detect_scenes.py",
			"--video", analysisVideo,
			"--output", filepath.Join(p.dir, "scenes.json"),
		)
		analysisCh <- analysisResult{"scene detection", err}
	}()
	go func() {
		err := p.runPython(ctx, "python/detection/detect_facecam.py",
			"--video", analysisVideo,
			"--output", filepath.Join(p.dir, "facecam.json"),
			"--detector", p.cfg.FacecamDetector,
		)
		analysisCh <- analysisResult{"facecam detection", err}
	}()

	for i := 0; i < 3; i++ {
		r := <-analysisCh
		if r.err != nil {
			log.Printf("[pipeline] warning: %s failed: %v", r.name, r.err)
			// Non-fatal: continue with degraded output
		}
	}

	// Stage 7: Highlight ranking
	log.Println("[pipeline] stage 7: highlight ranking")
	clipsPath := filepath.Join(p.dir, "clips.json")
	if err := p.runPython(ctx, "python/ranking/rank_clips.py",
		"--transcript", filepath.Join(p.dir, "transcript.json"),
		"--scenes", filepath.Join(p.dir, "scenes.json"),
		"--facecam", filepath.Join(p.dir, "facecam.json"),
		"--output", clipsPath,
		"--provider", p.cfg.LLMProvider,
		"--min-clip", fmt.Sprintf("%d", p.cfg.MinClipLength),
		"--max-clip", fmt.Sprintf("%d", p.cfg.MaxClipLength),
	); err != nil {
		return nil, fmt.Errorf("highlight ranking failed: %w", err)
	}

	// Stage 8: Render & encode
	log.Println("[pipeline] stage 8: render")
	if err := p.render(ctx, clipsPath, result); err != nil {
		return nil, fmt.Errorf("render failed: %w", err)
	}

	log.Printf("[pipeline %s] complete: %s", p.jobID, result.OutputPath)
	return result, nil
}

func (p *Pipeline) extractAudio(ctx context.Context, videoPath, audioPath string) error {
	cmd := exec.CommandContext(ctx, "ffmpeg",
		"-i", videoPath,
		"-vn",
		"-acodec", "pcm_s16le",
		"-ar", "16000",
		"-ac", "1",
		"-y",
		audioPath,
	)
	cmd.Stdout = os.Stdout
	cmd.Stderr = os.Stderr
	return cmd.Run()
}

func copyFile(src, dst string) error {
	data, err := os.ReadFile(src)
	if err != nil {
		return err
	}
	return os.WriteFile(dst, data, 0644)
}

func (p *Pipeline) render(ctx context.Context, clipsPath string, result *models.ProcessingResult) error {
	// Copy source video to Remotion's public/ directory for local access
	publicDir := filepath.Join(projectRoot, "renderer", "public")
	os.MkdirAll(publicDir, 0755)
	publicVideo := filepath.Join(publicDir, "source.mp4")
	if err := copyFile(result.VideoPath, publicVideo); err != nil {
		return fmt.Errorf("copy video to public dir: %w", err)
	}
	cmd := exec.CommandContext(ctx, "npx",
		"remotion", "render",
		filepath.Join(projectRoot, "renderer", "src", "Root.tsx"),
		"ShortComposition",
		result.OutputPath,
		"--props", fmt.Sprintf(`{"clips":"%s","video":"source.mp4","facecam":"%s","transcript":"%s"}`,
			clipsPath,
			filepath.Join(p.dir, "facecam.json"),
			filepath.Join(p.dir, "transcript.json"),
		),
	)
	cmd.Dir = filepath.Join(projectRoot, "renderer")
	cmd.Stdout = os.Stdout
	cmd.Stderr = os.Stderr
	return cmd.Run()
}

// transcodeIfNeeded converts video to H.264 if the codec isn't supported by OpenCV.
func (p *Pipeline) transcodeIfNeeded(ctx context.Context, src, dst string) error {
	// Check if source exists and is playable
	if _, err := os.Stat(src); err != nil {
		return err
	}
	// Check if already transcoded
	if _, err := os.Stat(dst); err == nil {
		return nil
	}
	// Probe codec
	probe := exec.CommandContext(ctx, "ffprobe", "-v", "error",
		"-select_streams", "v:0",
		"-show_entries", "stream=codec_name",
		"-of", "csv=p=0",
		src,
	)
	out, err := probe.Output()
	if err != nil {
		return fmt.Errorf("probe failed: %w", err)
	}
	codec := strings.TrimSpace(string(out))
	supported := map[string]bool{"h264": true, "h265": true, "hevc": true, "mpeg4": true}
	if supported[codec] {
		return nil // already a supported codec
	}
	log.Printf("[pipeline] transcoding %s (%s) to H.264...", src, codec)
	// Try NVENC first, fallback to libx264 if it fails
	encoder := "libx264"
	hasNVENC := false
	if _, err := exec.LookPath("ffmpeg"); err == nil {
		check := exec.CommandContext(ctx, "ffmpeg", "-encoders")
		encOut, _ := check.Output()
		if strings.Contains(string(encOut), "h264_nvenc") {
			hasNVENC = true
			encoder = "h264_nvenc"
		}
	}
	cmd := exec.CommandContext(ctx, "ffmpeg",
		"-i", src,
		"-c:v", encoder,
		"-preset", "p4",
		"-cq", "23",
		"-c:a", "copy",
		"-y", dst,
	)
	cmd.Stdout = os.Stdout
	cmd.Stderr = os.Stderr
	var tErr error
	tErr = cmd.Run()
	if tErr != nil && hasNVENC {
		log.Printf("[pipeline] NVENC failed, falling back to libx264")
		cmd2 := exec.CommandContext(ctx, "ffmpeg",
			"-i", src,
			"-c:v", "libx264",
			"-preset", "fast",
			"-crf", "23",
			"-c:a", "copy",
			"-y", dst,
		)
		cmd2.Stdout = os.Stdout
		cmd2.Stderr = os.Stderr
		return cmd2.Run()
	}
	return tErr
}

func (p *Pipeline) runPython(ctx context.Context, script string, args ...string) error {
	fullPath := filepath.Join(projectRoot, script)
	cmd := exec.CommandContext(ctx, "python3", append([]string{fullPath}, args...)...)
	cmd.Stdout = os.Stdout
	cmd.Stderr = os.Stderr
	return cmd.Run()
}

// loadJSON reads a JSON file into the given interface.
func loadJSON(path string, v interface{}) error {
	f, err := os.Open(path)
	if err != nil {
		return err
	}
	defer f.Close()
	return json.NewDecoder(f).Decode(v)
}

// saveJSON writes an interface as a JSON file.
func saveJSON(path string, v interface{}) error {
	f, err := os.Create(path)
	if err != nil {
		return err
	}
	defer f.Close()
	return json.NewEncoder(f).Encode(v)
}

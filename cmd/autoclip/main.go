package main

import (
	"context"
	"fmt"
	"log"
	"os"
	"os/signal"
	"path/filepath"
	"syscall"

	"github.com/spf13/cobra"
	"github.com/your-org/autoclip-ai/internal/config"
	"github.com/your-org/autoclip-ai/internal/orchestrator"
)

var (
	url         string
	videoPath   string
	outputPath  string
	maxDuration int
	cfgFile     string
	jobDir      string
)

func main() {
	rootCmd := &cobra.Command{
		Use:   "autoclip",
		Short: "Convert long gaming videos into viral vertical shorts",
		Long: `AutoClip AI processes a video (local file or YouTube URL),
detects highlights, adds animated subtitles, and produces a
platform-optimized 1080x1920 short.

Examples:
  autoclip --url "https://youtube.com/watch?v=EXAMPLE"
  autoclip --video ./my-recording.mp4`,
		RunE: run,
	}

	rootCmd.Flags().StringVarP(&url, "url", "u", "", "YouTube video URL")
	rootCmd.Flags().StringVarP(&videoPath, "video", "f", "", "Local video file path")
	rootCmd.Flags().StringVarP(&outputPath, "output", "o", "", "Output file path")
	rootCmd.Flags().IntVarP(&maxDuration, "max-duration", "d", 30, "Maximum output duration in seconds")
	rootCmd.Flags().StringVar(&cfgFile, "config", "", "Path to config file")
	rootCmd.Flags().StringVar(&jobDir, "dir", "", "Working directory (resumes from cache if source.mp4 exists)")

	rootCmd.MarkFlagsOneRequired("url", "video")

	if err := rootCmd.Execute(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

func run(cmd *cobra.Command, args []string) error {
	// Load configuration
	cfg, err := config.Load()
	if err != nil {
		return fmt.Errorf("load config: %w", err)
	}

	// CLI flags override config
	if maxDuration > 0 {
		cfg.OutputDuration = maxDuration
	}

	// Context with signal handling
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()

	sigCh := make(chan os.Signal, 1)
	signal.Notify(sigCh, syscall.SIGINT, syscall.SIGTERM)
	go func() {
		<-sigCh
		log.Println("interrupt received, shutting down...")
		cancel()
	}()

	// If local video provided, copy it into the working directory as source.mp4
	if videoPath != "" {
		if jobDir == "" {
			jobDir = filepath.Join(cfg.WorkDir, fmt.Sprintf("job-%d", os.Getpid()))
			os.MkdirAll(jobDir, 0755)
		}
		srcDest := filepath.Join(jobDir, "source.mp4")
		if err := copyFile(videoPath, srcDest); err != nil {
			return fmt.Errorf("copy video: %w", err)
		}
		log.Printf("local video copied to %s", srcDest)
	}

	// Run pipeline
	var pipeline *orchestrator.Pipeline
	if jobDir != "" {
		pipeline = orchestrator.NewWithDir(cfg, jobDir)
	} else {
		jobID := fmt.Sprintf("job-%d", os.Getpid())
		pipeline = orchestrator.New(cfg, jobID)
	}

	result, err := pipeline.Run(ctx, url)
	if err != nil {
		return fmt.Errorf("pipeline failed: %w", err)
	}

	// Copy output if custom path specified
	outputFile := result.OutputPath
	if outputPath != "" {
		if err := copyFile(result.OutputPath, outputPath); err != nil {
			return fmt.Errorf("copy output: %w", err)
		}
		outputFile = outputPath
	}

	log.Printf("output: %s", outputFile)
	return nil
}

func copyFile(src, dst string) error {
	data, err := os.ReadFile(src)
	if err != nil {
		return err
	}
	return os.WriteFile(dst, data, 0644)
}

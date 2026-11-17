package config

import (
	"fmt"
	"os"
	"strconv"

	"github.com/joho/godotenv"
)

// Config holds all application configuration loaded from environment.
type Config struct {
	// LLM Provider
	LLMProvider      string
	LLMTemperature   float64
	LLMMaxTokens     int
	GeminiAPIKey     string
	OpenAIAPIKey     string
	AnthropicAPIKey  string
	DeepSeekAPIKey   string
	OpenRouterAPIKey string
	Api88APIKey      string
	Api88BaseURL     string
	Api88Model       string

	// Ollama
	OllamaHost  string
	OllamaModel string

	// WhisperX
	WhisperModel     string
	WhisperLanguage  string
	WhisperCompute   string
	WhisperBatchSize int
	WhisperDiarize   bool

	// Pipeline
	OutputDuration       int
	MinClipLength        int
	MaxClipLength        int
	ClipsPerVideo        int
	HighlightSensitivity float64
	FacecamRatio         float64
	FacecamDetector      string

	// Rendering
	OutputCodec     string
	OutputFPS       int
	VideoBitrate    string
	AudioBitrate    string
	EncodingPreset  string
	HardwareEncoder string
	SubtitleStyle   string
	TransitionStyle string

	// Paths
	OutputDir string
	WorkDir   string

	// Platform
	PlatformTarget string
}

// Load reads configuration from .env and environment variables.
func Load() (*Config, error) {
	// Try loading .env, but don't fail if it doesn't exist
	_ = godotenv.Load()

	cfg := &Config{
		// Defaults
		LLMProvider:          getEnv("LLM_PROVIDER", "gemini"),
		LLMTemperature:       getEnvFloat("LLM_TEMPERATURE", 0.3),
		LLMMaxTokens:         getEnvInt("LLM_MAX_TOKENS", 1024),
		GeminiAPIKey:         os.Getenv("GEMINI_API_KEY"),
		OpenAIAPIKey:         os.Getenv("OPENAI_API_KEY"),
		AnthropicAPIKey:      os.Getenv("ANTHROPIC_API_KEY"),
		DeepSeekAPIKey:       os.Getenv("DEEPSEEK_API_KEY"),
		OpenRouterAPIKey:     os.Getenv("OPENROUTER_API_KEY"),
		Api88APIKey:          os.Getenv("API88_API_KEY"),
			Api88BaseURL:         getEnv("API88_BASE_URL", "https://api.api88.com/v1"),
			Api88Model:           getEnv("API88_MODEL", "gpt-4o-mini"),
		OllamaHost:           getEnv("OLLAMA_HOST", "http://localhost:11434"),
		OllamaModel:          getEnv("OLLAMA_MODEL", "llama3.2"),
		WhisperModel:         getEnv("WHISPER_MODEL", "large-v3"),
		WhisperLanguage:      getEnv("WHISPER_LANGUAGE", "auto"),
		WhisperCompute:       getEnv("WHISPER_COMPUTE_TYPE", "float16"),
		WhisperBatchSize:     getEnvInt("WHISPER_BATCH_SIZE", 16),
		WhisperDiarize:       getEnvBool("WHISPER_DIARIZE", false),
		OutputDuration:       getEnvInt("OUTPUT_DURATION", 30),
		MinClipLength:        getEnvInt("MIN_CLIP_LENGTH", 8),
		MaxClipLength:        getEnvInt("MAX_CLIP_LENGTH", 15),
		ClipsPerVideo:        getEnvInt("CLIPS_PER_VIDEO", 3),
		HighlightSensitivity: getEnvFloat("HIGHLIGHT_SENSITIVITY", 0.7),
		FacecamRatio:         getEnvFloat("FACECAM_RATIO", 0.4),
		FacecamDetector:      getEnv("FACECAM_DETECTOR", "mediapipe"),
		OutputCodec:          getEnv("OUTPUT_CODEC", "h264"),
		OutputFPS:            getEnvInt("OUTPUT_FPS", 0), // 0 = match source
		VideoBitrate:         getEnv("VIDEO_BITRATE", "12M"),
		AudioBitrate:         getEnv("AUDIO_BITRATE", "192k"),
		EncodingPreset:       getEnv("ENCODING_PRESET", "medium"),
		HardwareEncoder:      getEnv("HARDWARE_ENCODER", "auto"),
		SubtitleStyle:        getEnv("SUBTITLE_STYLE", "animated"),
		TransitionStyle:      getEnv("TRANSITION_STYLE", "crossfade"),
		OutputDir:            getEnv("OUTPUT_DIR", "./output"),
		WorkDir:              getEnv("WORK_DIR", "/tmp/autoclip"),
		PlatformTarget:       getEnv("PLATFORM_TARGET", "auto"),
	}

	if err := cfg.validate(); err != nil {
		return nil, fmt.Errorf("config validation: %w", err)
	}

	return cfg, nil
}

func (c *Config) validate() error {
	validProviders := map[string]bool{
		"gemini": true, "openai": true, "anthropic": true,
		"deepseek": true, "openrouter": true, "ollama": true, "api88": true,
	}
	if !validProviders[c.LLMProvider] {
		return fmt.Errorf("invalid LLM_PROVIDER: %q", c.LLMProvider)
	}

	validModels := map[string]bool{
		"large-v3": true, "medium": true, "small": true, "base": true, "tiny": true,
	}
	if !validModels[c.WhisperModel] {
		return fmt.Errorf("invalid WHISPER_MODEL: %q", c.WhisperModel)
	}

	return nil
}

func getEnv(key, fallback string) string {
	if val := os.Getenv(key); val != "" {
		return val
	}
	return fallback
}

func getEnvInt(key string, fallback int) int {
	if val := os.Getenv(key); val != "" {
		if i, err := strconv.Atoi(val); err == nil {
			return i
		}
	}
	return fallback
}

func getEnvFloat(key string, fallback float64) float64 {
	if val := os.Getenv(key); val != "" {
		if f, err := strconv.ParseFloat(val, 64); err == nil {
			return f
		}
	}
	return fallback
}

func getEnvBool(key string, fallback bool) bool {
	if val := os.Getenv(key); val != "" {
		if b, err := strconv.ParseBool(val); err == nil {
			return b
		}
	}
	return fallback
}

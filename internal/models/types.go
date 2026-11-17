package models

// Job represents a single video processing job.
type Job struct {
	ID        string `json:"id"`
	URL       string `json:"url"`
	Status    string `json:"status"` // pending, running, completed, failed
	CreatedAt string `json:"created_at"`
	OutputDir string `json:"output_dir"`
	Config    Config `json:"config"`
}

// Config holds all pipeline configuration.
type Config struct {
	OutputDuration     int     `yaml:"output_duration" json:"output_duration"`         // seconds
	MinClipLength      int     `yaml:"min_clip_length" json:"min_clip_length"`          // seconds
	MaxClipLength      int     `yaml:"max_clip_length" json:"max_clip_length"`          // seconds
	ClipsPerVideo      int     `yaml:"clips_per_video" json:"clips_per_video"`
	HighlightSensitivity float64 `yaml:"highlight_sensitivity" json:"highlight_sensitivity"`
	FacecamRatio       float64 `yaml:"facecam_ratio" json:"facecam_ratio"`
	LLMProvider        string  `yaml:"llm_provider" json:"llm_provider"`
	WhisperModel       string  `yaml:"whisper_model" json:"whisper_model"`
	OutputResolution   string  `yaml:"output_resolution" json:"output_resolution"`
	Codec              string  `yaml:"codec" json:"codec"`
	VideoBitrate       string  `yaml:"video_bitrate" json:"video_bitrate"`
	EncodingPreset     string  `yaml:"encoding_preset" json:"encoding_preset"`
	SubtitleStyle      string  `yaml:"subtitle_style" json:"subtitle_style"`
}

// VideoMetadata from the download stage.
type VideoMetadata struct {
	Title       string    `json:"title"`
	Description string    `json:"description"`
	Duration    float64   `json:"duration"` // seconds
	Resolution  string    `json:"resolution"`
	FPS         float64   `json:"fps"`
	UploadDate  string    `json:"upload_date"`
	Uploader    string    `json:"uploader"`
	Chapters    []Chapter `json:"chapters,omitempty"`
}

// Chapter represents a video chapter.
type Chapter struct {
	Title     string  `json:"title"`
	StartTime float64 `json:"start_time"`
	EndTime   float64 `json:"end_time"`
}

// Transcript from the WhisperX stage.
type Transcript struct {
	Language string    `json:"language"`
	Duration float64   `json:"duration"`
	Segments []Segment `json:"segments"`
}

// Segment is a transcribed segment with speaker label.
type Segment struct {
	Start   float64 `json:"start"`
	End     float64 `json:"end"`
	Text    string  `json:"text"`
	Speaker string  `json:"speaker,omitempty"`
	Words   []Word  `json:"words"`
}

// Word is a single transcribed word with timestamp.
type Word struct {
	Word        string  `json:"word"`
	Start       float64 `json:"start"`
	End         float64 `json:"end"`
	Probability float64 `json:"probability"`
}

// Scene from PySceneDetect.
type Scene struct {
	Index     int     `json:"index"`
	StartTime float64 `json:"start_time"`
	EndTime   float64 `json:"end_time"`
}

// FacecamRegion defines the facecam bounding box.
type FacecamRegion struct {
	StartTime  float64 `json:"start_time"`
	EndTime    float64 `json:"end_time"`
	X          int     `json:"x"`
	Y          int     `json:"y"`
	Width      int     `json:"width"`
	Height     int     `json:"height"`
	Confidence float64 `json:"confidence"`
}

// CandidateClip is a potential highlight clip before scoring.
type CandidateClip struct {
	ID             int     `json:"id"`
	Start          float64 `json:"start"`
	End            float64 `json:"end"`
	Transcript     string  `json:"transcript"`
	AudioEnergy    float64 `json:"audio_energy"`
	FacecamActive  bool    `json:"facecam_active"`
	LaughterScore  float64 `json:"laughter_score"`
	ScreamScore    float64 `json:"scream_score"`
	SceneChanges   int     `json:"scene_changes"`
	ContextBefore  string  `json:"context_before"`
	ContextAfter   string  `json:"context_after"`
}

// ScoredClip is a highlight clip with LLM score.
type ScoredClip struct {
	Rank     int     `json:"rank"`
	Score    float64 `json:"score"`
	Start    float64 `json:"start"`
	End      float64 `json:"end"`
	Duration float64 `json:"duration"`
	Reason   string  `json:"reason"`
	Signals  Signals `json:"signals"`
}

// Signals holds the detection signal scores for a clip.
type Signals struct {
	TranscriptScore float64 `json:"transcript_score"`
	AudioEnergy     float64 `json:"audio_energy"`
	FacecamActive   bool    `json:"facecam_active"`
	LaughterScore   float64 `json:"laughter_score"`
	ScreamScore     float64 `json:"scream_score"`
	SceneChanges    int     `json:"scene_changes"`
}

// ClipManifest is the output of the highlight engine, consumed by the renderer.
type ClipManifest struct {
	Clips          []ScoredClip `json:"clips"`
	TotalCandidates int         `json:"total_candidates"`
	TotalSelected   int         `json:"total_selected"`
	LLMProvider    string       `json:"llm_provider"`
}

// ProcessingResult holds all artifacts produced by the pipeline.
type ProcessingResult struct {
	VideoPath     string          `json:"video_path"`
	AudioPath     string          `json:"audio_path"`
	MetadataPath  string          `json:"metadata_path"`
	Transcript    *Transcript     `json:"transcript,omitempty"`
	Scenes        []Scene         `json:"scenes,omitempty"`
	FacecamRegions []FacecamRegion `json:"facecam_regions,omitempty"`
	ClipManifest  *ClipManifest   `json:"clip_manifest,omitempty"`
	OutputPath    string          `json:"output_path"`
}
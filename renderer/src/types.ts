export interface ClipManifest {
  clips: ScoredClip[];
  totalCandidates: number;
  totalSelected: number;
  llmProvider: string;
}

export interface ScoredClip {
  rank: number;
  score: number;
  start: number;
  end: number;
  duration: number;
  reason: string;
  signals: Signals;
}

export interface Signals {
  transcriptScore: number;
  audioEnergy: number;
  facecamActive: boolean;
  laughterScore: number;
  screamScore: number;
  sceneChanges: number;
}

export interface FacecamData {
  detectionMethod: string;
  hasFacecam: boolean;
  facecamConfidence: number;
  regions: FacecamRegion[];
}

export interface FacecamRegion {
  startTime: number;
  endTime: number;
  x: number;
  y: number;
  width: number;
  height: number;
  confidence: number;
}

export interface Word {
  word: string;
  start: number;
  end: number;
  probability: number;
}

export interface Segment {
  start: number;
  end: number;
  text: string;
  speaker?: string;
  words: Word[];
}

export interface Transcript {
  language: string;
  duration: number;
  segments: Segment[];
}

export interface RenderInput {
  clips: string;
  video: string;
  facecam: string;
  transcript: string;
}

export interface SubtitleWord {
  text: string;
  start: number;
  end: number;
  isActive: boolean;
}

export interface LayoutConfig {
  facecamRatio: number;
  subtitleBottomMargin: number;
  subtitleFontSize: number;
  transitionDuration: number;
}
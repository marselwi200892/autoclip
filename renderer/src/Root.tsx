import React from 'react';
import { Composition, registerRoot } from 'remotion';
import { ShortComposition } from './compositions/ShortComposition';
import type { RenderInput } from './types';

// Default input data for preview mode
const defaultInput: RenderInput = {
  clips: JSON.stringify({
    clips: [
      { rank: 1, score: 0.92, start: 0, end: 10, duration: 10,
        reason: "Opening", signals: { transcriptScore: 0.8, audioEnergy: 0.9,
          facecamActive: true, laughterScore: 0.5, screamScore: 0, sceneChanges: 1 } },
    ],
    totalCandidates: 1, totalSelected: 1, llmProvider: "gemini",
  }),
  video: "/input/source.mp4",
  facecam: JSON.stringify({
    detectionMethod: "mediapipe", hasFacecam: true, facecamConfidence: 0.9,
    regions: [{ startTime: 0, endTime: 10, x: 1600, y: 50, width: 480, height: 480, confidence: 0.95 }],
  }),
  transcript: JSON.stringify({
    language: "id", duration: 10,
    segments: [{
      start: 0, end: 4.5, text: "Halo semuanya!",
      speaker: "SPEAKER_00",
      words: [
        { word: "Halo", start: 0, end: 0.5, probability: 0.98 },
        { word: "semuanya!", start: 0.6, end: 4.5, probability: 0.97 },
      ],
    }],
  }),
};

/**
 * Root composition — defines the Remotion project entry point.
 */
const Root: React.FC = () => {
  return (
    <>
      <Composition
        id="ShortComposition"
        component={ShortComposition}
        durationInFrames={30 * 30} // 30 seconds at 30fps
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ inputData: defaultInput }}
      />
    </>
  );
};

registerRoot(Root);
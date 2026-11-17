import { useMemo } from 'react';
import type { ScoredClip, Transcript, SubtitleWord } from '../types';

/**
 * Calculates the total duration of the composition in frames.
 */
export function useTotalDuration(
  clips: ScoredClip[],
  fps: number,
  transitionDuration: number,
): number {
  return useMemo(() => {
    if (clips.length === 0) return 0;
    const totalClipDuration = clips.reduce((sum, c) => sum + c.duration, 0);
    const overlap = (clips.length - 1) * (transitionDuration / 1000);
    return Math.ceil((totalClipDuration - overlap) * fps);
  }, [clips, fps, transitionDuration]);
}

/**
 * Maps a global frame number to the active clip index and local time.
 */
export function getClipAtFrame(
  frame: number,
  clips: ScoredClip[],
  fps: number,
  transitionDuration: number,
): { clip: ScoredClip; localTime: number; clipIndex: number } | null {
  let accumulatedFrames = 0;
  const overlapFrames = Math.ceil((transitionDuration / 1000) * fps);

  for (let i = 0; i < clips.length; i++) {
    const clip = clips[i];
    const clipFrames = Math.ceil(clip.duration * fps);
    const startFrame = accumulatedFrames;
    const endFrame = startFrame + clipFrames;

    if (frame >= startFrame && frame < endFrame) {
      const localFrame = frame - startFrame;
      return {
        clip,
        localTime: localFrame / fps + clip.start,
        clipIndex: i,
      };
    }

    accumulatedFrames += clipFrames - (i < clips.length - 1 ? overlapFrames : 0);
  }

  return null;
}

/**
 * Gets the active subtitle words for a given time in the transcript.
 */
export function getActiveWords(
  time: number,
  transcript: Transcript | null,
): SubtitleWord[] {
  if (!transcript) return [];

  const activeWords: SubtitleWord[] = [];
  for (const segment of transcript.segments) {
    if (time >= segment.start && time <= segment.end) {
      for (const word of segment.words) {
        activeWords.push({
          text: word.word,
          start: word.start,
          end: word.end,
          isActive: time >= word.start && time <= word.end,
        });
      }
    }
  }

  return activeWords;
}

/**
 * Gets the facecam region for a given time.
 */
export function getFacecamRegion(
  time: number,
  regions: { startTime: number; endTime: number; x: number; y: number; width: number; height: number }[],
): { x: number; y: number; width: number; height: number } | null {
  for (const region of regions) {
    if (time >= region.startTime && time <= region.endTime) {
      return { x: region.x, y: region.y, width: region.width, height: region.height };
    }
  }
  return null;
}
import React, { useMemo } from 'react';
import { Sequence, useVideoConfig } from 'remotion';
import type { ScoredClip, FacecamData, Transcript, RenderInput } from '../types';
import { GameplayLayer } from '../components/GameplayLayer';
import { FacecamLayer } from '../components/FacecamLayer';
import { SubtitleLayer } from '../components/SubtitleLayer';
import { useTotalDuration } from '../hooks/useTimeline';

interface ShortCompositionProps {
  inputData: RenderInput;
}

/**
 * Main short composition — assembles all clips into a vertical 9:16 video.
 *
 * Each clip is rendered as a Sequence with gameplay, optional facecam,
 * and animated subtitles. Transitions are applied between clips.
 */
export const ShortComposition: React.FC<ShortCompositionProps> = ({ inputData }) => {
  const { fps } = useVideoConfig();
  const transitionDuration = 300; // ms

  // Parse input data
  const clips: ScoredClip[] = useMemo(() => {
    try { return JSON.parse(inputData.clips).clips || []; }
    catch { return []; }
  }, [inputData.clips]);

  const facecamData: FacecamData | null = useMemo(() => {
    try { return JSON.parse(inputData.facecam); }
    catch { return null; }
  }, [inputData.facecam]);

  const transcript: Transcript | null = useMemo(() => {
    try { return JSON.parse(inputData.transcript); }
    catch { return null; }
  }, [inputData.transcript]);

  const totalDuration = useTotalDuration(clips, fps, transitionDuration);

  if (clips.length === 0) {
    return (
      <div style={{
        width: 1080, height: 1920,
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        backgroundColor: '#000', color: '#fff',
        fontSize: 32, fontFamily: 'sans-serif',
      }}>
        No clips to render
      </div>
    );
  }

  return (
    <div style={{
      width: 1080,
      height: 1920,
      backgroundColor: '#000',
      position: 'relative',
      overflow: 'hidden',
    }}>
      {clips.map((clip, index) => {
        const clipDurationFrames = Math.ceil(clip.duration * fps);
        const overlapFrames = Math.ceil((transitionDuration / 1000) * fps);
        const fromFrame = index === 0
          ? 0
          : index * clipDurationFrames - index * overlapFrames;

        return (
          <Sequence
            key={index}
            fromInFrames={fromFrame}
            durationInFrames={clipDurationFrames}
          >
            <GameplayLayer
              src={inputData.video}
              start={clip.start}
              end={clip.end}
            />

            {facecamData?.hasFacecam && (
              <FacecamLayer
                src={inputData.video}
                regions={facecamData.regions}
                clipStart={clip.start}
                clipEnd={clip.end}
                displayRatio={0.4}
                fps={fps}
              />
            )}

            <SubtitleLayer
              transcript={transcript}
              clipStart={clip.start}
              clipEnd={clip.end}
            />
          </Sequence>
        );
      })}
    </div>
  );
};
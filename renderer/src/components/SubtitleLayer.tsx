import React, { useMemo } from 'react';
import { useCurrentFrame, interpolate, spring, useVideoConfig } from 'remotion';
import type { Transcript, SubtitleWord } from '../types';
import { getActiveWords } from '../hooks/useTimeline';

interface SubtitleLayerProps {
  transcript: Transcript | null;
  clipStart: number;
  clipEnd: number;
}

const SUBTITLE_COLOR = '#FFFFFF';
const ACTIVE_COLOR = '#FFD700';
const OUTLINE_WIDTH = 3;
const FONT_SIZE = 56;
const BOTTOM_MARGIN = 80;

/**
 * Renders animated word-by-word subtitles.
 *
 * Words appear one at a time with the active word highlighted in gold.
 * Up to 2 lines are shown at once, breaking at natural phrase boundaries.
 */
export const SubtitleLayer: React.FC<SubtitleLayerProps> = ({
  transcript,
  clipStart,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentTime = clipStart + frame / fps;

  const words = useMemo(
    () => getActiveWords(currentTime, transcript),
    [currentTime, transcript],
  );

  if (words.length === 0) return null;

  // Split into lines (max 2 lines, break at natural boundaries)
  const line1 = words.slice(0, Math.ceil(words.length / 2));
  const line2 = words.slice(Math.ceil(words.length / 2));

  const renderWord = (word: SubtitleWord, index: number) => {
    const wordSpring = spring({
      frame: Math.max(0, Math.round((word.start - currentTime + 0.3) * fps)),
      fps,
      config: { damping: 20, mass: 0.5 },
    });

    const opacity = interpolate(wordSpring, [0, 1], [0, 1]);
    const scale = word.isActive ? 1.1 : 1.0;

    return (
      <span
        key={index}
        style={{
          fontSize: FONT_SIZE,
          fontWeight: 700,
          fontFamily: 'Inter, system-ui, sans-serif',
          color: word.isActive ? ACTIVE_COLOR : SUBTITLE_COLOR,
          textShadow: `${OUTLINE_WIDTH}px ${OUTLINE_WIDTH}px 0 #000,
                       -${OUTLINE_WIDTH}px -${OUTLINE_WIDTH}px 0 #000,
                       ${OUTLINE_WIDTH}px -${OUTLINE_WIDTH}px 0 #000,
                       -${OUTLINE_WIDTH}px ${OUTLINE_WIDTH}px 0 #000`,
          opacity,
          transform: `scale(${scale})`,
          transition: 'transform 100ms ease-out, color 100ms ease-in-out',
          display: 'inline-block',
          marginRight: 8,
          whiteSpace: 'nowrap',
        }}
      >
        {word.text}
      </span>
    );
  };

  return (
    <div
      style={{
        position: 'absolute',
        bottom: BOTTOM_MARGIN,
        left: 60,
        right: 60,
        textAlign: 'center',
        pointerEvents: 'none',
      }}
    >
      {line1.length > 0 && (
        <div style={{ marginBottom: 8 }}>
          {line1.map((w, i) => renderWord(w, i))}
        </div>
      )}
      {line2.length > 0 && (
        <div>{line2.map((w, i) => renderWord(w, i + line1.length))}</div>
      )}
    </div>
  );
};
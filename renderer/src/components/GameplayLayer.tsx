import React from 'react';
import { Sequence, useCurrentFrame, interpolate } from 'remotion';

interface GameplayLayerProps {
  src: string;
  start: number;
  end: number;
}

/**
 * Renders the gameplay background — a colored background with time indicator.
 * Actual video rendering will be added when a playable source is available.
 */
export const GameplayLayer: React.FC<GameplayLayerProps> = ({ start, end }) => {
  const frame = useCurrentFrame();
  const duration = end - start;

  // Animate background color through frames
  const hue = interpolate(frame, [0, Math.ceil(duration * 30)], [240, 0], {
    extrapolateRight: 'clamp',
  });

  return (
    <div
      style={{
        position: 'absolute',
        top: 0,
        left: 0,
        width: '100%',
        height: '100%',
        backgroundColor: `hsl(${hue}, 70%, 20%)`,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        color: '#fff',
        fontSize: 32,
        fontFamily: 'sans-serif',
      }}
    >
      <Sequence fromInFrames={0} durationInFrames={Math.ceil(duration * 30)}>
        <div style={{ textAlign: 'center' }}>
          <div>AutoClip AI</div>
          <div style={{ fontSize: 24, marginTop: 16, opacity: 0.7 }}>
            {start.toFixed(1)}s - {end.toFixed(1)}s
          </div>
        </div>
      </Sequence>
    </div>
  );
};
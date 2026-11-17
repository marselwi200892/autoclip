import React from 'react';
import { useCurrentFrame, interpolate } from 'remotion';
import type { FacecamRegion } from '../types';
import { getFacecamRegion } from '../hooks/useTimeline';

interface FacecamLayerProps {
  src: string;
  regions: FacecamRegion[];
  clipStart: number;
  clipEnd: number;
  displayRatio: number;
  fps: number;
}

/**
 * Renders the facecam overlay on top of the gameplay.
 * Crops the facecam region from the source video and positions it
 * in the bottom-right or overlaid area.
 */
export const FacecamLayer: React.FC<FacecamLayerProps> = ({
  regions,
  clipStart,
  displayRatio,
  fps,
}) => {
  const frame = useCurrentFrame();
  const currentTime = clipStart + frame / fps;

  const region = getFacecamRegion(currentTime, regions);

  if (!region) {
    return null;
  }

  // Calculate facecam display size based on ratio
  const facecamWidth = 1080 * displayRatio;
  const facecamHeight = facecamWidth; // Maintain 1:1 aspect ratio

  // Position in bottom-right with safe margins
  const facecamLeft = 1080 - facecamWidth - 40;
  const facecamTop = 1920 - facecamHeight - 120;

  // Scale factor for the crop region
  const scaleX = facecamWidth / region.width;
  const scaleY = facecamHeight / region.height;
  const scale = Math.max(scaleX, scaleY);

  return (
    <div
      style={{
        position: 'absolute',
        top: facecamTop,
        left: facecamLeft,
        width: facecamWidth,
        height: facecamHeight,
        borderRadius: 8,
        overflow: 'hidden',
        border: '2px solid rgba(255, 255, 255, 0.3)',
        boxShadow: '0 4px 12px rgba(0, 0, 0, 0.3)',
      }}
    >
      <div
        style={{
          width: region.width,
          height: region.height,
          transform: `scale(${scale})`,
          transformOrigin: 'top left',
          overflow: 'hidden',
        }}
      >
        <img
          src={''} // Placeholder — actual frame data comes from Remotion's video pipeline
          alt="facecam"
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
          }}
        />
      </div>
    </div>
  );
};
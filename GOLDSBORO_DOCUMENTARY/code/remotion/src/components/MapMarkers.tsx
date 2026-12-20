import React from 'react';
import {C} from '../lib';

type Pt = {x: number; y: number};

/**
 * Crash-area marker drawn over the MapSvg plate (Scenes 4 and 8):
 * a pulsing ring and a dot at Faro. No text labels.
 */
export const MapMarkers: React.FC<{fS: Pt; rings: number}> = ({fS, rings}) => (
  <div style={{position: 'absolute', left: fS.x, top: fS.y, width: 0, height: 0}}>
    <div
      style={{
        position: 'absolute',
        left: -(14 + 62 * rings),
        top: -(14 + 62 * rings),
        width: 28 + 124 * rings,
        height: 28 + 124 * rings,
        borderRadius: '50%',
        border: '1.5px solid rgba(242,194,124,0.9)',
        opacity: 1 - rings,
      }}
    />
    <div
      style={{
        position: 'absolute',
        left: -22,
        top: -22,
        width: 44,
        height: 44,
        borderRadius: '50%',
        border: '1.5px solid rgba(242,194,124,0.45)',
      }}
    />
    <div
      style={{
        position: 'absolute',
        left: -7,
        top: -7,
        width: 14,
        height: 14,
        borderRadius: '50%',
        backgroundColor: C.amberBright,
        boxShadow: '0 0 0 4px rgba(242,194,124,0.22)',
      }}
    />
  </div>
);

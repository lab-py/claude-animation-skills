import React from 'react';
import {C} from '../lib';

/**
 * Crash-area marker drawn inside the MapSvg viewBox (Scenes 4 and 8):
 * a pulsing ring and a dot at the Faro landmark (map coordinates), so it
 * follows every camera move and aspect-fit exactly. No text labels.
 * `scale` converts a screen-pixel size into viewBox units (vb[3] / 651 keeps
 * the marker about the same on-screen size at the state-wide view).
 */
export const MapMarkers: React.FC<{x: number; y: number; rings: number; scale?: number}> = ({x, y, rings, scale = 1}) => (
  <g transform={`translate(${x},${y})`} pointerEvents="none">
    <circle
      r={(14 + 62 * rings) * scale}
      fill="none"
      stroke="rgba(242,194,124,0.9)"
      strokeWidth={1.5 * scale}
      opacity={1 - rings}
    />
    <circle r={22 * scale} fill="none" stroke="rgba(242,194,124,0.45)" strokeWidth={1.5 * scale} />
    <circle r={11 * scale} fill="rgba(242,194,124,0.22)" />
    <circle r={7 * scale} fill={C.amberBright} />
  </g>
);

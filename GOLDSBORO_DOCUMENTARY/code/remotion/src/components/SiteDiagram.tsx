import React from 'react';
import {C, FONT, eIO, eOut} from '../lib';

/**
 * Crash-site plan view, drawn to scale from SCDR 81-61 p. 5:
 * main wreckage at the centre, Weapon 1 about 1 mile (5,280 ft) short (left),
 * Weapon 2 about 1,500 ft past the wreckage (right).
 * 6,780 ft spans 705 px (x = 71 .. 776), origin at x = 620.
 */
export const SiteDiagram: React.FC<{a: number; at: number}> = ({a, at}) => {
  const p1 = eIO(a, at, at + 0.75);
  const p2 = eIO(a, at + 0.25, at + 1.0);
  const pc = eOut(a, at, at + 0.4);
  const dust = Math.max(0, Math.min(1, (a - at - 0.55) / 1.6));
  const X1 = 71;
  const XC = 620;
  const X2 = 776;
  const GY = 316;
  const chute = eOut(a, at + 0.15, at + 0.85);
  const ring = ((a - at) * 0.9) % 1;

  return (
    <svg viewBox="0 0 900 470" preserveAspectRatio="xMidYMid meet" style={{width: '100%', height: '100%', display: 'block'}}>
      <defs>
        <pattern id="siteGround" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1="0" y1="0" x2="0" y2="8" stroke="#7f97a3" strokeWidth="1" strokeOpacity="0.32" />
        </pattern>
        <radialGradient id="siteDust" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor="#cbb89d" stopOpacity="0.34" />
          <stop offset="100%" stopColor="#cbb89d" stopOpacity="0" />
        </radialGradient>
      </defs>

      {/* scale bar */}
      <g opacity={pc}>
        <line x1="60" y1="62" x2="164" y2="62" stroke="#c7d6dc" strokeWidth="2" />
        <line x1="60" y1="54" x2="60" y2="70" stroke="#c7d6dc" strokeWidth="2" />
        <line x1="164" y1="54" x2="164" y2="70" stroke="#c7d6dc" strokeWidth="2" />
        <text x="60" y="46" fontFamily={FONT.mono} fontSize="17" fill={C.muted} letterSpacing="1">
          1,000 ft
        </text>
        <text x="850" y="46" textAnchor="end" fontFamily={FONT.mono} fontSize="17" fill={C.muted} letterSpacing="2.4">
          PLAN VIEW · TO SCALE
        </text>
      </g>

      {/* ground */}
      <line x1="30" y1={GY} x2="870" y2={GY} stroke="#b6c5cc" strokeWidth="1.8" />
      <rect x="30" y={GY} width="840" height="30" fill="url(#siteGround)" />

      {/* dimension line: W1 to wreckage (1 mile) */}
      <g opacity={p1}>
        <line x1={X1} y1="238" x2={X1 + (XC - X1) * p1} y2="238" stroke={C.amber} strokeWidth="1.6" strokeDasharray="5 5" />
        <line x1={X1} y1="228" x2={X1} y2="248" stroke={C.amber} strokeWidth="1.6" />
        <line x1={XC} y1="228" x2={XC} y2="248" stroke={C.amber} strokeWidth="1.6" opacity={p1 > 0.98 ? 1 : 0} />
        <text x={(X1 + XC) / 2} y="222" textAnchor="middle" fontFamily={FONT.mono} fontSize="21" fill={C.amberBright} letterSpacing="0.8" opacity={p1}>
          1 mi = 5,280 ft
        </text>
      </g>
      {/* dimension line: wreckage to W2 (1,500 ft) */}
      <g opacity={p2}>
        <line x1={XC} y1="238" x2={XC + (X2 - XC) * p2} y2="238" stroke="#d9a08a" strokeWidth="1.6" strokeDasharray="5 5" />
        <line x1={X2} y1="228" x2={X2} y2="248" stroke="#d9a08a" strokeWidth="1.6" opacity={p2 > 0.98 ? 1 : 0} />
        <text x={(XC + X2) / 2} y="222" textAnchor="middle" fontFamily={FONT.mono} fontSize="21" fill="#e3aa93" letterSpacing="0.8" opacity={p2}>
          1,500 ft
        </text>
      </g>

      {/* main wreckage (centre) */}
      <g opacity={pc} transform={`translate(${XC},${GY})`}>
        <polygon points="-16,0 -6,-30 4,-22 14,-34 24,0" fill="#1a2c36" stroke="#93aab5" strokeWidth="1.4" />
        <polygon points="28,0 34,-20 44,-14 50,0" fill="#172831" stroke="#93aab5" strokeWidth="1.2" />
        <polygon points="-42,0 -36,-16 -28,-10 -24,0" fill="#172831" stroke="#93aab5" strokeWidth="1.2" />
        <rect x="-6" y="-52" width="12" height="18" fill="#20343f" stroke="#93aab5" strokeWidth="1" transform="rotate(22)" />
        <rect x="16" y="-58" width="10" height="14" fill="#20343f" stroke="#93aab5" strokeWidth="1" transform="rotate(-18)" />
      </g>

      {/* W1: hanging in a tree, chute attached */}
      <g opacity={eOut(a, at + 0.1, at + 0.5)} transform={`translate(${X1},${GY})`}>
        <polygon points="0,0 -22,0 0,-74 22,0" fill="#122a24" stroke="#5f8f7a" strokeWidth="1.3" />
        <line x1="0" y1="-74" x2="0" y2="-96" stroke="#5f8f7a" strokeWidth="1.3" />
        <g transform="translate(0,-118)" opacity={chute}>
          <path d="M-34,0 Q-30,-38 0,-40 Q30,-38 34,0" fill="rgba(242,194,124,0.10)" stroke={C.amberBright} strokeWidth="1.8" />
          <path d="M-17,0 Q-15,-20 0,-22 Q15,-20 17,0" fill="rgba(242,194,124,0.10)" stroke={C.amberBright} strokeWidth="1.4" />
          <line x1="-34" y1="0" x2="0" y2="38" stroke={C.amberBright} strokeWidth="1" opacity="0.7" />
          <line x1="34" y1="0" x2="0" y2="38" stroke={C.amberBright} strokeWidth="1" opacity="0.7" />
        </g>
        <g transform="translate(0,-70)">
          <rect x="-7" y="-12" width="14" height="26" rx="6" fill="rgba(60,42,20,0.95)" stroke={C.amberBright} strokeWidth="1.4" />
        </g>
      </g>

      {/* W2: struck the ground, dust and fragments */}
      <g opacity={eOut(a, at + 0.45, at + 0.85)}>
        <ellipse cx={X2} cy={GY} rx={64 * (0.5 + 0.5 * dust)} ry={26 * (0.5 + 0.5 * dust)} fill="url(#siteDust)" opacity={Math.max(0.25, 1 - dust * 0.5)} />
        <circle cx={X2} cy={GY} r={10 + 34 * ring} fill="none" stroke="#e3aa93" strokeWidth="1.3" opacity={(1 - ring) * 0.8} />
        <g transform={`translate(${X2},${GY})`}>
          <polygon points="-10,0 -2,-30 8,-24 12,0" fill="#4a332c" stroke="#e3aa93" strokeWidth="1.3" />
          <polygon points="16,0 24,-20 34,-12 38,0" fill="#3e2c26" stroke="#e3aa93" strokeWidth="1.2" />
          <line x1="-30" y1="0" x2="-44" y2="12" stroke="#141a1d" strokeWidth="2" />
          <line x1="32" y1="0" x2="50" y2="10" stroke="#141a1d" strokeWidth="2" />
        </g>
      </g>

      {/* labels below ground */}
      <g opacity={eOut(a, at + 0.35, at + 0.8)} fontFamily={FONT.mono} textAnchor="middle">
        <text x={X1} y={GY + 62} fontSize="23" fill={C.amberBright} letterSpacing="1.2" fontFamily={FONT.num} fontWeight={600}>
          W1
        </text>
        <text x={30} y={GY + 90} textAnchor="start" fontSize="18" fill={C.ink} opacity="0.9">
          -5,280 ft (-1 mi)
        </text>
        <text x={30} y={GY + 114} textAnchor="start" fontSize="15" fill={C.muted} letterSpacing="1">
          IN A TREE · CHUTE DEPLOYED
        </text>

        <text x={XC} y={GY + 62} fontSize="23" fill={C.inkStrong} letterSpacing="1.2" fontFamily={FONT.num} fontWeight={600}>
          MAIN WRECKAGE
        </text>
        <text x={XC} y={GY + 90} fontSize="18" fill={C.ink} opacity="0.9">
          0 ft
        </text>

        <text x={X2} y={GY + 62} fontSize="23" fill="#e3aa93" letterSpacing="1.2" fontFamily={FONT.num} fontWeight={600}>
          W2
        </text>
        <text x={X2} y={GY + 90} fontSize="18" fill={C.ink} opacity="0.9">
          +1,500 ft
        </text>
        <text x={X2} y={GY + 114} fontSize="15" fill={C.muted} letterSpacing="1">
          FREE FALL · BROKE APART
        </text>
      </g>
    </svg>
  );
};

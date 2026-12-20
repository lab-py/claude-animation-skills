import React from 'react';
import {Background, C, CH, DataReadout, FONT, MARKS, Panel, SceneFade, eIO, eOut, eOutQ, prog, useT} from '../lib';

/** Illustrative reconstruction of Weapon 2's free-fall, failed parachute, impact and break-up (no explosion). */
const FallStage: React.FC<{a: number}> = ({a}) => {
  const groundY = 690;
  const releaseA = 41.55;
  const impact = MARKS.impact;
  const impactX = 454;

  const p = prog(a, releaseA, impact);
  const bx = 446 + 12 * Math.sin(p * 7) * p;
  const by = 275 + (groundY - 275) * Math.pow(p, 1.32);
  const rot = 8 + 10 * Math.sin(p * 9) + 4 * p;
  const dt = a - impact;
  const hit = dt >= 0;

  // failed parachute: it tries to open, collapses at once, then disappears
  const chuteIn = eOut(a, 43.42, 43.6);
  const chuteFail = eIO(a, 43.62, 43.98);
  const chuteOp = chuteIn * (1 - prog(a, 44.02, 44.35));
  const squeeze = 1 - 0.62 * chuteFail;
  const crossOp = eOut(a, 43.78, 43.95) * (1 - prog(a, 44.05, 44.35));

  const dust = Array.from({length: 22}).map((_, i) => {
    if (!hit) return null;
    const d2 = Math.max(0, dt);
    const ang = -Math.PI * (0.1 + (0.8 * ((i * 47) % 100)) / 100);
    const sp = 50 + (i % 5) * 28;
    const q = Math.min(1, d2 / 1.9);
    const dx = Math.cos(ang) * sp * q;
    const dy = Math.sin(ang) * sp * q * 0.55 + 26 * (1 - Math.pow(1 - Math.min(1, d2 / 0.9), 2)) * (i % 3 ? 1 : -0.3);
    const op = Math.max(0, 1 - d2 / 1.9) * 0.5;
    const r = 2.5 + (i % 4) * 1.8;
    return <circle key={i} cx={impactX + dx} cy={groundY - 4 + dy} r={r} fill={i % 3 === 0 ? '#c9b598' : '#8f8d86'} opacity={op} />;
  });

  const frags = Array.from({length: 5}).map((_, i) => {
    if (!hit) return null;
    const d2 = Math.max(0, dt);
    const q = eOutQ(d2, 0, 0.9);
    const dir = i % 2 ? 1 : -1;
    const fx = impactX + dir * (12 + i * 13) * q + (i - 2) * 6;
    const fy = groundY - 6 - (18 + (i % 3) * 11) * Math.sin(Math.min(1, d2 / 0.7) * Math.PI) - (i % 2) * 5;
    return (
      <g key={i} transform={`translate(${fx},${fy}) rotate(${dir * (25 + i * 35) * q + i * 30})`} opacity={Math.min(1, d2 / 0.12)}>
        <rect x="-9" y="-4" width={14 + (i % 3) * 3} height={7 + (i % 2) * 3} rx="2" fill="#5b4a3f" stroke="#e0b8a2" strokeWidth="1.1" />
      </g>
    );
  });

  return (
    <svg viewBox="0 0 900 770" preserveAspectRatio="xMidYMid meet" style={{width: '100%', height: '100%', display: 'block'}}>
      <defs>
        <pattern id="groundHatch6" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1="0" y1="0" x2="0" y2="8" stroke="#7f97a3" strokeWidth="1" strokeOpacity="0.35" />
        </pattern>
        <linearGradient id="sky6" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#101d26" />
          <stop offset="70%" stopColor="#0b141a" />
          <stop offset="100%" stopColor="#0a1217" />
        </linearGradient>
        <radialGradient id="dustGlow6" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor="#cbb89d" stopOpacity="0.35" />
          <stop offset="100%" stopColor="#cbb89d" stopOpacity="0" />
        </radialGradient>
      </defs>
      <rect x="0" y="0" width="900" height="770" fill="url(#sky6)" />

      {/* estimated release-altitude bracket */}
      <g opacity={eOut(a, 41.45, 41.9)}>
        <line x1="64" y1="300" x2="64" y2="520" stroke="#7f97a3" strokeWidth="1.4" />
        <line x1="54" y1="300" x2="74" y2="300" stroke="#7f97a3" strokeWidth="1.4" />
        <line x1="54" y1="520" x2="74" y2="520" stroke="#7f97a3" strokeWidth="1.4" />
        <line x1="54" y1="410" x2="74" y2="410" stroke="#7f97a3" strokeWidth="1" opacity="0.6" />
        <text x="86" y="294" fontFamily={FONT.mono} fontSize="21" fill={C.ink} letterSpacing="0.6">5,000 ft</text>
        <text x="86" y="542" fontFamily={FONT.mono} fontSize="21" fill={C.ink} letterSpacing="0.6">2,000 ft</text>
        <text x="86" y="574" fontFamily={FONT.mono} fontSize="15" fill={C.muted} letterSpacing="1.8">EST. RELEASE ALTITUDE · NOT TO SCALE</text>
      </g>

      {/* ground */}
      <line x1="36" y1={groundY} x2="812" y2={groundY} stroke="#b6c5cc" strokeWidth="1.6" />
      <rect x="36" y={groundY} width="776" height="46" fill="url(#groundHatch6)" />

      {/* separation point + dashed drop axis */}
      <line x1="446" y1="275" x2={bx} y2={Math.min(by, groundY)} stroke="#d9a08a" strokeWidth="1.3" strokeDasharray="2 6" opacity="0.55" />
      <circle cx="446" cy="275" r="9" fill="none" stroke="#e3aa93" strokeWidth="1.4" />
      <text x="466" y="270" fontFamily={FONT.mono} fontSize="18" fill={C.muted} letterSpacing="1.4">SEPARATION</text>

      {/* failing parachute */}
      {a > 43.38 && a < 44.45 ? (
        <g opacity={Math.max(0, chuteOp)}>
          <g transform={`translate(${bx},${by - 86}) scale(${squeeze},${1})`}>
            <path d="M-40,0 Q-36,-42 0,-44 Q36,-42 40,0" fill="rgba(217,160,138,0.08)" stroke="#e3aa93" strokeWidth="1.8" strokeDasharray="5 5" />
            <line x1="-40" y1="0" x2="-14" y2="34" stroke="#e3aa93" strokeWidth="1.1" opacity="0.8" />
            <line x1="40" y1="0" x2="14" y2="34" stroke="#e3aa93" strokeWidth="1.1" opacity="0.8" />
            <line x1="0" y1="-44" x2="0" y2="34" stroke="#e3aa93" strokeWidth="0.9" opacity="0.5" />
          </g>
          <g opacity={crossOp} transform={`translate(${bx + 38},${by - 122})`}>
            <line x1="-10" y1="-10" x2="10" y2="10" stroke="#ff7b64" strokeWidth="2.6" strokeLinecap="round" />
            <line x1="10" y1="-10" x2="-10" y2="10" stroke="#ff7b64" strokeWidth="2.6" strokeLinecap="round" />
          </g>
        </g>
      ) : null}

      {/* falling bomb */}
      {!hit && a >= 41.55 ? (
        <g transform={`translate(${bx},${by}) rotate(${rot})`}>
          <polygon points="-8,-25 8,-25 4,-15 -4,-15" fill="rgba(70,32,26,0.92)" stroke="#e3aa93" strokeWidth="1.2" />
          <rect x="-6.5" y="-16" width="13" height="34" rx="5.5" fill="rgba(70,32,26,0.92)" stroke="#e3aa93" strokeWidth="1.4" />
          <path d="M-6,18 L0,31 L6,18 Z" fill="#e3aa93" fillOpacity="0.85" stroke="#e3aa93" strokeWidth="1.1" />
        </g>
      ) : null}

      {/* impact: dust, cracks, fragments — no explosion */}
      {hit ? (
        <>
          <ellipse cx={impactX} cy={groundY} rx={210} ry={84} fill="url(#dustGlow6)" opacity={Math.max(0, 1 - dt / 1.4)} />
          {[0, 1, 2].map((i) => {
            const ph = (((dt * 1.05 + i * 0.33) % 1) + 1) % 1;
            return (
              <ellipse
                key={i}
                cx={impactX}
                cy={groundY}
                rx={26 + 150 * ph}
                ry={5 + 26 * ph}
                fill="none"
                stroke="#c9b598"
                strokeWidth="1.4"
                opacity={Math.max(0, 1 - ph) * 0.55 * Math.max(0, 1 - dt / 2.0)}
              />
            );
          })}
          <g stroke="#141a1d" strokeWidth="2.2" fill="none" opacity={Math.min(1, dt / 0.12) * 0.85}>
            <polyline points={`${impactX},${groundY} ${impactX - 22},${groundY + 14} ${impactX - 40},${groundY + 12} ${impactX - 58},${groundY + 28}`} />
            <polyline points={`${impactX},${groundY} ${impactX + 24},${groundY + 12} ${impactX + 44},${groundY + 9} ${impactX + 66},${groundY + 24}`} />
            <polyline points={`${impactX - 4},${groundY} ${impactX - 12},${groundY + 24} ${impactX - 26},${groundY + 38}`} />
          </g>
          {dust}
          {frags}
        </>
      ) : null}
    </svg>
  );
};

/** SCENE 6 — THE SECOND BOMB (00:41.0–00:48.75) */
export const Scene6: React.FC = () => {
  const t = useT(); // local 0..7.75
  const a = 41.0 + t;
  const jolt = t > MARKS.impact - 41 ? 7 * Math.exp(-(t - (MARKS.impact - 41)) * 7) * Math.sin((t - (MARKS.impact - 41)) * 42) : 0;

  return (
    <Background glow="red" style={{backgroundColor: '#06090c'}}>
      <Panel style={{left: 72, top: 186, width: 936, height: 760, transform: `translateY(${jolt}px)`}}>
        <div style={{position: 'absolute', inset: 0}}>
          <FallStage a={a} />
        </div>
        <div style={{position: 'absolute', left: 28, top: 24, fontFamily: FONT.mono, fontSize: 20, letterSpacing: '0.16em', color: C.muted}}>
          WEAPON 2 · FREE-FALL DIAGRAM · ILLUSTRATIVE
        </div>
      </Panel>

      <div style={{position: 'absolute', left: 72, top: 978, width: 936}}>
        <DataReadout
          a={a}
          at={CH.s6a.start}
          out={CH.s6b.start - 0.03}
          label="WEAPON 2 · FORWARD BOMB BAY"
          value="2,000–5,000"
          unit="ft"
          formula="t = sqrt(2h/g) ~ 11–18 s · VACUUM"
          color="#e3aa93"
          size={88}
        />
        <DataReadout
          a={a}
          at={CH.s6b.start}
          out={CH.s6c.start - 0.03}
          label="WEAPON 2 · PARACHUTE SYSTEM"
          value="0"
          unit="DEPLOYED"
          formula="DEPLOYMENT BAG FOUND AT RELEASE POINT"
          color="#e3aa93"
          size={148}
        />
        <DataReadout
          a={a}
          at={CH.s6c.start}
          out={CH.s6d.start - 0.03}
          label="GROUND IMPACT"
          value="1,500"
          unit="ft PAST WRECKAGE"
          formula="TIMER STOPPED AT ~ 12 s"
          color="#e3aa93"
          size={136}
        />
        <DataReadout
          a={a}
          at={CH.s6d.start}
          out={CH.s6d.end + 0.22}
          label="RESULT · 2 × MK 39"
          value="0"
          unit="DETONATIONS"
          formula="W1 SAFE · W2 SAFE"
          size={150}
        />
      </div>

      <SceneFade t={t} dur={7.75} inDur={0.28} outDur={0.3} />
    </Background>
  );
};

import React from 'react';
import {Img, staticFile} from 'remotion';
import {Background, C, CH, Display, MARKS, SceneFade, eIO, eOut, eOutQ, prog, useT} from '../lib';

/** Illustrative reconstruction of Weapon 2's free-fall, failed parachute, impact and break-up (no explosion). */
const FallStage: React.FC<{a: number}> = ({a}) => {
  const groundY = 690;
  const releaseA = 73.55;
  const impact = MARKS.impact;
  const impactX = 454;

  const p = prog(a, releaseA, impact);
  const bx = 446 + 12 * Math.sin(p * 7) * p;
  const by = 275 + (groundY - 275) * Math.pow(p, 1.32);
  const rot = 8 + 10 * Math.sin(p * 9) + 4 * p;
  const dt = a - impact;
  const hit = dt >= 0;

  // failed parachute: it tries to open, collapses at once, then disappears
  const chuteIn = eOut(a, 72.62, 72.8);
  const chuteFail = eIO(a, 72.84, 73.2);
  const chuteOp = chuteIn * (1 - prog(a, 73.25, 73.6));
  const squeeze = 1 - 0.62 * chuteFail;
  const crossOp = eOut(a, 72.98, 73.18) * (1 - prog(a, 73.3, 73.6));

  const dust = Array.from({length: 22}).map((_, i) => {
    if (!hit) return null;
    const d2 = Math.max(0, dt);
    const ang = -Math.PI * (0.1 + 0.8 * ((i * 47) % 100) / 100);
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

      {/* ground */}
      <line x1="36" y1={groundY} x2="812" y2={groundY} stroke="#b6c5cc" strokeWidth="1.6" />
      <rect x="36" y={groundY} width="776" height="46" fill="url(#groundHatch6)" />

      {/* separation point + dashed drop axis */}
      <line x1="446" y1="275" x2={bx} y2={Math.min(by, groundY)} stroke="#d9a08a" strokeWidth="1.3" strokeDasharray="2 6" opacity="0.55" />
      <circle cx="446" cy="275" r="9" fill="none" stroke="#e3aa93" strokeWidth="1.4" />

      {/* failing parachute */}
      {a > 72.58 && a < 73.7 ? (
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
      {!hit && a >= 72.55 ? (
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
            const ph = ((dt * 1.05 + i * 0.33) % 1 + 1) % 1;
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

/** SCENE 6 — THE SECOND BOMB (01:10–01:22) */
export const Scene6: React.FC = () => {
  const t = useT(); // local 0..12
  const a = 70 + t;

  const aOut = 1 - eOut(t, 2.2, 2.45);
  const bIn = eOut(t, 2.4, 2.62);
  const jolt = t > MARKS.impact - 70 ? 7 * Math.exp(-(t - (MARKS.impact - 70)) * 7) * Math.sin((t - (MARKS.impact - 70)) * 42) : 0;

  return (
    <Background glow="red" style={{backgroundColor: '#06090c'}}>
      {/* ---------- PHASE A: recovery photograph (70.0–72.45) ---------- */}
      {t < 3.2 ? (
        <div style={{position: 'absolute', inset: 0, opacity: eOut(t, 0.1, 0.5) * aOut}}>
          <div
            style={{
              position: 'absolute',
              left: 72,
              top: 214,
              width: 936,
              height: 560,
              overflow: 'hidden',
              borderRadius: 2,
              border: `1px solid ${C.line}`,
              boxShadow: '0 26px 60px rgba(0,0,0,0.5)',
              backgroundColor: '#0a1014',
            }}
          >
            <Img
              src={staticFile('photos/buried_recovery.jpg')}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                objectPosition: '50% 45%',
                transform: `scale(${1.05 + 0.08 * prog(t, 0, 3.2)}) translateX(${-10 + 16 * prog(t, 0, 3.2)}px)`,
                filter: 'grayscale(0.3) contrast(1.08) brightness(0.86) sepia(0.12)',
              }}
            />
            <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(5,8,11,0.62) 0%, rgba(5,8,11,0) 26%, rgba(5,8,11,0) 72%, rgba(5,8,11,0.6) 100%)'}} />
          </div>

          <div style={{position: 'absolute', left: 72, top: 840, width: 936}}>
            <Display a={a} at={CH.s6a.start} out={CH.s6a.end + 0.15} size={62}>
              THE SECOND BOMB FOLLOWED
              <br />
              A DIFFERENT PATH
            </Display>
          </div>
        </div>
      ) : null}

      {/* ---------- PHASE B: explanatory animation (72.4–82.0) ---------- */}
      {t >= 2.4 ? (
        <div style={{position: 'absolute', inset: 0, opacity: bIn}}>
          <div
            style={{
              position: 'absolute',
              left: 72,
              top: 208,
              width: 936,
              height: 790,
              borderRadius: 3,
              border: `1px solid ${C.line}`,
              overflow: 'hidden',
              backgroundColor: '#0a131a',
              boxShadow: '0 26px 60px rgba(0,0,0,0.45)',
              transform: `translateY(${jolt}px)`,
            }}
          >
            <FallStage a={a} />
          </div>

          <div style={{position: 'absolute', left: 72, top: 1030, width: 936}}>
            <Display a={a} at={CH.s6b.start} out={CH.s6c.start - 0.03} size={76}>
              ITS PARACHUTE
              <br />
              NEVER OPENED
            </Display>
            <Display a={a} at={CH.s6c.start} out={CH.s6d.start - 0.03} size={74}>
              IT STRUCK THE GROUND
              <br />
              AND BROKE APART
            </Display>
            <Display a={a} at={CH.s6d.start} out={CH.s6d.end + 0.22} size={84} align="center">
              NEITHER WEAPON
              <br />
              DETONATED.
            </Display>
          </div>
        </div>
      ) : null}

      <SceneFade t={t} dur={12} inDur={0.28} outDur={0.32} />
    </Background>
  );
};

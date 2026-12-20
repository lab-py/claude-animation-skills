import React from 'react';
import {Img, staticFile} from 'remotion';
import {Background, C, CH, DataReadout, FONT, MARKS, Panel, SceneFade, eIO, eOut, fmt, prog, useT} from '../lib';
import {SafetyChain} from '../components/SafetyChain';

const STAGE_TIMES = [33.65, 34.11, 34.57, 35.03, 35.49];

/* ---------- Weapon 1 parachute descent schematic (28-ft pilot + 100-ft main chute) ---------- */
const W1Descent: React.FC<{a: number}> = ({a}) => {
  const yB = 150 + 200 * prog(a, 31.3, 33.4);
  return (
    <svg viewBox="0 0 460 600" preserveAspectRatio="xMidYMid meet" style={{width: '100%', height: '100%', display: 'block'}}>
      <defs>
        <pattern id="groundHatch5" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1="0" y1="0" x2="0" y2="8" stroke="#7f97a3" strokeWidth="1" strokeOpacity="0.35" />
        </pattern>
      </defs>

      {/* altitude reference lines */}
      <g stroke="#39515f" strokeWidth="1" strokeDasharray="3 8" opacity="0.8">
        <line x1="120" y1="86" x2="436" y2="86" />
        <line x1="120" y1="190" x2="436" y2="190" />
      </g>
      <text x="30" y="92" fontFamily={FONT.mono} fontSize="19" fill={C.ink} opacity="0.9">9,000 ft</text>
      <text x="30" y="196" fontFamily={FONT.mono} fontSize="19" fill={C.ink} opacity="0.9">7,000 ft</text>
      <text x="30" y="62" fontFamily={FONT.mono} fontSize="15" fill={C.muted} letterSpacing="1.6">EST. RELEASE</text>

      {/* ground */}
      <line x1="30" y1="520" x2="436" y2="520" stroke="#b6c5cc" strokeWidth="1.6" />
      <rect x="30" y="520" width="406" height="28" fill="url(#groundHatch5)" />

      {/* descent trail */}
      <line x1="250" y1="80" x2="250" y2={yB - 152} stroke={C.amberBright} strokeWidth="1.2" strokeDasharray="3 8" opacity="0.45" />

      {/* parachute + weapon */}
      <g transform={`translate(250,${yB})`}>
        <path d="M-104,-92 Q-86,-140 0,-148 Q86,-140 104,-92" fill="rgba(242,194,124,0.08)" stroke={C.amberBright} strokeWidth="2.2" />
        <path d="M-38,-110 Q-32,-138 0,-142 Q32,-138 38,-110" fill="rgba(242,194,124,0.12)" stroke={C.amberBright} strokeWidth="1.6" />
        <line x1="-104" y1="-92" x2="-9" y2="-24" stroke={C.amberBright} strokeWidth="1.1" opacity="0.75" />
        <line x1="104" y1="-92" x2="9" y2="-24" stroke={C.amberBright} strokeWidth="1.1" opacity="0.75" />
        <line x1="-40" y1="-110" x2="-6" y2="-26" stroke={C.amberBright} strokeWidth="1" opacity="0.55" />
        <line x1="40" y1="-110" x2="6" y2="-26" stroke={C.amberBright} strokeWidth="1" opacity="0.55" />
        {/* weapon */}
        <polygon points="-9,-34 9,-34 5,-22 -5,-22" fill="rgba(60,42,20,0.95)" stroke={C.amberBright} strokeWidth="1.3" />
        <rect x="-9" y="-23" width="18" height="46" rx="8" fill="rgba(60,42,20,0.95)" stroke={C.amberBright} strokeWidth="1.6" />
        <polygon points="-8,23 0,40 8,23" fill={C.amberBright} fillOpacity="0.85" stroke={C.amberBright} strokeWidth="1.2" />
        <line x1="0" y1="-18" x2="0" y2="20" stroke={C.amberBright} strokeWidth="1" opacity="0.5" />
        {/* canopy labels */}
        <text x="118" y="-98" fontFamily={FONT.num} fontWeight={600} fontSize="27" fill={C.amberBright}>100 ft</text>
        <text x="118" y="-74" fontFamily={FONT.mono} fontSize="15" fill={C.muted} letterSpacing="1.4">MAIN CHUTE</text>
        <text x="-118" y="-116" textAnchor="end" fontFamily={FONT.num} fontWeight={600} fontSize="23" fill={C.amber}>28 ft</text>
        <text x="-118" y="-94" textAnchor="end" fontFamily={FONT.mono} fontSize="14" fill={C.muted} letterSpacing="1.2">PILOT</text>
      </g>

      {/* weapon tag */}
      <text x="250" y="580" textAnchor="middle" fontFamily={FONT.mono} fontSize="18" fill={C.muted} letterSpacing="2.4">
        W1 · AFT BOMB BAY
      </text>
    </svg>
  );
};

/* ---------- simplified MC-772 Arm/Safe switch graphic (illustrative) ---------- */
const SwitchPanel: React.FC<{id: string; lit: number}> = ({id, lit}) => {
  const ticks = Array.from({length: 9}).map((_, i) => {
    const deg = 180 - i * 22.5;
    const rad = (deg * Math.PI) / 180;
    const r0 = 176;
    const r1 = i % 2 === 0 ? 194 : 186;
    return {
      x1: 450 + Math.cos(rad) * r0,
      y1: 440 - Math.sin(rad) * r0,
      x2: 450 + Math.cos(rad) * r1,
      y2: 440 - Math.sin(rad) * r1,
      major: i % 2 === 0,
    };
  });
  const screws = [
    [62, 62],
    [838, 62],
    [62, 718],
    [838, 718],
  ];
  return (
    <svg viewBox="0 0 900 780" preserveAspectRatio="xMidYMid meet" style={{width: '100%', height: '100%', display: 'block'}}>
      <defs>
        <linearGradient id={`panel-${id}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#1d2a32" />
          <stop offset="52%" stopColor="#111b21" />
          <stop offset="100%" stopColor="#0a1217" />
        </linearGradient>
        <radialGradient id={`lamp-${id}`} cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor={C.amberBright} stopOpacity={0.42 * lit} />
          <stop offset="100%" stopColor={C.amberBright} stopOpacity="0" />
        </radialGradient>
        <linearGradient id={`lever-${id}`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#7b8e98" />
          <stop offset="100%" stopColor="#d7a25a" />
        </linearGradient>
        <linearGradient id={`glass-${id}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#0c171d" />
          <stop offset="100%" stopColor="#05090c" />
        </linearGradient>
      </defs>

      <rect x="18" y="18" width="864" height="744" rx="24" fill={`url(#panel-${id})`} stroke="#3e5460" strokeWidth="2" />
      <rect x="36" y="36" width="828" height="708" rx="15" fill="none" stroke="rgba(215,162,90,0.20)" strokeWidth="1.2" />
      <rect x="44" y="44" width="812" height="692" rx="11" fill="none" stroke="rgba(0,0,0,0.55)" strokeWidth="2" />
      {screws.map(([x, y], i) => (
        <g key={i}>
          <circle cx={x} cy={y} r="10" fill="#22313a" stroke="#627b88" strokeWidth="1.4" />
          <line x1={x - 6} y1={y - 3} x2={x + 6} y2={y + 3} stroke="#0a1217" strokeWidth="2" />
        </g>
      ))}

      {/* plate labels */}
      <text x="450" y="128" textAnchor="middle" fontFamily={FONT.mono} fontWeight={500} fontSize="33" letterSpacing="7" fill="#a9bcc4">
        MC-772
      </text>
      <text x="450" y="160" textAnchor="middle" fontFamily={FONT.mono} fontSize="17" letterSpacing="3.2" fill={C.muted}>
        ARM / SAFE SWITCH · WEAPON 1
      </text>
      <text x="72" y="100" fontFamily={FONT.mono} fontSize="17" letterSpacing="1.6" fill={C.muted}>
        T-380 · SAFE
      </text>
      <text x="828" y="100" textAnchor="end" fontFamily={FONT.mono} fontSize="17" letterSpacing="1.6" fill={C.muted}>
        T-249 · OFF
      </text>

      {/* labels */}
      <text x="208" y="382" textAnchor="middle" fontFamily={FONT.display} fontWeight={800} fontSize="62" letterSpacing="2" fill="#b97b6e">
        ARM
      </text>
      <text x="692" y="382" textAnchor="middle" fontFamily={FONT.display} fontWeight={800} fontSize="62" letterSpacing="2" fill={C.amberBright}>
        SAFE
      </text>

      {/* dial arc + ticks */}
      <path d="M 276 440 A 174 174 0 0 1 624 440" fill="none" stroke="#4d636f" strokeWidth="5" />
      {ticks.map((tk, i) => (
        <line key={i} x1={tk.x1} y1={tk.y1} x2={tk.x2} y2={tk.y2} stroke={tk.major ? '#a9bcc4' : '#5f7884'} strokeWidth={tk.major ? 2 : 1.2} />
      ))}

      {/* lever pointing to SAFE + hub */}
      <g>
        <rect x="438" y="424" width="142" height="32" rx="16" fill={`url(#lever-${id})`} stroke="#e9c38a" strokeWidth="1.4" />
        <circle cx="580" cy="440" r="25" fill={C.amberBright} stroke="#fbe2b8" strokeWidth="2.4" />
        <circle cx="580" cy="440" r="10" fill="#2a3b45" stroke="#f3d29f" strokeWidth="1.4" />
      </g>
      <circle cx="450" cy="440" r="58" fill="#26363f" stroke="#708994" strokeWidth="3" />
      <circle cx="450" cy="440" r="38" fill="#14212a" stroke="#4d636f" strokeWidth="2" />
      <circle cx="450" cy="440" r="12" fill="#d7a25a" />

      {/* indicator window */}
      <rect x="300" y="550" width="300" height="94" rx="9" fill={`url(#glass-${id})`} stroke="#4d636f" strokeWidth="2.2" />
      <ellipse cx="450" cy="600" rx="160" ry="72" fill={`url(#lamp-${id})`} />
      {lit > 0.01 ? <rect x="300" y="550" width="300" height="94" rx="9" fill="none" stroke={C.amberBright} strokeWidth="2.4" opacity={lit} /> : null}
      <text x="450" y="617" textAnchor="middle" fontFamily={FONT.mono} fontWeight={500} fontSize="48" letterSpacing="9" fill={C.amberBright} opacity={0.22 + 0.78 * lit}>
        SAFE
      </text>
    </svg>
  );
};

/** SCENE 5 — THE FIRST BOMB (00:31.25–00:41.0) */
export const Scene5: React.FC = () => {
  const t = useT(); // local 0..9.75
  const a = 31.25 + t;

  // phase envelopes (absolute seconds)
  const aIn = eOut(a, 31.3, 31.55) * (1 - eIO(a, 33.3, 33.52));
  const bIn = eIO(a, 33.42, 33.62) * (1 - eIO(a, 35.88, 36.08));
  const cIn = eIO(a, 35.9, 36.12);

  // safety sequence
  const litStages = STAGE_TIMES.reduce((acc, at) => acc + eOut(a, at, at + 0.22), 0);
  const stageCount = Math.round(litStages);
  const timerVal = 42 * eOut(a, STAGE_TIMES[4], STAGE_TIMES[4] + 0.34);

  // SAFE reveal: the indicator lights on the word "SAFE", with no pause
  const safeLit = eOut(a, MARKS.safeWord, MARKS.safeWord + 0.28);

  return (
    <Background glow="amber" style={{backgroundColor: '#06090c'}}>
      {/* ---------- PHASE A: Weapon 1 photograph + parachute schematic ---------- */}
      {a < 33.6 ? (
        <div style={{position: 'absolute', inset: 0, opacity: aIn}}>
          <div
            style={{
              position: 'absolute',
              left: 72,
              top: 196,
              width: 432,
              height: 600,
              overflow: 'hidden',
              borderRadius: 4,
              border: `1px solid ${C.line}`,
              boxShadow: '0 26px 60px rgba(0,0,0,0.5)',
              backgroundColor: '#0c1114',
            }}
          >
            <Img
              src={staticFile('photos/weapon1_color.jpg')}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                objectPosition: '50% 42%',
                transform: `scale(${1.04 + 0.07 * prog(a, 31.3, 33.4)}) translateY(${8 - 14 * prog(a, 31.3, 33.4)}px)`,
                filter: 'contrast(1.06) saturate(0.82) brightness(0.9) sepia(0.08)',
              }}
            />
            <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(5,8,11,0.62) 0%, rgba(5,8,11,0) 24%, rgba(5,8,11,0) 74%, rgba(5,8,11,0.62) 100%)'}} />
            <div style={{position: 'absolute', left: 18, bottom: 16, fontFamily: FONT.mono, fontSize: 17, letterSpacing: '0.12em', color: C.ink, opacity: 0.82}}>
              W1 AS FOUND · 1961
            </div>
          </div>

          <Panel style={{left: 522, top: 196, width: 486, height: 600}}>
            <div style={{position: 'absolute', inset: 0}}>
              <W1Descent a={a} />
            </div>
          </Panel>

          <div style={{position: 'absolute', left: 72, top: 878, width: 936}}>
            <DataReadout
              a={a}
              at={CH.s5a.start}
              out={CH.s5b.start - 0.03}
              label="WEAPON 1 · AFT BOMB BAY · PARACHUTES"
              value="100 ft"
              unit="MAIN CHUTE"
              formula="28 ft + PILOT CHUTE · RELEASE 7,000–9,000 ft"
              color={C.amberBright}
              size={124}
            />
          </div>
        </div>
      ) : null}

      {/* ---------- PHASE B: safety sequence schematic ---------- */}
      {a >= 33.4 && a < 36.1 ? (
        <div style={{position: 'absolute', inset: 0, opacity: bIn}}>
          <Panel style={{left: 72, top: 196, width: 936, height: 640}}>
            <div style={{position: 'absolute', left: 28, top: 24, fontFamily: FONT.mono, fontSize: 20, letterSpacing: '0.16em', color: C.muted}}>
              WEAPON 1 · SAFETY SEQUENCE
            </div>
            <div style={{position: 'absolute', right: 28, top: 20, textAlign: 'right'}}>
              <div style={{fontFamily: FONT.mono, fontSize: 18, letterSpacing: '0.14em', color: C.muted}}>MC-543 TIMER</div>
              <div style={{fontFamily: FONT.num, fontWeight: 600, fontSize: 52, lineHeight: 1.05, color: timerVal > 1 ? C.amberBright : C.faint, fontVariantNumeric: 'tabular-nums'}}>
                {fmt(timerVal)} s
              </div>
            </div>
            <div style={{position: 'absolute', left: 0, right: 0, top: 285}}>
              <SafetyChain a={a} times={STAGE_TIMES} />
            </div>
            <div style={{position: 'absolute', left: 0, right: 0, bottom: 34, textAlign: 'center', fontFamily: FONT.mono, fontSize: 19, letterSpacing: '0.16em', color: C.muted}}>
              SEQUENCE RECONSTRUCTED FROM SCDR 81-61 · FIG. 4
            </div>
          </Panel>

          <div style={{position: 'absolute', left: 72, top: 890, width: 936}}>
            <DataReadout
              a={a}
              at={CH.s5b.start}
              out={CH.s5c1.start - 0.03}
              label="WEAPON 1 · SAFETY SEQUENCE"
              value={`${stageCount}/5`}
              unit="STAGES ADVANCED"
              formula="SAFING PINS / CHUTES / BAROSWITCH / POWER / TIMER"
              color={C.amberBright}
              size={136}
            />
          </div>
        </div>
      ) : null}

      {/* ---------- PHASE C/D: MC-772 Arm/Safe switch ---------- */}
      {a >= 35.86 ? (
        <div style={{position: 'absolute', inset: 0, opacity: cIn}}>
          <Panel style={{left: 72, top: 196, width: 936, height: 760}} grid={false}>
            <div style={{position: 'absolute', inset: 0}}>
              <SwitchPanel id="mc772" lit={safeLit} />
            </div>
          </Panel>

          <div style={{position: 'absolute', left: 72, top: 994, width: 936}}>
            <DataReadout
              a={a}
              at={CH.s5c1.start}
              out={CH.s5c2a.start - 0.03}
              label="WEAPON 1 · MC-543 TIMER"
              value="42 s"
              unit="CLOSED ON IMPACT"
              formula="NOSE CRUSHED · SEQUENCE HAD ADVANCED"
              size={132}
            />
            <DataReadout
              a={a}
              at={CH.s5c2a.start}
              out={CH.s5c2b.start - 0.03}
              label="WEAPON 1 · MC-772 ARM/SAFE"
              value="SAFE"
              unit="SWITCH"
              formula="MC-788 SAFING SWITCH · SAFE"
              color={C.amberBright}
              size={136}
            />
            <DataReadout
              a={a}
              at={CH.s5c2b.start}
              out={CH.s5c2b.end + 0.22}
              label="ARMING STATUS · 2 × MK 39"
              value="0 / 2"
              unit="WEAPONS ARMED"
              formula="T-380 SAFE · T-249 OFF · MC-788 SAFE"
              size={136}
            />
          </div>
        </div>
      ) : null}

      <SceneFade t={t} dur={9.75} inDur={0.28} outDur={0.28} />
    </Background>
  );
};

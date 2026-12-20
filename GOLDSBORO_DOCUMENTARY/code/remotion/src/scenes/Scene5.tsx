import React from 'react';
import {Img, staticFile} from 'remotion';
import {Background, C, CH, Display, FONT, MARKS, SceneFade, eOut, prog, useT} from '../lib';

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
          <stop offset="0%" stopColor={C.amberBright} stopOpacity={0.38 * lit} />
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

      {/* labels */}
      <text x="208" y="364" textAnchor="middle" fontFamily={FONT.display} fontWeight={800} fontSize="62" letterSpacing="2" fill="#b97b6e">
        ARM
      </text>
      <text x="692" y="364" textAnchor="middle" fontFamily={FONT.display} fontWeight={800} fontSize="62" letterSpacing="2" fill={C.amberBright}>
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
      {lit > 0.01 ? <rect x="300" y="550" width="300" height="94" rx="9" fill="none" stroke={C.amberBright} strokeWidth="2.2" opacity={lit} /> : null}
      <text x="450" y="617" textAnchor="middle" fontFamily={FONT.mono} fontWeight={500} fontSize="48" letterSpacing="9" fill={C.amberBright}>
        SAFE
      </text>
    </svg>
  );
};

/** SCENE 5 — THE FIRST BOMB (00:55–01:10) */
export const Scene5: React.FC = () => {
  const t = useT(); // local 0..15
  const a = 55 + t;

  // phase envelopes
  const aOut = 1 - eOut(t, 2.85, 3.08);
  const bIn = eOut(t, 3.0, 3.25);
  const bOut = 1 - eOut(t, 6.88, 7.12);
  const cIn = eOut(t, 6.95, 7.2);
  const cOut = 1 - eOut(t, 10.42, 10.64);
  const dIn = eOut(t, 10.42, 10.68);

  // safety-sequence stages light one after the other while the line is spoken
  const stages = [58.42, 58.94, 59.46, 59.98, 60.46];
  const litStages = stages.reduce((acc, at) => acc + eOut(a, at, at + 0.22), 0);
  const lineFill = stages.length > 1 ? (litStages / stages.length) * 100 : 100;

  // SAFE reveal: the indicator lights on the word "SAFE", without any pause
  const safeLit = eOut(a, MARKS.safeWord, MARKS.safeWord + 0.28);

  return (
    <Background glow="amber" style={{backgroundColor: '#06090c'}}>
      {/* ---------- PHASE A: archival weapon photograph (55.0–58.1) ---------- */}
      {t < 3.1 ? (
        <div style={{position: 'absolute', inset: 0, opacity: eOut(t, 0.1, 0.5) * aOut}}>
          <div
            style={{
              position: 'absolute',
              left: 200,
              top: 200,
              width: 680,
              height: 840,
              overflow: 'hidden',
              borderRadius: 2,
              border: `1px solid ${C.line}`,
              boxShadow: '0 30px 70px rgba(0,0,0,0.55)',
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
                transform: `scale(${1.03 + 0.07 * prog(t, 0, 3.2)}) translateY(${8 - 14 * prog(t, 0, 3.2)}px)`,
                filter: 'contrast(1.06) saturate(0.82) brightness(0.9) sepia(0.08)',
              }}
            />
            <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(5,8,11,0.62) 0%, rgba(5,8,11,0) 24%, rgba(5,8,11,0) 74%, rgba(5,8,11,0.62) 100%)'}} />
          </div>
          <div style={{position: 'absolute', left: 72, top: 1080, width: 936}}>
            <Display a={a} at={CH.s5a.start} out={CH.s5a.end + 0.22} size={82}>
              ONE BOMB DEPLOYED
              <br />
              ITS PARACHUTE
            </Display>
          </div>
        </div>
      ) : null}

      {/* ---------- PHASE B: safety sequence (58.0–62.1) ---------- */}
      {t >= 3.0 && t < 7.2 ? (
        <div style={{position: 'absolute', inset: 0, opacity: bIn * bOut}}>
          <div style={{position: 'absolute', left: 72, top: 300, width: 936, textAlign: 'center'}}>
            <Display a={a} at={CH.s5b.start} out={CH.s5b.end + 0.22} size={78} align="center">
              THE SAFETY SEQUENCE
              <br />
              ADVANCED
            </Display>
          </div>

          {/* one clean row of stages: the steps light up in order, no extra copy */}
          <div style={{position: 'absolute', left: 72, top: 700, width: 936, height: 160}}>
            <div style={{position: 'absolute', left: 58, top: 78, width: 820, height: 3, backgroundColor: C.lineSoft}} />
            <div style={{position: 'absolute', left: 58, top: 78, width: (820 * Math.max(0, lineFill - 20)) / 80, height: 3, backgroundColor: C.amber}} />
            <div style={{position: 'absolute', left: 0, top: 0, width: 936, height: 160, display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
              {stages.map((at, i) => {
                const p = eOut(a, at, at + 0.22);
                return (
                  <div
                    key={i}
                    style={{
                      width: 116,
                      height: 116,
                      borderRadius: '50%',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      border: `2px solid rgba(242,194,124,${0.3 + 0.7 * p})`,
                      backgroundColor: `rgba(242,194,124,${0.9 * p})`,
                      boxShadow: p > 0.5 ? '0 0 34px rgba(242,194,124,0.25)' : 'none',
                      fontFamily: FONT.num,
                      fontWeight: 600,
                      fontSize: 34,
                      color: p > 0.5 ? '#1a1208' : '#c7b28f',
                    }}
                  >
                    {i + 1}
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      ) : null}

      {/* ---------- PHASE C: declassified report page (62.0–65.6) ---------- */}
      {t >= 6.95 && t < 10.65 ? (
        <div style={{position: 'absolute', inset: 0, opacity: cIn * cOut}}>
          <div
            style={{
              position: 'absolute',
              left: 120,
              top: 200,
              width: 840,
              height: 1020,
              overflow: 'hidden',
              borderRadius: 2,
              border: '1px solid rgba(236,230,218,0.22)',
              boxShadow: '0 34px 70px rgba(0,0,0,0.6)',
              backgroundColor: '#e9e6dd',
              transform: `rotate(${-1.1 + 0.4 * prog(t, 7.2, 10.4)}deg)`,
            }}
          >
            <Img
              src={staticFile('docs/sandia_p10_analysis.png')}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                objectPosition: '50% 36%',
                transform: `scale(${1.03 + 0.08 * prog(t, 7.2, 10.4)})`,
                filter: 'contrast(1.04) brightness(0.97) sepia(0.06)',
              }}
            />
            <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(20,14,8,0.10) 0%, rgba(20,14,8,0) 18%, rgba(20,14,8,0) 82%, rgba(20,14,8,0.18) 100%)'}} />
          </div>

          <div style={{position: 'absolute', left: 72, top: 1250, width: 936}}>
            <Display a={a} at={CH.s5c1.start} out={CH.s5c1.end + 0.22} size={70}>
              BUT ONE CRUCIAL DETAIL REMAINED
            </Display>
          </div>
        </div>
      ) : null}

      {/* ---------- PHASE D: the switch, then SAFE on the word (65.4–70.0) ---------- */}
      {t >= 10.4 ? (
        <div style={{position: 'absolute', inset: 0, opacity: dIn}}>
          <div style={{position: 'absolute', left: 72, top: 190, width: 936, textAlign: 'center'}}>
            <Display a={a} at={CH.s5c2a.start} out={CH.s5c2b.start - 0.03} size={68} align="center">
              ITS ARM/SAFE SWITCH
              <br />
              WAS STILL IN THE
            </Display>
            <Display a={a} at={CH.s5c2b.start} out={CH.s5c2b.end + 0.22} size={112} align="center" color="#f5d190">
              SAFE POSITION.
            </Display>
          </div>

          <div
            style={{
              position: 'absolute',
              left: 72,
              top: 440,
              width: 936,
              height: 811,
              borderRadius: 4,
              overflow: 'hidden',
            }}
          >
            <SwitchPanel id="mc772" lit={safeLit} />
          </div>
        </div>
      ) : null}

      <SceneFade t={t} dur={15} inDur={0.28} outDur={0.28} />
    </Background>
  );
};

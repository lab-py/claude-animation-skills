import React from 'react';
import {Background, C, CH, DataReadout, FONT, Panel, SceneFade, eIO, eOut, useT} from '../lib';
import {SafetyChain} from '../components/SafetyChain';
import {SiteDiagram} from '../components/SiteDiagram';

const TIMELINE = [
  {at: 57.48, date: '24 JAN 1961', label: 'MID-AIR BREAK-UP · GOLDSBORO'},
  {at: 58.08, date: 'FEB 1961', label: 'SANDIA SAFETY REPORT SCDR 81-61'},
  {at: 58.78, date: '2014', label: 'FIRST PARTIAL RELEASE'},
  {at: 59.48, date: '2021–2022', label: 'FULLER RELEASE · NNSA / FOIA'},
];

/** SCENE 7 — THE INVESTIGATION (00:48.75–01:01.0), all code-drawn schematics */
export const Scene7: React.FC = () => {
  const t = useT(); // local 0..12.25
  const a = 48.75 + t;

  // phase envelopes
  const aOut = 1 - eIO(a, 50.95, 51.2);
  const bIn = eIO(a, 50.95, 51.18);
  const bOut = 1 - eIO(a, 53.72, 53.95);
  const cIn = eIO(a, 53.72, 53.95);
  const cOut = 1 - eIO(a, 57.28, 57.5);
  const tlIn = eIO(a, 57.32, 57.55);

  // timeline line progress
  const lineP = eIO(a, 57.4, 60.05);

  // phase C: the readout counts the stages as the chain lights, gate closes last
  const C_TIMES = [53.98, 54.24, 54.5, 54.76, 55.02];
  const cStages = Math.round(C_TIMES.reduce((acc, at) => acc + eOut(a, at, at + 0.22), 0));

  return (
    <Background glow="steel" style={{backgroundColor: '#06090c'}}>
      {/* ---------- A: wreckage field to scale ---------- */}
      {a < 51.25 ? (
        <div style={{position: 'absolute', inset: 0, opacity: aOut}}>
          <Panel style={{left: 72, top: 196, width: 936, height: 560}}>
            <div style={{position: 'absolute', inset: 0, padding: '6px 10px 0'}}>
              <SiteDiagram a={a} at={48.95} />
            </div>
          </Panel>
          <div style={{position: 'absolute', left: 72, top: 788, width: 936}}>
            <DataReadout
              a={a}
              at={CH.s7a1.start}
              out={CH.s7a2.start - 0.03}
              label="WRECKAGE FIELD · SCDR 81-61 p. 5"
              value="1 mi"
              unit="W1 SHORT OF WRECKAGE"
              formula="W2 1,500 ft PAST · 1 mi = 5,280 ft"
              color={C.amberBright}
              size={124}
            />
          </div>
        </div>
      ) : null}

      {/* ---------- B: arming path + MC-772 gate ---------- */}
      {a >= 50.95 && a < 53.98 ? (
        <div style={{position: 'absolute', inset: 0, opacity: bIn * bOut}}>
          <Panel style={{left: 72, top: 196, width: 936, height: 560}}>
            <div style={{position: 'absolute', left: 28, top: 24, fontFamily: FONT.mono, fontSize: 20, letterSpacing: '0.16em', color: C.muted}}>
              ARMING PATH · WEAPON 1
            </div>
            <div style={{position: 'absolute', left: 12, right: 12, top: 150}}>
              <SafetyChain
                a={a}
                gate
                times={[50.98, 51.08, 51.18, 51.28, 51.38]}
                gateAt={51.56}
              />
            </div>
            {/* open arm contact */}
            <svg viewBox="0 0 900 210" preserveAspectRatio="xMidYMid meet" style={{position: 'absolute', left: 0, right: 0, bottom: 16, height: 210, width: '100%'}}>
              <g opacity={eOut(a, 51.18, 51.45)}>
                <line x1="120" y1="82" x2="300" y2="82" stroke="#7f97a3" strokeWidth="2.4" />
                <line x1="600" y1="82" x2="780" y2="82" stroke="#7f97a3" strokeWidth="2.4" />
                <circle cx="300" cy="82" r="9" fill="#0a1218" stroke={C.amberBright} strokeWidth="2.4" />
                <circle cx="600" cy="82" r="9" fill="#0a1218" stroke={C.amberBright} strokeWidth="2.4" />
                <line x1="300" y1="74" x2="512" y2="24" stroke={C.amberBright} strokeWidth="3.2" strokeLinecap="round" />
                <circle cx="512" cy="24" r="6" fill={C.amberBright} />
                <line x1="512" y1="24" x2="600" y2="82" stroke={C.amberBright} strokeWidth="1.2" strokeDasharray="4 6" opacity="0.55" />
                <text x="540" y="52" fontFamily={FONT.mono} fontSize="21" fill={C.amberBright} letterSpacing="2.4">OPEN</text>
                <text x="300" y="130" textAnchor="middle" fontFamily={FONT.mono} fontSize="18" fill={C.muted} letterSpacing="2">ARM CONTACT</text>
                <text x="450" y="184" textAnchor="middle" fontFamily={FONT.mono} fontSize="20" fill={C.ink} opacity="0.9" letterSpacing="1.6">
                  MC-772 STAYED IN SAFE · ARM CONTACTS NEVER CLOSED
                </text>
              </g>
            </svg>
          </Panel>
          <div style={{position: 'absolute', left: 72, top: 788, width: 936}}>
            <DataReadout
              a={a}
              at={51.3}
              out={CH.s7b.start - 0.03}
              label="WEAPON 1 · WHY IT DID NOT FIRE"
              value="MC-772"
              unit="SAFE"
              formula="5 STAGES ADVANCED · ARM CONTACT OPEN"
              color={C.amberBright}
              size={128}
            />
          </div>
        </div>
      ) : null}

      {/* ---------- C: how close it came (5/5 stages vs one gate) ---------- */}
      {a >= 53.72 && a < 57.52 ? (
        <div style={{position: 'absolute', inset: 0, opacity: cIn * cOut}}>
          <Panel style={{left: 72, top: 196, width: 936, height: 560}}>
            <div style={{position: 'absolute', left: 28, top: 24, fontFamily: FONT.mono, fontSize: 20, letterSpacing: '0.16em', color: C.muted}}>
              WEAPON 1 · ARMING PATH
            </div>
            <div style={{position: 'absolute', left: 12, right: 12, top: 190}}>
              <SafetyChain
                a={a}
                gate
                times={C_TIMES}
                gateAt={55.26}
              />
            </div>
            <div style={{position: 'absolute', left: 0, right: 0, bottom: 44, display: 'flex', justifyContent: 'center', gap: 18, alignItems: 'center', opacity: eOut(a, 55.26, 55.55)}}>
              <div style={{fontFamily: FONT.mono, fontSize: 20, letterSpacing: '0.14em', color: C.amberBright}}>5 / 5 STAGES PASSED</div>
              <div style={{width: 60, height: 2, backgroundColor: C.amber}} />
              <div style={{fontFamily: FONT.mono, fontSize: 20, letterSpacing: '0.14em', color: C.ink}}>1 GATE CLOSED · SAFE</div>
            </div>
          </Panel>
          <div style={{position: 'absolute', left: 72, top: 788, width: 936}}>
            <DataReadout
              a={a}
              at={CH.s7b.start}
              out={CH.s7b.end + 0.22}
              label="WEAPON 1 · ARMING PATH"
              value={`${cStages} / 5`}
              unit="STAGES ADVANCED"
              formula={cStages < 5 ? 'MC-772 SAFE GATE · ARM CONTACT OPEN' : 'STOPPED AT 1 SWITCH: MC-772 · SAFE'}
              color={C.amberBright}
              size={140}
            />
          </div>
        </div>
      ) : null}

      {/* ---------- D: declassified timeline (silent beat) ---------- */}
      {a >= 57.3 ? (
        <div style={{position: 'absolute', inset: 0, opacity: tlIn}}>
          <Panel style={{left: 72, top: 230, width: 936, height: 760}}>
            <div style={{position: 'absolute', left: 30, top: 26, fontFamily: FONT.mono, fontSize: 20, letterSpacing: '0.16em', color: C.muted}}>
              THE RECORD · DECLASSIFIED
            </div>

            {/* vertical rail */}
            <div style={{position: 'absolute', left: 86, top: 118, width: 2, height: 600, backgroundColor: C.lineSoft}} />
            <div style={{position: 'absolute', left: 86, top: 118, width: 2, height: 600 * lineP, backgroundColor: C.amber}} />

            {TIMELINE.map((ev, i) => {
              const p = eOut(a, ev.at, ev.at + 0.3);
              const y = 118 + i * 160;
              return (
                <div key={ev.date} style={{position: 'absolute', left: 0, top: y, width: 936, height: 140, opacity: p}}>
                  <div
                    style={{
                      position: 'absolute',
                      left: 77,
                      top: 16,
                      width: 20,
                      height: 20,
                      borderRadius: '50%',
                      backgroundColor: p > 0.4 ? C.amberBright : '#0a1218',
                      border: `2px solid ${C.amberBright}`,
                      boxShadow: p > 0.4 ? '0 0 18px rgba(242,194,124,0.45)' : 'none',
                    }}
                  />
                  <div
                    style={{
                      position: 'absolute',
                      left: 136,
                      top: 0,
                      fontFamily: FONT.num,
                      fontWeight: 600,
                      fontSize: 56,
                      lineHeight: 1,
                      letterSpacing: '-0.02em',
                      color: i === 0 ? C.inkStrong : i === 3 ? C.amberBright : C.inkStrong,
                      transform: `translateX(${(1 - p) * 16}px)`,
                    }}
                  >
                    {ev.date}
                  </div>
                  <div
                    style={{
                      position: 'absolute',
                      left: 138,
                      top: 68,
                      fontFamily: FONT.mono,
                      fontSize: 25,
                      lineHeight: 1.2,
                      letterSpacing: '0.06em',
                      color: C.muted,
                      transform: `translateX(${(1 - p) * 16}px)`,
                    }}
                  >
                    {ev.label}
                  </div>
                </div>
              );
            })}

            <div style={{position: 'absolute', left: 30, bottom: 24, fontFamily: FONT.mono, fontSize: 17, letterSpacing: '0.14em', color: C.faint}}>
              SOURCES: SCDR 81-61 · SCDR 101-61 · NARA · NSARCHIVE
            </div>
          </Panel>
        </div>
      ) : null}

      <SceneFade t={t} dur={12.25} inDur={0.28} outDur={0.3} />
    </Background>
  );
};

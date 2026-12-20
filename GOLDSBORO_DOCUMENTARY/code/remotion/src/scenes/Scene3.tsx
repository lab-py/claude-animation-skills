import React from 'react';
import {Background, C, CH, DataReadout, FONT, Fade, Panel, SceneFade, eIO, eOut, fmt, useT} from '../lib';
import {B52Plan} from '../components/B52Plan';

const PLATE = {left: 72, top: 186, width: 936, height: 690};

/** SCENE 3 — THE FAILURE (00:17.75–00:25.0) */
export const Scene3: React.FC = () => {
  const t = useT(); // local 0..7.25
  const a = 17.75 + t;

  const hl = eOut(a, 17.92, 18.55);
  const leakOn = eOut(a, 18.02, 18.85);
  const leak = leakOn * (0.78 + 0.22 * Math.sin(a * 8.5));
  const callout = eOut(a, 18.35, 18.75);

  // live numbers
  const total = 37000 * eOut(a, CH.s3a.start, CH.s3a.start + 1.0);
  const gP = eIO(a, CH.s3c1.start, CH.s3c1.start + 1.3);
  const live = 37000 * gP;

  return (
    <Background glow="red" style={{backgroundColor: '#06090c'}}>
      {/* ---------- B-52G plan-view schematic ---------- */}
      <Panel style={PLATE}>
        <div style={{position: 'absolute', inset: 0, padding: '8px 6px 0'}}>
          <B52Plan id="s3" t={a} highlight={hl} leak={leak} />
        </div>

        {/* callout to the right wing */}
        <div style={{position: 'absolute', left: 28, top: 24, fontFamily: FONT.mono, fontSize: 20, letterSpacing: '0.16em', color: C.muted}}>
          B-52G · PLAN VIEW
        </div>
        <svg viewBox="0 0 900 760" preserveAspectRatio="xMidYMid meet" style={{position: 'absolute', inset: 0, width: '100%', height: '100%'}}>
          <g opacity={callout} stroke={C.amberBright} fill="none">
            <polyline points="792,214 792,332 742,446" strokeWidth="1.5" strokeDasharray="5 5" />
            <circle cx="742" cy="446" r="9" strokeWidth="1.6" />
            <circle cx="742" cy="446" r={9 + 5 * ((a * 1.4) % 1)} strokeWidth="1.2" opacity={1 - ((a * 1.4) % 1)} />
          </g>
        </svg>
        <div
          style={{
            position: 'absolute',
            right: 34,
            top: 30,
            opacity: callout,
            textAlign: 'right',
            fontFamily: FONT.mono,
            fontWeight: 500,
          }}
        >
          <div style={{fontSize: 21, letterSpacing: '0.16em', color: C.amberBright}}>RIGHT WING</div>
          <div style={{fontSize: 18, letterSpacing: '0.1em', color: C.ink, opacity: 0.85, marginTop: 4}}>LEAK · JET FUEL</div>
        </div>
      </Panel>

      {/* ---------- data readouts ---------- */}
      <div style={{position: 'absolute', left: 72, top: 922, width: 936}}>
        <DataReadout
          a={a}
          at={CH.s3a.start}
          out={CH.s3b.start - 0.03}
          label="RIGHT-WING FUEL LEAK"
          value={fmt(total)}
          unit="lb"
          formula="37,000 lb LOST IN UNDER 3 MIN"
          color={C.amberBright}
          size={136}
        />
        <DataReadout
          a={a}
          at={CH.s3b.start}
          out={CH.s3c1.start - 0.03}
          label="AVERAGE LEAK RATE"
          value="12,333"
          unit="lb/min"
          formula="37,000 lb / 3 min = 12,333 lb/min"
          color={C.amberBright}
          size={128}
        />
        <Fade a={a} at={CH.s3c1.start} out={CH.s3c2.start - 0.03} style={{position: 'absolute', left: 0, top: 0, width: 936}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 14, fontFamily: FONT.mono, fontWeight: 500, fontSize: 27, letterSpacing: '0.15em', color: C.amber, marginBottom: 16}}>
            <span style={{display: 'inline-block', width: 34, height: 2, backgroundColor: C.amber, opacity: 0.85}} />
            <span>FUEL LOST · LIVE</span>
          </div>
          <div style={{display: 'flex', alignItems: 'baseline', gap: 18, whiteSpace: 'nowrap'}}>
            <span style={{fontFamily: FONT.num, fontWeight: 600, fontSize: 136, lineHeight: 0.94, letterSpacing: '-0.035em', color: C.amberBright, fontVariantNumeric: 'tabular-nums'}}>
              {fmt(live)}
            </span>
            <span style={{fontFamily: FONT.num, fontWeight: 500, fontSize: 46, color: C.muted}}>lb</span>
          </div>
          {/* draining fuel bar */}
          <div style={{position: 'relative', width: 860, height: 16, marginTop: 24, backgroundColor: 'rgba(127,151,163,0.16)', borderRadius: 8, overflow: 'hidden'}}>
            <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${gP * 100}%`, backgroundColor: C.amber, borderRadius: 8}} />
            <div style={{position: 'absolute', inset: 0, backgroundImage: 'repeating-linear-gradient(90deg, rgba(0,0,0,0.55) 0 2px, transparent 2px 44px)'}} />
          </div>
          <div style={{marginTop: 16, display: 'flex', justifyContent: 'space-between', width: 860, fontFamily: FONT.mono, fontWeight: 500, fontSize: 29, color: C.ink, opacity: 0.9}}>
            <span>0:00</span>
            <span>37,000 lb / 3 min</span>
            <span>3:00</span>
          </div>
        </Fade>
        <DataReadout
          a={a}
          at={CH.s3c2.start}
          out={CH.s3c2.end + 0.22}
          label="B-52G KEEP 19 · CREW"
          value="8"
          unit="ABOARD"
          formula="RTB: SEYMOUR JOHNSON AFB"
          size={140}
        />
      </div>

      <SceneFade t={t} dur={7.25} inDur={0.28} outDur={0.3} />
    </Background>
  );
};

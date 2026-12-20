import React, {CSSProperties} from 'react';
import {C, FONT, eOut} from '../lib';

/**
 * Weapon 1 safety sequence schematic (SCDR 81-61 p. 11 / Fig. 4), simplified.
 * Five stages light in order at the supplied times; an optional sixth block is
 * the MC-772 Arm/Safe gate that stopped the sequence.
 */
const STEPS = [
  {code: 'LANYARD', line1: 'SAFING PINS', line2: 'REMOVED'},
  {code: 'CHUTES', line1: '28 + 100 ft', line2: 'PILOT CHUTE'},
  {code: 'MC-832', line1: 'BAROSWITCH', line2: 'CLOSED'},
  {code: 'POWER', line1: 'BATTERY + GEN', line2: 'ACTIVATED'},
  {code: 'MC-543', line1: 'TIMER CLOSED', line2: 'AT 42 s'},
];

export const SafetyChain: React.FC<{
  a: number;
  times: number[];
  gate?: boolean;
  gateAt?: number;
  style?: CSSProperties;
}> = ({a, times, gate = false, gateAt, style}) => {
  const boxW = gate ? 126 : 142;
  const gap = gate ? 8 : 12;
  const conn = gate ? 10 : 18;
  const pad = gate ? '16px 4px 14px' : '22px 8px 20px';
  const codeSize = gate ? 22 : 26;
  const lineSize = gate ? 14 : 17;
  const idxSize = gate ? 17 : 20;
  const gateP = gateAt !== undefined ? eOut(a, gateAt, gateAt + 0.25) : 1;

  return (
    <div style={{display: 'flex', alignItems: 'center', justifyContent: 'center', width: '100%', ...style}}>
      {STEPS.map((s, i) => {
        const p = eOut(a, times[i], times[i] + 0.22);
        const lit = p > 0.35;
        return (
          <React.Fragment key={s.code}>
            {i > 0 ? <div style={{width: conn, height: 2, backgroundColor: p > 0.05 ? C.amber : C.line, margin: '0 2px'}} /> : null}
            <div
              style={{
                width: boxW,
                flex: '0 0 auto',
                padding: pad,
                borderRadius: 6,
                border: `1.5px solid rgba(242,194,124,${0.22 + 0.78 * p})`,
                backgroundColor: `rgba(242,194,124,${0.10 * p})`,
                boxShadow: p > 0.5 ? '0 0 26px rgba(242,194,124,0.12)' : 'none',
                textAlign: 'center',
                transform: `translateY(${(1 - p) * 8}px)`,
              }}
            >
              <div style={{fontFamily: FONT.mono, fontSize: idxSize, lineHeight: 1, letterSpacing: '0.12em', color: lit ? C.amberBright : C.faint, marginBottom: 7}}>
                {String(i + 1).padStart(2, '0')}
              </div>
              <div style={{fontFamily: FONT.num, fontWeight: 600, fontSize: codeSize, lineHeight: 1.05, color: lit ? C.inkStrong : C.muted, whiteSpace: 'nowrap'}}>
                {s.code}
              </div>
              <div style={{marginTop: 8, fontFamily: FONT.mono, fontSize: lineSize, lineHeight: 1.34, letterSpacing: '0.01em', color: lit ? C.ink : C.faint}}>
                {s.line1}
                <br />
                {s.line2}
              </div>
            </div>
          </React.Fragment>
        );
      })}
      {gate ? (
        <>
          <div style={{width: gap, height: 2, backgroundColor: gateP > 0.05 ? C.amber : C.line, margin: '0 2px'}} />
          <div
            style={{
              width: 124,
              flex: '0 0 auto',
              padding: '16px 6px 14px',
              borderRadius: 6,
              border: `2px solid rgba(242,194,124,${0.3 + 0.7 * gateP})`,
              backgroundColor: `rgba(242,194,124,${0.14 * gateP})`,
              boxShadow: gateP > 0.5 ? '0 0 34px rgba(242,194,124,0.2)' : 'none',
              textAlign: 'center',
            }}
          >
            <div style={{fontFamily: FONT.mono, fontSize: 17, lineHeight: 1, letterSpacing: '0.12em', color: C.amberBright, marginBottom: 7}}>
              GATE
            </div>
            <div style={{fontFamily: FONT.num, fontWeight: 600, fontSize: 26, lineHeight: 1.05, color: C.inkStrong}}>MC-772</div>
            <div style={{marginTop: 8, fontFamily: FONT.mono, fontSize: 17, lineHeight: 1.34, color: C.amberBright, letterSpacing: '0.06em'}}>
              ARM/SAFE
              <br />
              SAFE
            </div>
          </div>
        </>
      ) : null}
    </div>
  );
};

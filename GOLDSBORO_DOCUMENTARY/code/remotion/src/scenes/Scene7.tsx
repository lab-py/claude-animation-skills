import React from 'react';
import {Img, staticFile} from 'remotion';
import {Background, C, CH, Display, FONT, SceneFade, eOut, prog, useT} from '../lib';

const SHEET = {left: 140, top: 158, width: 800, height: 1006};

const DocSheet: React.FC<{
  src: string;
  pos: string;
  zoom: number;
  rotate: number;
  filter?: string;
}> = ({src, pos, zoom, rotate, filter = 'contrast(1.04) brightness(0.97) sepia(0.06)'}) => (
  <div
    style={{
      position: 'absolute',
      left: SHEET.left,
      top: SHEET.top,
      width: SHEET.width,
      height: SHEET.height,
      overflow: 'hidden',
      borderRadius: 2,
      border: '1px solid rgba(236,230,218,0.22)',
      boxShadow: '0 34px 70px rgba(0,0,0,0.62)',
      backgroundColor: '#e9e6dd',
      transform: `rotate(${rotate}deg)`,
    }}
  >
    <Img
      src={staticFile(src)}
      style={{
        width: '100%',
        height: '100%',
        objectFit: 'cover',
        objectPosition: pos,
        transform: `scale(${zoom})`,
        filter,
      }}
    />
    <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(20,14,8,0.10) 0%, rgba(20,14,8,0) 16%, rgba(20,14,8,0) 84%, rgba(20,14,8,0.2) 100%)'}} />
  </div>
);

/** SCENE 7 — THE INVESTIGATION (01:22–01:38) */
export const Scene7: React.FC = () => {
  const t = useT(); // local 0..16
  const a = 82 + t;

  // phase envelopes (local seconds)
  const d1Out = 1 - eOut(t, 2.12, 2.35);
  const d2In = eOut(t, 2.2, 2.44);
  const d2Out = 1 - eOut(t, 4.92, 5.14);
  const d3In = eOut(t, 5.02, 5.28);
  const d3Out = 1 - eOut(t, 8.72, 8.95);
  const tlIn = eOut(t, 8.85, 9.15);

  // timeline cards, one at a time during the silent passage
  const cards = [
    {date: '24 JAN 1961', title: 'MID-AIR BREAKUP NEAR GOLDSBORO', at: 91.25, out: 93.3},
    {date: 'FEB 1961', title: 'SANDIA SAFETY ANALYSES', at: 93.4, out: 95.45},
    {date: '2014–2022', title: 'THE RECORD BECOMES PUBLIC', at: 95.55, out: 97.72},
  ];

  return (
    <Background glow="steel" style={{backgroundColor: '#06090c'}}>
      {/* ---------- DOC 1: NARA / Sandia internal review memo (82.0–84.3) ---------- */}
      {t < 2.4 ? (
        <div style={{position: 'absolute', inset: 0, opacity: eOut(t, 0.1, 0.5) * d1Out}}>
          <DocSheet
            src="docs/nara_memo_2.jpg"
            pos="50% 42%"
            zoom={1.03 + 0.07 * prog(t, 0, 3.2)}
            rotate={-1.2 + 0.5 * prog(t, 0, 3.2)}
            filter="contrast(1.06) brightness(0.95) sepia(0.14)"
          />
          <div style={{position: 'absolute', left: 72, top: 1225, width: 936}}>
            <Display a={a} at={CH.s7a1.start} out={CH.s7a2.start - 0.03} size={74}>
              INVESTIGATORS EXAMINED
              <br />
              THE WRECKAGE
            </Display>
          </div>
        </div>
      ) : null}

      {/* ---------- DOC 2: Sandia SCDR 81-61 p.11 (84.2–87.1) ---------- */}
      {t >= 2.18 && t < 5.15 ? (
        <div style={{position: 'absolute', inset: 0, opacity: d2In * d2Out}}>
          <DocSheet
            src="docs/sandia_p10_analysis.png"
            pos="50% 36%"
            zoom={1.03 + 0.08 * prog(t, 2.2, 5.0)}
            rotate={1.0 - 0.4 * prog(t, 2.2, 5.0)}
          />
          <div style={{position: 'absolute', left: 72, top: 1225, width: 936}}>
            <Display a={a} at={CH.s7a2.start} out={CH.s7a2.end + 0.20} size={68}>
              SERIOUS QUESTIONS ABOUT
              <br />
              NUCLEAR WEAPON SAFETY
            </Display>
          </div>
        </div>
      ) : null}

      {/* ---------- DOC 3: Sandia SCDR 81-61 p.14 (87.0–91.0) ---------- */}
      {t >= 5.0 && t < 8.96 ? (
        <div style={{position: 'absolute', inset: 0, opacity: d3In * d3Out}}>
          <DocSheet
            src="docs/sandia_p13_mc772.png"
            pos="50% 40%"
            zoom={1.03 + 0.08 * prog(t, 5.05, 8.8)}
            rotate={-0.9 + 0.4 * prog(t, 5.05, 8.8)}
          />
          <div style={{position: 'absolute', left: 72, top: 1225, width: 936}}>
            <Display a={a} at={CH.s7b.start} out={CH.s7b.end + 0.22} size={68}>
              HOW CLOSE A
              <br />
              ROUTINE FLIGHT
              <br />
              CAME TO CATASTROPHE
            </Display>
          </div>
        </div>
      ) : null}

      {/* ---------- TIMELINE: one card at a time (91.0–98.0) ---------- */}
      {t >= 8.85 ? (
        <div style={{position: 'absolute', inset: 0, opacity: tlIn}}>
          <div style={{position: 'absolute', left: 72, top: 700, width: 936, textAlign: 'center'}}>
            {cards.map((c) => (
              <div key={c.date}>
                <Display a={a} at={c.at} out={c.out} size={58} align="center" color={C.amberBright} style={{fontFamily: FONT.num, fontWeight: 600, letterSpacing: '0.02em'}}>
                  {c.date}
                </Display>
                <Display a={a} at={c.at} out={c.out} size={40} align="center" style={{marginTop: 20, letterSpacing: '0.01em'}}>
                  {c.title}
                </Display>
              </div>
            ))}
          </div>
        </div>
      ) : null}

      <SceneFade t={t} dur={16} inDur={0.28} outDur={0.3} />
    </Background>
  );
};

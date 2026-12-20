import React from 'react';
import {AbsoluteFill, OffthreadVideo, staticFile} from 'remotion';
import {C, CH, DataReadout, FONT, LineReveal, MARKS, SceneFade, eOut, prog, useT} from '../lib';

const STAGE_TIMES = [4.92, 5.26, 5.6, 5.94, 6.28];

/** SCENE 1 — THE HOOK (00:00–00:07.75) */
export const Scene1: React.FC = () => {
  const t = useT(); // local 0..7.75 = absolute seconds
  const a = t;
  const videoIn = eOut(t, 0.22, 1.0);
  const titleIn = MARKS.titleReveal;
  const titleOut = 1 - eOut(t, CH.s1a.end - 0.10, CH.s1a.end + 0.14);
  const scale = 1.07 + 0.11 * prog(t, 0, 7.75);
  const tx = -12 + 20 * prog(t, 0, 7.75);
  const gateP = eOut(a, 6.44, 6.7);

  return (
    <AbsoluteFill style={{backgroundColor: '#040506', overflow: 'hidden'}}>
      <AbsoluteFill style={{opacity: videoIn}}>
        <AbsoluteFill style={{transform: `scale(${scale}) translate(${tx}px, ${-8 + 14 * prog(t, 0, 7.75)}px)`}}>
          <OffthreadVideo
            src={staticFile('footage/clip_clouds.mp4')}
            startFrom={6}
            muted
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'cover',
              objectPosition: '50% 44%',
              filter: 'grayscale(0.18) contrast(1.1) brightness(0.70) saturate(0.78) sepia(0.08)',
            }}
          />
        </AbsoluteFill>
      </AbsoluteFill>

      {/* cinematic gradients */}
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(180deg, rgba(3,5,7,0.90) 0%, rgba(3,5,7,0.62) 18%, rgba(3,5,7,0.0) 42%, rgba(3,5,7,0.0) 56%, rgba(3,5,7,0.68) 82%, rgba(3,5,7,0.94) 100%)',
        }}
      />

      {/* title block, revealed as the narration starts */}
      <div style={{position: 'absolute', left: 72, top: 210, width: 940, opacity: titleOut}}>
        <LineReveal t={t} at={titleIn} dur={0.7}>
          <div
            style={{
              fontFamily: FONT.body,
              fontWeight: 700,
              fontSize: 42,
              lineHeight: 1.1,
              letterSpacing: '0.2em',
              color: C.amberBright,
              textShadow: '0 2px 18px rgba(0,0,0,0.65)',
            }}
          >
            THE NUCLEAR BOMB
          </div>
        </LineReveal>
        <LineReveal t={t} at={titleIn + 0.12} dur={0.8} style={{marginTop: 18}}>
          <div
            style={{
              fontFamily: FONT.display,
              fontWeight: 800,
              fontSize: 98,
              lineHeight: 0.96,
              letterSpacing: '-0.018em',
              color: C.inkStrong,
              textShadow: '0 4px 26px rgba(0,0,0,0.72)',
            }}
          >
            AMERICA ALMOST
          </div>
        </LineReveal>
        <LineReveal t={t} at={titleIn + 0.26} dur={0.8}>
          <div
            style={{
              fontFamily: FONT.display,
              fontWeight: 800,
              fontSize: 98,
              lineHeight: 1.0,
              letterSpacing: '-0.018em',
              color: C.inkStrong,
              textShadow: '0 4px 26px rgba(0,0,0,0.72)',
            }}
          >
            DROPPED ON ITSELF
          </div>
        </LineReveal>
        <LineReveal t={t} at={titleIn + 0.5} dur={0.7} style={{marginTop: 30}}>
          <div
            style={{
              fontFamily: FONT.mono,
              fontWeight: 500,
              fontSize: 30,
              letterSpacing: '0.18em',
              color: C.ink,
              opacity: 0.86,
              textShadow: '0 2px 12px rgba(0,0,0,0.7)',
            }}
          >
            GOLDSBORO · 24 JAN 1961
          </div>
        </LineReveal>
      </div>

      {/* hook schematic: five arming stages run, the MC-772 gate stays SAFE */}
      {t >= CH.s1b.start - 0.05 ? (
        <div style={{position: 'absolute', left: 72, top: 360, width: 936}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 8}}>
            {STAGE_TIMES.map((at, i) => {
              const p = eOut(a, at, at + 0.2);
              return (
                <React.Fragment key={i}>
                  {i > 0 ? <div style={{width: 16, height: 2, backgroundColor: p > 0.1 ? C.amber : C.line}} /> : null}
                  <div
                    style={{
                      width: 104,
                      height: 104,
                      borderRadius: 6,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      fontFamily: FONT.num,
                      fontWeight: 600,
                      fontSize: 46,
                      color: p > 0.5 ? '#1a1208' : C.muted,
                      border: `1.5px solid rgba(242,194,124,${0.25 + 0.75 * p})`,
                      backgroundColor: `rgba(242,194,124,${0.92 * p})`,
                      opacity: eOut(a, CH.s1b.start - 0.02, CH.s1b.start + 0.22),
                    }}
                  >
                    {i + 1}
                  </div>
                </React.Fragment>
              );
            })}
            <div style={{width: 28, height: 2, backgroundColor: gateP > 0.1 ? C.amber : C.line, margin: '0 6px'}} />
            <div
              style={{
                height: 104,
                padding: '0 22px',
                borderRadius: 6,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                border: `2px solid rgba(242,194,124,${0.3 + 0.7 * gateP})`,
                backgroundColor: `rgba(242,194,124,${0.12 * gateP})`,
                boxShadow: gateP > 0.5 ? '0 0 36px rgba(242,194,124,0.22)' : 'none',
                opacity: eOut(a, CH.s1b.start - 0.02, CH.s1b.start + 0.22),
              }}
            >
              <div style={{fontFamily: FONT.mono, fontSize: 20, letterSpacing: '0.14em', color: C.amberBright}}>MC-772</div>
              <div style={{fontFamily: FONT.num, fontWeight: 600, fontSize: 34, lineHeight: 1.1, color: C.inkStrong}}>SAFE</div>
            </div>
          </div>

          <DataReadout
            a={a}
            at={6.44}
            out={CH.s1b.end + 0.22}
            label="WEAPON 1 · ARMING SEQUENCE"
            value="5 / 5"
            unit="STAGES ADVANCED"
            formula="STOPPED AT ONE GATE: MC-772 · SAFE"
            size={132}
            style={{marginTop: 96}}
          />
        </div>
      ) : null}

      <SceneFade t={t} dur={7.75} inDur={0.42} outDur={0.26} />
    </AbsoluteFill>
  );
};

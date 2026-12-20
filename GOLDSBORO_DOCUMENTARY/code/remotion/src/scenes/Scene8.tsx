import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {Background, C, CH, Display, FONT, LineReveal, MARKS, SceneFade, eIO, eOut, prog, useT} from '../lib';
import {LM, MapSvg, VB_REGION, VB_STATE, VB_ZOOM, lerpVB, toScreen, zoomVB} from '../components/MapView';
import {MapMarkers} from '../components/MapMarkers';

/** SCENE 8 — THE ENDING (01:38–01:55) */
export const Scene8: React.FC = () => {
  const t = useT(); // local 0..17
  const a = 98 + t;

  // phase envelopes
  const aOut = 1 - eOut(t, 5.0, 5.25);
  const mapIn = eOut(t, 5.22, 5.5);
  const mapOut = 1 - eOut(t, 9.8, 10.05);
  const blackIn = prog(t, 9.95, 10.25);

  // map camera
  const stage = {left: 72, top: 190, width: 936, height: 655.2};
  const p1 = eIO(t, 5.35, 8.05);
  const p2 = eIO(t, 8.05, 9.8);
  const zoomed = zoomVB(VB_ZOOM, 1.0);
  const drift = zoomVB(zoomed, 0.95, 533, 138);
  const vb = lerpVB(lerpVB(VB_STATE, VB_REGION, p1), drift, p2);
  const fS = toScreen(LM.faro, vb, stage);
  const rings = (t * 0.85) % 1;

  // final title starts on the spoken place name
  const titleAt = MARKS.finalTitle - 98;
  const titleFade = 1 - prog(t, 16.25, 17.0);

  return (
    <Background glow="amber" style={{backgroundColor: '#06090c'}}>
      {/* ---------- PHASE A: archival rural North Carolina photograph (98.0–103.3) ---------- */}
      {t < 5.35 ? (
        <div style={{position: 'absolute', inset: 0, opacity: eOut(t, 0.1, 0.5) * aOut}}>
          <div
            style={{
              position: 'absolute',
              left: 0,
              top: 232,
              width: 1080,
              height: 754,
              overflow: 'hidden',
              backgroundColor: '#0c1114',
            }}
          >
            <Img
              src={staticFile('photos/loc_wake_hay_1939.jpg')}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                objectPosition: '50% 50%',
                transform: `scale(${1.06 + 0.09 * prog(t, 0, 5.3)}) translateX(${16 - 32 * prog(t, 0, 5.3)}px)`,
                filter: 'sepia(0.42) grayscale(0.22) contrast(1.1) brightness(0.8) saturate(0.6)',
              }}
            />
            <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(5,8,11,0.86) 0%, rgba(5,8,11,0.06) 24%, rgba(5,8,11,0) 62%, rgba(5,8,11,0.92) 100%)'}} />
          </div>

          <div style={{position: 'absolute', left: 72, top: 1030, width: 936}}>
            <Display a={a} at={CH.s8a.start} out={CH.s8a.end + 0.22} size={64}>
              ONE OF THE MOST ALARMING
              <br />
              NUCLEAR ACCIDENTS
              <br />
              IN AMERICAN HISTORY
            </Display>
          </div>
        </div>
      ) : null}

      {/* ---------- PHASE B: slow map zoom (103.3–108.0) ---------- */}
      {t >= 5.2 && t < 10.15 ? (
        <div style={{position: 'absolute', inset: 0, opacity: mapIn * mapOut}}>
          <div
            style={{
              position: 'absolute',
              left: stage.left,
              top: stage.top,
              width: stage.width,
              height: stage.height,
              overflow: 'hidden',
              borderRadius: 3,
              border: `1px solid ${C.line}`,
              backgroundColor: '#09131a',
              boxShadow: '0 26px 60px rgba(0,0,0,0.45)',
            }}
          >
            <MapSvg id="s8" vb={vb} counties={eOut(t, 5.4, 7.0) * 0.85} wayne={eOut(t, 6.5, 7.2)} />
            <MapMarkers fS={fS} rings={rings} />
          </div>

          <div style={{position: 'absolute', left: 72, top: 884, width: 936}}>
            <Display a={a} at={CH.s8b.start} out={CH.s8b.end + 0.22} size={66}>
              FOR YEARS, THE STORY
              <br />
              STAYED OUT OF PUBLIC VIEW
            </Display>
          </div>
        </div>
      ) : null}

      {/* ---------- PHASE C: black + final title (108.0–115.0) ---------- */}
      {t >= 9.9 ? (
        <AbsoluteFill style={{backgroundColor: '#000', opacity: blackIn, zIndex: 200}} />
      ) : null}
      {t >= titleAt ? (
        <AbsoluteFill style={{zIndex: 210, opacity: titleFade, alignItems: 'center', justifyContent: 'center'}}>
          <div style={{position: 'absolute', left: 0, top: 740, width: 1080, textAlign: 'center'}}>
            <LineReveal
              t={t}
              at={titleAt}
              dur={0.95}
              style={{display: 'inline-block'}}
              innerStyle={{
                fontFamily: FONT.display,
                fontWeight: 800,
                fontSize: 142,
                lineHeight: 1.0,
                letterSpacing: '-0.015em',
                color: C.inkStrong,
              }}
            >
              GOLDSBORO
            </LineReveal>
          </div>

          <div style={{position: 'absolute', left: 0, top: 910, width: 1080, textAlign: 'center', opacity: eOut(t, titleAt + 0.35, titleAt + 0.95)}}>
            <div style={{fontFamily: FONT.display, fontWeight: 700, fontSize: 78, lineHeight: 1.0, letterSpacing: '0.1em', color: C.amberBright}}>
              — 1961 —
            </div>
          </div>
        </AbsoluteFill>
      ) : null}

      <SceneFade t={t} dur={17} inDur={0.3} outDur={0} />
    </Background>
  );
};

import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {Background, C, CH, DataReadout, FONT, LineReveal, MARKS, SceneFade, eIO, eOut, prog, useT} from '../lib';
import {LM, MapSvg, VB_REGION, VB_STATE, VB_ZOOM, lerpVB, zoomVB} from '../components/MapView';
import {MapMarkers} from '../components/MapMarkers';

const STAGE = {left: 72, top: 196, width: 936, height: 600};

/** SCENE 8 — THE ENDING (01:01.0–01:14.5) */
export const Scene8: React.FC = () => {
  const t = useT(); // local 0..13.5
  const a = 61.0 + t;

  // phase envelopes
  const aOut = 1 - eIO(a, 64.55, 64.85);
  const mapIn = eIO(a, 64.62, 64.92);
  const blackIn = prog(a, 67.72, 68.02);

  // map camera
  const p1 = eIO(a, 64.68, 66.4);
  const p2 = eIO(a, 66.4, 67.75);
  const zoomed = zoomVB(VB_ZOOM, 1.0);
  const drift = zoomVB(zoomed, 0.95, 533, 138);
  const vb = lerpVB(lerpVB(VB_STATE, VB_REGION, p1), drift, p2);
  const rings = ((a - 64.6) * 0.85) % 1;

  // final title starts on the spoken place name
  const titleAt = MARKS.finalTitle;
  const titleFade = 1 - prog(a, 73.25, 74.05);

  return (
    <Background glow="amber" style={{backgroundColor: '#06090c'}}>
      {/* ---------- PHASE A: 1939 rural North Carolina photograph + yield comparison ---------- */}
      {a < 64.9 ? (
        <div style={{position: 'absolute', inset: 0, opacity: eOut(a, 61.08, 61.5) * aOut}}>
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
                transform: `scale(${1.06 + 0.09 * prog(a, 61.0, 64.8)}) translateX(${16 - 32 * prog(a, 61.0, 64.8)}px)`,
                filter: 'sepia(0.42) grayscale(0.22) contrast(1.1) brightness(0.8) saturate(0.6)',
              }}
            />
            <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(5,8,11,0.86) 0%, rgba(5,8,11,0.06) 24%, rgba(5,8,11,0) 62%, rgba(5,8,11,0.94) 100%)'}} />
          </div>

          <div style={{position: 'absolute', left: 72, top: 1010, width: 936}}>
            <DataReadout
              a={a}
              at={CH.s8a.start}
              out={CH.s8b.start - 0.03}
              label="2 × MK 39 · 3.8 Mt EACH"
              value="~ 500×"
              unit="HIROSHIMA"
              formula="3.8 Mt ~ 250 × 15 kt · 2 BOMBS = 7.6 Mt"
              color={C.amberBright}
              size={144}
            />
          </div>
        </div>
      ) : null}

      {/* ---------- PHASE B: map zoom + declassification arithmetic ---------- */}
      {a >= 64.6 && a < 68.1 ? (
        <div style={{position: 'absolute', inset: 0, opacity: mapIn}}>
          <div
            style={{
              position: 'absolute',
              left: STAGE.left,
              top: STAGE.top,
              width: STAGE.width,
              height: STAGE.height,
              overflow: 'hidden',
              borderRadius: 4,
              border: `1px solid ${C.line}`,
              backgroundColor: '#09131a',
              boxShadow: '0 26px 60px rgba(0,0,0,0.45)',
            }}
          >
            <MapSvg id="s8" vb={vb} counties={eOut(a, 64.75, 66.0) * 0.85} wayne={eOut(a, 65.6, 66.3)}>
              <MapMarkers x={LM.faro.x} y={LM.faro.y} rings={rings} scale={vb[3] / 651} />
            </MapSvg>
          </div>

          <div style={{position: 'absolute', left: 72, top: 862, width: 936}}>
            <DataReadout
              a={a}
              at={CH.s8b.start}
              out={CH.s8b.end + 0.22}
              label="DECLASSIFICATION · 1961-2014"
              value="53"
              unit="YEARS"
              formula="FIRST PARTIAL RELEASE IN 2014 · FULLER RELEASE 2021–22 (61 YEARS)"
              color={C.amberBright}
              size={140}
            />
          </div>
        </div>
      ) : null}

      {/* ---------- PHASE C: black + final title ---------- */}
      {a >= 67.7 ? <AbsoluteFill style={{backgroundColor: '#000', opacity: blackIn, zIndex: 200}} /> : null}
      {a >= titleAt - 0.02 ? (
        <AbsoluteFill style={{zIndex: 210, opacity: titleFade, alignItems: 'center', justifyContent: 'center'}}>
          <div style={{position: 'absolute', left: 0, top: 740, width: 1080, textAlign: 'center'}}>
            <LineReveal
              t={t}
              at={titleAt - 61}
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

          <div style={{position: 'absolute', left: 0, top: 910, width: 1080, textAlign: 'center', opacity: eOut(a, titleAt + 0.35, titleAt + 0.95)}}>
            <div style={{fontFamily: FONT.display, fontWeight: 700, fontSize: 78, lineHeight: 1.0, letterSpacing: '0.1em', color: C.amberBright}}>
              — 1961 —
            </div>
          </div>

          <div style={{position: 'absolute', left: 0, top: 1052, width: 1080, textAlign: 'center', opacity: eOut(a, titleAt + 0.6, titleAt + 1.2)}}>
            <div style={{fontFamily: FONT.mono, fontWeight: 500, fontSize: 30, letterSpacing: '0.18em', color: C.muted}}>
              35.49°N · 77.86°W
            </div>
          </div>
        </AbsoluteFill>
      ) : null}

      <SceneFade t={t} dur={13.5} inDur={0.26} outDur={0} />
    </Background>
  );
};

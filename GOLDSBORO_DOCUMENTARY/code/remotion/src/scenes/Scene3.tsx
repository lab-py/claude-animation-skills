import React from 'react';
import {OffthreadVideo, staticFile} from 'remotion';
import {Background, C, CH, Display, SceneFade, eOut, prog, useT} from '../lib';
import {B52Plan} from '../components/B52Plan';

/** SCENE 3 — THE FAILURE (00:25–00:42) */
export const Scene3: React.FC = () => {
  const t = useT(); // local 0..17
  const a = 25 + t;

  // Phase envelopes: A = profile footage, B = fuel-leak diagram, C = head-on footage
  const aOut = 1 - eOut(t, 2.78, 3.02);
  const bIn = eOut(t, 2.95, 3.2);
  const bOut = 1 - eOut(t, 7.5, 7.72);
  const cIn = eOut(t, 7.42, 7.68);

  // Diagram animation
  const hl = eOut(t, 3.05, 4.0);
  const leakOn = eOut(t, 3.0, 3.9);
  const leakIntensity = leakOn * (0.78 + 0.22 * Math.sin(t * 8.5));

  const cZoom = 1.03 + 0.10 * prog(t, 7.4, 17.0);

  return (
    <Background glow="red" style={{backgroundColor: '#06090c'}}>
      {/* ---------- PHASE A: archival profile (25.0–28.0) ---------- */}
      {t < 3.1 ? (
        <div style={{position: 'absolute', inset: 0, opacity: aOut}}>
          <div style={{position: 'absolute', left: 0, top: 206, width: 1080, height: 810, overflow: 'hidden'}}>
            <OffthreadVideo
              src={staticFile('footage/clip_profile.mp4')}
              startFrom={12}
              muted
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                transform: `scale(${1.04 + 0.05 * prog(t, 0, 3.2)}) translateX(${-8 + 16 * prog(t, 0, 3.2)}px)`,
                filter: 'grayscale(0.22) contrast(1.1) brightness(0.78) saturate(0.72) sepia(0.06)',
              }}
            />
            <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(5,8,11,0.82) 0%, rgba(5,8,11,0.05) 26%, rgba(5,8,11,0.0) 68%, rgba(5,8,11,0.9) 100%)'}} />
          </div>

          <div style={{position: 'absolute', left: 72, top: 1060, width: 936}}>
            <Display a={a} at={CH.s3a.start} out={CH.s3a.end + 0.22} size={88}>
              THEN DISASTER BEGAN.
            </Display>
          </div>
        </div>
      ) : null}

      {/* ---------- PHASE B: fuel-leak diagram (28.0–32.6) ---------- */}
      {t >= 2.9 && t < 7.8 ? (
        <div style={{position: 'absolute', inset: 0, opacity: bIn * bOut}}>
          {/* diagram stage */}
          <div
            style={{
              position: 'absolute',
              left: 72,
              top: 292,
              width: 936,
              height: 700,
              borderRadius: 3,
              border: `1px solid ${C.line}`,
              overflow: 'hidden',
              background: 'radial-gradient(700px 520px at 50% 44%, #11202a 0%, #0b151c 58%, #081015 100%)',
              boxShadow: '0 26px 60px rgba(0,0,0,0.42)',
            }}
          >
            <div
              style={{
                position: 'absolute',
                inset: 0,
                backgroundImage:
                  'linear-gradient(rgba(127,151,163,0.07) 1px, transparent 1px), linear-gradient(90deg, rgba(127,151,163,0.07) 1px, transparent 1px)',
                backgroundSize: '52px 52px',
                maskImage: 'radial-gradient(ellipse at 50% 45%, black 30%, transparent 82%)',
              }}
            />
            <div style={{position: 'absolute', inset: 0, padding: '8px 6px 0'}}>
              <B52Plan id="s3" t={t} highlight={hl} leak={leakIntensity} />
            </div>
          </div>

          {/* lower display block */}
          <div style={{position: 'absolute', left: 72, top: 1036, width: 936}}>
            <Display a={a} at={CH.s3b.start} out={CH.s3c1.start - 0.03} size={78}>
              A SEVERE FUEL LEAK
              <br />
              ON THE RIGHT WING
            </Display>
            <Display a={a} at={CH.s3c1.start} out={CH.s3c2.start - 0.03} size={78}>
              THE AIRCRAFT STARTED
              <br />
              LOSING FUEL
            </Display>
          </div>
        </div>
      ) : null}

      {/* ---------- PHASE C: head-on archival footage (32.5–42.0) ---------- */}
      {t >= 7.3 ? (
        <div style={{position: 'absolute', inset: 0, opacity: cIn}}>
          <div style={{position: 'absolute', left: 0, top: 196, width: 1080, height: 810, overflow: 'hidden'}}>
            <OffthreadVideo
              src={staticFile('footage/clip_headon.mp4')}
              startFrom={4}
              muted
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                transform: `scale(${cZoom}) translateY(${6 - 10 * prog(t, 7.4, 17.0)}px)`,
                filter: 'grayscale(0.3) contrast(1.12) brightness(0.72) saturate(0.7) sepia(0.05)',
              }}
            />
            <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(5,8,11,0.85) 0%, rgba(5,8,11,0.05) 26%, rgba(5,8,11,0.0) 66%, rgba(5,8,11,0.92) 100%)'}} />
          </div>

          <div style={{position: 'absolute', left: 72, top: 1052, width: 936}}>
            <Display a={a} at={CH.s3c2.start} out={CH.s3c2.end + 0.22} size={78}>
              THE CREW STRUGGLED
              <br />
              TO KEEP CONTROL.
            </Display>
          </div>
        </div>
      ) : null}

      <SceneFade t={t} dur={17} inDur={0.28} outDur={0.36} />
    </Background>
  );
};

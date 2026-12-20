import React from 'react';
import {Img, staticFile} from 'remotion';
import {Background, C, CH, Display, SceneFade, eIO, eOut, prog, useT} from '../lib';
import {LM, MAP, MapSvg, VB_STATE, pointOnPolyline} from '../components/MapView';

/** SCENE 2 — THE MISSION (00:10–00:25) */
export const Scene2: React.FC = () => {
  const t = useT(); // local 0..15
  const a = 10 + t; // absolute seconds
  const photoIn = eOut(a, 10.15, 10.7);
  const swap = eIO(a, 13.5, 13.95);
  const mapIn = eIO(a, 19.55, 19.95);
  const routeP = eIO(a, 19.85, 22.6);
  const pulse = (a * 0.85) % 1;
  const marker = pointOnPolyline(MAP.route.all, routeP);
  const mapScale = 1.012 + 0.026 * eIO(a, 19.6, 25.0);

  return (
    <Background glow="steel">
      {/* ---------- photo plate ---------- */}
      <div
        style={{
          position: 'absolute',
          left: 72,
          top: 232,
          width: 936,
          height: 624,
          overflow: 'hidden',
          borderRadius: 2,
          border: `1px solid ${C.line}`,
          backgroundColor: '#0a1015',
          opacity: photoIn * (1 - mapIn),
          boxShadow: '0 26px 60px rgba(0,0,0,0.45)',
        }}
      >
        <Img
          src={staticFile('photos/b52g_in_flight_01.jpg')}
          style={{
            position: 'absolute',
            inset: 0,
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            objectPosition: '50% 46%',
            opacity: 1 - swap,
            transform: `scale(${1.06 + 0.07 * prog(a, 10, 14)}) translateX(${-10 + 18 * prog(a, 10, 14)}px)`,
            filter: 'contrast(1.07) saturate(0.8) brightness(0.9) sepia(0.08)',
          }}
        />
        <Img
          src={staticFile('photos/b52g_in_flight_02.jpg')}
          style={{
            position: 'absolute',
            inset: 0,
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            objectPosition: '50% 50%',
            opacity: swap,
            transform: `scale(${1.04 + 0.05 * prog(a, 13.5, 20.0)}) translateY(${8 - 12 * prog(a, 13.5, 20.0)}px)`,
            filter: 'contrast(1.06) saturate(0.78) brightness(0.88) sepia(0.07)',
          }}
        />
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: 'linear-gradient(180deg, rgba(4,7,10,0.55) 0%, rgba(4,7,10,0) 24%, rgba(4,7,10,0) 72%, rgba(4,7,10,0.62) 100%)',
          }}
        />
      </div>

      {/* ---------- map plate ---------- */}
      <div
        style={{
          position: 'absolute',
          left: 72,
          top: 200,
          width: 936,
          height: 655.2,
          overflow: 'hidden',
          borderRadius: 2,
          border: `1px solid ${C.line}`,
          backgroundColor: '#09131a',
          opacity: mapIn,
          boxShadow: '0 26px 60px rgba(0,0,0,0.45)',
        }}
      >
        <div style={{position: 'absolute', inset: 0, transform: `scale(${mapScale})`, transformOrigin: '48% 38%'}}>
          <MapSvg id="s2" vb={VB_STATE} counties={0.18}>
            {/* route: ghost + drawn line */}
            <polyline
              points={MAP.route.all.map((p: number[]) => p.join(',')).join(' ')}
              fill="none"
              stroke={C.amber}
              strokeOpacity={0.26}
              strokeWidth={1.4}
              strokeDasharray="4 6"
              vectorEffect="non-scaling-stroke"
            />
            <polyline
              points={MAP.route.all.map((p: number[]) => p.join(',')).join(' ')}
              fill="none"
              stroke={C.amberBright}
              strokeWidth={3.2}
              strokeLinecap="round"
              strokeLinejoin="round"
              pathLength={1}
              strokeDasharray="1"
              strokeDashoffset={1 - routeP}
              vectorEffect="non-scaling-stroke"
            />
            {/* moving marker */}
            {routeP > 0.001 ? (
              <>
                <circle cx={marker.x} cy={marker.y} r={12} fill={C.amberBright} opacity={0.22} />
                <circle cx={marker.x} cy={marker.y} r={5} fill="#f8d9a6" stroke="#0a1218" strokeWidth={1.2} />
              </>
            ) : null}
            {/* home base and town markers (no text labels) */}
            <circle cx={LM.sjafb.x} cy={LM.sjafb.y} r={7 + 16 * pulse} fill="none" stroke={C.amberBright} strokeWidth={1.2} opacity={(1 - pulse) * 0.8} />
            <circle cx={LM.sjafb.x} cy={LM.sjafb.y} r={6} fill={C.amberBright} stroke="#0a1218" strokeWidth={1.4} />
            <circle cx={LM.goldsboro.x} cy={LM.goldsboro.y} r={3.4} fill="#c7d6dc" stroke="#0a1218" strokeWidth={1} />
          </MapSvg>
        </div>
      </div>

      {/* ---------- synchronised display ---------- */}
      <div style={{position: 'absolute', left: 72, top: 940, width: 936}}>
        <Display a={a} at={CH.s2a.start} out={CH.s2a.end + 0.22} size={94} style={{whiteSpace: 'nowrap'}}>
          JANUARY 24, <span style={{color: C.amberBright}}>1961</span>
        </Display>
        <Display a={a} at={CH.s2b1.start} out={CH.s2b2.start - 0.03} size={76}>
          A B-52 BOMBER
          <br />
          OVER NORTH CAROLINA
        </Display>
        <Display a={a} at={CH.s2b2.start} out={CH.s2b2.end + 0.22} size={76}>
          TWO MARK 39
          <br />
          HYDROGEN BOMBS
        </Display>
        <Display a={a} at={CH.s2c.start} out={CH.s2c.end + 0.22} size={64} style={{whiteSpace: 'nowrap'}}>
          ANOTHER ROUTINE MISSION
        </Display>
      </div>

      <SceneFade t={t} dur={15} inDur={0.3} outDur={0.28} />
    </Background>
  );
};

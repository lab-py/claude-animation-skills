import React from 'react';
import {Img, staticFile} from 'remotion';
import {Background, C, CH, DataReadout, FONT, SceneFade, eIO, eOut, prog, useT} from '../lib';
import {LM, MAP, MapSvg, VB_STATE, pointOnPolyline} from '../components/MapView';

const PLATE = {left: 72, top: 196, width: 936, height: 610};
const DATA = {left: 72, top: 884, width: 936};

/** 24-hour airborne-alert dial: one full sweep of the ring during the line. */
const AlertDial: React.FC<{a: number; at: number}> = ({a, at}) => {
  const sweep = eIO(a, at + 0.08, at + 1.9);
  const R = 196;
  const cx = 450;
  const cy = 286;
  const ticks = Array.from({length: 24}).map((_, i) => {
    const ang = (i / 24) * Math.PI * 2 - Math.PI / 2;
    const r0 = i % 6 === 0 ? R - 22 : R - 11;
    return {
      x1: cx + Math.cos(ang) * r0,
      y1: cy + Math.sin(ang) * r0,
      x2: cx + Math.cos(ang) * R,
      y2: cy + Math.sin(ang) * R,
      major: i % 6 === 0,
    };
  });
  const arcAngle = sweep * Math.PI * 2;
  const endX = cx + Math.cos(arcAngle - Math.PI / 2) * R;
  const endY = cy + Math.sin(arcAngle - Math.PI / 2) * R;
  const large = sweep > 0.5 ? 1 : 0;
  return (
    <svg viewBox="0 0 900 610" preserveAspectRatio="xMidYMid meet" style={{width: '100%', height: '100%', display: 'block'}}>
      <circle cx={cx} cy={cy} r={R} fill="none" stroke="#3e5460" strokeWidth="2" />
      <circle cx={cx} cy={cy} r={R - 38} fill="none" stroke="#2b3d47" strokeWidth="1" strokeDasharray="3 9" />
      {ticks.map((tk, i) => (
        <line key={i} x1={tk.x1} y1={tk.y1} x2={tk.x2} y2={tk.y2} stroke={tk.major ? '#a9bcc4' : '#5f7884'} strokeWidth={tk.major ? 2.4 : 1.2} />
      ))}
      {sweep > 0.002 ? (
        <>
          <path
            d={`M ${cx} ${cy - R} A ${R} ${R} 0 ${large} 1 ${endX} ${endY}`}
            fill="none"
            stroke={C.amberBright}
            strokeWidth="5"
            strokeLinecap="round"
          />
          <circle cx={endX} cy={endY} r="11" fill={C.amberBright} />
          <circle cx={endX} cy={endY} r="22" fill="none" stroke={C.amberBright} strokeWidth="1.4" opacity="0.5" />
        </>
      ) : null}
      <text x={cx} y={cy + 36} textAnchor="middle" fontFamily={FONT.num} fontWeight={600} fontSize="150" fill={C.inkStrong} letterSpacing="-4">
        24 h
      </text>
      <text x={cx} y={cy + 86} textAnchor="middle" fontFamily={FONT.mono} fontSize="21" fill={C.muted} letterSpacing="3.2">
        AIRBORNE ALERT
      </text>
      <text x={cx} y={570} textAnchor="middle" fontFamily={FONT.mono} fontSize="20" fill={C.muted} letterSpacing="3">
        SEYMOUR JOHNSON AFB · ROUTINE PATROL
      </text>
    </svg>
  );
};

/** SCENE 2 — THE MISSION (00:07.75–00:17.75) */
export const Scene2: React.FC = () => {
  const t = useT(); // local 0..10
  const a = 7.75 + t;

  // plate cross-fades
  const mapA = eOut(a, 7.98, 8.24) * (1 - eIO(a, 10.42, 10.66));
  const photoA = eIO(a, 10.42, 10.66) * (1 - eIO(a, 13.22, 13.44));
  const photoB = eIO(a, 13.26, 13.48) * (1 - eIO(a, 15.3, 15.55));
  const clockIn = eIO(a, 15.38, 15.62);

  const routeP = eIO(a, 8.0, 9.7);
  const pulse = (a * 0.85) % 1;
  const marker = pointOnPolyline(MAP.route.all, routeP);
  const mapScale = 1.015 + 0.03 * prog(a, 7.95, 10.6);
  const ring = (a * 0.9) % 1;

  return (
    <Background glow="steel">
      {/* ---------- plate ---------- */}
      <div
        style={{
          position: 'absolute',
          ...PLATE,
          overflow: 'hidden',
          borderRadius: 4,
          border: `1px solid ${C.line}`,
          backgroundColor: '#081119',
          boxShadow: '0 26px 60px rgba(0,0,0,0.45)',
        }}
      >
        {/* A: route map */}
        <div style={{position: 'absolute', inset: 0, opacity: mapA}}>
          <div style={{position: 'absolute', inset: 0, transform: `scale(${mapScale})`, transformOrigin: '48% 38%'}}>
            <MapSvg id="s2a" vb={VB_STATE} counties={0.18}>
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
              {routeP > 0.001 ? (
                <>
                  <circle cx={marker.x} cy={marker.y} r={12} fill={C.amberBright} opacity={0.22} />
                  <circle cx={marker.x} cy={marker.y} r={5} fill="#f8d9a6" stroke="#0a1218" strokeWidth={1.2} />
                </>
              ) : null}
              <circle cx={LM.sjafb.x} cy={LM.sjafb.y} r={7 + 16 * pulse} fill="none" stroke={C.amberBright} strokeWidth={1.2} opacity={(1 - pulse) * 0.8} />
              <circle cx={LM.sjafb.x} cy={LM.sjafb.y} r={6} fill={C.amberBright} stroke="#0a1218" strokeWidth={1.4} />
              <circle cx={LM.goldsboro.x} cy={LM.goldsboro.y} r={3.4} fill="#c7d6dc" stroke="#0a1218" strokeWidth={1} />
              <circle cx={LM.faro.x} cy={LM.faro.y} r={6 + 22 * ring} fill="none" stroke={C.amberBright} strokeWidth={1.5} opacity={(1 - ring) * 0.9} />
              <circle cx={LM.faro.x} cy={LM.faro.y} r={5.5} fill={C.amberBright} stroke="#0a1218" strokeWidth={1.4} />
            </MapSvg>
          </div>
        </div>

        {/* B: B-52G plate 1 */}
        <div style={{position: 'absolute', inset: 0, opacity: photoA}}>
          <Img
            src={staticFile('photos/b52g_in_flight_01.jpg')}
            style={{
              position: 'absolute',
              inset: 0,
              width: '100%',
              height: '100%',
              objectFit: 'cover',
              objectPosition: '50% 46%',
              transform: `scale(${1.05 + 0.07 * prog(a, 10.4, 13.3)}) translateX(${-10 + 18 * prog(a, 10.4, 13.3)}px)`,
              filter: 'contrast(1.07) saturate(0.8) brightness(0.9) sepia(0.08)',
            }}
          />
          <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(4,7,10,0.55) 0%, rgba(4,7,10,0) 24%, rgba(4,7,10,0) 72%, rgba(4,7,10,0.62) 100%)'}} />
        </div>

        {/* C: B-52G plate 2 */}
        <div style={{position: 'absolute', inset: 0, opacity: photoB}}>
          <Img
            src={staticFile('photos/b52g_in_flight_02.jpg')}
            style={{
              position: 'absolute',
              inset: 0,
              width: '100%',
              height: '100%',
              objectFit: 'cover',
              objectPosition: '50% 50%',
              transform: `scale(${1.04 + 0.06 * prog(a, 13.2, 15.4)}) translateY(${8 - 12 * prog(a, 13.26, 15.4)}px)`,
              filter: 'contrast(1.06) saturate(0.78) brightness(0.88) sepia(0.07)',
            }}
          />
          <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(4,7,10,0.55) 0%, rgba(4,7,10,0) 24%, rgba(4,7,10,0) 72%, rgba(4,7,10,0.62) 100%)'}} />
        </div>

        {/* D: 24-hour alert dial */}
        <div style={{position: 'absolute', inset: 0, opacity: clockIn, padding: '14px 0 0'}}>
          <AlertDial a={a} at={CH.s2c.start} />
        </div>
      </div>

      {/* ---------- data readouts (values, not narration copy) ---------- */}
      <div style={{position: 'absolute', ...DATA}}>
        <DataReadout
          a={a}
          at={CH.s2a.start}
          out={CH.s2b1.start - 0.03}
          label="CRASH SITE · WAYNE COUNTY, NC"
          value="12 mi"
          unit="N OF GOLDSBORO"
          formula="~ 00:15 EST · NEAR FARO"
          size={128}
        />
        <DataReadout
          a={a}
          at={CH.s2b1.start}
          out={CH.s2b2.start - 0.03}
          label="B-52G · 4241st STRATEGIC WING"
          value="58-0187"
          unit="KEEP 19"
          formula="8 CREW ABOARD · SEYMOUR JOHNSON AFB"
          size={112}
        />
        <DataReadout
          a={a}
          at={CH.s2b2.start}
          out={CH.s2c.start - 0.03}
          label="2 × MK 39 MOD 2"
          value="3.8 Mt"
          unit="EACH"
          formula="~ 6,650 lb · 12 ft LONG · HYDROGEN"
          size={136}
        />
        <DataReadout
          a={a}
          at={CH.s2c.start}
          out={CH.s2c.end + 0.22}
          label="CHROME DOME · AIRBORNE ALERT"
          value="24 h"
          unit="ON PATROL"
          formula="ROUTINE MISSION · SEYMOUR JOHNSON AFB"
          size={140}
        />
      </div>

      <SceneFade t={t} dur={10} inDur={0.28} outDur={0.28} />
    </Background>
  );
};

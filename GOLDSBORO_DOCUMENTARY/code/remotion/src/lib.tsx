import React, {CSSProperties} from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import timing from './generated/timing.json';

export const FPS = timing.fps;
export const WIDTH = timing.width;
export const HEIGHT = timing.height;
export const DURATION = timing.duration;
export const MARKS = timing.marks;
export type ChunkTime = {start: number; end: number; duration: number};
/** Real speech timing of every narration chunk (absolute seconds). */
export const CH = timing.chunks as Record<string, ChunkTime>;

export const C = {
  bg: '#070a0d',
  bgSoft: '#0b1116',
  panel: 'rgba(17, 25, 31, 0.82)',
  ink: '#ece6da',
  inkStrong: '#f6f2e9',
  muted: '#9a9a93',
  faint: '#66737a',
  amber: '#d7a25a',
  amberBright: '#f2c27c',
  red: '#c85644',
  redDeep: '#7d3026',
  steel: '#7f97a3',
  line: 'rgba(236, 230, 218, 0.18)',
  lineSoft: 'rgba(236, 230, 218, 0.10)',
};

export const FONT = {
  display: '"Inter Tight", "Inter", sans-serif',
  body: '"Inter", sans-serif',
  mono: '"JetBrains Mono", monospace',
  num: '"Poppins", "Inter", sans-serif',
};

export const prog = (t: number, a: number, b: number): number => {
  if (b <= a) return t >= b ? 1 : 0;
  return Math.min(1, Math.max(0, (t - a) / (b - a)));
};
export const easeOutCubic = (x: number): number => 1 - Math.pow(1 - x, 3);
const easeInOutCubic = (x: number): number => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const easeOutQuint = (x: number): number => 1 - Math.pow(1 - x, 5);
export const eOut = (t: number, a: number, b: number): number => easeOutCubic(prog(t, a, b));
export const eIO = (t: number, a: number, b: number): number => easeInOutCubic(prog(t, a, b));
export const eOutQ = (t: number, a: number, b: number): number => easeOutQuint(prog(t, a, b));
export const lerp = (a: number, b: number, p: number): number => a + (b - a) * p;
export const useT = (): number => useCurrentFrame() / FPS;

/** Masked line reveal for big typography. */
export const LineReveal: React.FC<{
  t: number;
  at: number;
  dur?: number;
  style?: CSSProperties;
  innerStyle?: CSSProperties;
  children: React.ReactNode;
}> = ({t, at, dur = 0.8, style, innerStyle, children}) => {
  const p = easeOutQuint(prog(t, at, at + dur));
  return (
    <div style={{overflow: 'hidden', paddingBottom: '0.08em', marginBottom: '-0.08em', ...style}}>
      <div style={{transform: `translateY(${(1 - p) * 112}%)`, willChange: 'transform', ...innerStyle}}>{children}</div>
    </div>
  );
};

export const fmt = (n: number, digits = 0): string =>
  n.toLocaleString('en-US', {minimumFractionDigits: digits, maximumFractionDigits: digits});

export const clock = (s: number): string => {
  const m = Math.floor(s / 60);
  const r = Math.floor(s % 60);
  return `${m}:${String(r).padStart(2, '0')}`;
};

/** Generic fade-in at `at` / fade-out ending at `out` (absolute seconds). */
export const Fade: React.FC<{
  a: number;
  at: number;
  out: number;
  rise?: number;
  style?: CSSProperties;
  children: React.ReactNode;
}> = ({a, at, out, rise = 14, style, children}) => {
  const p = eOut(a, at, at + 0.24);
  const q = 1 - eOut(a, out - 0.18, out);
  const op = Math.min(p, q);
  if (op <= 0.001) return null;
  return <div style={{opacity: op, transform: `translateY(${(1 - p) * rise}px)`, ...style}}>{children}</div>;
};

/**
 * Data readout (numbers and units, not narration copy). Appears at `at` and is
 * fully gone at `out` (absolute seconds). The bottom subtitle is the only
 * sentence on screen; every readout is a measured value, a unit, and a short
 * formula or qualifier.
 */
export const DataReadout: React.FC<{
  a: number;
  at: number;
  out: number;
  label?: React.ReactNode;
  value: React.ReactNode;
  unit?: React.ReactNode;
  formula?: React.ReactNode;
  align?: 'left' | 'center';
  color?: string;
  size?: number;
  style?: CSSProperties;
}> = ({a, at, out, label, value, unit, formula, align = 'left', color = C.inkStrong, size = 112, style}) => {
  const p = eOut(a, at, at + 0.26);
  const q = 1 - eOut(a, out - 0.18, out);
  const op = Math.min(p, q);
  if (op <= 0.001) return null;
  return (
    <div
      style={{
        opacity: op,
        transform: `translateY(${(1 - p) * 18}px)`,
        textAlign: align,
        display: 'flex',
        flexDirection: 'column',
        alignItems: align === 'center' ? 'center' : 'flex-start',
        ...style,
      }}
    >
      {label ? (
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 14,
            fontFamily: FONT.mono,
            fontWeight: 500,
            fontSize: 27,
            lineHeight: 1.1,
            letterSpacing: '0.15em',
            textTransform: 'uppercase',
            color: C.amber,
            marginBottom: 16,
          }}
        >
          <span style={{display: 'inline-block', width: 34, height: 2, backgroundColor: C.amber, opacity: 0.85}} />
          <span>{label}</span>
        </div>
      ) : null}
      <div style={{display: 'flex', alignItems: 'baseline', gap: 18, whiteSpace: 'nowrap'}}>
        <span
          style={{
            fontFamily: FONT.num,
            fontWeight: 600,
            fontSize: size,
            lineHeight: 0.94,
            letterSpacing: '-0.035em',
            color,
            fontVariantNumeric: 'tabular-nums',
            whiteSpace: 'nowrap',
          }}
        >
          {value}
        </span>
        {unit ? (
          <span
            style={{
              fontFamily: FONT.num,
              fontWeight: 500,
              fontSize: Math.max(30, Math.round(size * 0.34)),
              lineHeight: 1.05,
              letterSpacing: '-0.01em',
              color: C.muted,
              whiteSpace: 'nowrap',
            }}
          >
            {unit}
          </span>
        ) : null}
      </div>
      {formula ? (
        <div
          style={{
            marginTop: 18,
            fontFamily: FONT.mono,
            fontWeight: 500,
            fontSize: 31,
            lineHeight: 1.34,
            letterSpacing: '-0.01em',
            color: C.ink,
            opacity: 0.9,
          }}
        >
          {formula}
        </div>
      ) : null}
    </div>
  );
};

/** Dark schematic plate with a faint reference grid. */
export const Panel: React.FC<{style?: CSSProperties; grid?: boolean; children?: React.ReactNode}> = ({
  style,
  grid = true,
  children,
}) => (
  <div
    style={{
      position: 'absolute',
      borderRadius: 4,
      border: `1px solid ${C.line}`,
      overflow: 'hidden',
      background: 'radial-gradient(700px 520px at 50% 44%, #11202a 0%, #0b151c 58%, #081015 100%)',
      boxShadow: '0 26px 60px rgba(0,0,0,0.42)',
      ...style,
    }}
  >
    {grid ? (
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundImage:
            'linear-gradient(rgba(127,151,163,0.07) 1px, transparent 1px), linear-gradient(90deg, rgba(127,151,163,0.07) 1px, transparent 1px)',
          backgroundSize: '52px 52px',
          maskImage: 'radial-gradient(ellipse at 50% 45%, black 30%, transparent 88%)',
          WebkitMaskImage: 'radial-gradient(ellipse at 50% 45%, black 30%, transparent 88%)',
        }}
      />
    ) : null}
    {children}
  </div>
);

/** Cinematic dip to black at scene edges (in and/or out). */
export const SceneFade: React.FC<{
  t: number;
  dur: number;
  inDur?: number;
  outDur?: number;
}> = ({t, dur, inDur = 0.30, outDur = 0.30}) => {
  const a = inDur > 0 ? 1 - prog(t, 0, inDur) : 0;
  const b = outDur > 0 ? prog(t, dur - outDur, dur) : 0;
  const op = Math.min(1, Math.max(a, b));
  return <AbsoluteFill style={{backgroundColor: '#000', opacity: op, zIndex: 300, pointerEvents: 'none'}} />;
};

export const Background: React.FC<{glow?: 'amber' | 'steel' | 'red' | 'none'; style?: CSSProperties; children?: React.ReactNode}> = ({
  glow = 'amber',
  style,
  children,
}) => {
  const tint =
    glow === 'amber'
      ? 'radial-gradient(950px 760px at 50% 38%, rgba(190, 132, 66, 0.13), rgba(7,10,13,0) 70%)'
      : glow === 'steel'
      ? 'radial-gradient(950px 760px at 52% 38%, rgba(84, 122, 142, 0.16), rgba(7,10,13,0) 70%)'
      : glow === 'red'
      ? 'radial-gradient(950px 760px at 50% 40%, rgba(170, 66, 48, 0.15), rgba(7,10,13,0) 70%)'
      : 'none';
  return (
    <AbsoluteFill
      style={{
        backgroundColor: C.bg,
        backgroundImage: `${tint}, linear-gradient(180deg, #0a0f14 0%, #070a0d 46%, #050708 100%)`,
        overflow: 'hidden',
        ...style,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

/** Global film finish: vignette + animated subtle grain. */
export const FilmFinish: React.FC = () => {
  const frame = useCurrentFrame();
  const dx = Math.round(Math.abs(Math.sin(frame * 12.9898) * 43758.5453) % 28);
  const dy = Math.round(Math.abs(Math.sin(frame * 78.233 + 1.3) * 24634.6345) % 28);
  return (
    <>
      <AbsoluteFill
        style={{
          background:
            'radial-gradient(ellipse at 50% 44%, rgba(0,0,0,0) 46%, rgba(0,0,0,0.36) 82%, rgba(0,0,0,0.62) 100%)',
          zIndex: 80,
          pointerEvents: 'none',
        }}
      />
      <AbsoluteFill
        style={{
          zIndex: 85,
          pointerEvents: 'none',
          overflow: 'hidden',
        }}
      >
        <Img
          src={staticFile('textures/grain.png')}
          style={{
            position: 'absolute',
            left: -32 - dx,
            top: -32 - dy,
            width: WIDTH + 64,
            height: HEIGHT + 64,
            objectFit: 'cover',
            opacity: 0.085,
            mixBlendMode: 'overlay',
          }}
        />
        <Img
          src={staticFile('textures/grain.png')}
          style={{
            position: 'absolute',
            left: -32 - ((dx * 3) % 28),
            top: -32 - ((dy * 5) % 28),
            width: WIDTH + 64,
            height: HEIGHT + 64,
            objectFit: 'cover',
            opacity: 0.035,
          }}
        />
      </AbsoluteFill>
    </>
  );
};

type Cue = {id: string; start: number; end: number; lines: string[]; text: string};

/** Subtitles: separate editing layer, white bold sans-serif, max two lines, lower third. */
export const Subtitles: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  const cues = timing.cues as Cue[];
  // Walk backwards: the last matching cue wins if two ever touch.
  let active: Cue | null = null;
  for (let i = cues.length - 1; i >= 0; i--) {
    const c = cues[i];
    if (t >= c.start - 0.04 && t <= c.end + 0.08) {
      active = c;
      break;
    }
  }
  if (!active) return null;
  const fadeIn = prog(t, active.start - 0.04, active.start + 0.09);
  const fadeOut = 1 - prog(t, active.end - 0.09, active.end + 0.07);
  const opacity = Math.min(fadeIn, fadeOut);
  const maxLen = Math.max(...active.lines.map((l) => l.length));
  const fontSize = Math.max(40, Math.min(48, Math.floor(966 / (maxLen * 0.585))));
  return (
    <>
      <AbsoluteFill
        style={{
          zIndex: 390,
          pointerEvents: 'none',
          opacity: opacity * 0.9,
          background: 'linear-gradient(to top, rgba(0,0,0,0.62) 0%, rgba(0,0,0,0.34) 12%, rgba(0,0,0,0) 24%)',
        }}
      />
      <AbsoluteFill
        style={{
          zIndex: 400,
          pointerEvents: 'none',
          justifyContent: 'flex-end',
          alignItems: 'center',
          paddingBottom: 132,
        }}
      >
        <div
          style={{
            maxWidth: 980,
            padding: '0 24px',
            textAlign: 'center',
            fontFamily: FONT.body,
            fontWeight: 700,
            fontSize,
            lineHeight: 1.27,
            letterSpacing: '-0.012em',
            color: '#ffffff',
            opacity,
            transform: `translateY(${(1 - fadeIn) * 8}px)`,
            textShadow: '0 2px 3px rgba(0,0,0,0.95), 0 0 18px rgba(0,0,0,0.75), 0 1px 0 rgba(0,0,0,0.85)',
          }}
        >
          {active.lines.map((line, i) => (
            <div key={i}>{line}</div>
          ))}
        </div>
      </AbsoluteFill>
    </>
  );
};

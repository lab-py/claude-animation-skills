# GOLDSBORO — 1961 · Remotion project

Editable 1080×1920, 30 fps, 115 s composition built with **Remotion 4.0.550**, React 19 and TypeScript. Every scene is a React component; all historical material, typography, maps and overlays are local assets in `public/`.

## Quick start

```bash
cd GOLDSBORO_DOCUMENTARY/code/remotion
npm install                     # restores node_modules from package-lock.json
npm run studio                  # opens Remotion Studio for editing (not needed for delivery)
```

Preview/render one frame:

```bash
npx remotion still src/index.ts Goldsboro --frame=1680 out/still.png
```

Render the full **picture-only** master (muted; audio is muxed separately by ffmpeg):

```bash
npx remotion render src/index.ts Goldsboro ../../../.work/goldsboro/render/picture.mp4 \
  --muted --codec=h264 --crf=15 --x264-preset=medium --pixel-format=yuv420p \
  --concurrency=4 --overwrite
```

Then mux with the mastered mix:

```bash
bash ../ffmpeg/encode_final.sh ../../../.work/goldsboro/render/picture.mp4 ../../audio/final_mix.wav ../../../goldsboro-1961.mp4
```

`npm run render` uses Remotion's default render with the composition's own `<Audio>` element (the same `public/audio/final_mix.wav`), which produces an equivalent MP4 directly in Studio/or CLI if you prefer a one-step render. The delivered file was produced with the two-step `--muted` render + ffmpeg mux, so picture and sound are always the same master.

## Project structure

```
src/
├── index.ts               registerRoot
├── Root.tsx               <Composition id="Goldsboro" 1080×1920 30 fps 3450 frames>
├── Goldsboro.tsx          master timeline: Fonts, <Audio>, 8 <Sequence>s, FilmFinish, Subtitles
├── fonts.tsx              loads local OFL woff2 fonts with the FontFace API + delayRender()
├── lib.tsx                palette, type stacks, easing, timing helpers, CH (narration chunk marks),
│                          Display (on-screen text timed to the narration), LineReveal,
│                          SceneFade, Background, FilmFinish (vignette + animated grain), Subtitles (separate layer)
├── generated/
│   ├── timing.json        scene grid, chunk timings, 28 caption cues, key marks
│   └── maps.json          generated map geometry (from code/python/build_map.py)
├── components/
│   ├── MapView.tsx        MapSvg + camera interpolation helpers
│   ├── MapMarkers.tsx     map marker shared by Scenes 4 and 8 (Faro crash-area ring + dot)
│   └── B52Plan.tsx        plan-view B-52 with right-wing fuel leak
└── scenes/
    ├── Scene1.tsx         THE HOOK            0–10 s   archival B-52 cloud clip + title
    ├── Scene2.tsx         THE MISSION        10–25 s   archival plates + route map
    ├── Scene3.tsx         THE FAILURE        25–42 s   B-52 footage + fuel-leak diagram + head-on clip
    ├── Scene4.tsx         TWO BOMBS FALL     42–55 s   break-up diagram + impact-geometry map
    ├── Scene5.tsx         THE FIRST BOMB     55–70 s   archive photo, safety sequence, report p. 11, SAFE reveal + switch
    ├── Scene6.tsx         THE SECOND BOMB    70–82 s   recovery photo, descent/impact diagram, verdict statement
    ├── Scene7.tsx         THE INVESTIGATION  82–98 s   NARA memo, report pp. 11 & 14, dated timeline cards
    └── Scene8.tsx         THE ENDING         98–115 s   LoC 1939 photo, slow map zoom, fade, final title
```

## Public assets (`public/`)

Only the files the scenes load are kept here (the full research set stays in `../../archives/`).

- `photos/` — the photographs used on screen: `b52g_in_flight_01.jpg`, `b52g_in_flight_02.jpg`, `weapon1_color.jpg`, `weapon1_bw.jpg`, `weapon1_closeup.jpg`, `buried_recovery.jpg`, `loc_wake_hay_1939.jpg` (see `../../credits/asset_licences.csv`).
- `docs/` — the three document pages used on screen: `sandia_p10_analysis.png`, `sandia_p13_mc772.png`, `nara_memo_2.jpg`.
- `footage/` — the four H.264 clips cut from the public-domain USAF "B-52 Annual Report 1960": `clip_clouds.mp4`, `clip_profile.mp4`, `clip_headon.mp4`, `clip_bank.mp4`.
- `fonts/` — Inter, Inter Tight, JetBrains Mono, Poppins woff2 + OFL licence texts.
- `textures/grain.png` — procedural film-grain overlay.
- `audio/final_mix.wav` — mastered 48 kHz stereo mix (115.0 s).
- `subtitles/goldsboro-1961.srt` — copy of the delivery SRT.

## Scene timing (fixed, 30 fps)

| Scene | Seconds | Frames (from–to) |
|---|---|---|
| 1 The Hook | 0–10 | 0–300 |
| 2 The Mission | 10–25 | 300–750 |
| 3 The Failure | 25–42 | 750–1260 |
| 4 Two Bombs Fall | 42–55 | 1260–1650 |
| 5 The First Bomb | 55–70 | 1650–2100 |
| 6 The Second Bomb | 70–82 | 2100–2460 |
| 7 The Investigation | 82–98 | 2460–2940 |
| 8 The Ending | 98–115 | 2940–3450 |

## Sync rules (on-screen text and subtitles)

- Every spoken display text uses the `Display` component in `lib.tsx`, driven by `CH.<id>.start` / `CH.<id>.end` (narration chunk bounds from `generated/timing.json`). `Display` fades in at the start of its chunk and is gone at `CH.<id>.end + 0.22` (or at the next chunk's start − 0.03 when two chunks share one beat), so the headline leaves together with the bottom subtitle.
- Two display texts sit in silent beats and are tied to neighbouring marks instead of a voice chunk: the Scene 4 map caption (`CH.s4b2.end + 1.3` to `CH.s5a.start - 0.55`) and the three Scene 7 timeline cards (91.25–97.72 s). The final title reveal reads `MARKS.finalTitle` (108.35 s).
- At most two pieces of information on screen at once: one display text (maximum two or three short lines) plus the bottom subtitle. No kicker, no chip, no caption, no corner label.
- `Subtitles` renders cues from `generated/timing.json` as a separate top layer: white bold Inter, auto-fitted 40–48 px, maximum two lines, centred in the lower third above a soft gradient scrim. The same cues are exported to `../../subtitles/goldsboro-1961.srt`. Cue 17 ends at 67.64 s and cue 18 ("SAFE position.") starts at 67.72 s: the caption changes with no gap, and the subtitle layer sits above the final title card so the last line ("Goldsboro, North Carolina. 1961.") is captioned too.

## Fonts and headless rendering

Fonts are self-hosted and loaded in `fonts.tsx` with the `FontFace` API + `delayRender()`: each woff2 file is decoded and added to `document.fonts` before the frame is captured, with a 15 s safety timeout. No system font is needed for the text to render. On a minimal Linux server, Chrome only needs its usual shared libraries (`libnss3`, `libnspr4`); the build VM used a local sysroot via `LD_LIBRARY_PATH`.

## Editing notes

- Narration timings live in `src/generated/timing.json`; `Scene6` reads the impact mark through `MARKS.impact` and the final title uses `MARKS.finalTitle`, so the Weapon 2 impact and the title card follow the data. Narration uses deterministic per-line sampling seeds and a per-line gain profile (see `SEEDS` and `DELIVERY` in `code/python/make_vo.py`). If you change the voice-over, re-run `code/python/make_vo.py` and `build_audio.py`, then re-render both picture and mix. `make_vo.py` seeds the global RNG before loading the model, so a full run or a line-by-line debug run gives the same take for every line; `make_vo.py` also refreshes `../../exports/goldsboro-1961.srt` and the copy in `public/subtitles/`.
- Scene-local animation curves are plain functions of `useT()` (seconds inside each `<Sequence>`), so scrubbing in Studio matches the render exactly.
- On-screen copy is deliberately minimal: the narration and subtitles carry the detail, while the picture shows one short statement or diagram per beat. The unused header/kicker/chip components were removed from `lib.tsx` in the 2026 readability pass.
- `src/generated/maps.json` is generated; edit `code/python/build_map.py` instead of hand-editing it.
- The map marker (Faro crash-area ring + dot) is one component, `src/components/MapMarkers.tsx`, used by Scene 4 and Scene 8; change it once for both.

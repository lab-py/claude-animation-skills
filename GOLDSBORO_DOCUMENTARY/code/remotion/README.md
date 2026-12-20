# GOLDSBORO — 1961 · Remotion project

Editable 1080×1920, 30 fps, **74.5 s** composition built with **Remotion 4.0.550**, React 19 and TypeScript. Every scene is a React component; the film combines archival photographs and one period B-52 clip with **code-drawn data readouts and schematics** (no document-page scans). All assets are local files in `public/`.

## Quick start

```bash
cd GOLDSBORO_DOCUMENTARY/code/remotion
npm install                     # restores node_modules from package-lock.json
npm run studio                  # opens Remotion Studio for editing (not needed for delivery)
```

Preview/render one frame:

```bash
npx remotion still src/index.ts Goldsboro --frame=800 out/still.png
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
├── Root.tsx               <Composition id="Goldsboro" 1080×1920 30 fps 2235 frames>
├── Goldsboro.tsx          master timeline: Fonts, <Audio>, 8 <Sequence>s, FilmFinish, Subtitles
├── fonts.tsx              loads local OFL woff2 fonts with the FontFace API + delayRender()
├── lib.tsx                palette, FONT stacks, easing (prog/eIO/eOut), fmt/clock, CH (narration chunk marks),
│                          MARKS, Fade, DataReadout (label + big value + unit + formula), Panel, LineReveal,
│                          SceneFade, Background, FilmFinish (vignette + animated grain), Subtitles (separate layer)
├── generated/
│   ├── timing.json        scene grid (74.5 s), 28 chunk timings, 28 caption cues, key marks
│   └── maps.json          generated map geometry (from code/python/build_map.py)
├── components/
│   ├── MapView.tsx        MapSvg + camera interpolation helpers
│   ├── MapMarkers.tsx     SVG map marker (Faro crash-area ring + dot) drawn inside MapSvg in Scenes 4 and 8
│   ├── B52Plan.tsx        plan-view B-52G with right-wing fuel leak
│   ├── SafetyChain.tsx    five-stage arming chain (LANYARD / CHUTES / MC-832 / POWER / MC-543) + optional MC-772 gate
│   └── SiteDiagram.tsx    wreckage-field plan view to scale (W1 −5,280 ft, wreckage 0, W2 +1,500 ft)
└── scenes/
    ├── Scene1.tsx         THE HOOK            0–7.75 s    cloud clip, title, 5-stage chain → MC-772 SAFE gate
    ├── Scene2.tsx         THE MISSION         7.75–17.75  route map, B-52G 58-0187, 2 × Mk 39 (3.8 Mt), 24 h alert dial
    ├── Scene3.tsx         THE FAILURE         17.75–25    B52Plan with leak, 37,000 lb, 12,333 lb/min, live fuel counter, 8 crew
    ├── Scene4.tsx         TWO BOMBS FALL      25–31.25    break-up diagram, 3/8 killed, separation altitudes, impact-site map
    ├── Scene5.tsx         THE FIRST BOMB      31.25–41    W1 photo + parachute diagram, SafetyChain, MC-772 switch panel, SAFE at 39.44 s
    ├── Scene6.tsx         THE SECOND BOMB     41–48.75    free-fall diagram, 0 chute deployed, impact at 45.05 s, 0 detonations
    ├── Scene7.tsx         THE INVESTIGATION   48.75–61    SiteDiagram, arming chain + open arm contact, 5/5 stages vs 1 gate, declassified timeline
    └── Scene8.tsx         THE ENDING          61–74.5     LoC 1939 photo + ~500× Hiroshima, map + 53 years, fade to black, final title
```

## Public assets (`public/`)

Only the files the scenes load are kept here (the full research set stays in `../../archives/`).

- `photos/` — four photographs: `b52g_in_flight_01.jpg`, `b52g_in_flight_02.jpg`, `weapon1_color.jpg`, `loc_wake_hay_1939.jpg` (see `../../credits/asset_licences.csv`).
- `footage/` — one H.264 clip cut from the public-domain USAF "B-52 Annual Report 1960": `clip_clouds.mp4`.
- `fonts/` — Inter, Inter Tight, JetBrains Mono, Poppins woff2 + OFL licence texts.
- `textures/grain.png` — procedural film-grain overlay.
- `audio/final_mix.wav` — mastered 48 kHz stereo mix (74.5 s).
- `subtitles/goldsboro-1961.srt` — copy of the delivery SRT.

No `docs/` folder exists in `public/`: the declassified scans and the NARA memo are unreadable on a phone, so the film no longer shows them. They stay in `../../archives/documents/` as research verification only.

## Scene timing (fixed, 30 fps)

| Scene | Seconds | Frames (from–to) |
|---|---|---|
| 1 The Hook | 0–7.75 | 0–233 |
| 2 The Mission | 7.75–17.75 | 233–533 |
| 3 The Failure | 17.75–25 | 533–750 |
| 4 Two Bombs Fall | 25–31.25 | 750–938 |
| 5 The First Bomb | 31.25–41 | 938–1230 |
| 6 The Second Bomb | 41–48.75 | 1230–1463 |
| 7 The Investigation | 48.75–61 | 1463–1830 |
| 8 The Ending | 61–74.5 | 1830–2235 |

## Sync rules (data readouts, schematics and subtitles)

- The bottom subtitle is the **only sentence** on screen. It renders cues from `generated/timing.json` as a separate top layer: white bold Inter, auto-fitted 40–48 px, maximum two lines, centred in the lower third above a soft gradient scrim. The same cues are exported to `../../subtitles/goldsboro-1961.srt`.
- The picture layer carries **values, units, short formulas and diagrams**, never a copy of the narration. `DataReadout` (in `lib.tsx`: mono label + large Poppins value + unit + formula) and the schematic components are driven by the narration chunk bounds `CH.<id>` and by `Fade` at/out times: a readout enters at the start of its chunk and leaves with the subtitle (`CH.<id>.end + 0.22`, or the next chunk's start − 0.03 when two chunks share a beat). All numbers are rendered with `FONT.num` (Poppins) and all labels/formulas with `FONT.mono` (JetBrains Mono); glyphs outside the Latin subset (≈, →, √, −, ÷) are deliberately avoided so no tofu box can appear.
- Silent-beat graphics are tied to neighbouring marks: the Scene 7 timeline (`a >= 57.3`) and the final title reveal at `MARKS.finalTitle` (68.10 s); the fade to black before the title is 67.72–68.02 s; the fade-out is `MARKS.fadeOutStart`–`MARKS.fadeOutEnd` (73.75–74.5 s).
- At most two pieces of information on screen at once: one data readout or schematic + the bottom subtitle. No narration copy, no kicker, no chip, no corner label, no production mention.
- "SAFE" continuity: cue 17 ends at 39.34 s and cue 18 ("SAFE position.") starts at 39.44 s, with the word "SAFE" spoken at 39.44 s. Cue 17/18 leave a 0.10 s gap and no pause; the MC-772 panel, the amber SAFE indicator and the 0/2 readout stay lit (no blackout). The subtitle layer sits above the final title card so "Goldsboro, North Carolina. 1961." is captioned too.

## Fonts and headless rendering

Fonts are self-hosted and loaded in `fonts.tsx` with the `FontFace` API + `delayRender()`: each woff2 file is decoded and added to `document.fonts` before the frame is captured, with a 15 s safety timeout. No system font is needed for the text to render. On a minimal Linux server, Chrome only needs its usual shared libraries (`libnss3`, `libnspr4`); the build VM used a local sysroot via `LD_LIBRARY_PATH`. The woff2 files are Latin-subset builds: keep on-screen text to Latin characters, digits, basic punctuation and the tested symbols (`·`, `×`, `°`, `–`, `—`, `~`, `/`).

## Editing notes

- Narration timings live in `src/generated/timing.json`; `Scene6` reads the impact mark through `MARKS.impact` and the final title uses `MARKS.finalTitle`, so the Weapon 2 impact and the title card follow the data. The narration uses deterministic per-line sampling seeds and a per-line gain profile (see `SEEDS` and `DELIVERY` in `code/python/make_vo.py`). If you change the voice-over, re-run `code/python/make_vo.py` and `build_audio.py`, then re-render both picture and mix. `make_vo.py` reuses cached line WAVs in `audio/narration/lines/` when `pocket-tts` is not installed; re-timing is done by the cached lines and the scene grid; it also refreshes `../../exports/goldsboro-1961.srt` and the copy in `public/subtitles/`.
- Scene-local animation curves are plain functions of `useT()` (seconds inside each `<Sequence>`), so scrubbing in Studio matches the render exactly. In Scene 5 the Weapon 1 descent diagram labels the 28-ft drogue and the 100-ft main canopy on the right column, clear of the estimated-release altitude lines on the left; the top of the Scene 4 break-up panel carries a dark scrim behind its "B-52G · BREAK-UP · ILLUSTRATIVE" title.
- On-screen graphics show calculated or source-verified values, each with its unit and short derivation: `12 mi` (~00:15 EST, near Faro), `3.8 Mt` (~6,650 lb, 12 ft, hydrogen; ~250 × 15 kt Hiroshima), `37,000 lb / 3 min = 12,333 lb/min`, W1 `7,000–9,000 ft` / W2 `2,000–5,000 ft`, `t = sqrt(2h/g) ~ 11–18 s` (vacuum), timer `42 s` (W1) / `~ 12 s` (W2), `1 mi = 5,280 ft` (W1 short of wreckage), W2 `1,500 ft` past wreckage, `53 years` (1961–2014) / `61 years` (2021–22), `0 / 2 weapons armed`, `0 detonations`. Sources and arithmetic are in `../../research/fact_check.md`.
- `src/generated/maps.json` is generated; edit `code/python/build_map.py` instead of hand-editing it.
- The map marker (Faro crash-area ring + dot) is one component, `src/components/MapMarkers.tsx`, used by Scenes 4 and 8. It is rendered as a `<g>` inside `<MapSvg>` at the Faro map coordinates (`LM.faro`), so it follows zooms and the SVG aspect-fit automatically; do not position it with HTML offsets. `qc.py` probes the delivered MP4 at 30.15 s and 66.40 s to confirm the amber dot sits at the projected Faro position.
- Scene 7's phase C readout counts the lit stages (`0 → 5 / 5`) from the same `C_TIMES` array that lights the chain boxes, and the "5 / 5 STAGES PASSED — 1 GATE CLOSED · SAFE" footer only fades in as the gate closes (55.26 s).

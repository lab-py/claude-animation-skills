# GOLDSBORO — 1961

**THE NUCLEAR BOMB AMERICA ALMOST DROPPED ON ITSELF**
A **74.5-second** vertical (1080×1920, 30 fps) English historical documentary about the 24 January 1961 Goldsboro B-52 accident, built with code, genuine archival material, and code-drawn schematics and data readouts.

- **Final film:** `../goldsboro-1961.mp4` — workspace root, outside the Git repository (too large for GitHub; the download link is in the top-level README). MP4, H.264 High, yuv420p, 1080×1920, 30 fps, 74.5 s, AAC-LC 48 kHz stereo, −16 LUFS, fast-start.
- **Final SRT:** [`subtitles/goldsboro-1961.srt`](subtitles/goldsboro-1961.srt) (28 cues, separately layered in the film).
- **Sources:** [`research/historical_sources.md`](research/historical_sources.md)
- **Fact-check (narration + every on-screen value and calculation):** [`research/fact_check.md`](research/fact_check.md)
- **Licences:** [`credits/asset_licences.csv`](credits/asset_licences.csv) · [`credits/CREDITS.md`](credits/CREDITS.md)
- **QC report:** [`exports/qc_report.txt`](exports/qc_report.txt) · **Export notes:** [`exports/EXPORT_NOTES.md`](exports/EXPORT_NOTES.md)
- **Editable Remotion project:** [`code/remotion/`](code/remotion/README.md)

## What changed in the compact cut (74.5 s)

The earlier cut ran 115 s. The narration (28 lines) and its wording are unchanged; the film was re-timed and re-built around one rule: **the bottom subtitle is the only sentence on screen**.

- **Values and calculations instead of repeated narration.** Each beat shows a data readout (mono label + large Poppins value + unit + short formula) or a schematic driven by the narration timing — never a copy of the spoken line.
- **No declassified document images.** The Sandia report pages and the NARA memo were unreadable on a phone; they were removed from the picture and from `code/remotion/public/`. They stay in `archives/documents/` as research verification only.
- **Schematics that show the situation visually**: five-stage arming chain with the MC-772 SAFE gate, plan-view B-52G with the right-wing fuel leak, break-up and separation-altitude diagram, parachute diagram, MC-772 Arm/Safe switch panel, Weapon 2 free-fall diagram, and the wreckage-field plan view to scale (W1 −5,280 ft, wreckage 0, W2 +1,500 ft).
- **Faster rhythm**: eight scenes on a 74.5 s grid, cross-fades at scene changes, a live fuel counter, a counting yield comparison and a dated declassification timeline.

## Folder map

```text
GOLDSBORO_DOCUMENTARY/
├── research/        historical_sources.md · fact_check.md
├── archives/        photographs/ · footage/ (+ clips/) · documents/ (+ rendered_pages/) · maps/
├── audio/           narration/ · music/ · ambience/ · sound_effects/ (+ sources/) · final_mix.wav · loudness report · mix_notes.md
├── code/            remotion/ (editable project) · python/ (pipeline + qc.py) · ffmpeg/ (encode_final.sh)
├── subtitles/       goldsboro-1961.srt · captions.json
├── credits/         asset_licences.csv · CREDITS.md
├── exports/         EXPORT_NOTES.md · goldsboro-1961.srt · qc_report.txt · checksums.sha256
└── README.md
```

## Scene timecodes

| # | Scene | Time (s) | Picture: values and schematics | Archival plate |
|---|---|---|---|---|
| 1 | The Hook | 0–7.75 | Title; five-stage chain → MC-772 SAFE gate; `5 / 5 STAGES ADVANCED · STOPPED AT ONE GATE: MC-772 · SAFE` | 1960 USAF B-52 cloud clip |
| 2 | The Mission | 7.75–17.75 | `12 mi N OF GOLDSBORO · ~ 00:15 EST · NEAR FARO`; B-52G `58-0187 KEEP 19 · 8 CREW ABOARD`; `2 × MK 39 MOD 2 · 3.8 Mt EACH · ~ 6,650 lb · 12 ft LONG · HYDROGEN`; 24 h airborne-alert dial | Route map; two B-52G plates (illustrative) |
| 3 | The Failure | 17.75–25 | B-52G plan view with right-wing leak; `37,000 lb LOST IN UNDER 3 MIN`; `37,000 lb / 3 min = 12,333 lb/min`; live fuel counter 0:00 → 3:00; `8 ABOARD · RTB: SEYMOUR JOHNSON AFB` | — |
| 4 | Two Bombs Fall | 25–31.25 | Break-up diagram (label on a top scrim); `8 CREW ABOARD · 3 KILLED · 5 SURVIVED`; `W1 7,000–9,000 ft` / `W2 2,000–5,000 ft` (`W1 = AFT BAY · W2 = FORWARD BAY`); impact-site map (marker at Faro inside highlighted Wayne County) `12 mi N OF GOLDSBORO · 35.49°N 77.86°W` | — |
| 5 | The First Bomb | 31.25–41 | W1 photo + parachute diagram (`100 ft MAIN CHUTE`, `28 ft DROGUE`, `EST. RELEASE 9,000 ft` / `7,000 ft`); `100 ft MAIN CHUTE · 28 ft DROGUE + PILOT CHUTE · RELEASE 7,000–9,000 ft`; five-stage chain (LANYARD / CHUTES / MC-832 / POWER / MC-543); `MC-543 TIMER · 42 s CLOSED ON IMPACT`; MC-772 Arm/Safe panel (T-380 SAFE · T-249 OFF), SAFE lit at 39.44 s; `0 / 2 WEAPONS ARMED` | W1 in a tree, 1961 (USAF) |
| 6 | The Second Bomb | 41–48.75 | W2 free-fall diagram `2,000–5,000 ft · t = sqrt(2h/g) ~ 11–18 s · VACUUM`; `0 DEPLOYED`; ground impact `1,500 ft PAST WRECKAGE · TIMER STOPPED AT ~ 12 s`; `0 DETONATIONS · W1 SAFE · W2 SAFE` | — |
| 7 | The Investigation | 48.75–61 | Wreckage-field plan view to scale (`W1 −5,280 ft (−1 mi)` · `MAIN WRECKAGE 0 ft` · `W2 +1,500 ft`); arming-path chain with arm contact open and a readout counting `0 → 5 / 5 STAGES ADVANCED` as the boxes light, gate last, then `5 / 5 STAGES PASSED — 1 GATE CLOSED · SAFE`; declassified timeline 1961 / Feb 1961 / 2014 / 2021–2022 | — |
| 8 | The Ending | 61–74.5 | `~ 500× HIROSHIMA · 3.8 Mt ~ 250 × 15 kt · 2 BOMBS = 7.6 Mt`; map zoom + `53 YEARS · FIRST PARTIAL RELEASE IN 2014 · FULLER RELEASE 2021–22 (61 YEARS)`; fade to black; title `GOLDSBORO — 1961 — 35.49°N · 77.86°W` | 1939 rural North Carolina photo (LoC) |

All seven audio layers are separate stems and are mastered to −16 LUFS. On-screen graphics appear with their narration chunk and leave with the bottom subtitle; the two silent beats (Scene 7 chain and timeline) are timed to neighbouring marks. At most two pieces of information are on screen at once (one readout or schematic + the bottom subtitle). The sentence runs straight into "SAFE" (no pause, no blackout), and a brief silence follows "Neither weapon detonated."

## Key verified facts and values on screen

- B-52G-95-BW **"Keep 19"** (s/n 58-0187), 4241st Strategic Wing, Seymour Johnson AFB; 8 crew aboard, 3 killed, 5 survived; broke up over Wayne County near Faro, ~12 miles north of Goldsboro, on **24 January 1961** (~00:15 EST).
- Two **Mk 39 Mod 2** weapons, **3.8 Mt** each (≈ 250 × the 15 kt Hiroshima weapon; two bombs = 7.6 Mt ≈ 500×), ≈ 6,650 lb, ≈ 12 ft long.
- About **37,000 lb** of fuel lost in under 3 min — average **12,333 lb/min** (`37,000 / 3`).
- Separation altitudes: Weapon 1 **7,000–9,000 ft** (aft bay), Weapon 2 **2,000–5,000 ft** (forward bay). Vacuum free-fall time for 2,000–5,000 ft: **≈ 11–18 s** (`t = sqrt(2h/g)`).
- **Weapon 1**: 28-ft drogue and 100-ft main parachutes plus pilot chute; five stages advanced (lanyard, chutes, MC-832 baroswitch, power, MC-543 timer); timer closed at **42 s** on impact; Arm/Safe switch MC-772 **SAFE** (as were MC-788 Safing Switch, T-380 SAFE, T-249 OFF); came down about **1 mile (5,280 ft) short** of the main wreckage in a tree. **0 / 2 weapons armed.**
- **Weapon 2**: parachute never opened (deployment bag found at release point), free fall, struck **1,500 ft past** the wreckage, timer stopped after **≈ 12 s**, high-voltage battery not activated, MC-772 SAFE. **0 detonations.**
- Declassification: partial release **2014** (53 years after 1961), fuller release **2021–22** (61 years); reports SCDR 81-61 and SCDR 101-61. Every value and calculation is traced to its source in [`research/fact_check.md`](research/fact_check.md) §2.

## Notes on integrity

- No AI image or video generation. Archival photographs and the 1960 USAF cloud clip are genuine; motion graphics, maps, schematics, grain, music and transitions are generated by code.
- Narration is locally synthesised TTS (Kyutai Pocket TTS 4.0.1, English model, built-in voice `marius`; deterministic per-line seeds, per-line gain trims), disclosed in the credits. For this compact cut the same cached line takes were re-timed (no new synthesis run); the film was not auditioned by ear in the headless build environment — audio was verified analytically (loudness, true peak, silence windows) and the speech was checked with an automated ASR pass on the lines. A human listening pass is recommended.
- No preview panel was opened during production; frames were inspected from Remotion stills and from frames extracted from the delivered MP4.

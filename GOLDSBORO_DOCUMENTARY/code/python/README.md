# code/python/ — reproducible production pipeline

All scripts are plain Python 3.12. They resolve the bundle (`GOLDSBORO_DOCUMENTARY/`) and its parent workspace from `__file__`. Working intermediates go to `<workspace>/.work/` so the deliverable tree stays clean.

| Script | Purpose | Inputs | Outputs |
|---|---|---|---|
| `build_map.py` | Project us-atlas TopoJSON to schematic SVG paths, viewboxes, landmarks and the illustrative alert route | us-atlas states/counties (`.work/goldsboro/raw/maps`, falling back to `archives/maps/us-atlas_*.json`) | `archives/maps/goldsboro_map_paths.json`, `north_carolina_schematic.svg` (the Remotion project loads the committed copy at `code/remotion/src/generated/maps.json`) |
| `make_vo.py` | Split the narration into 28 chunks, place each on the fixed **74.5 s** scene grid, trim, build the narration stem (chest/presence EQ, two-stage compression, per-line automation), timings and captions. With `pocket-tts` + `torch` installed it synthesises each chunk (Kyutai Pocket TTS 4.0.1, English model, built-in voice `marius`, deterministic per-line seeds from `SEEDS`, gain trims −0.4 to +2.0 dB from `DELIVERY`); without them (or with cached WAVs) it **reuses** `audio/narration/lines/*.wav` and only recomputes placement, marks, SRT and captions | `pocket-tts==4.0.1` + `torch` (CPU) only to synthesise new lines; otherwise the cached line WAVs; FFmpeg | `audio/narration/lines/*.wav`, `audio/narration/narration.wav`, `narration_timing.json`, `narration_script.txt`, `subtitles/captions.json`, `subtitles/goldsboro-1961.srt` (+ copies in `exports/` and `code/remotion/public/subtitles/`), `code/remotion/src/generated/timing.json` |
| `build_audio.py` | Synthesise the original score and effects; prepare the 14 Freesound CC0 sources; build six non-VO stems; duck under narration; impose the brief Scene 6 silence (no pause before "SAFE"); mix, limit, master to −16 LUFS and measure — all for 74.5 s | narration stem + timings, `audio/sound_effects/sources/*.mp3`, FFmpeg | `audio/music/original_score.wav`, `audio/ambience/*.wav`, `audio/sound_effects/*.wav`, `audio/final_mix.wav` (+ public copy), `audio/loudness_report.json/.txt` |
| `prepare_archives.py` | Copy researched originals into `archives/`, copy only the files the scenes load into `code/remotion/public/` (4 photos, `clip_clouds.mp4`, no document pages), generate procedural grain | `.work/goldsboro/raw`, `kit/fonts` | `archives/**`, `code/remotion/public/**` |
| `qc.py` | Final QC on the delivered MP4, SRT, loudness, silences, black frames, frame count, design constraints (no document scans, schematic components present), map-marker pixel probe (Scenes 4 and 8) and licence CSV | `goldsboro-1961.mp4`, `subtitles/goldsboro-1961.srt`, `credits/asset_licences.csv`, Remotion sources | prints report, writes `exports/qc_report.txt`; exit 0 iff all PASS |

## Typical order

```bash
# In the production VM, make_vo.py ran in a dedicated venv with pocket-tts 4.0.1, torch (CPU),
# numpy and soundfile; build_audio.py only needs numpy and soundfile.
python3 code/python/build_map.py
.work/venv_cb/bin/python code/python/make_vo.py    # optional: synthesises the lines (needs pocket-tts); else reuses cached WAVs
.work/venv/bin/python code/python/build_audio.py   # expects <workspace>/.work/bin/ffmpeg
python3 code/python/prepare_archives.py
# … render in code/remotion, mux with code/ffmpeg/encode_final.sh …
python3 code/python/qc.py
```

## Dependencies

`numpy`, `soundfile`, `Pillow`, `PyMuPDF` (fitz), `pocket-tts==4.0.1` + `torch` + `soundfile` (only to synthesise new narration lines), and an FFmpeg binary supporting `alimiter`, `loudnorm`, `volumedetect`, `blackdetect`. `make_vo.py`, `build_audio.py` and `qc.py` look for FFmpeg in `<workspace>/.work/bin/ffmpeg` (production VM) first, then on `PATH`; `qc.py` also honours an `FFMPEG` env variable. The scratch `.work/` folder is not shipped: without a pinned binary the scripts use FFmpeg from `PATH`; without any FFmpeg, `qc.py` stops with an explicit message before changing its report. An optional `faster-whisper` pass (not required by the pipeline) transcribes the generated lines for an automated intelligibility check (WER).

## Notes

- Exact narration timings are data: `timing.json` and `narration_timing.json`. Scenes 5 and 6 read the delivered marks (`safeWord` 39.440 s, `impact` 45.050 s) from `timing.json` via `MARKS`, and `build_audio.py` uses the same marks for the SAFE reveal chord, the Scene 6 impact hits, the Scene 7 swell and the final title accent (68.10 s), so picture and sound follow a regenerated narration together. In `Scene6.tsx` the fall is computed backwards from `MARKS.impact` (Scene 6 starts at 41.0 s).
- Anchors that must stay fixed for the QC windows: `s5c2a` (cue end 39.34 s) and `s5c2b` (start 39.44 s, "SAFE" spoken at 39.440 s, gap 0.10 s in the narration), `s6c` starts at 44.95 s and ends at 46.369 s, `s6d` ends at 47.858 s (`end_at`), the Scene 6 silence gate is 47.94–48.29 s, the fade to black before the final title is 67.72–68.02 s, and the fade-out is 73.75–74.5 s. If you change these anchors, update the fixed windows in `qc.py` (no-pause window before SAFE 39.0–40.0 s, Scene 6 silence 47.8–48.35 s and max_vol at 48.00 s, luma at 67.95 s) and the black-interval allowances.
- Compact cut (74.5 s): the 28 narration lines are unchanged and were re-timed on a tighter 8-scene grid (scene starts 0, 7.75, 17.75, 25.0, 31.25, 41.0, 48.75, 61.0, end 74.5 s) from the cached line WAVs; `make_vo.py` and `build_audio.py` were re-run, the Remotion scenes were rewritten around measured values and schematics, and the document-page images were removed from `public/`. `prepare_archives.py` now copies only the 4 photos and 1 clip the film loads (no `public/docs/`); the declassified scans and the NARA memo stay in `archives/documents/` as verification references.
- Expressive delivery profile: Pocket TTS has no speed parameter, so emphasis lives in the voice's own prosody, the deterministic sampling seeds (`SEEDS`, default 1, `s1a` = 2) and the per-line gain trims (`DELIVERY`). `timing.json` records each line's `seed`, `gain_db` and the full voice metadata/chain under `voice` (the stem normalisation gain is logged as `stem_gain_db`). Reproducibility: Pocket TTS derives each line's sampling seed from the global torch RNG, so `make_vo.py` seeds that RNG once before loading the model; without it a partial re-run gives different takes.
- The original score is 100 % synthesised in `build_audio.py`; there are no music samples.
- `prepare_archives.py` is a research-phase copy script: it reads the original downloads from `.work/goldsboro/raw` (not shipped). The delivered `archives/` and `code/remotion/public/` are the result of that script plus later edits, so re-running it needs those raw downloads.
- `prepare_archives.py` contains historical working filenames from the research phase (e.g. `sandia_scdr_8-81_2021.pdf` → `sandia_scdr_81-61_1961.pdf`); the destination names are the corrected ones. It copies the full research set into `archives/`, but only the photos, fonts, grain, audio mix, SRT and the single clip the scenes load into `code/remotion/public/`.

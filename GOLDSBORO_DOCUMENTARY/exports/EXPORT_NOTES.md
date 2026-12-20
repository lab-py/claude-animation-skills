# GOLDSBORO — 1961 · Export Notes

## Deliverable

| Property | Value |
|---|---|
| File | [`../../goldsboro-1961.mp4`](../../goldsboro-1961.mp4) (workspace root, outside `GOLDSBORO_DOCUMENTARY/`) |
| Size | 101,447,215 bytes (≈ 96.8 MiB / 101.4 MB) |
| SHA-256 | `0930241d4266e99d753d548da6987006327e77f02d55323a3402a8f1a04be8da` |
| Container | MP4 (ISO-BMFF, `isom`), fast-start (`moov` before `mdat`) |
| Video | H.264 High, yuv420p, 1080×1920 (9:16, SAR 1:1), 30 fps, 2,235 frames, 74.500 s, ≈ 10.70 Mb/s, progressive, BT.709 (primaries/transfer/matrix explicitly signalled via `h264_metadata`) |
| Audio | AAC-LC, 48 kHz stereo, 191,887 b/s (≈ 191 kb/s; 192 kb/s target), 74.5 s |
| Overall bitrate | ≈ 10.89 Mb/s |
| Loudness (measured on final MP4) | **−16.03 LUFS integrated**, **−1.89 dBTP true peak**, LRA 7.8 LU (EBU R128 / FFmpeg `loudnorm`) |
| Colour / finishing | Dark archival grade, amber/red accents, subtle animated procedural film grain, vignette, cross-fade dips at scene changes |
| Subtitles | Delivered separately as [`../subtitles/goldsboro-1961.srt`](../subtitles/goldsboro-1961.srt) (also copied to [`goldsboro-1961.srt`](goldsboro-1961.srt)); separate burned-in caption layer in the picture; 28 cues, max 2 lines, white bold Inter, lower third |

## Compact cut (74.5 s): what was done

1. **Narration & timing** — `code/python/make_vo.py`: the same 28 narration lines (Kyutai Pocket TTS 4.0.1, English model, built-in voice `marius`, deterministic per-line seeds, per-line gain trims, chest/presence EQ, two-stage compression) were **re-timed on a 74.5 s eight-scene grid** (scenes at 0, 7.75, 17.75, 25.0, 31.25, 41.0, 48.75, 61.0, end 74.5 s). The cached line WAVs in `audio/narration/lines/` were reused (`pocket-tts` is not installed in the build venv); only placement, marks, SRT and captions were recomputed. The "still in the / SAFE position." sentences stay contiguous (chunk gap 0.10 s; "SAFE" spoken at **39.440 s**).
2. **Music, sound design, mix & master** — `code/python/build_audio.py` re-rendered every stem for 74.5 s: original synthesised score, 14 Freesound CC0 recordings, synthetic effects; seven stems; ducking; one brief silence after "Neither weapon detonated."; −16 LUFS master with limiter. Mechanical ticks follow the five safety-sequence stages (33.65, 34.11, 34.57, 35.03, 35.49 s), soft switch clicks at 37.60 s and 39.44 s (SAFE), data-reveal ticks on each readout; main hits at 25.02 s (break-up), 27.06 s (weapon separation), 39.44 s (SAFE reveal), 45.05 s (Weapon 2 ground impact — dull thud and debris, no explosion), 60.15 s (S7→S8 swell), 68.10 s (title card). Result: `audio/final_mix.wav` (48 kHz stereo 24-bit, 74.5 s).
3. **Picture** — Remotion 4.0.550 project `code/remotion/`, rendered picture-only:
   `npx remotion render src/index.ts Goldsboro picture.mp4 --muted --codec=h264 --crf=15 --x264-preset=medium --pixel-format=yuv420p --concurrency=4 --overwrite` → 2,235 frames, 99.4 MB, 74.50 s.
   Scenes were rebuilt around **verified values and code-drawn schematics** instead of repeated narration text: `DataReadout` (mono label + big Poppins value + unit + formula), `SafetyChain` (5 stages + MC-772 SAFE gate), `SiteDiagram` (wreckage field to scale), B-52G plan view, break-up stage, parachute diagram, MC-772 switch panel, W2 free-fall diagram and a dated declassification timeline. All `Display` narration-copy components were removed; document-page images (`public/docs/`) and unused photos/clips were removed from `code/remotion/public/` and the layout was fixed so no label is clipped. A post-audit pass fixed four visual issues before the final render: the crash-area marker is now drawn inside the map SVG at the Faro coordinates (it had been double-offset outside Wayne County in Scenes 4 and 8); the Scene 5 parachute labels (`100 ft MAIN CHUTE`, `28 ft DROGUE`) sit on the right column clear of the release-altitude lines; the Scene 4 break-up title sits on a dark top scrim; and the Scene 7 readout counts the lit stages (`0 → 5 / 5`) in step with the chain, with its footer appearing as the gate closes. Fonts remain self-hosted and loaded with the `FontFace` API.
4. **Final assembly** — `code/ffmpeg/encode_final.sh`: stream-copies the H.264 picture, rewrites colour metadata to BT.709, encodes the master WAV once to AAC-LC 192 kb/s with `-aac_coder fast`, pins duration to 74.5 s, `+faststart`, neutral metadata tags (title and sources only).
5. **QC** — `code/python/qc.py` → [`qc_report.txt`](qc_report.txt): **all 50 checks pass** (tree, SRT rules, licence CSV integrity + archive-photo coverage, design constraints — no document scan loaded, schematics present, marker drawn inside the map SVG, streams, full decode, frame count, loudness, silencedetect no-pause check, Scene 6 silence, black-frame scan, fade-to-black, final fade, and an amber-dot pixel probe at 30.15 s and 66.40 s confirming the crash-area marker sits at Faro).

## Measured checks on the final MP4

- **Decode:** full video + audio decode with zero errors; frame count **2,235**; duration **74.50 s**.
- **SAFE continuity and silences:**
  - **No pause before "SAFE":** `silencedetect (-50 dB, ≥0.2 s)` on the muxed AAC finds no silence between 39.0 and 40.0 s; "SAFE" is spoken at 39.440 s in the master and the audio bed continues under the whole sentence. Cue 17 ends 39.344 s and cue 18 ("SAFE position.") starts 39.424 s (0.08 s gap).
  - **Brief silence after "Neither weapon detonated.":** the same scan detects only **47.94–48.30 s** and the end fade tail (74.17–74.52 s); max volume in the muxed AAC during 48.00–48.24 s is **−53.2 dBFS** (master max RMS in that window −62.3 dBFS).
- **Loudness on final MP4:** −16.03 LUFS integrated, −1.89 dBTP true peak, LRA 7.8 LU. Master WAV: −16.02 LUFS, −1.89 dBTP, LRA 7.8 LU (`audio/loudness_report.txt`).
- **Black-frame scan:** 0.00–0.27, 7.73–7.93, 17.63–17.87, 24.93–25.13, 31.17–31.37, 40.97–41.13, 48.63–48.90, 60.93–61.10, 67.97–68.27 and 74.00–74.47 s (opening/closing fades, brief scene dips, fade between the map and the title card, final fade-out). No black frames during 38.8–40.5 s. Luma at 68.05 s is 16.41 (black level 16) and the final frame is 16.00.
- **Licence CSV:** `credits/asset_licences.csv` parses to 51 data rows × 11 columns, no empty cells, unique asset IDs, licence and source URL on every row, and all 15 photographs in `archives/photographs/` have a row (checked by `qc.py`).
- **Map marker probe:** on the delivered MP4, the 5×5 px patch at the projected Faro position is rgb(234,185,116) at 30.15 s (Scene 4, pixel 599,467) and rgb(231,184,119) at 66.40 s (Scene 8, pixel 594,449) — the amber dot, inside the highlighted Wayne County polygon.
- **QC:** `code/python/qc.py` re-run on this file: **all 50 checks pass**.

## Frame/sync inspection of the final file

The whole film was reviewed on contact sheets extracted from a half-scale draft render (0.5–74.4 s across all eight scenes), then the delivered MP4 was checked on frames extracted across three passes (6.9, 9.0, 14.2, 20.5, 28.2, 39.8, 42.6, 45.4, 47.4, 50.2, 55.6, 58.4, 62.8, 66.6, 69.6, 73.8 s, plus 28.2, 31.6, 54.8 and 66.4 s after the audit fixes, and Remotion stills at 31.4, 51.3, 55.4, 66.4 s). The first final render showed left-clipped labels on the wreckage-field diagram; the labels were re-anchored and checked at 50.2 s. The audit then found the crash-area marker outside Wayne County (double HTML offset) and an overlap in the Scene 5 descent labels; both were fixed, the Scene 4 title scrim and Scene 7 stage count were aligned, and the film was re-rendered a final time. They confirm: one data readout or schematic plus the bottom subtitle on every beat; five-stage chain + MC-772 SAFE gate in Scene 1 (6.9 s); B-52G 58-0187 plate, 3.8 Mt formula, route map and 24 h dial (9.0–16.8 s); fuel-leak plan view, 12,333 lb/min formula and live counter (19.0–22.9 s); break-up, casualties and separation altitudes (26.2–28.2 s); W1 photo, parachute diagram, chain, MC-772 panel and the lit SAFE indicator with "0 / 2 weapons armed" (32.4–39.8 s); W2 free-fall diagram, `t = sqrt(2h/g)` readout, impact debris without fireball, "0 detonations" (42.6–47.4 s); wreckage-field plan view to scale and arming-path chain (50.2–55.6 s); declassification timeline (58.4–60.0 s); "~ 500× Hiroshima" yield comparison, 53/61-year map readout, black beat at 68.05 s, final title "GOLDSBORO — 1961" with the final subtitle, and fade to black (73.8–74.4 s). No document scans, no narration copy on the picture layer, no production mentions or watermarks appear on screen.

## Honest limitations

- **Audio was not auditioned by ear** in the headless build environment; it was verified by loudness, true-peak, silence, waveform/stem and AAC-decode measurements. The narration lines are the same cached takes as the earlier 115 s cut (ASR-checked there at below 4 % WER, mostly number-format differences) and were only re-timed. A human listening pass is recommended.
- **No preview panel** was opened. Picture QC used still renders from Remotion and frames extracted from the delivered MP4.
- The final H.264 picture is a stream copy of the CRF 15 Remotion render, so the file is relatively large (≈ 101 MB for 74.5 s) because the 1080×1920 frame carries archival grain. If a smaller upload master is needed, re-encode with e.g. `-crf 20` in a separate file; the delivered master preserves maximum quality (and stays just above GitHub's 100 MB file limit, so it is published through a temporary download link).
- Narration is synthetic TTS (Kyutai Pocket TTS 4.0.1, English model, built-in voice `marius`; model weights CC BY 4.0), not a human voice actor; this is disclosed in the credits and narration files. The compact cut did not run new TTS synthesis.
- Only one audio AAC generation and zero picture re-encodes occur after the Remotion render; colour tags are corrected at bitstream level without re-encoding.

## Folder hygiene

- `code/remotion/public/` holds only the files the scenes load: 4 photos (`b52g_in_flight_01.jpg`, `b52g_in_flight_02.jpg`, `weapon1_color.jpg`, `loc_wake_hay_1939.jpg`), 1 clip (`clip_clouds.mp4`), fonts + OFL texts, `textures/grain.png`, `audio/final_mix.wav`, `subtitles/goldsboro-1961.srt`. No `docs/` folder: the three report page renders and the NARA memo scan stay in `archives/documents/` only. The other 3 photos and 3 clips stay in `archives/` only. `prepare_archives.py` was updated to match.
- `code/remotion/node_modules` is not committed in the bundle; `npm ci` restores it from `package-lock.json`.
- The delivered file was re-rendered, re-muxed and re-uploaded after the compact-cut rework and the audit fixes; it is now SHA-256 `0930241d…` (101,447,215 bytes), 74.5 s.
- Mirror uploads (20 December 2026, after the temp.sh download limit was reached): Gofile master `https://gofile.io/d/JRxbI8zG` (101,447,215 bytes, MD5 `6760f22e3294e49b5697a071775df650`, same as the local master), backup `https://gofile.io/d/I2yrPcDS`, and a 31 MB copy `https://gofile.io/d/Z0h8X8RK` (`upload_small.mp4`, CRF 20 from the same picture render, same audio, 2235 frames, 74.500 s). The small copy is a derived upload file and is not in git. A free Gofile file stays online for 10 days without a download.

## Outputs in this folder

| File | Purpose |
|---|---|
| `EXPORT_NOTES.md` | This document |
| `goldsboro-1961.srt` | Copy of the final English SRT as exported |
| `qc_report.txt` | Full machine-generated QC log (50 checks) |
| `checksums.sha256` | SHA-256 of the final MP4 and key deliverables |

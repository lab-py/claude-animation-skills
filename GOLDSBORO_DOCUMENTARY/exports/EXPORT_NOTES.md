# GOLDSBORO — 1961 · Export Notes

## Deliverable

| Property | Value |
|---|---|
| File | [`../../goldsboro-1961.mp4`](../../goldsboro-1961.mp4) (workspace root, outside `GOLDSBORO_DOCUMENTARY/`) |
| Size | 174,775,960 bytes (≈ 166.7 MiB / 174.8 MB) |
| SHA-256 | `dfd494c66ef5144081be2cf844f3782d6a0ec19dccbf7958137222e97e8dde93` |
| Container | MP4 (ISO-BMFF, `isom`), fast-start (`moov` before `mdat`) |
| Video | H.264 High, yuv420p, 1080×1920 (9:16, SAR 1:1), 30 fps, 3,450 frames, 115.000 s, ≈ 11.96 Mb/s, progressive, BT.709 (primaries/transfer/matrix explicitly signalled via `h264_metadata`) |
| Audio | AAC-LC, 48 kHz stereo, ≈ 191 kb/s (192 kb/s target), 115.0 s |
| Overall bitrate | ≈ 12.16 Mb/s |
| Loudness (measured on final MP4) | **−16.03 LUFS integrated**, **−1.90 dBTP true peak**, LRA 7.0 LU (EBU R128 / FFmpeg `loudnorm`) |
| Colour / finishing | Dark archival grade, amber/red accents, subtle animated procedural film grain, vignette, controlled dip-to-black transitions |
| Subtitles | Delivered separately as [`../subtitles/goldsboro-1961.srt`](../subtitles/goldsboro-1961.srt) (also copied to [`goldsboro-1961.srt`](goldsboro-1961.srt)); separate burned-in caption layer in the picture; 28 cues, max 2 lines, white bold Inter, lower third |

## How it was produced

1. **Narration & timing** — `code/python/make_vo.py` (Kyutai Pocket TTS 4.0.1, English model, built-in voice `marius` — a pocket-tts voice embedding from `kyutai/pocket-tts` `embeddings_v3`, model weights CC BY 4.0; deterministic per-line seeds `SEEDS`, default 1, `s1a` = 2; temperature 0.50), 28 chunks placed on the fixed 8-scene grid, with expressive per-line gain trims (−0.4 to +2.0 dB; "SAFE position." at +2.0 dB; failure/break-up/impact lines +1.0 to +1.7 dB; closing line −0.4 dB), chest/presence EQ, two-stage compression and per-line automation; SRT and `timing.json` generated from the real voice timings. The "still in the / SAFE position." sentences were re-timed together so the word "SAFE" follows with no pause (chunk gap 0.10 s; "SAFE" spoken at 67.736 s).
2. **Music, sound design, mix & master** — `code/python/build_audio.py`: original synthesised score + 14 Freesound CC0 recordings + synthetic effects; seven stems; ducking; one brief silence after "Neither weapon detonated."; −16 LUFS master with limiter. Relay ticks follow the five safety-sequence stages (58.42, 58.94, 59.46, 59.98, 60.46 s); the SAFE chord and low hit land at 67.74 s; the title tick and accent land with the title card at 108.35 s. Result: `audio/final_mix.wav` (48 kHz stereo 24-bit, 115.0 s).
3. **Maps & assets** — `code/python/build_map.py`, `code/python/prepare_archives.py`.
4. **Picture** — Remotion 4.0.550 project `code/remotion/`, rendered picture-only:
   `npx remotion render src/index.ts Goldsboro picture.mp4 --muted --codec=h264 --crf=15 --x264-preset=medium --pixel-format=yuv420p --concurrency=4 --overwrite` → 3,450 frames, 171.9 MB, 115.00 s. 2026 readability and sync pass: every spoken display text is driven by the narration chunk bounds (`CH` / `Display`, appearing at the chunk start and leaving with the subtitle at chunk end + 0.22 s or the next chunk start − 0.03 s), the two silent beats (Scene 4 map caption, Scene 7 timeline cards) are tied to neighbouring marks, at most two pieces of information are on screen at once (one display text + the bottom subtitle), production mentions and labels/chips/kickers/callouts were removed, the pause and blackout before "SAFE" were removed, the final subtitle now sits above the title card, and fonts load with the `FontFace` API so text renders on minimal Linux hosts.
5. **Final assembly** — `code/ffmpeg/encode_final.sh`: stream-copies the H.264 picture, rewrites colour metadata to BT.709, encodes the master WAV once to AAC-LC 192 kb/s with `-aac_coder fast`, pins duration to 115.0 s, `+faststart`, neutral metadata tags (title and sources only).
6. **QC** — `code/python/qc.py` → [`qc_report.txt`](qc_report.txt): **all 42 checks pass** (tree, SRT rules, licence CSV integrity + archive-photo coverage, streams, full decode, frame count, loudness, silencedetect no-pause check, Scene 6 silence, black-frame scan, fade-to-black).

## Measured checks on the final MP4

- **Decode:** full video + audio decode with zero errors; frame count **3,450**; duration **115.00 s**.
- **SAFE continuity and silences:**
  - **No pause before "SAFE":** `silencedetect (-50 dB, ≥0.2 s)` on the muxed AAC finds no silence between 67.0 and 69.0 s; "SAFE" is spoken at 67.736 s in the master and the audio bed continues under the whole sentence.
  - **Brief silence after "Neither weapon detonated.":** the same scan detects only **81.07–81.43 s** and the end fade tail (114.65–115.0 s); max volume in the muxed AAC during 81.13–81.37 s is **−51.5 dBFS**.
- **Loudness on final MP4:** −16.03 LUFS integrated, −1.90 dBTP true peak, LRA 7.0 LU. Master WAV: −16.03 LUFS, −1.89 dBTP, LRA 7.0 LU (`audio/loudness_report.txt`).
- **Black-frame scan:** 0.00–0.27, 10.00–10.17, 54.93–55.13, 69.93–70.13, 81.87–82.13, 97.87–98.13 and 108.13–108.53 s (opening/closing fades, brief scene dips, fade between the map and the title card). No black frames during 67.5–69.0 s. Luma at 108.27 s is 16.26 (black level 16) and the final frame is 16.25.
- **Licence CSV:** `credits/asset_licences.csv` parses to 51 data rows × 11 columns, no empty cells, unique asset IDs, licence and source URL on every row, and all 15 photographs in `archives/photographs/` have a row (checked by `qc.py`).
- **QC:** `code/python/qc.py` re-run on this file: **all 42 checks pass**.

## Frame/sync inspection of the final file

Frames were inspected as Remotion stills across all eight scenes (2.5, 11.5, 15.0, 20.5, 26.0, 28.8, 31.6, 33.2, 43.0, 46.5, 48.1, 52.0, 56.2, 59.0, 63.0, 66.5, 68.0, 71.2, 73.0, 76.4, 80.3, 83.0, 85.5, 88.5, 92.2, 100.0, 105.0, 108.1, 108.27, 109.5, 110.5, 113.3, 114.9 s) and as frames extracted from the delivered MP4 at 67.85, 88.5 and 109.5 s. They confirm: one display text (two or three short lines, no wrap) plus the bottom subtitle on every beat; the "SAFE POSITION." reveal with the switch and the "SAFE position." subtitle with no pause or blackout (67.85 s); both weapons separating together during "BOTH WEAPONS SEPARATED" (46.5 s); the Scene 6 verdict "NEITHER WEAPON DETONATED." with dust/debris only, no explosion (80.3 s); the Scene 7 documents with their three-line titles (88.5 s); the title card "GOLDSBORO — 1961" with the final subtitle "Goldsboro, North Carolina. 1961." (109.5 s); and the fade to black (114.9 s). No production mentions, badges or labels appear on screen.

## Honest limitations

- **Audio was not auditioned by ear** in the headless build environment; it was verified by loudness, true-peak, silence, waveform/stem and AAC-decode measurements, and the narration by an automated ASR pass (below 4 % WER, mostly number-format and hyphenation differences). A human listening pass is recommended.
- **No preview panel** was opened, per the brief. Picture QC used still renders from Remotion and frames extracted from the final MP4.
- The final H.264 picture is a stream copy of the CRF 15 Remotion render, so the file is relatively large (≈ 175 MB for 115 s) because the 1080×1920 frame is full of archival grain. If a smaller upload master is needed, re-encode with e.g. `-crf 20` in a separate file; the delivered master preserves maximum quality.
- Narration is synthetic TTS (Kyutai Pocket TTS 4.0.1, English model, built-in voice `marius`; model weights CC BY 4.0), not a human voice actor; this is disclosed in the credits and narration files.
- The expressive delivery comes from Pocket TTS `marius` itself (built-in voice, wider pitch range and energy dynamics than the earlier `javert` take) plus deterministic per-line seeds and gain trims, not an acted human performance or a speed control (Pocket TTS has none). It was chosen on comparative proxy measurements (~21-semitone pitch range, large energy dynamics), not judged by ear; listen to the voice in the mix before broadcast.
- Only one audio AAC generation and zero picture re-encodes occur after the Remotion render; colour tags are corrected at bitstream level without re-encoding.

## Folder hygiene

- The workspace was cleaned after the final render: old preview frames and preview HTML from earlier videos, the earlier project working folders and the scratch `.work/` build folder (pinned FFmpeg, virtualenvs, picture render) were removed. `skill` style folders (`skills/`, `kit/`, `docs/`, `.claude-plugin/`) and the MP4 files (`goldsboro-1961.mp4`, the earlier `moon-gone.mp4` and `never-sleep.mp4`) were kept; `projects/moon-gone` and `projects/never-sleep` (sources and audio of the earlier shorts) were removed.
- `code/remotion/node_modules` and `out/` were removed from the bundle; `npm ci` restores them from `package-lock.json`. The Remotion `public/` folder holds only the files the scenes load (7 photos, 3 document pages, 4 clips, fonts, grain, mix, SRT); the other research photos and rendered pages remain in `archives/` only.
- The film was then re-rendered after the 2026 readability and sync pass (narration and mix re-timed around "SAFE", scenes rewritten, subtitles raised above the final title card) and re-muxed; the delivered file is now SHA-256 `dfd494c6…` (174,775,960 bytes).

## Outputs in this folder

| File | Purpose |
|---|---|
| `EXPORT_NOTES.md` | This document |
| `goldsboro-1961.srt` | Copy of the final English SRT as exported |
| `qc_report.txt` | Full machine-generated QC log (42 checks) |
| `checksums.sha256` | SHA-256 of the final MP4 and key deliverables |

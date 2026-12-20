# GOLDSBORO — 1961 · Sound Design and Mix Notes

All audio is 48 kHz stereo. The master is **74.5 s, 24-bit WAV** at `audio/final_mix.wav` (a copy sits in `code/remotion/public/audio/final_mix.wav` for the editable Remotion project). The delivered MP4 encodes this mix to AAC-LC 192 kb/s.

The compact 2026 cut keeps the same 28 narration lines and the same synthesised score and sound-design vocabulary, re-timed and rebuilt for a **74.5 s** film (the earlier cut ran 115 s). The cached narration line WAVs in `audio/narration/lines/` were placed on the new, tighter scene grid; `build_audio.py` re-rendered every stem, the duck automation, the silence gate and the master for 74.5 s.

## 1. Layers (seven separate stems)

| # | Layer | Stem file | Source / content |
|---|---|---|---|
| 1 | Narration | `audio/narration/narration.wav` | Kyutai Pocket TTS 4.0.1 (English model, built-in voice `marius` from `kyutai/pocket-tts` `embeddings_v3`; model weights CC BY 4.0), deterministic per-line sampling seeds (`SEEDS`; `s1a` = 2), temperature 0.50, gain trims −0.4 to +2.0 dB; 28 chunks re-placed on the 74.5 s scene grid; chest/presence EQ, two-stage compression, per-line level automation; dominant over all beds |
| 2 | Original score | `audio/music/original_score.wav` | Original composition synthesised in numpy (`code/python/build_audio.py`): D-minor drones, evolving pads, rising tension clusters, low brass-like swells, sub pulse/heartbeat, piano motifs, rolled D-minor chord on "SAFE", reflective piano theme and final chord at the title. Convolution reverb with a synthetic impulse response |
| 3 | Aircraft ambience | `audio/ambience/aircraft.wav` | Freesound CC0 jet engine, flybys and sub rumble (see credits) + envelopes |
| 4 | Wind and environment | `audio/ambience/wind_environment.wav` | Freesound CC0 rolling wind, gusts, strong wind + synthesised room tone for the investigation/ending scenes |
| 5 | Radio static | `audio/sound_effects/radio_static.wav` | Freesound CC0 AM static and tuning sweeps (mission, failure, transitions) |
| 6 | Mechanical | `audio/sound_effects/mechanical.wav` | Freesound CC0 typewriter clicks + synthesised structural creaks and debris crunches; relay ticks timed to the five safety-sequence stages in Scene 5 (33.65, 34.11, 34.57, 35.03, 35.49 s); light data-reveal ticks on the schematic readouts (8.15, 10.70, 13.30, 19.55, 21.70, 25.40, 31.60, 35.98, 37.60, 41.40, 44.95, 46.75, 49.10, 51.00, 53.80, 61.40, 64.75 s); soft switch-panel clicks at 37.60 s (MC-772 panel) and 39.44 s (SAFE indicator); small title tick at 68.10 s |
| 7 | Transitions and impacts | `audio/sound_effects/transitions_impacts.wav` | Synthesised booms, risers, whooshes, debris + Freesound CC0 deep impact and riser-slam; main hits at 25.02 s (break-up), 27.06 s (weapon separation inside the break-up), 39.44 s (SAFE reveal), 45.05 s (Weapon 2 ground impact — a dull thud and debris, no explosion), 60.15 s (S7→S8 swell) and 68.10 s (title card) |

**Expressive delivery.** The narration voice is the built-in Pocket TTS voice `marius` (chosen in the earlier pass over `javert`: brighter, ~21-semitone pitch range, much larger energy dynamics). Pocket TTS has no speed parameter, so emphasis comes from the voice's own prosody, deterministic per-line seeds (`SEEDS` in `make_vo.py`; default 1, `s1a` = 2) and per-line gain trims: the failure, break-up and impact lines are trimmed up (+1.0 to +1.7 dB), `SAFE position.` gets the largest trim (+2.0 dB), `Neither weapon detonated.` is +1.3 dB and the closing reflection is held back (−0.4 dB); mission and investigation lines sit between −0.4 and +0.4 dB. The voice chain is high-pass 62 Hz, chest +2.2 dB at 105 Hz, −0.8 dB at 260 Hz, +0.8 dB at 1.25 kHz, +2.0 dB at 3.1 kHz, +0.8 dB at 6.8 kHz, a leveling compressor (−22 dB, 2.2:1), a fast pressure compressor (−12 dB, 4:1) and a limiter. In this cut the line WAVs were not synthesised again (pocket-tts is not installed in the build venv); `make_vo.py` reused the cached takes and recomputed every chunk start/end, so the delivery and the ASR result of the earlier pass still apply (below 4 % WER, mostly number-format differences).

Stems are pre-duck. The mix script applies ducking and silence gates before summing (`code/python/build_audio.py`).

## 2. Ducking

An envelope follows every narration chunk with 140 ms pre-attack and 360 ms release. Reductions while narration is active:

- music: 55 % (gain 0.45, about −6.9 dB) — the score sits roughly 14 dB or more below the voice at all times;
- aircraft: 40 % reduction;
- wind: 38 %;
- radio: 35 %;
- mechanical: 20 %;
- transitions/impacts: 8 %.

After ducking the narration remains the clear, dominant element; music is always well below it.

## 3. Silence handling and "SAFE"

There is **no pause and no silence before "SAFE"**: the sentence runs straight through (chunk `s5c2a` ends at 39.34 s, chunk `s5c2b` "SAFE position." starts at 39.44 s, and the word "SAFE" is spoken at **39.440 s**). The tension riser and the low music bed continue under the whole sentence, and the rolled piano chord and soft low hit land on the word at 39.444 s. The narration chunks and the music were re-timed together, so no silence gate exists before "SAFE" in `build_audio.py`.

The only deliberate silence is after "Neither weapon detonated." (Scene 6):

| Moment | Window (s) | Measured max RMS in final mix |
|---|---|---|
| After "Neither weapon detonated." (Scene 6) | 47.98 – 48.24 | **−62.3 dBFS** (near-silence, residual tail) |

The Scene 6 impact (45.05 s) is followed by wind decay, then the silence after the final word (gate 47.94–48.29 s); a soft swell leads into Scene 7 at 48.75 s. `silencedetect` at −50 dB on the master finds only this window and the end fade tail (73.75–74.5 s).

## 4. Master chain and loudness

1. Sum of gated/ducked stems (premix checked: sample peak below 0.995, no clipping; pre-limit premix −16.64 LUFS, TP −1.01 dBTP).
2. Fade-in 0.22 s; fade-out 73.75–74.5 s (cosine-squared, on the full mix, matching `MARKS.fadeOutStart` / `MARKS.fadeOutEnd`).
3. Gain iteration + FFmpeg `alimiter` (limit 0.80, attack 5 ms, release 80 ms, level disabled) to hit the online target.

Final measured values (`audio/loudness_report.json`, EBU R128 via FFmpeg `loudnorm`):

- **Integrated loudness: −16.02 LUFS** (target −16.0 LUFS, online video)
- **True peak: −1.89 dBTP** (ceiling −1.5 dBTP)
- **Loudness range: 7.8 LU**
- Sample peak: −1.94 dBFS; format 48 kHz stereo 24-bit, 74.5 s

Stem peaks (pre-duck, from the build log): music −8.55 dBFS (active RMS −29.0 dBFS), aircraft −10.72, wind −8.85, radio −19.12, mechanical −15.09, transitions −9.80 dBFS.

## 5. Rebuilding

`code/python/make_vo.py` recomputes the 28 chunk placements and writes `timing.json`, the captions and the SRT; with `pocket-tts` + `torch` installed it synthesises the lines, otherwise it reuses the cached WAVs in `audio/narration/lines/`. `code/python/build_audio.py` regenerates the score, all six non-VO stems, the gated/ducked mix, the master and the loudness report for 74.5 s. It reads exact narration timings from `audio/narration/narration_timing.json` — including the SAFE reveal chord, the riser cut, the Scene 6 impact and the final title accent, which all follow the timing marks — and expects the 14 Freesound CC0 MP3s in `audio/sound_effects/sources/` and an FFmpeg binary with `alimiter` and `loudnorm` (set via `FFMPEG` at the top of the script). In the production VM run it with `.work/venv/bin/python`.

## 6. Verification note

The production environment is a headless cloud VM without audio playback. The mix was therefore verified **analytically** on the compact cut: loudness and true-peak measurement on the master and on the muxed MP4, `silencedetect` (no silence before "SAFE", the Scene 6 window, the end tail), per-block RMS analysis of the silence window, stem peak/RMS checks, and AAC decode integrity. It was **not auditioned by ear** in this environment. The narration lines are the same cached takes as the earlier 115 s cut. A human listening pass on the delivered MP4 is recommended before broadcast.

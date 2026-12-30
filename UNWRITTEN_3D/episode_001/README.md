# UNWRITTEN — Episode 001: "What if every human vanished?"

Master file: **`unwritten_ep001_loop.mp4`** (also `contact_sheet.jpg`).
Produced 2026-12-30 with the official prompt (`../UNWRITTEN_OFFICIAL_PROMPT.md`),
THE GUIDE from `../MASCOT_IDENTITY/` and the approved 3D assets of `../3D référence/`.
Revision 13 (3D animation pass, 2026-12-30): the four former 2.5D still shots were replaced
by four real animated 3D shots rendered at 1080×1920; timeline, audio, subtitles and the
82.0 s loop are unchanged.

## Master specs

| Item | Value |
|---|---|
| File | `unwritten_ep001_loop.mp4` — 75 872 009 bytes, 7.27 Mbps video (7.40 Mbps total) |
| Image | 1080 × 1920 (9:16), 30 fps, 2 460 frames = 82.000 s, H.264 yuvj420p |
| Sound | AAC 48 kHz stereo, 82.005 s, integrated −19.7 LUFS, LRA 3.6 LU, true peak −2.1 dBFS |
| Structure | 82.0 s closed loop, no end card, no episode number on screen, no credits, no fade to black |
| Subtitles | English, burned in, max 2 lines, ivory `#F2F0EA` on Inter Bold 46 px, keywords `#FF8A2B` |
| Audio source | Approved Ep. 001 voice/music/SFX pack (same narrator Brian, Ethan = Will, score 82 s) |
| Pictures | 10 rendered 3D sources, **zero still images**: 6 Cycles clips (432×768 → 1080×1920) + 4 native 1080×1920 animated 3D shots |

## Story and timeline

| Time | Picture | Story beat |
|---|---|---|
| 0.00 – 2.00 | `guide_loop` (3D, 2.0 s seamless loop) + title "WHAT IF / EVERY HUMAN / VANISHED?" | Cold open: THE GUIDE floats over the deserted dawn avenue and asks the question. |
| 2.00 – 4.50 | `ethan_door` (3D clip) | 7:42 AM — Ethan Carter steps out of his door into the empty morning street. |
| 4.50 – 5.87 | `guide_present` (3D clip) | THE GUIDE drifts over the crosswalk: the world is empty. |
| 5.87 – 14.60 | **`anim_traffic`** (3D animated, 1080×1920, rate 0.355) | Green light on a silent avenue: camera pushes in on the light, trees sway, autumn leaves drift, the green glow breathes. "Every human being on Earth was gone." |
| 14.60 – 16.42 | `phone_call` (3D clip, slow motion) | "LILY — calling…" then "No answer". |
| 16.42 – 20.90 | **`anim_dusk`** (3D animated, 1080×1920, rate 0.625) | "Lily, please pick up. Where are you?" — dusk avenue, forward dolly, wind in the trees, papers tumbling on the road. |
| 20.90 – 27.70 | **`anim_traffic`** (3D animated, 2nd trim: sourceIn 0.30, rate 0.41) | Evacuation? Empty streets, stores, emergency broadcasts. |
| 27.70 – 29.08 | `guide_present` | "Nothing. No one answered." |
| 29.08 – 34.40 | **`anim_dusk`** (3D animated, 2nd trim: sourceIn 0.05, rate 0.515) | Power grids, water, transport: what breaks down first. |
| 34.40 – 37.20 | **`anim_overgrown`** (3D animated, 1080×1920, sourceIn 0.03, rate 0.96) | Civilization starts to stall — grass and ivy wave in the wind as the camera moves through. |
| 37.20 – 39.28 | `guide_present` (slow) | "Some systems might continue automatically." |
| 39.28 – 44.90 | **`anim_overgrown`** (2nd trim: sourceIn 0.04, rate 0.49) | "Others would fail with time." — "This can't be happening…" |
| 44.90 – 52.60 | `dog_hope` (3D clip, normal speed then two slow-motion passes) | The dog: the first living thing since he woke up. "Hey… you're still here." |
| 52.60 – 58.20 | **`anim_overgrown`** (3rd trim: sourceIn 0.06, rate 0.49) | Days, months: nature reclaims abandoned spaces. |
| 58.20 – 59.70 | `guide_present` | THE GUIDE watches nature take over. |
| 59.70 – 65.60 | **`anim_overgrown`** (4th trim: sourceIn 0.02, rate 0.468) | Buildings decay, wildlife returns, infrastructure disappears. |
| 65.60 – 68.10 | `rooftop` (3D clip, slow motion) | On the roof at sunrise: "If I'm really the last human… what happens when I'm gone too?" |
| 68.10 – 78.00 | **`anim_rooftop_wide`** (3D animated, 1080×1920, rate 0.385) | "Perhaps the greatest mystery isn't what happens when humanity disappears… but what happens to the world after us." — camera cranes in on Ethan at the parapet, the sun swells, birds cross the dawn sky. |
| 78.00 – 82.00 | `guide_loop` × 2 (source 0 → 2.0 s twice) | THE GUIDE returns to the opening composition: the question starts again. |

THE GUIDE appears in 6 places (opening, 4 brief appearances, closing) — about 12.3 s of 82 s.

The four former stills filled 55.15 s of the 82 s timeline (67 %). They are all gone; every
picture in the master now comes from a rendered 3D shot with real motion.

## The four animated 3D shots (new, native 1080×1920)

Each shot is **rendered in Blender 4.5.3 Cycles on CPU at 1080×1920** (4 spp + OpenImageDenoise,
adaptive threshold 0.30, max 2 bounces, diffuse/glossy 1), 24 fps, saved as JPEG frames.
The delivered clip is a **60 fps boomerang**: frames 1..N then N-1..2 (smooth push-in / pull-out,
no jump at the turnaround), interpolated 24 → 60 fps with ffmpeg `minterpolate`
(mci / aobmc / bidir), H.264 CRF 15 yuv420p. The editor slows each clip further (playbackRate).

| Clip | Rendered frames @24 fps | 60 fps clip | What actually moves in 3D |
|---|---|---|---|
| `anim_traffic` | 40 (1.63 s) | 3.183 s, 191 frames | Dolly-in + zoom 35 → 40 mm on the green light (`f/2.9 → 2.4`); wind Displace modifier on 4 street trees (height-weighted vertex group, noise field slid by an animated empty) so branches and leaf cards sway; 16 real 3D autumn leaves keyframed (position + tumbling); green lens emission and point glow pulse (`6.5 → 8.5`, `8.5 → 13 W`). |
| `anim_dusk` | 36 (1.46 s) | 2.850 s, 171 frames | Forward dolly 2.8 m + slight rise down the centre line, lens 26 → 27.5 mm, `f/4.2 → 3.6`; wind in 5 trees; 8 paper sheets skimming the asphalt + 8 leaves in the air, all keyframed. |
| `anim_overgrown` | 36 (1.46 s) | 2.850 s, 171 frames | Dolly ≈1.6 m through the growth, lens 30 → 32.5 mm, `f/3.4 → 3.0`; wind Displace modifier on the 4 merged grass meshes (weight rises with height, bases stay planted) and on 2 tree crowns; 13 keyframed drifting leaves. |
| `anim_rooftop_wide` | 48 (1.96 s) | 3.850 s, 231 frames | ≈5.7 m crane-in from the wide skyline to Ethan at the parapet, lens 27 → 32.5 mm, `f/5.6 → 4.8`; Ethan's rig keyed (breathing, chest lift, head raises toward the sun); sun energy 5.2 → 6.3 and dawn sky strength 1.0 → 1.12 swell; 6 birds soar on slow arcs with flapping wings in front of the sun. |

Render times (4 CPU cores): rooftop 578 s, dusk 1 069 s, overgrown 1 340 s, traffic 1 852 s —
4 839 s ≈ 81 min for 160 native 1080×1920 frames. The boomerang clips live in
`production/out/ep001/clips/` (git-ignored, rebuildable).

## Seamless loop — measured evidence (from the exported MP4)

**Picture.** Mean absolute RGB difference between decoded frames (270×480 proxy):

| Frame pair | Difference |
|---|---|
| 0 → 1 | 9.61 |
| 1 → 2 | 9.28 |
| 2 → 3 | 0.01 (30 fps resample repeat) |
| 1200 → 1201 | 0.02 (30 fps resample repeat) |
| 2400 → 2401 | 9.78 |
| 2458 → 2459 | 9.75 |
| **2459 (last frame) → 0 (first frame) — the loop seam** | **10.25** |

The last→first difference (10.25) is the same order as ordinary consecutive frames
(≈ 9.3–9.8): no jump, no lighting change, no position change. The last and first frames
show THE GUIDE at the same place (same camera, same dawn light, same ring).

**Sound.** Audio decoded from the export (48 kHz):

- Sample jump across the seam: `max |x[0] − x[-1]| = 0.0084`, against a last-3-second
  median of 0.0013, p99.9 of 0.0112 and max of 0.0169 → no click.
- RMS: last 0.25 s 0.0365 vs first 0.25 s 0.0394; last 0.05 s 0.0327 vs first 0.05 s 0.0398
  → no artificial silence, no cut; the music (opening pad folded onto the tail) runs
  straight through the seam.
- The score's first 2.5 s were cross-faded onto the last 2.5 s, so the seam is a
  continuous musical passage on both sides.

**Narrative.** Last line: "…but what happens to the world after us." → THE GUIDE
reappears with the opening shot and the title question comes back: the Short can replay
without feeling restarted.

**Ending graphics.** Nothing after 77.95 s except the GUIDE shot; no "UNWRITTEN
EPISODE 001", no number, no credits, no logo animation, no fade to black.

## How it was built

- 3D scenes, clips, animated shots and legacy stills: `../production/episode001.py`
  (Blender 4.5.3, reuses `production/mascot.py` THE GUIDE builder untouched,
  `unwritten_street.blend`, the cars and street objects of `../3D référence/`; Cycles).
  - Original six clips 432 × 768, 24 fps, 8 spp (rooftop 10 spp) → upscaled to 1080 × 1920
    with lanczos + light unsharp (H.264 CRF 15).
  - Animated 3D shots: native 1080 × 1920, 24 fps, 4 spp + OIDN → 60 fps boomerang clips
    (lanczos not needed, `minterpolate` 24 → 60 fps).
  - The legacy `still_*` builders stay in the code for the record only; they are not used
    by the master anymore.
- Assembly, subtitles, title and export: Freebuff video editor (artifact revision 13),
  scene source archived in `../production/episode001_editor_scene.tsx`.
- Audio: approved Ep. 001 pack (voice tracks, score, SFX), mixed and folded to an
  82.000 s loop by `../production/out/mix_ep001.sh`.
- All build outputs live in `production/out/` (ignored by git); only the master,
  contact sheet and documentation are stored here.

## Rebuild quick reference (from `UNWRITTEN_3D/production/`)

```bash
./bl45.sh -b --factory-startup -P episode001.py -- list
./bl45.sh -b --factory-startup -P episode001.py -- clip <guide_loop|ethan_door|guide_present|phone_call|dog_hope|rooftop>
./bl45.sh -b --factory-startup -P episode001.py -- anim <anim_traffic|anim_dusk|anim_overgrown|anim_rooftop_wide> [f0 f1]
bash out/build_anim_clips.sh   # boomerang + 60 fps H.264 clips -> out/ep001/clips/
bash out/mix_ep001.sh          # rebuilds out/ep001/audio/mix_ep001.wav (82.000 s)
```

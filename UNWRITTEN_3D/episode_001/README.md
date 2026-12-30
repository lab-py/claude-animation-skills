# UNWRITTEN — Episode 001: "What if every human vanished?"

Master file: **`unwritten_ep001_loop.mp4`** (also `contact_sheet.jpg`).
Produced 2026-12-30 with the official prompt (`../UNWRITTEN_OFFICIAL_PROMPT.md`),
THE GUIDE from `../MASCOT_IDENTITY/` and the approved 3D assets of `../3D référence/`.

## Master specs

| Item | Value |
|---|---|
| File | `unwritten_ep001_loop.mp4` — 74 303 657 bytes, 7.25 Mbps |
| Image | 1080 × 1920 (9:16), 30 fps, 2 460 frames = 82.000 s, H.264 yuvj420p |
| Sound | AAC 48 kHz stereo, 82.005 s, integrated −19.7 LUFS, LRA 3.6 LU, true peak −2.1 dBFS |
| Structure | 82.0 s closed loop, no end card, no episode number on screen, no credits, no fade to black |
| Subtitles | English, burned in, max 2 lines, ivory `#F2F0EA` on Inter Bold 46 px, keywords `#FF8A2B` |
| Audio source | Approved Ep. 001 voice/music/SFX pack (same narrator Brian, Ethan = Will, score 82 s) |

## Story and timeline

| Time | Picture | Story beat |
|---|---|---|
| 0.00 – 2.00 | `guide_loop` (3D, 2.0 s seamless loop) + title "WHAT IF / EVERY HUMAN / VANISHED?" | Cold open: THE GUIDE floats over the deserted dawn avenue and asks the question. |
| 2.00 – 4.50 | `ethan_door` (3D clip) | 7:42 AM — Ethan Carter steps out of his door into the empty morning street. |
| 4.50 – 5.87 | `guide_present` (3D clip) | THE GUIDE drifts over the crosswalk: the world is empty. |
| 5.87 – 14.60 | `still_traffic` (3D still, slow push-in) | Green light on a silent street: every human is gone. |
| 14.60 – 16.42 | `phone_call` (3D clip, slow motion) | "LILY — calling…" then "No answer". |
| 16.42 – 20.90 | `still_dusk` (3D still, push-in) | "Lily, please pick up. Where are you?" |
| 20.90 – 27.70 | `still_traffic` (3D still, pull-out) | Evacuation? Empty streets, stores, emergency broadcasts. |
| 27.70 – 29.08 | `guide_present` | "Nothing. No one answered." |
| 29.08 – 34.40 | `still_dusk` (push-in) | Power grids, water, transport: what breaks down first. |
| 34.40 – 37.20 | `still_overgrown` (3D still, push-in) | Civilization starts to stall. |
| 37.20 – 39.28 | `guide_present` (slow) | "Some systems might continue automatically." |
| 39.28 – 44.90 | `still_overgrown` (push-in) | "Others would fail with time." — "This can't be happening…" |
| 44.90 – 52.60 | `dog_hope` (3D clip, normal speed then two slow-motion passes) | The dog: the first living thing since he woke up. "Hey… you're still here." |
| 52.60 – 58.20 | `still_overgrown` (push-in) | Days, months: nature reclaims abandoned spaces. |
| 58.20 – 59.70 | `guide_present` | THE GUIDE watches nature take over. |
| 59.70 – 65.60 | `still_overgrown` (pull-out) | Buildings decay, wildlife returns, infrastructure disappears. |
| 65.60 – 68.10 | `rooftop` (3D clip, slow motion) | On the roof at sunrise: "If I'm really the last human… what happens when I'm gone too?" |
| 68.10 – 78.00 | `still_rooftop_wide` (3D still, push-in then pull-out) | "Perhaps the greatest mystery isn't what happens when humanity disappears… but what happens to the world after us." |
| 78.00 – 82.00 | `guide_loop` × 2 (source 0 → 2.0 s twice) | THE GUIDE returns to the opening composition: the question starts again. |

THE GUIDE appears in 6 places (opening, 4 brief appearances, closing) — about 12.3 s of 82 s.

## Seamless loop — measured evidence (from the exported MP4)

**Picture.** Mean absolute RGB difference between decoded frames:

| Frame pair | Difference |
|---|---|
| 2400 → 2401 (inside the closing loop) | 10.14 |
| 2457 → 2458 | 0.08 (30 fps resample repeat) |
| 2458 → 2459 | 10.08 |
| **2459 (last frame) → 0 (first frame) — the loop seam** | **10.60** |
| 0 → 1 | 9.94 |

The last→first difference (10.60) is the same order as ordinary consecutive frames
(≈10): no jump, no lighting change, no position change. The last frame and the first
frame show THE GUIDE at the same place (same camera, same dawn light, same ring).

**Sound.** Audio decoded from the export (48 kHz):

- Sample jump across the seam: `|x[0] − x[-1]| = 0.0067`, against a typical last-second
  median of 0.0012, p99.9 of 0.0056 and max of 0.0149 → no click.
- RMS: last 0.25 s 0.031 vs first 0.25 s 0.038; last 0.05 s 0.030 vs first 0.05 s 0.034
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

- 3D scenes and stills: `../production/episode001.py` (Blender 4.5.3, reuses
  `production/mascot.py` THE GUIDE builder untouched, `unwritten_street.blend`, the cars
  and street objects of `../3D référence/`; Cycles).
  - Clips 432 × 768, 24 fps, 8 spp (rooftop 10 spp) → upscaled to 1080 × 1920 with
    lanczos + light unsharp (H.264 CRF 15).
  - Stills 648 × 1152, 14–16 spp PNG, animated in 2.5D (Ken Burns pushes/pull-outs).
- Assembly, subtitles, title and export: Freebuff video editor (artifact revision 11),
  scene source archived in `../production/episode001_editor_scene.tsx`.
- Audio: approved Ep. 001 pack (voice tracks, score, SFX), mixed and folded to an
  82.000 s loop by `../production/out/mix_ep001.sh`.
- All build outputs live in `production/out/` (ignored by git); only the master,
  contact sheet and documentation are stored here.

## Rebuild quick reference (from `UNWRITTEN_3D/production/`)

```bash
./bl45.sh -b --factory-startup -P episode001.py -- clip <guide_loop|ethan_door|guide_present|phone_call|dog_hope|rooftop>
./bl45.sh -b --factory-startup -P episode001.py -- still_final <still_traffic|still_dusk|still_overgrown|still_rooftop_wide> 648 1152 16
bash out/mix_ep001.sh          # rebuilds out/ep001/audio/mix_ep001.wav (82.000 s)
```

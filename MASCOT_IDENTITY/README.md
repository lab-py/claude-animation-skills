# MASCOT_IDENTITY — THE GUIDE (UNWRITTEN mascot, V4)

**Status: APPROVED recurring main visual character of UNWRITTEN (official, 2026-12-29).**
This folder is the dedicated identity folder of the mascot. Before any new video: inspect this
folder, reuse the original asset directly, and do not redesign or replace it.

> Provenance: no separate mascot identity folder existed in the workspace at the time of the
> pipeline update, so this folder was assembled from the approved V4 mascot files of this
> project (`3d_local_test_v4/`). Geometry, materials and performance are the exact V4 files;
> nothing was redesigned.

## 1. Files

| File | What it is |
|---|---|
| `unwritten_guide_v4.blend` | **Reference asset** (Blender 4.5.3, 650 KB). Rig + 7.0 s baked performance (frames 1–168 at 24 fps), 44 objects, 9 procedural materials, own `G_GLOW` and `G_POOL` lights, no camera, no world, no external image. |
| `unwritten_guide_v4.glb` | Rest-pose export of the same character at the origin (glTF 2.0 binary, 1.08 MB, 56 180 triangles). Geometry + simplified PBR only; use the `.blend` for exact shading. |
| `identity_sheet.jpg` | Four-view identity sheet: front, 3/4 front, 3/4 rear, wide-eye ("éclat"). The visual reference of the character. |
| `reference_still.jpg` | The approved in-scene look (frame 158 of the V4 street test, 64 spp). |
| `reference_short_7s.mp4` | The approved 7.0 s test short: empty avenue → mascot enters from the right → floats → observes → reacts → faces the viewer. |
| `identity.json` | Machine-readable tokens and geometry constants. |
| `source/` | Exact copies of the mascot source code: `v4_mascot.py` (geometry, materials, rig, performance, camera dolly), `v4_core.py` (shared helpers), `v4_studio.py` (four studio views), `v4_identity_export.py` (GLB export), `bl45.sh` (Blender launcher). Canonical copies live in `3d_local_test_v4/`. |

## 2. Visual identity — do not change

| Element | Value |
|---|---|
| Body | Polished obsidian pebble (satin ceramic clear-coat) `#08090D`; soft pear shape `1 + 0.10·z − 0.08·z²`, slightly asymmetric, no arms, no legs, no human anatomy, no robot parts |
| Eyes | Two ivory porcelain eyes `#F2F0EA` (r 0.068 m) set 18 mm into the shell in slim sockets with a gold rim; amber iris (≈ 30° angular radius) with limbal ring, painted pupil driven by `PUPIL_ANGLE`, one glossy clear-coated eye so catchlights run across the whole eye |
| Orbital ring | Open 304° arc around the body: brushed metal band + ember rail, thin and elegant (radius 0.520 m, tube 0.0130 m, rail 0.5060 m); orange `#FF7417` ember emission, controlled; 2 small gold pearls (satellites) orbiting on the ring |
| Accents | Two fine gold latitude hairlines flush on the shell (crown `z = +0.50`, low `z = −0.56`), two meridian seams at the rear, three small gold studs at the right temple, ember dot under the eyes, gunmetal keel; brushed gold `#D99A52` |
| Size | 1.02 m wide × 1.07 m deep × 0.745 m high (body + ring, rest pose); 56 180 triangles; 9 materials, all procedural (no texture files) |
| On screen | Ring ≈ 50 % of frame width at the end of the V4 test (45–51 % width, 18.4–20.8 % height from 3.4 s) — it reads as a small, precious, mysterious object, never a giant balloon |
| Shading | Cycles, AgX Punchy, exposure +0.10; OIDN RGB_ALBEDO_NORMAL / ACCURATE / HIGH |

Do **not** change the fundamental geometry, proportions, colours, eyes or the orange orbital ring.
The mascot must look like the same character in every episode.

## 3. Rig and animation controllers

```
GUIDE_ROOT            location (world float path), yaw        spot G_POOL (warm pool on the ground)
└─ GUIDE_BODY         pitch, roll                             → G_GLOW point light (ember glow)
   ├─ G_SHELL + G_INLAY_CROWN / G_INLAY_LOW + rear seams + temple studs + keel + lens + ember dot
   ├─ G_EYE_R / G_EYE_L        ivory ball, iris, pupil (PUPIL_ANGLE), socket collar + gold rim
   │   ├─ G_GAZE_R / G_GAZE_L  eye rotation = gaze (yaw, pitch)
   │   ├─ G_LIDU_R / G_LIDU_L  upper eyelid
   │   └─ G_LIDL_R / G_LIDL_L  lower eyelid
   └─ G_RING_TILT → G_RING_SPIN → metal band + ember rail + gold collars
                    → G_SAT_SPIN → G_SAT_1, G_SAT_2 (gold pearls)
```

- **In the `.blend`**: every channel above is baked as one linear key per frame (17 actions,
  24 fps, frames 1–168 = 7.0 s) — open the file and press Play to see the reference performance.
- **In `source/v4_mascot.py`**: the same channels are analytic functions of time
  (`channels(t)`, `gaze_angles(c)`, `set_pose_channels(rig, c)`, `animate_guide(rig)`), so a new
  performance can be authored by editing keys/envelopes without touching geometry.
- **Key controls** (values of the reference performance in `channels(t)`; full ranges in `identity.json`):
  root position/yaw (gentle float, ease-in/out, no sudden rotation or bounce),
  body pitch −3…+8° and roll −9…+5° (calm float about ±2°), gaze yaw/pitch (look at relevant
  objects, converge on the lens), upper lid rest −42° (blink to −72°), lower lid rest +32°
  (blink to +24°), pupil angle 0.092–0.148, ring spin 0.36–0.86 rad/s (0.50 at rest) + ring
  tilt, satellite spin −0.44…−0.26 rad/s, `G_GLOW` 14 W (+ 6·delight ± 1.5 W → 12.5–21.5 W),
  `G_POOL` 150 W (+ 70·delight ± 6 W → 144–226 W). The studio sheet (`v4_studio.py`) uses
  dimmer preview lights (glow 13–20 W, pool 22–40 W, like the V4 street shot); do not copy
  those studio values into a film performance — film beams use the 150 W pool / 14 W glow.
- **Reference beats (7.0 s test)**: 0.0 empty avenue · 0.85 enters from the right, gliding ·
  2.0 settled, calm float · 2.5 curious look to the right (+16°) · 3.4 observes the city ·
  4.2 delight (wide eyes, ring flare, rises 46 mm) · 4.55 soft settle · 5.05 returns to the
  camera · 5.5 gaze locked on the lens · 6.2 open-eyed blink · 6.55 faces the viewer, eyes open.
  Blink 1 at 2.56 s, blink 2 at 6.04 s.

## 4. Reuse

Fastest reuse — append the approved character into a scene:

```python
# Blender: File > Append > MASCOT_IDENTITY/unwritten_guide_v4.blend > Collection > GUIDE
# The character keeps its own G_GLOW / G_POOL lights and its 7.0 s action (frames 1–168).
# Move GUIDE_ROOT to place it; delete or retime the actions to author a new performance.
```

Or rebuild it from code (exact same result):

```python
import sys; sys.path.insert(0, 'MASCOT_IDENTITY/source')
import v4_mascot
rig = v4_mascot.build_guide(col, loc=(0.40, 8.0, 1.86))   # col = bpy collection
v4_mascot.animate_guide(rig, fps=24, dur=7.0)             # or set_pose_channels(rig, c) per frame
```

Rebuild / re-export:

```bash
cd 3d_local_test_v4
./bl45.sh -b --factory-startup -P v4_mascot.py -- asset          # rewrites out/unwritten_guide_v4.blend
./bl45.sh -b --factory-startup -P v4_identity_export.py          # rewrites MASCOT_IDENTITY/unwritten_guide_v4.glb
./bl45.sh -b --factory-startup -P v4_studio.py -- sheet          # four studio views (out/dbg/guide_sheet_*.jpg)
./bl45.sh -b --factory-startup -P v4_lookcheck.py                # analytic gaze-lock check
```

If `v4_mascot.py` changes, copy it to `MASCOT_IDENTITY/source/` again and bump the version note below.

## 5. Role and personality (official)

THE GUIDE is the recurring visual presenter of UNWRITTEN. It is:

- curious, intelligent, mysterious, observant, expressive;
- occasionally humorous, emotionally engaging;
- the one who opens a hypothetical question, accompanies the viewer through the story and reacts
  to important events.

It can float through environments, observe objects, direct attention to important details with
its movements, react with its eyes, move toward or away from the camera, appear in cinematic
establishing shots and interact with its environment when appropriate.

**Use it strategically.** Do not show it constantly. Its appearances must stay meaningful.

**Narrative roles are distinct.** The human protagonist of each episode lives the hypothetical
events (emotions, decisions, actions). THE GUIDE introduces and accompanies the viewer through
that experience and never replaces the protagonist. The protagonist changes every episode;
THE GUIDE is permanent.

## 6. Version history

| Version | Date | Status | Notes |
|---|---|---|---|
| V4 (this folder) | 2026-12-29 | **approved** | Refined pebble body, inset ivory/amber eyes, 50 %-width ring, gold hairline inlays, 7.0 s reference performance + street test. Post-audit fixes: inlays flush on shell, iris 0.52 rad, lids −42° / 32°. |
| V3 and earlier | 2026-12-29 and before | archived, not for production | `3d_local_test_v3/` and earlier tests stay in the workspace for history only. |

# UNWRITTEN 3D

Single production home of **UNWRITTEN 3D**: the approved mascot **THE GUIDE**, the approved
3D reference folder (`3D référence/`), the validation folder (`3D à valider/`) and the
production code that builds the street, the mascot and the reusable objects.

Everything related to UNWRITTEN lives in this folder. The rest of the repository
(`projects/moon-gone`, `projects/never-sleep`, `skills/`, `kit/`, `docs/`, `.claude-plugin/`)
belongs to other projects and is not part of UNWRITTEN.

## Layout

| Path | Contents |
|---|---|
| `UNWRITTEN_OFFICIAL_PROMPT.md` | Official video prompt: recurring mascot, new protagonist each episode, seamless-loop ending, no ending graphics. |
| `UNWRITTEN_PIPELINE.md` | Operating rule set: mascot, roles, reference folder, validation workflow, ending rules, GitHub workflow. |
| `MASCOT_IDENTITY/` | THE GUIDE — approved recurring mascot: `the_guide.blend`, `the_guide.glb`, identity sheet, reference still, 7.0 s reference short, `identity.json`, source code. |
| `3D référence/` | **Approved reusable 3D assets**, flat files (no folder per object): `<name>.blend`, `<name>.glb`, `<name>.jpg` preview, optional `<name>_views.jpg`, plus `approved.json`, `index.json`, `README.md`. |
| `3D à valider/` | Objects waiting for the owner's explicit approval: **one JPEG per object** (`<name>.jpg`) + `README.md`. No 3D files, no sub-folders. |
| `episode_001/` | Episode 001 master: `unwritten_ep001_loop.mp4` (82.0 s, 1080×1920, 30 fps, seamless loop with THE GUIDE), `contact_sheet.jpg`, `README.md` (timeline, measured loop evidence, rebuild notes). |
| `production/` | Production source code: mascot, street scene, reusable object builders, pending-object builder, catalogue tools, `unwritten_street.blend`, Episode 001 code (`episode001.py`, `episode001_editor_scene.tsx`). Working files go to `production/build/` and `production/out/` (ignored by git). |

## Current state (2026-12-30)

| Item | State |
|---|---|
| Mascot | **THE GUIDE, approved** — `MASCOT_IDENTITY/the_guide.blend` (rig + 7.0 s baked performance, 56 180 triangles) and `the_guide.glb` (rest pose). |
| Reference short | `MASCOT_IDENTITY/reference_short_7s.mp4` (7.0 s, 432×768, 24 fps), still `reference_still.jpg`, identity sheet `identity_sheet.jpg` — no end card. |
| 3D référence | **16 approved assets**: THE GUIDE (stored in `MASCOT_IDENTITY/`) + the 3 trees, swan-neck street lamp, park bench, litter bin, kerb bollard, Morris column, café table set, terrace planter, traffic light + the 4 parked cars (`car_sedan_sand`, `car_hatch_crimson`, `car_suv_navy`, `car_van_cream`). |
| 3D à valider | **Empty** — no object waits for validation. The 4 cars were approved on 2026-12-30: their JPEGs left `3D à valider/` and their models are in `3D référence/`. |
| Street scene | `production/unwritten_street.blend`; rebuilt from code by `production/render.py`. |
| Episode 001 | **Master produced 2026-12-30, 3D animation pass (rev 13)**: `episode_001/unwritten_ep001_loop.mp4` — 82.0 s, 1080×1920, 30 fps, H.264 + AAC, −19.7 LUFS, 75.9 MB (7.27 Mbps video). Ethan Carter + THE GUIDE, seamless loop, no end card, no episode number, no credits. **All pictures are rendered 3D shots**: the four former 2.5D stills (55.15 s, 67 % of the timeline) were replaced by native 1080×1920 Cycles animated shots (`anim_traffic`, `anim_dusk`, `anim_overgrown`, `anim_rooftop_wide`). Loop evidence and timeline in `episode_001/README.md`; contact sheet updated. |

## Quick start

```bash
cd UNWRITTEN_3D/production

# build one new object (sources in production/build/, ONE preview JPEG in 3D à valider/)
./bl45.sh -b --factory-startup -P pending.py -- <name> --force
# rebuild every pending object (resumable)
./run_pending.sh

# re-composite the JPEG previews and refresh 3D à valider/README.md
python3 pipeline.py pending
# refresh 3D référence/README.md and index.json
python3 pipeline.py library
```

Approval of a pending object (owner only):

```bash
cd UNWRITTEN_3D/production
python3 pipeline.py approve <asset_id>
```

`approve` moves `<name>.blend` + `<name>.glb` into `3D référence/`, moves the JPEG there as
`<name>.jpg` (plus `<name>_views.jpg` when the 4 raw views exist), deletes the JPEG from
`3D à valider/` and updates both indexes. The working folder `production/build/<name>/` is
removed afterwards.

## Rules

Read `UNWRITTEN_OFFICIAL_PROMPT.md` and `UNWRITTEN_PIPELINE.md` before producing anything for
UNWRITTEN: reuse THE GUIDE as-is, reuse the assets of `3D référence/` first, never approve an
object without the owner's explicit decision, and end every short on a seamless loop with no
end card or episode number.

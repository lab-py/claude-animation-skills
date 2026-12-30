# UNWRITTEN 3D

Single production home of **UNWRITTEN 3D**: the approved mascot **THE GUIDE**, the approved
3D asset library, the pending-asset review area and the production code that builds the
street, the mascot and the reusable objects.

Everything related to UNWRITTEN lives in this folder. The rest of the repository
(`projects/moon-gone`, `projects/never-sleep`, `skills/`, `kit/`, `docs/`, `.claude-plugin/`)
belongs to other projects and is not part of UNWRITTEN.

## Layout

| Path | Contents |
|---|---|
| `UNWRITTEN_PIPELINE.md` | Official rule set: mascot, roles, library, pending area, ending rules, GitHub workflow. |
| `MASCOT_IDENTITY/` | THE GUIDE — approved recurring mascot: `the_guide.blend`, `the_guide.glb`, identity sheet, reference still, 7.0 s reference short, `identity.json`, source code. |
| `3D_REFERENCE_LIBRARY/` | Approved reusable 3D assets only (12 entries, `approved.json`, `index.json`, `README.md`), organised by category. |
| `3D a valider/` | Objects waiting for the owner's explicit approval: studio previews, 4-view sheets, `.blend` / `.glb` sources, `README.md`, `_sources/manifest.json`. |
| `production/` | Production source code: mascot, street scene, reusable object builders, pending catalogue builder, catalogue tools, `unwritten_street.blend`. |

## Current state (2026-12-30)

| Item | State |
|---|---|
| Mascot | **THE GUIDE, approved** — `MASCOT_IDENTITY/the_guide.blend` (rig + 7.0 s baked performance, 56 180 triangles) and `the_guide.glb` (rest pose). |
| Reference short | `MASCOT_IDENTITY/reference_short_7s.mp4` (7.0 s, 432×768, 24 fps), still `reference_still.jpg`, identity sheet `identity_sheet.jpg` — no end card. |
| Approved library | **12 assets**: THE GUIDE + 3 trees, swan-neck street lamp, park bench, litter bin, kerb bollard, Morris column, café table set, terrace planter, traffic light. |
| Pending review | **4 parked cars**: `car_sedan_sand`, `car_hatch_crimson`, `car_suv_navy`, `car_van_cream` — previews, 4-view sheets and sources in `3D a valider/`, awaiting the owner's approval. |
| Street scene | `production/unwritten_street.blend`; rebuilt from code by `production/render.py`. |

## Quick start

```bash
cd UNWRITTEN_3D/production

# rebuild one pending object (preview + 4-view sheet + .blend/.glb), e.g. a car
./bl45.sh -b --factory-startup -P pending.py -- car_sedan_sand --force
# rebuild every pending object (resumable)
./run_pending.sh

# re-composite previews/sheets and refresh 3D a valider/README.md
python3 pipeline.py pending
# refresh 3D_REFERENCE_LIBRARY/README.md, index.json and category READMEs
python3 pipeline.py library
```

Approval of a pending object (owner only):

```bash
cd UNWRITTEN_3D/production
python3 pipeline.py approve <asset_id>
```

## Rules

Read `UNWRITTEN_PIPELINE.md` before producing anything for UNWRITTEN: reuse THE GUIDE as-is,
reuse approved library assets first, never approve an object without the owner's explicit
decision, and end every short on a seamless loop with no end card or episode number.

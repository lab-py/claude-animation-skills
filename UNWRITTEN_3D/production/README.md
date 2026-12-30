# UNWRITTEN 3D — production source

Source code that builds the UNWRITTEN 3D world, the mascot **THE GUIDE**, the reusable
objects and the asset catalogues. Blender 4.5.3 LTS, Cycles CPU + OpenImageDenoise,
system `python3` + Pillow/numpy for the catalogue tools.

## Modules

| File | Role |
|---|---|
| `core.py` | Shared helpers: scene reset, collections, mesh primitives (loft, lathe, box, cyl, torus, tube, join, bake), procedural material builders, logging, `out/` paths. |
| `env.py` | Street environment, buildings, trees, street furniture (lamp, bench, bin, bollard, column, café set, planter, traffic light), reusable object builders (`make_tree`, `swan_lamp`, `make_street_furniture`). |
| `street_cars.py` | Background traffic cars used by the street scene. |
| `car.py` | Reusable parked car builder — `make_car(col, name, kind='sedan'|'hatch'|'suv'|'van', paint=..., dust=..., seed=..., dark_rim=..., roof_rails=...)`. Used by the pending catalogue. |
| `mascot.py` | THE GUIDE: geometry, procedural materials, rig, analytic 7.0 s performance, camera dolly. `-- asset` writes `out/the_guide.blend`. |
| `render.py` | Street scene + mascot renders: `preview`, `frames`, `still`, `anim`, `blend` (writes `out/unwritten_street.blend`). |
| `studio.py` | Four studio views of the mascot (identity sheet source). |
| `deliver.py` | Post-production sheets from `out/`: contact sheet, model sheet, still JPG. |
| `identity_export.py` | Rest-pose GLB export of THE GUIDE into `../MASCOT_IDENTITY/the_guide.glb` + `_glb_stats.json`. |
| `lookcheck.py` | Analytic check of the gaze lock on the camera. |
| `pending.py` | Builds the pending objects listed in `ORDER`/`CONFIG`: saves `.blend` + `.glb` and raw studio views in `build/<name>/` (ignored), records the object sheet in `pending.json`, writes ONE preview JPEG per object into `../3D à valider/<name>.jpg`. Resumable (`--force` redoes everything; `--source-only` skips renders). |
| `pipeline.py` | Catalogue composer (no Blender): composites the preview JPEGs, writes `../3D à valider/README.md`, `../3D référence/README.md` + `index.json`; `approve <id>` moves a pending object (`.blend` + `.glb` + JPEG, plus `_views.jpg`) into `../3D référence/`, deletes its JPEG from `../3D à valider/` and updates the indexes. |
| `bl45.sh` | Blender 4.5.3 launcher with local X11/GL libraries (`/tmp/xlibs`). Override with `BLENDER_BIN` / `BLENDER_XLIBS`. |
| `run_pending.sh` | Resumable loop that builds every pending object. |
| `assets/` | HDRI, PBR textures and fonts used by the scene builders. |
| `unwritten_street.blend` | Saved copy of the complete street scene + mascot (Blender 4.5.3), ready to open from this folder; `render.py blend` rebuilds it into `out/`. |

`out/` holds temporary renders, logs and stats and `build/` holds pending-object working files
(`<name>/<name>.blend|glb`, `raw/`, `views/`) — both ignored by git. `pending.json` keeps the sheet
of the objects waiting for approval (one JPEG each in `../3D à valider/`). The public reference
deliverables are kept in `../MASCOT_IDENTITY/` (`reference_short_7s.mp4`, `reference_still.jpg`,
`identity_sheet.jpg`).

## Commands

```bash
cd UNWRITTEN_3D/production

# street scene + mascot
./bl45.sh -b --factory-startup -P render.py -- preview 432 768 12 158 test     # quick preview
./bl45.sh -b --factory-startup -P render.py -- frames 432 768 24 k 6 61 158    # key frames
./bl45.sh -b --factory-startup -P render.py -- still 864 1536 64 158           # high-quality still
./bl45.sh -b --factory-startup -P render.py -- anim 432 768 24 1 168           # 7.0 s animation (resumable)
./bl45.sh -b --factory-startup -P render.py -- blend                           # scene blend

# mascot identity
./bl45.sh -b --factory-startup -P mascot.py -- asset                           # out/the_guide.blend
./bl45.sh -b --factory-startup -P identity_export.py                           # ../MASCOT_IDENTITY/the_guide.glb
./bl45.sh -b --factory-startup -P studio.py -- sheet                           # 4 studio views
./bl45.sh -b --factory-startup -P lookcheck.py                                 # gaze-lock check

# sheets
python3 deliver.py contact && python3 deliver.py model_sheet && python3 deliver.py still_jpg

# pending catalogue (one object, all pending objects, redo with --force)
./bl45.sh -b --factory-startup -P pending.py -- car_sedan_sand --probe
./bl45.sh -b --factory-startup -P pending.py -- car_sedan_sand --force
./run_pending.sh

# catalogue indexes (system python3)
python3 pipeline.py pending
python3 pipeline.py library
python3 pipeline.py approve <asset_id>
```

## Render settings

- Cycles CPU, AgX view transform, look Punchy, exposure +0.10; OIDN denoiser
  (`RGB_ALBEDO_NORMAL` / `ACCURATE` / `HIGH`).
- Reference animation: 432×768, 24 fps, 168 frames (7.0 s), 24 samples, adaptive threshold
  0.04, fixed seed 7 (no temporal flicker).
- Reference still: 864×1536, 64 samples.
- Pending previews: 960×960 hero at 36 samples + 640×640 views at 28 samples, neutral studio
  lighting, composited over a grey gradient by `pipeline.py`.
- Camera for the reference short: 30 mm, sensor 36 vertical, f/4.0 → 3.3, dolly and subject
  framing computed analytically so THE GUIDE keeps a steady on-screen size; horizon stays in
  frame.

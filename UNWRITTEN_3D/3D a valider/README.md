# 3D a valider — pending approval catalogue

This folder is the **review area** of UNWRITTEN: new reusable 3D objects created for the project,
shown as studio previews and **waiting for explicit approval**. Nothing here belongs to the official
library yet. Silence is not approval.

- **Approved library:** `../3D_REFERENCE_LIBRARY/` (only assets the owner explicitly approved)
- **How approval works:** the owner reviews the previews below. On explicit approval, run
  `python3 UNWRITTEN_3D/production/pipeline.py approve <asset_name>`: it copies the source asset
  (`.blend` + `.glb`) and the previews to `../3D_REFERENCE_LIBRARY/<category>/<asset_name>/`,
  adds the entry to `../3D_REFERENCE_LIBRARY/approved.json`, removes the object from this
  folder and regenerates the indexes. `pending.py` ignores approved ids. On rejection the
  object stays out of the library.
- **Category keys** are the library folder names (`02_vehicles`, `04_street_objects`, `05_furniture`, ...).
- **Source files:** every preview traces to `_sources/<name>/<name>.blend` (clean asset scene, full
  procedural / textured materials) and `_sources/<name>/<name>.glb` (geometry + base PBR exchange).
  Raw transparent studio renders live in `_sources/<name>/raw/`.
- **Date created:** 2026-12-30 · **validation status of every object below:** `pending`

## Catalogue

| Object | Category | Preview | Views | Source files | Formats | Created | Status |
|---|---|---|---|---|---|---|---|
| `car_hatch_crimson` | 02_vehicles | [preview](car_hatch_crimson_preview.jpg) | [4 views](car_hatch_crimson_views.jpg) | [.blend](_sources/car_hatch_crimson/car_hatch_crimson.blend) · [.glb](_sources/car_hatch_crimson/car_hatch_crimson.glb) | blend, glb | 2026-12-30 | pending |
| `car_sedan_sand` | 02_vehicles | [preview](car_sedan_sand_preview.jpg) | [4 views](car_sedan_sand_views.jpg) | [.blend](_sources/car_sedan_sand/car_sedan_sand.blend) · [.glb](_sources/car_sedan_sand/car_sedan_sand.glb) | blend, glb | 2026-12-30 | pending |
| `car_suv_navy` | 02_vehicles | [preview](car_suv_navy_preview.jpg) | [4 views](car_suv_navy_views.jpg) | [.blend](_sources/car_suv_navy/car_suv_navy.blend) · [.glb](_sources/car_suv_navy/car_suv_navy.glb) | blend, glb | 2026-12-30 | pending |
| `car_van_cream` | 02_vehicles | [preview](car_van_cream_preview.jpg) | [4 views](car_van_cream_views.jpg) | [.blend](_sources/car_van_cream/car_van_cream.blend) · [.glb](_sources/car_van_cream/car_van_cream.glb) | blend, glb | 2026-12-30 | pending |

## Object notes (modelling and rendering information)

### Vehicles

#### `car_hatch_crimson`
- **Description:** Compact five-door hatchback: deep crimson paint, steep tailgate with roof spoiler, dark alloy wheels.
- **Preview:** `car_hatch_crimson_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop) · **views:** `car_hatch_crimson_views.jpg` (front, side, back, three-quarter; 640 × 640 per view, 28 spp)
- **Source model:** `_sources/car_hatch_crimson/car_hatch_crimson.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/car_hatch_crimson/car_hatch_crimson.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 2.04 wide × 4.14 deep × 1.86 high · **triangles:** 15934 · **vertices:** 8561 · **materials:** 14
- **Created from:** car.make_car(kind='hatch', paint='#9C2A1C', dust=0.30, seed=2, dark_rim=True)
- **Notes:** 4.02 m, wheelbase 2.56 m, tailgate spoiler, rear wiper, dark twin-spoke alloys.
- **Date created:** 2026-12-30 · **Status:** pending validation

#### `car_sedan_sand`
- **Description:** Four-door saloon: crisp sand-gold body, chrome-window glazed cabin, twin-spoke alloy wheels, full lamp clusters.
- **Preview:** `car_sedan_sand_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop) · **views:** `car_sedan_sand_views.jpg` (front, side, back, three-quarter; 640 × 640 per view, 28 spp)
- **Source model:** `_sources/car_sedan_sand/car_sedan_sand.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/car_sedan_sand/car_sedan_sand.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 2.09 wide × 4.76 deep × 1.79 high · **triangles:** 15702 · **vertices:** 8439 · **materials:** 14
- **Created from:** car.make_car(kind='sedan', paint='#A8895A', dust=0.25, seed=1)
- **Notes:** 4.62 m, wheelbase 2.72 m, cut wheel arches with dark trims, twin-spoke alloys, detailed lamp clusters.
- **Date created:** 2026-12-30 · **Status:** pending validation

#### `car_suv_navy`
- **Description:** Family SUV: navy blue paint, roof rails, dark wheel-arch cladding, larger wheels, tailgate spoiler.
- **Preview:** `car_suv_navy_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop) · **views:** `car_suv_navy_views.jpg` (front, side, back, three-quarter; 640 × 640 per view, 28 spp)
- **Source model:** `_sources/car_suv_navy/car_suv_navy.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/car_suv_navy/car_suv_navy.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 2.17 wide × 4.84 deep × 1.85 high · **triangles:** 16198 · **vertices:** 8703 · **materials:** 14
- **Created from:** car.make_car(kind='suv', paint='#1D3554', dust=0.35, seed=3, roof_rails=True)
- **Notes:** 4.72 m, wheelbase 2.78 m, roof rails, arch cladding, tailgate spoiler.
- **Date created:** 2026-12-30 · **Status:** pending validation

#### `car_van_cream`
- **Description:** Panel van: cream-white paint, glazed front doors, painted cargo sides, double rear doors with vertical tail lamps.
- **Preview:** `car_van_cream_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop) · **views:** `car_van_cream_views.jpg` (front, side, back, three-quarter; 640 × 640 per view, 28 spp)
- **Source model:** `_sources/car_van_cream/car_van_cream.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/car_van_cream/car_van_cream.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 2.25 wide × 5.24 deep × 2.10 high · **triangles:** 16316 · **vertices:** 8766 · **materials:** 14
- **Created from:** car.make_car(kind='van', paint='#D6D0BE', dust=0.40, seed=4)
- **Notes:** 5.05 m, high roof 2.03 m, sliding door rail, rear door seam + handles, dark rear step bumper.
- **Date created:** 2026-12-30 · **Status:** pending validation

---

Regenerate previews, sheets and this README after a new export: `python3 UNWRITTEN_3D/production/pipeline.py pending`.
Rebuild sources and raw renders: `./bl45.sh -b --factory-startup -P pending.py -- all` (in `UNWRITTEN_3D/production/`).

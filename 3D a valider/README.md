# 3D a valider — pending approval catalogue

This folder is the **review area** of UNWRITTEN: new reusable 3D objects created for the project,
shown as studio previews and **waiting for explicit approval**. Nothing here belongs to the official
library yet. Silence is not approval.

- **Approved library:** `../3D_REFERENCE_LIBRARY/` (only assets the owner explicitly approved)
- **How approval works:** the owner reviews the previews below. On explicit approval, run
  `python3 3d_local_test_v4/v4_pipeline.py approve <asset_name>`: it copies the source asset
  (`.blend` + `.glb`) and the previews to `../3D_REFERENCE_LIBRARY/<category>/<asset_name>/`,
  adds the entry to `../3D_REFERENCE_LIBRARY/approved.json`, removes the object from this
  folder and regenerates the indexes. `v4_pending.py` ignores approved ids. On rejection the
  object stays out of the library.
- **Category keys** are the library folder names (`02_vehicles`, `04_street_objects`, `05_furniture`, ...).
- **Source files:** every preview traces to `_sources/<name>/<name>.blend` (clean asset scene, full
  procedural / textured materials) and `_sources/<name>/<name>.glb` (geometry + base PBR exchange).
  Raw transparent studio renders live in `_sources/<name>/raw/`.
- **Date created:** 2026-12-29 · **validation status of every object below:** `pending`

## Catalogue

| Object | Category | Preview | Views | Source files | Formats | Created | Status |
|---|---|---|---|---|---|---|---|
| `car_hatch_crimson_v2` | 02_vehicles | [preview](car_hatch_crimson_v2_preview.jpg) | [4 views](car_hatch_crimson_v2_views.jpg) | [.blend](_sources/car_hatch_crimson_v2/car_hatch_crimson_v2.blend) · [.glb](_sources/car_hatch_crimson_v2/car_hatch_crimson_v2.glb) | blend, glb | 2026-12-29 | pending |
| `car_sedan_sand_v2` | 02_vehicles | [preview](car_sedan_sand_v2_preview.jpg) | [4 views](car_sedan_sand_v2_views.jpg) | [.blend](_sources/car_sedan_sand_v2/car_sedan_sand_v2.blend) · [.glb](_sources/car_sedan_sand_v2/car_sedan_sand_v2.glb) | blend, glb | 2026-12-29 | pending |
| `car_suv_navy_v2` | 02_vehicles | [preview](car_suv_navy_v2_preview.jpg) | [4 views](car_suv_navy_v2_views.jpg) | [.blend](_sources/car_suv_navy_v2/car_suv_navy_v2.blend) · [.glb](_sources/car_suv_navy_v2/car_suv_navy_v2.glb) | blend, glb | 2026-12-29 | pending |
| `car_van_cream_v2` | 02_vehicles | [preview](car_van_cream_v2_preview.jpg) | [4 views](car_van_cream_v2_views.jpg) | [.blend](_sources/car_van_cream_v2/car_van_cream_v2.blend) · [.glb](_sources/car_van_cream_v2/car_van_cream_v2.glb) | blend, glb | 2026-12-29 | pending |

## Object notes (modelling and rendering information)

### Vehicles

#### `car_hatch_crimson_v2`
- **Description:** Compact five-door hatchback rebuilt (v2): deep crimson paint, steep tailgate, dark alloy wheels.
- **Preview:** `car_hatch_crimson_v2_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop) · **views:** `car_hatch_crimson_v2_views.jpg` (front, side, back, three-quarter; 640 × 640 per view, 28 spp)
- **Source model:** `_sources/car_hatch_crimson_v2/car_hatch_crimson_v2.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/car_hatch_crimson_v2/car_hatch_crimson_v2.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 2.05 wide × 4.10 deep × 1.85 high · **triangles:** 12054 · **vertices:** 6517 · **materials:** 12
- **Created from:** v4_car_v2.make_car(kind='hatch', paint='#9C2A1C', dust=0.30, seed=2, dark_rim=True)
- **Notes:** Replaces car_hatch_crimson_v1 (v1 rejected on 2026-12-30). 4.02 m, wheelbase 2.56 m, rear wiper.
- **Date created:** 2026-12-29 · **Status:** pending validation

#### `car_sedan_sand_v2`
- **Description:** Four-door saloon rebuilt (v2): crisp sand-gold body, chrome-window glazed cabin, alloy wheels, full lamp clusters.
- **Preview:** `car_sedan_sand_v2_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop) · **views:** `car_sedan_sand_v2_views.jpg` (front, side, back, three-quarter; 640 × 640 per view, 28 spp)
- **Source model:** `_sources/car_sedan_sand_v2/car_sedan_sand_v2.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/car_sedan_sand_v2/car_sedan_sand_v2.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 2.11 wide × 4.70 deep × 1.78 high · **triangles:** 11994 · **vertices:** 6485 · **materials:** 12
- **Created from:** v4_car_v2.make_car(kind='sedan', paint='#A8895A', dust=0.25, seed=1)
- **Notes:** Replaces car_sedan_sand_v1 (v1 rejected on 2026-12-30). 4.62 m, wheelbase 2.72 m, cut wheel arches, 10-spoke alloys.
- **Date created:** 2026-12-29 · **Status:** pending validation

#### `car_suv_navy_v2`
- **Description:** Family SUV rebuilt (v2): navy blue paint, roof rails, dark wheel-arch cladding, larger wheels.
- **Preview:** `car_suv_navy_v2_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop) · **views:** `car_suv_navy_v2_views.jpg` (front, side, back, three-quarter; 640 × 640 per view, 28 spp)
- **Source model:** `_sources/car_suv_navy_v2/car_suv_navy_v2.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/car_suv_navy_v2/car_suv_navy_v2.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 2.19 wide × 4.80 deep × 1.83 high · **triangles:** 12926 · **vertices:** 6971 · **materials:** 12
- **Created from:** v4_car_v2.make_car(kind='suv', paint='#1D3554', dust=0.35, seed=3, roof_rails=True)
- **Notes:** Replaces car_suv_navy_v1 (v1 rejected on 2026-12-30). 4.72 m, wheelbase 2.78 m, roof rails, arch cladding.
- **Date created:** 2026-12-29 · **Status:** pending validation

#### `car_van_cream_v2`
- **Description:** Panel van rebuilt (v2): cream-white paint, glazed front doors, painted cargo sides and double rear doors.
- **Preview:** `car_van_cream_v2_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop) · **views:** `car_van_cream_v2_views.jpg` (front, side, back, three-quarter; 640 × 640 per view, 28 spp)
- **Source model:** `_sources/car_van_cream_v2/car_van_cream_v2.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/car_van_cream_v2/car_van_cream_v2.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 2.27 wide × 5.15 deep × 2.09 high · **triangles:** 13294 · **vertices:** 7163 · **materials:** 12
- **Created from:** v4_car_v2.make_car(kind='van', paint='#D6D0BE', dust=0.40, seed=4)
- **Notes:** Replaces car_van_cream_v1 (v1 rejected on 2026-12-30). 5.05 m, high roof 2.04 m, sliding door rail, rear door seam + handles.
- **Date created:** 2026-12-29 · **Status:** pending validation

---

Regenerate previews, sheets and this README after a new export: `python3 3d_local_test_v4/v4_pipeline.py pending`.
Rebuild sources and raw renders: `./bl45.sh -b --factory-startup -P v4_pending.py -- all` (in `3d_local_test_v4/`).

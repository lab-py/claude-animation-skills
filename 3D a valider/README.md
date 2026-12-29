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
| `car_hatch_crimson_v1` | 02_vehicles | [preview](car_hatch_crimson_v1_preview.jpg) | — | [.blend](_sources/car_hatch_crimson_v1/car_hatch_crimson_v1.blend) · [.glb](_sources/car_hatch_crimson_v1/car_hatch_crimson_v1.glb) | blend, glb | 2026-12-29 | pending |
| `car_sedan_sand_v1` | 02_vehicles | [preview](car_sedan_sand_v1_preview.jpg) | [4 views](car_sedan_sand_v1_views.jpg) | [.blend](_sources/car_sedan_sand_v1/car_sedan_sand_v1.blend) · [.glb](_sources/car_sedan_sand_v1/car_sedan_sand_v1.glb) | blend, glb | 2026-12-29 | pending |
| `car_suv_navy_v1` | 02_vehicles | [preview](car_suv_navy_v1_preview.jpg) | — | [.blend](_sources/car_suv_navy_v1/car_suv_navy_v1.blend) · [.glb](_sources/car_suv_navy_v1/car_suv_navy_v1.glb) | blend, glb | 2026-12-29 | pending |
| `car_van_cream_v1` | 02_vehicles | [preview](car_van_cream_v1_preview.jpg) | — | [.blend](_sources/car_van_cream_v1/car_van_cream_v1.blend) · [.glb](_sources/car_van_cream_v1/car_van_cream_v1.glb) | blend, glb | 2026-12-29 | pending |
| `bollard_kerb_v1` | 04_street_objects | [preview](bollard_kerb_v1_preview.jpg) | — | [.blend](_sources/bollard_kerb_v1/bollard_kerb_v1.blend) · [.glb](_sources/bollard_kerb_v1/bollard_kerb_v1.glb) | blend, glb | 2026-12-29 | pending |
| `litter_bin_v1` | 04_street_objects | [preview](litter_bin_v1_preview.jpg) | — | [.blend](_sources/litter_bin_v1/litter_bin_v1.blend) · [.glb](_sources/litter_bin_v1/litter_bin_v1.glb) | blend, glb | 2026-12-29 | pending |
| `morris_column_v1` | 04_street_objects | [preview](morris_column_v1_preview.jpg) | — | [.blend](_sources/morris_column_v1/morris_column_v1.blend) · [.glb](_sources/morris_column_v1/morris_column_v1.glb) | blend, glb | 2026-12-29 | pending |
| `street_lamp_swan_v1` | 04_street_objects | [preview](street_lamp_swan_v1_preview.jpg) | [4 views](street_lamp_swan_v1_views.jpg) | [.blend](_sources/street_lamp_swan_v1/street_lamp_swan_v1.blend) · [.glb](_sources/street_lamp_swan_v1/street_lamp_swan_v1.glb) | blend, glb | 2026-12-29 | pending |
| `traffic_light_v1` | 04_street_objects | [preview](traffic_light_v1_preview.jpg) | — | [.blend](_sources/traffic_light_v1/traffic_light_v1.blend) · [.glb](_sources/traffic_light_v1/traffic_light_v1.glb) | blend, glb | 2026-12-29 | pending |
| `bench_park_v1` | 05_furniture | [preview](bench_park_v1_preview.jpg) | — | [.blend](_sources/bench_park_v1/bench_park_v1.blend) · [.glb](_sources/bench_park_v1/bench_park_v1.glb) | blend, glb | 2026-12-29 | pending |
| `cafe_table_stools_v1` | 05_furniture | [preview](cafe_table_stools_v1_preview.jpg) | [4 views](cafe_table_stools_v1_views.jpg) | [.blend](_sources/cafe_table_stools_v1/cafe_table_stools_v1.blend) · [.glb](_sources/cafe_table_stools_v1/cafe_table_stools_v1.glb) | blend, glb | 2026-12-29 | pending |
| `tree_green_avenue_v1` | 06_trees_vegetation | [preview](tree_green_avenue_v1_preview.jpg) | — | [.blend](_sources/tree_green_avenue_v1/tree_green_avenue_v1.blend) · [.glb](_sources/tree_green_avenue_v1/tree_green_avenue_v1.glb) | blend, glb | 2026-12-29 | pending |
| `tree_maple_autumn_v1` | 06_trees_vegetation | [preview](tree_maple_autumn_v1_preview.jpg) | [4 views](tree_maple_autumn_v1_views.jpg) | [.blend](_sources/tree_maple_autumn_v1/tree_maple_autumn_v1.blend) · [.glb](_sources/tree_maple_autumn_v1/tree_maple_autumn_v1.glb) | blend, glb | 2026-12-29 | pending |
| `tree_plane_street_v1` | 06_trees_vegetation | [preview](tree_plane_street_v1_preview.jpg) | — | [.blend](_sources/tree_plane_street_v1/tree_plane_street_v1.blend) · [.glb](_sources/tree_plane_street_v1/tree_plane_street_v1.glb) | blend, glb | 2026-12-29 | pending |
| `cafe_planter_box_v1` | 11_environmental_props | [preview](cafe_planter_box_v1_preview.jpg) | — | [.blend](_sources/cafe_planter_box_v1/cafe_planter_box_v1.blend) · [.glb](_sources/cafe_planter_box_v1/cafe_planter_box_v1.glb) | blend, glb | 2026-12-29 | pending |

## Object notes (modelling and rendering information)

### Vehicles

#### `car_hatch_crimson_v1`
- **Description:** Compact five-door hatchback, deep crimson paint, dark rims.
- **Preview:** `car_hatch_crimson_v1_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop)
- **Source model:** `_sources/car_hatch_crimson_v1/car_hatch_crimson_v1.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/car_hatch_crimson_v1/car_hatch_crimson_v1.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 1.78 wide × 3.98 deep × 1.59 high · **triangles:** 12962 · **vertices:** 6777 · **materials:** 11
- **Created from:** v4_car.make_car(kind='hatch', paint='#9C2A1C', dust=0.30, seed=2, dark_rim=True)
- **Notes:** City car silhouette (3.98 m), tailgate closed.
- **Date created:** 2026-12-29 · **Status:** pending validation

#### `car_sedan_sand_v1`
- **Description:** Four-door saloon, sand-gold metallic paint, dusty tyres; parked family car of the avenue.
- **Preview:** `car_sedan_sand_v1_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop) · **views:** `car_sedan_sand_v1_views.jpg` (front, side, back, three-quarter; 640 × 640 per view, 28 spp)
- **Source model:** `_sources/car_sedan_sand_v1/car_sedan_sand_v1.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/car_sedan_sand_v1/car_sedan_sand_v1.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 1.87 wide × 4.45 deep × 1.52 high · **triangles:** 12972 · **vertices:** 6782 · **materials:** 11
- **Created from:** v4_car.make_car(kind='sedan', paint='#A8895A', dust=0.25, seed=1)
- **Notes:** Wheelbase 2.68 m, 5 seats cabin, chrome trim, painted headlamps (unlit).
- **Date created:** 2026-12-29 · **Status:** pending validation

#### `car_suv_navy_v1`
- **Description:** Family SUV, navy blue paint, roof rails, larger wheels.
- **Preview:** `car_suv_navy_v1_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop)
- **Source model:** `_sources/car_suv_navy_v1/car_suv_navy_v1.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/car_suv_navy_v1/car_suv_navy_v1.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 2.03 wide × 4.68 deep × 1.87 high · **triangles:** 13030 · **vertices:** 6815 · **materials:** 11
- **Created from:** v4_car.make_car(kind='suv', paint='#1D3554', dust=0.35, seed=3, roof_rails=True)
- **Notes:** 4.68 m, ground clearance of the SUV profile, roof rails.
- **Date created:** 2026-12-29 · **Status:** pending validation

#### `car_van_cream_v1`
- **Description:** Panel van, cream-white paint, work vehicle of the street.
- **Preview:** `car_van_cream_v1_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop)
- **Source model:** `_sources/car_van_cream_v1/car_van_cream_v1.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/car_van_cream_v1/car_van_cream_v1.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 2.16 wide × 5.16 deep × 2.13 high · **triangles:** 12996 · **vertices:** 6794 · **materials:** 11
- **Created from:** v4_car.make_car(kind='van', paint='#D6D0BE', dust=0.40, seed=4)
- **Notes:** 5.05 m long, high roof (2.04 m), closed rear doors.
- **Date created:** 2026-12-29 · **Status:** pending validation

### Street objects

#### `bollard_kerb_v1`
- **Description:** Kerb bollard: tapered dark green iron post with ball finial and base ring.
- **Preview:** `bollard_kerb_v1_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop)
- **Source model:** `_sources/bollard_kerb_v1/bollard_kerb_v1.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/bollard_kerb_v1/bollard_kerb_v1.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 0.19 wide × 0.19 deep × 0.95 high · **triangles:** 256 · **vertices:** 134 · **materials:** 1
- **Created from:** v4_env.make_street_furniture() -> BOLLARD_1_122, BOLLARD_T_1_122, BOLLARD_R_1_122
- **Notes:** 0.88 m tall, 0.15 m diameter.
- **Date created:** 2026-12-29 · **Status:** pending validation

#### `litter_bin_v1`
- **Description:** Open-top public litter bin, dark green cast-iron body with iron rim ring.
- **Preview:** `litter_bin_v1_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop)
- **Source model:** `_sources/litter_bin_v1/litter_bin_v1.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/litter_bin_v1/litter_bin_v1.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 0.57 wide × 0.57 deep × 0.88 high · **triangles:** 300 · **vertices:** 152 · **materials:** 2
- **Created from:** v4_env.make_street_furniture() -> BIN_0, BIN_R_0
- **Notes:** 0.86 m tall, 0.54 m top diameter.
- **Date created:** 2026-12-29 · **Status:** pending validation

#### `morris_column_v1`
- **Description:** Morris advertising column: dark green cylinder, moulded base, domed crown with finial.
- **Preview:** `morris_column_v1_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop)
- **Source model:** `_sources/morris_column_v1/morris_column_v1.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/morris_column_v1/morris_column_v1.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 1.84 wide × 1.84 deep × 3.80 high · **triangles:** 720 · **vertices:** 381 · **materials:** 1
- **Created from:** v4_env.make_street_furniture() -> COLUMN_K, COLUMN_BASE, COLUMN_DOME, COLUMN_FINIAL
- **Notes:** 3.80 m tall, 1.56 m diameter; plain green surface (poster strips can be added per episode).
- **Date created:** 2026-12-29 · **Status:** pending validation

#### `street_lamp_swan_v1`
- **Description:** Parisian swan-neck street lamp: dark green cast-iron base and pole, curved neck, dish shade and warm glowing globe.
- **Preview:** `street_lamp_swan_v1_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop) · **views:** `street_lamp_swan_v1_views.jpg` (front, side, back, three-quarter; 640 × 640 per view, 28 spp)
- **Source model:** `_sources/street_lamp_swan_v1/street_lamp_swan_v1.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/street_lamp_swan_v1/street_lamp_swan_v1.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 3.42 wide × 0.74 deep × 6.61 high · **triangles:** 1252 · **vertices:** 680 · **materials:** 2
- **Created from:** v4_env.swan_lamp(side=+1, lit=True) after v4_env.env_mats()
- **Notes:** Height 8.4 m; the neck reaches 1.55 m over the road; globe uses ENV_BULB emissive material (9 W).
- **Date created:** 2026-12-29 · **Status:** pending validation

#### `traffic_light_v1`
- **Description:** Junction traffic light: iron pole, three-lamp head with dark red/amber/green lenses (unlit).
- **Preview:** `traffic_light_v1_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop)
- **Source model:** `_sources/traffic_light_v1/traffic_light_v1.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/traffic_light_v1/traffic_light_v1.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 0.30 wide × 0.25 deep × 3.68 high · **triangles:** 648 · **vertices:** 334 · **materials:** 4
- **Created from:** v4_env.make_street_furniture() -> TL_POLE_-1, TL_BOX_-1, TL_L-1_0..2
- **Notes:** 3.8 m tall; lenses are separate materials (ENV_TL_0..2) for switching colours per episode.
- **Date created:** 2026-12-29 · **Status:** pending validation

### Furniture

#### `bench_park_v1`
- **Description:** Park bench: three dark wood slats resting on two flat iron legs.
- **Preview:** `bench_park_v1_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop)
- **Source model:** `_sources/bench_park_v1/bench_park_v1.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/bench_park_v1/bench_park_v1.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 1.40 wide × 0.26 deep × 0.47 high · **triangles:** 60 · **vertices:** 40 · **materials:** 2
- **Created from:** v4_env.make_street_furniture() -> BENCH_S0_*, BENCH_L0_*
- **Notes:** 1.40 m wide, seat height 0.47 m. Three wood slats + two flat iron leg plates.
- **Date created:** 2026-12-29 · **Status:** pending validation

#### `cafe_table_stools_v1`
- **Description:** Café terrace set: round bistro table with two stools (dark top, green iron stem and feet).
- **Preview:** `cafe_table_stools_v1_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop) · **views:** `cafe_table_stools_v1_views.jpg` (front, side, back, three-quarter; 640 × 640 per view, 28 spp)
- **Source model:** `_sources/cafe_table_stools_v1/cafe_table_stools_v1.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/cafe_table_stools_v1/cafe_table_stools_v1.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 1.34 wide × 0.92 deep × 0.74 high · **triangles:** 540 · **vertices:** 288 · **materials:** 3
- **Created from:** v4_env.make_street_furniture() -> CAFE_T0_*, CAFE_ST0_*
- **Notes:** Table top 0.66 m, height 0.75 m; stools 0.48 m high; table + two stools in one mesh.
- **Date created:** 2026-12-29 · **Status:** pending validation

### Trees and vegetation

#### `tree_green_avenue_v1`
- **Description:** Green avenue tree with a dense rounded crown and bright green foliage.
- **Preview:** `tree_green_avenue_v1_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop)
- **Source model:** `_sources/tree_green_avenue_v1/tree_green_avenue_v1.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/tree_green_avenue_v1/tree_green_avenue_v1.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 6.51 wide × 6.10 deep × 11.28 high · **triangles:** 12772 · **vertices:** 12269 · **materials:** 6
- **Created from:** v4_env.make_tree(height=10.2, crown=4.4, species='green', seed=63, density=1.05, leaf_scale=1.03)
- **Notes:** Full-detail LOD; green palette (#4E6E2A, #64842C, #3F5C24, #86962E).
- **Date created:** 2026-12-29 · **Status:** pending validation

#### `tree_maple_autumn_v1`
- **Description:** Autumn maple, orange and ember crown, slender trunk; the signature warm foliage of the V4 avenue.
- **Preview:** `tree_maple_autumn_v1_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop) · **views:** `tree_maple_autumn_v1_views.jpg` (front, side, back, three-quarter; 640 × 640 per view, 28 spp)
- **Source model:** `_sources/tree_maple_autumn_v1/tree_maple_autumn_v1.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/tree_maple_autumn_v1/tree_maple_autumn_v1.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 6.28 wide × 6.50 deep × 9.49 high · **triangles:** 16688 · **vertices:** 16269 · **materials:** 6
- **Created from:** v4_env.make_tree(height=10.0, crown=4.2, species='maple', seed=26, density=1.05, leaf_scale=1.03)
- **Notes:** Full-detail LOD; maple palette (#D2581C, #E68626, #B23A18, #EFB02E).
- **Date created:** 2026-12-29 · **Status:** pending validation

#### `tree_plane_street_v1`
- **Description:** London plane street tree, early-autumn crown (olive green to gold), bent trunk, near-cinema leaf density.
- **Preview:** `tree_plane_street_v1_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop)
- **Source model:** `_sources/tree_plane_street_v1/tree_plane_street_v1.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/tree_plane_street_v1/tree_plane_street_v1.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 6.45 wide × 5.66 deep × 10.66 high · **triangles:** 14216 · **vertices:** 14074 · **materials:** 6
- **Created from:** v4_env.make_tree(height=10.2, crown=4.4, species='plane', seed=12, density=1.05, leaf_scale=1.03)
- **Notes:** Full-detail LOD (near camera). Joined mesh: trunk + branches + leaf cards, 5 materials. Base at z=0.
- **Date created:** 2026-12-29 · **Status:** pending validation

### Environmental props

#### `cafe_planter_box_v1`
- **Description:** Terrace planter: dark box with two clipped box-shrub balls.
- **Preview:** `cafe_planter_box_v1_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop)
- **Source model:** `_sources/cafe_planter_box_v1/cafe_planter_box_v1.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/cafe_planter_box_v1/cafe_planter_box_v1.glb`
- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)
- **Dimensions (m):** 0.67 wide × 0.68 deep × 1.37 high · **triangles:** 756 · **vertices:** 384 · **materials:** 2
- **Created from:** v4_env.make_street_furniture() -> TERRACE_PLANTER_0, TERRACE_SHRUB_0, TERRACE_SHRUB_0_B
- **Notes:** Box 0.64 x 0.64 x 0.56 m, shrub balls to 0.88 m.
- **Date created:** 2026-12-29 · **Status:** pending validation

---

Regenerate previews, sheets and this README after a new export: `python3 3d_local_test_v4/v4_pipeline.py pending`.
Rebuild sources and raw renders: `./bl45.sh -b --factory-startup -P v4_pending.py -- all` (in `3d_local_test_v4/`).

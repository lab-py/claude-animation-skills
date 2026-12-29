# UNWRITTEN — 3D Reference Library

Official library of **approved, reusable 3D assets** for UNWRITTEN episodes. It grows only when the
owner explicitly approves an object from `../3D a valider/`.

## Rules

1. Search this library **first** before modelling anything for a new episode.
2. Reuse approved assets directly. Adapt placement, lighting, materials or animation without
   damaging the source file.
3. Create a new model only when no approved asset fits. New objects go to `../3D a valider/` with a
   preview; they enter this library only after explicit approval.
4. Never overwrite an approved asset with a revised version: add `_v2`, `_v3` and keep the old one.
5. Every asset keeps: source `.blend`, `.glb`, preview JPG, description, dimensions and originating builder.

## Approved assets (1)

| Asset | Category | Approved | Files | Preview |
|---|---|---|---|---|
| **THE GUIDE — UNWRITTEN mascot (V4)** | 01_mascot | 2026-12-29 | [blend](../MASCOT_IDENTITY/unwritten_guide_v4.blend) · [glb](../MASCOT_IDENTITY/unwritten_guide_v4.glb) · [sheet](../MASCOT_IDENTITY/identity_sheet.jpg) · [still](../MASCOT_IDENTITY/reference_still.jpg) · [short](../MASCOT_IDENTITY/reference_short_7s.mp4) · [readme](../MASCOT_IDENTITY/README.md) · [code](../MASCOT_IDENTITY/source/v4_mascot.py) | [image](../MASCOT_IDENTITY/identity_sheet.jpg) |

### THE GUIDE — UNWRITTEN mascot (V4)
- **id:** `mascot_the_guide_v4` · **category:** `01_mascot` · **status:** approved (2026-12-29)
- **Location:** `../MASCOT_IDENTITY`
- **Description:** Approved recurring main visual character of UNWRITTEN. Obsidian pebble body (#08090D), two inset ivory eyes (#F2F0EA) with amber iris, thin 304° ember-orange orbital ring (#FF7417), brushed gold accents (#D99A52); no arms, legs or robot parts. 56 180 triangles, 9 procedural materials. Reference asset with baked 7.0 s performance + rest-pose GLB + identity sheet + 7.0 s reference short.
- **blend:** `MASCOT_IDENTITY/unwritten_guide_v4.blend`
- **glb:** `MASCOT_IDENTITY/unwritten_guide_v4.glb`
- **sheet:** `MASCOT_IDENTITY/identity_sheet.jpg`
- **still:** `MASCOT_IDENTITY/reference_still.jpg`
- **short:** `MASCOT_IDENTITY/reference_short_7s.mp4`
- **readme:** `MASCOT_IDENTITY/README.md`
- **code:** `MASCOT_IDENTITY/source/v4_mascot.py`

## Empty categories

Categories reserved for future approved assets (no approved object yet):

- `02_vehicles/` — Cars, vans, buses, two-wheelers and other vehicles
- `03_buildings_architecture/` — Buildings, facades, architectural modules and monuments
- `04_street_objects/` — Street lamps, bollards, bins, traffic lights, columns, signs, benches
- `05_furniture/` — Café, park, office, interior and exterior furniture
- `06_trees_vegetation/` — Trees, shrubs, planters, grass and plants
- `07_interior_objects/` — Interior props, decor and room elements
- `08_scientific_equipment/` — Laboratory, medical, measurement and field science equipment
- `09_technology_machines/` — Machines, devices, robots, computers and vehicles of technology
- `10_everyday_objects/` — Small everyday objects (tools, dishes, bags, books, clothes)
- `11_environmental_props/` — Terrain pieces, rocks, water, weather and nature props
- `12_scenario_special_objects/` — Unique objects created for a hypothetical scenario

## Pending review area

Objects waiting for approval are listed in `../3D a valider/README.md`. They are **not** part of this library.

Regenerate `README.md` and `index.json` after adding an approved entry to `approved.json`:
`python3 3d_local_test_v4/v4_pipeline.py library`

# 3D référence — UNWRITTEN (objets 3D validés)

Tous les objets 3D **bien rendus et validés par le propriétaire**, prêts à être réutilisés
dans les prochaines vidéos UNWRITTEN sans les régénérer ni les faire valider à nouveau.

## Contenu du dossier (fichiers à plat, aucun sous-dossier par objet)

| Fichier | Rôle |
|---|---|
| `<nom>.blend` | Modèle Blender 4.5.3 de référence (matériaux procéduraux complets, origine au centre de la base, face avant vers −Y). |
| `<nom>.glb` | Export glTF 2.0 (géométrie + PBR simplifié) pour l'échange et les scènes web. |
| `<nom>.jpg` | Aperçu studio 960 × 960 de l'objet validé (Cycles CPU + OIDN, fond gris neutre). |
| `<nom>_views.jpg` | Planche 4 vues (face, côté, dos, 3/4) quand elle existe. |
| `approved.json` · `index.json` · `README.md` | Index et documentation du dossier. |

La mascotte **THE GUIDE** (validée) reste dans son dossier d'identité dédié `../MASCOT_IDENTITY/`
(`the_guide.blend`, `the_guide.glb`, planche d'identité, court-métrage de référence, code) ;
elle est indexée ci-dessous avec les autres objets validés.

## Règles d'utilisation

1. Chercher ici **en premier** avant de modéliser quoi que ce soit pour un nouvel épisode.
2. Réutiliser les modèles tels quels ; adapter position, éclairage, matériaux ou animation sans
   modifier les fichiers sources validés.
3. Ne créer un nouvel objet que si aucun objet validé ne convient. Un nouvel objet passe par
   `../3D à valider/` (un seul JPEG) et n'entre ici qu'après validation explicite du propriétaire.
4. Ne jamais écraser un objet validé par une version retravaillée : lui donner un nouvel
   identifiant et garder l'ancien.
5. Chaque objet validé garde : `.blend`, `.glb`, aperçu JPEG, description, dimensions et notes.

## Objets validés (16)

| Objet | Catégorie | Validé le | Fichiers 3D | Aperçu |
|---|---|---|---|---|
| **THE GUIDE — UNWRITTEN mascot** | Mascotte | 2026-12-29 | [blend](../MASCOT_IDENTITY/the_guide.blend) · [glb](../MASCOT_IDENTITY/the_guide.glb) | [image](../MASCOT_IDENTITY/identity_sheet.jpg) |
| **Tree Plane Street** | Arbres et végétation | 2026-12-29 | [blend](tree_plane_street.blend) · [glb](tree_plane_street.glb) | [image](tree_plane_street.jpg) |
| **Tree Maple Autumn** | Arbres et végétation | 2026-12-29 | [blend](tree_maple_autumn.blend) · [glb](tree_maple_autumn.glb) | [image](tree_maple_autumn.jpg) |
| **Tree Green Avenue** | Arbres et végétation | 2026-12-29 | [blend](tree_green_avenue.blend) · [glb](tree_green_avenue.glb) | [image](tree_green_avenue.jpg) |
| **Street Lamp Swan** | Objets de rue | 2026-12-29 | [blend](street_lamp_swan.blend) · [glb](street_lamp_swan.glb) | [image](street_lamp_swan.jpg) |
| **Bench Park** | Mobilier | 2026-12-29 | [blend](bench_park.blend) · [glb](bench_park.glb) | [image](bench_park.jpg) |
| **Litter Bin** | Objets de rue | 2026-12-29 | [blend](litter_bin.blend) · [glb](litter_bin.glb) | [image](litter_bin.jpg) |
| **Bollard Kerb** | Objets de rue | 2026-12-29 | [blend](bollard_kerb.blend) · [glb](bollard_kerb.glb) | [image](bollard_kerb.jpg) |
| **Morris Column** | Objets de rue | 2026-12-29 | [blend](morris_column.blend) · [glb](morris_column.glb) | [image](morris_column.jpg) |
| **Cafe Table Stools** | Mobilier | 2026-12-29 | [blend](cafe_table_stools.blend) · [glb](cafe_table_stools.glb) | [image](cafe_table_stools.jpg) |
| **Cafe Planter Box** | Accessoires d'environnement | 2026-12-29 | [blend](cafe_planter_box.blend) · [glb](cafe_planter_box.glb) | [image](cafe_planter_box.jpg) |
| **Traffic Light** | Objets de rue | 2026-12-29 | [blend](traffic_light.blend) · [glb](traffic_light.glb) | [image](traffic_light.jpg) |
| **Car Sedan Sand** | Véhicules | 2026-12-30 | [blend](car_sedan_sand.blend) · [glb](car_sedan_sand.glb) | [image](car_sedan_sand.jpg) |
| **Car Hatch Crimson** | Véhicules | 2026-12-30 | [blend](car_hatch_crimson.blend) · [glb](car_hatch_crimson.glb) | [image](car_hatch_crimson.jpg) |
| **Car Suv Navy** | Véhicules | 2026-12-30 | [blend](car_suv_navy.blend) · [glb](car_suv_navy.glb) | [image](car_suv_navy.jpg) |
| **Car Van Cream** | Véhicules | 2026-12-30 | [blend](car_van_cream.blend) · [glb](car_van_cream.glb) | [image](car_van_cream.jpg) |

## Fiches des objets validés

### THE GUIDE — UNWRITTEN mascot
- **id :** `mascot_the_guide` · **catégorie :** Mascotte · **statut :** validé (2026-12-29)
- **Emplacement :** `MASCOT_IDENTITY`
- **Description :** Approved recurring main visual character of UNWRITTEN. Obsidian pebble body (#08090D), two inset ivory eyes (#F2F0EA) with amber iris, thin 304° ember-orange orbital ring (#FF7417), brushed gold accents (#D99A52); no arms, legs or robot parts. 56 180 triangles, 9 procedural materials. Reference asset with baked 7.0 s performance + rest-pose GLB + identity sheet + 7.0 s reference short.
- **blend :** `MASCOT_IDENTITY/the_guide.blend`
- **glb :** `MASCOT_IDENTITY/the_guide.glb`
- **sheet :** `MASCOT_IDENTITY/identity_sheet.jpg`
- **still :** `MASCOT_IDENTITY/reference_still.jpg`
- **short :** `MASCOT_IDENTITY/reference_short_7s.mp4`
- **readme :** `MASCOT_IDENTITY/README.md`
- **code :** `MASCOT_IDENTITY/source/mascot.py`

### Tree Plane Street
- **id :** `tree_plane_street` · **catégorie :** Arbres et végétation · **statut :** validé (2026-12-29)
- **Emplacement :** `3D référence`
- **Description :** London plane street tree, early-autumn crown (olive green to gold), bent trunk, near-cinema leaf density.
- **Dimensions (m) :** 6.45 large × 5.66 profondeur × 10.66 haut · **triangles :** 14216 · **matériaux :** 6
- **Construit par :** env.make_tree(height=10.2, crown=4.4, species='plane', seed=12, density=1.05, leaf_scale=1.03)
- **Notes :** Full-detail LOD (near camera). Joined mesh: trunk + branches + leaf cards, 5 materials. Base at z=0.
- **blend :** `3D référence/tree_plane_street.blend`
- **glb :** `3D référence/tree_plane_street.glb`
- **preview :** `3D référence/tree_plane_street.jpg`

### Tree Maple Autumn
- **id :** `tree_maple_autumn` · **catégorie :** Arbres et végétation · **statut :** validé (2026-12-29)
- **Emplacement :** `3D référence`
- **Description :** Autumn maple, orange and ember crown, slender trunk; the signature warm foliage of the avenue.
- **Dimensions (m) :** 6.28 large × 6.50 profondeur × 9.49 haut · **triangles :** 16688 · **matériaux :** 6
- **Construit par :** env.make_tree(height=10.0, crown=4.2, species='maple', seed=26, density=1.05, leaf_scale=1.03)
- **Notes :** Full-detail LOD; maple palette (#D2581C, #E68626, #B23A18, #EFB02E).
- **blend :** `3D référence/tree_maple_autumn.blend`
- **glb :** `3D référence/tree_maple_autumn.glb`
- **preview :** `3D référence/tree_maple_autumn.jpg`
- **views :** `3D référence/tree_maple_autumn_views.jpg`

### Tree Green Avenue
- **id :** `tree_green_avenue` · **catégorie :** Arbres et végétation · **statut :** validé (2026-12-29)
- **Emplacement :** `3D référence`
- **Description :** Green avenue tree with a dense rounded crown and bright green foliage.
- **Dimensions (m) :** 6.51 large × 6.10 profondeur × 11.28 haut · **triangles :** 12772 · **matériaux :** 6
- **Construit par :** env.make_tree(height=10.2, crown=4.4, species='green', seed=63, density=1.05, leaf_scale=1.03)
- **Notes :** Full-detail LOD; green palette (#4E6E2A, #64842C, #3F5C24, #86962E).
- **blend :** `3D référence/tree_green_avenue.blend`
- **glb :** `3D référence/tree_green_avenue.glb`
- **preview :** `3D référence/tree_green_avenue.jpg`

### Street Lamp Swan
- **id :** `street_lamp_swan` · **catégorie :** Objets de rue · **statut :** validé (2026-12-29)
- **Emplacement :** `3D référence`
- **Description :** Parisian swan-neck street lamp: dark green cast-iron base and pole, curved neck, dish shade and warm glowing globe.
- **Dimensions (m) :** 3.42 large × 0.74 profondeur × 6.61 haut · **triangles :** 1252 · **matériaux :** 2
- **Construit par :** env.swan_lamp(side=+1, lit=True) after env.env_mats()
- **Notes :** Height 8.4 m; the neck reaches 1.55 m over the road; globe uses ENV_BULB emissive material (9 W).
- **blend :** `3D référence/street_lamp_swan.blend`
- **glb :** `3D référence/street_lamp_swan.glb`
- **preview :** `3D référence/street_lamp_swan.jpg`
- **views :** `3D référence/street_lamp_swan_views.jpg`

### Bench Park
- **id :** `bench_park` · **catégorie :** Mobilier · **statut :** validé (2026-12-29)
- **Emplacement :** `3D référence`
- **Description :** Park bench: three dark wood slats resting on two flat iron legs.
- **Dimensions (m) :** 1.40 large × 0.26 profondeur × 0.47 haut · **triangles :** 60 · **matériaux :** 2
- **Construit par :** env.make_street_furniture() -> BENCH_S0_*, BENCH_L0_*
- **Notes :** 1.40 m wide, seat height 0.47 m. Three wood slats + two flat iron leg plates.
- **blend :** `3D référence/bench_park.blend`
- **glb :** `3D référence/bench_park.glb`
- **preview :** `3D référence/bench_park.jpg`

### Litter Bin
- **id :** `litter_bin` · **catégorie :** Objets de rue · **statut :** validé (2026-12-29)
- **Emplacement :** `3D référence`
- **Description :** Open-top public litter bin, dark green cast-iron body with iron rim ring.
- **Dimensions (m) :** 0.57 large × 0.57 profondeur × 0.88 haut · **triangles :** 300 · **matériaux :** 2
- **Construit par :** env.make_street_furniture() -> BIN_0, BIN_R_0
- **Notes :** 0.86 m tall, 0.54 m top diameter.
- **blend :** `3D référence/litter_bin.blend`
- **glb :** `3D référence/litter_bin.glb`
- **preview :** `3D référence/litter_bin.jpg`

### Bollard Kerb
- **id :** `bollard_kerb` · **catégorie :** Objets de rue · **statut :** validé (2026-12-29)
- **Emplacement :** `3D référence`
- **Description :** Kerb bollard: tapered dark green iron post with ball finial and base ring.
- **Dimensions (m) :** 0.19 large × 0.19 profondeur × 0.95 haut · **triangles :** 256 · **matériaux :** 1
- **Construit par :** env.make_street_furniture() -> BOLLARD_1_122, BOLLARD_T_1_122, BOLLARD_R_1_122
- **Notes :** 0.88 m tall, 0.15 m diameter.
- **blend :** `3D référence/bollard_kerb.blend`
- **glb :** `3D référence/bollard_kerb.glb`
- **preview :** `3D référence/bollard_kerb.jpg`

### Morris Column
- **id :** `morris_column` · **catégorie :** Objets de rue · **statut :** validé (2026-12-29)
- **Emplacement :** `3D référence`
- **Description :** Morris advertising column: dark green cylinder, moulded base, domed crown with finial.
- **Dimensions (m) :** 1.84 large × 1.84 profondeur × 3.80 haut · **triangles :** 720 · **matériaux :** 1
- **Construit par :** env.make_street_furniture() -> COLUMN_K, COLUMN_BASE, COLUMN_DOME, COLUMN_FINIAL
- **Notes :** 3.80 m tall, 1.56 m diameter; plain green surface (poster strips can be added per episode).
- **blend :** `3D référence/morris_column.blend`
- **glb :** `3D référence/morris_column.glb`
- **preview :** `3D référence/morris_column.jpg`

### Cafe Table Stools
- **id :** `cafe_table_stools` · **catégorie :** Mobilier · **statut :** validé (2026-12-29)
- **Emplacement :** `3D référence`
- **Description :** Café terrace set: round bistro table with two stools (dark top, green iron stem and feet).
- **Dimensions (m) :** 1.34 large × 0.92 profondeur × 0.74 haut · **triangles :** 540 · **matériaux :** 3
- **Construit par :** env.make_street_furniture() -> CAFE_T0_*, CAFE_ST0_*
- **Notes :** Table top 0.66 m, height 0.75 m; stools 0.48 m high; table + two stools in one mesh.
- **blend :** `3D référence/cafe_table_stools.blend`
- **glb :** `3D référence/cafe_table_stools.glb`
- **preview :** `3D référence/cafe_table_stools.jpg`
- **views :** `3D référence/cafe_table_stools_views.jpg`

### Cafe Planter Box
- **id :** `cafe_planter_box` · **catégorie :** Accessoires d'environnement · **statut :** validé (2026-12-29)
- **Emplacement :** `3D référence`
- **Description :** Terrace planter: dark box with two clipped box-shrub balls.
- **Dimensions (m) :** 0.67 large × 0.68 profondeur × 1.37 haut · **triangles :** 756 · **matériaux :** 2
- **Construit par :** env.make_street_furniture() -> TERRACE_PLANTER_0, TERRACE_SHRUB_0, TERRACE_SHRUB_0_B
- **Notes :** Box 0.64 x 0.64 x 0.56 m, shrub balls to 0.88 m.
- **blend :** `3D référence/cafe_planter_box.blend`
- **glb :** `3D référence/cafe_planter_box.glb`
- **preview :** `3D référence/cafe_planter_box.jpg`

### Traffic Light
- **id :** `traffic_light` · **catégorie :** Objets de rue · **statut :** validé (2026-12-29)
- **Emplacement :** `3D référence`
- **Description :** Junction traffic light: iron pole, three-lamp head with dark red/amber/green lenses (unlit).
- **Dimensions (m) :** 0.30 large × 0.25 profondeur × 3.68 haut · **triangles :** 648 · **matériaux :** 4
- **Construit par :** env.make_street_furniture() -> TL_POLE_-1, TL_BOX_-1, TL_L-1_0..2
- **Notes :** 3.8 m tall; lenses are separate materials (ENV_TL_0..2) for switching colours per episode.
- **blend :** `3D référence/traffic_light.blend`
- **glb :** `3D référence/traffic_light.glb`
- **preview :** `3D référence/traffic_light.jpg`

### Car Sedan Sand
- **id :** `car_sedan_sand` · **catégorie :** Véhicules · **statut :** validé (2026-12-30)
- **Emplacement :** `3D référence`
- **Description :** Four-door saloon: crisp sand-gold body, chrome-window glazed cabin, twin-spoke alloy wheels, full lamp clusters.
- **Dimensions (m) :** 2.09 large × 4.76 profondeur × 1.79 haut · **triangles :** 15702 · **matériaux :** 14
- **Construit par :** car.make_car(kind='sedan', paint='#A8895A', dust=0.25, seed=1)
- **Notes :** 4.62 m, wheelbase 2.72 m, cut wheel arches with dark trims, twin-spoke alloys, detailed lamp clusters.
- **blend :** `3D référence/car_sedan_sand.blend`
- **glb :** `3D référence/car_sedan_sand.glb`
- **preview :** `3D référence/car_sedan_sand.jpg`
- **views :** `3D référence/car_sedan_sand_views.jpg`

### Car Hatch Crimson
- **id :** `car_hatch_crimson` · **catégorie :** Véhicules · **statut :** validé (2026-12-30)
- **Emplacement :** `3D référence`
- **Description :** Compact five-door hatchback: deep crimson paint, steep tailgate with roof spoiler, dark alloy wheels.
- **Dimensions (m) :** 2.04 large × 4.14 profondeur × 1.86 haut · **triangles :** 15934 · **matériaux :** 14
- **Construit par :** car.make_car(kind='hatch', paint='#9C2A1C', dust=0.30, seed=2, dark_rim=True)
- **Notes :** 4.02 m, wheelbase 2.56 m, tailgate spoiler, rear wiper, dark twin-spoke alloys.
- **blend :** `3D référence/car_hatch_crimson.blend`
- **glb :** `3D référence/car_hatch_crimson.glb`
- **preview :** `3D référence/car_hatch_crimson.jpg`
- **views :** `3D référence/car_hatch_crimson_views.jpg`

### Car Suv Navy
- **id :** `car_suv_navy` · **catégorie :** Véhicules · **statut :** validé (2026-12-30)
- **Emplacement :** `3D référence`
- **Description :** Family SUV: navy blue paint, roof rails, dark wheel-arch cladding, larger wheels, tailgate spoiler.
- **Dimensions (m) :** 2.17 large × 4.84 profondeur × 1.85 haut · **triangles :** 16198 · **matériaux :** 14
- **Construit par :** car.make_car(kind='suv', paint='#1D3554', dust=0.35, seed=3, roof_rails=True)
- **Notes :** 4.72 m, wheelbase 2.78 m, roof rails, arch cladding, tailgate spoiler.
- **blend :** `3D référence/car_suv_navy.blend`
- **glb :** `3D référence/car_suv_navy.glb`
- **preview :** `3D référence/car_suv_navy.jpg`
- **views :** `3D référence/car_suv_navy_views.jpg`

### Car Van Cream
- **id :** `car_van_cream` · **catégorie :** Véhicules · **statut :** validé (2026-12-30)
- **Emplacement :** `3D référence`
- **Description :** Panel van: cream-white paint, glazed front doors, painted cargo sides, double rear doors with vertical tail lamps.
- **Dimensions (m) :** 2.25 large × 5.24 profondeur × 2.10 haut · **triangles :** 16316 · **matériaux :** 14
- **Construit par :** car.make_car(kind='van', paint='#D6D0BE', dust=0.40, seed=4)
- **Notes :** 5.05 m, high roof 2.03 m, sliding door rail, rear door seam + handles, dark rear step bumper.
- **blend :** `3D référence/car_van_cream.blend`
- **glb :** `3D référence/car_van_cream.glb`
- **preview :** `3D référence/car_van_cream.jpg`
- **views :** `3D référence/car_van_cream_views.jpg`

## En attente de validation

Les objets en attente sont dans `../3D à valider/` : **un seul JPEG par objet**.
Ils ne font pas partie de cette référence tant que le propriétaire ne les a pas validés.

Régénérer `README.md` et `index.json` après une validation ou une modification de `approved.json` :
`python3 UNWRITTEN_3D/production/pipeline.py library`

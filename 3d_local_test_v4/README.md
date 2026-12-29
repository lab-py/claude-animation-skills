# UNWRITTEN — V4 · THE GUIDE finalisé + polish cinématographique

V4 part de V3 sans rien reconstruire : même avenue, même heure dorée, même identité
non humaine. Le personnage est redessiné (coque, yeux, anneau), sa performance et la
caméra sont maîtrisées, et la ville est enrichie sans bruit procédural excessif.

> Test de **7,0 s** (168 frames à 24 i/s) : ville vide → entrée du GUIDE → flottement →
> réaction expressive → regard direct au spectateur. Un still 64 spp, la planche
> contact, la planche de modèle, la comparaison V3/V4 et deux `.blend` réutilisables.
> V1, V2, V3 et `rules.md` sont intacts ; **les valeurs V4 qui remplacent celles de
> `rules.md` (V3) sont listées au §6**.

---

## 1. Livrables

| Livrable | Fichier (`out/`, copie à la racine du dépôt) |
|---|---|
| Still haute qualité 864×1536, 64 spp | `out/v4_still_864x1536_64spp.png` (+ `.jpg`) → racine : `v4_still_864x1536.png`, `v4_still_864x1536.jpg` |
| Animation 7,0 s — 432×768, 24 i/s, H.264 | `out/v4_guide_432x768.mp4` → racine : `v4_guide_432x768.mp4` |
| Planche contact (15 images clés) | `out/v4_guide_contact.jpg` → racine : `v4_guide_contact.jpg` |
| Planche de modèle (face, 3/4 avant, 3/4 arrière, éclat) | `out/v4_guide_model_sheet.jpg` → racine : `v4_guide_model_sheet.jpg` |
| Comparaison V3 → V4 (stills + zooms + grain) | `out/v4_vs_v3.jpg` → racine : `v4_vs_v3.jpg` |
| Personnage réutilisable (seul, animé 7,0 s) | `out/unwritten_guide_v4.blend` → racine : `unwritten_guide_v4.blend` |
| Scène complète | `out/unwritten_v4_street.blend` → racine : `unwritten_v4_street.blend` |

Fichiers de travail : `out/anim/f_0001…0168.jpg` (frames, JPEG q94), `out/dbg/`
(aperçus, vues studio), `out/stats_*.json` (temps, mémoire), `out/*.log`.

---

## 2. Ce qui change par rapport à V3

| Point | V3 | V4 |
|---|---|---|
| Coque | galet profil `1 + 0.20z − 0.14z²`, 2 filets, point doré | galet adouci `1 + 0.10z − 0.08z²` légèrement asymétrique (penché), **2 filets d'or fins**, **2 coutures méridiennes** à l'arrière, **3 clous dorés** à la tempe droite, point de braise sous les yeux, quille gunmetal plus fine |
| Yeux | billes ivoire saillantes (r 0.092) dans un bezel, iris 16°, pupille = maillage séparé, paupières hémisphériques | **enchâssés 18 mm** derrière la surface (bille r 0.068), collerette + liseré d'or, **iris ambre ≈ 30°** à fibres + anneau limbique, **pupille peinte** pilotée par `PUPIL_ANGLE`, paupières fines, convergence des yeux sur l'objectif |
| Anneau | tore R 0.600, tube 0.027, arc 306°, 3 perles, 5,4 rad/s à la surprise | **R 0.520**, bande **0.013** (+ rail de braise intérieur 0.0044), arc 304°, 3 colliers + 2 perles d'or, **0,36–0,86 rad/s** seulement, émission contenue |
| Animation | entrée par le haut, taille apparente ×~3, sursaut brusque | **entrée par la droite** en glissant, taille maîtrisée, 5 temps lisibles, **regard verrouillé sur l'objectif** (calcul analytique), clignements à 2,56 s et 6,04 s |
| Caméra | 32 mm, dolly 2.95 → 4.60 m, f/4.2 → 2.8, anneau jusqu'à ~70 % du cadre | **30 mm**, dolly 1.95 → 4.86 m (panoramique à droite pour attraper l'entrée puis recentrage), f/4.0 → 3.3, **anneau ≈ 40–50 % de la largeur**, horizon toujours visible, push-in final ≈ 10 % |
| Intégration | halo 55 W, pas de lumière de sol | 4 lumières GUIDE qui suivent la racine + `G_GLOW` 14 → 20 W + **nappe `G_POOL` 150 → 220 W** sous la quille ; les grands fills ne se reflètent plus (`visible_glossy = False`) → la coque reflète le ciel, l'anneau et la rue, pas les softbox |
| Asphalte | `ENV_ASPHALT_CLEAN` : grain 420, voronoi 190, bump 0.085 | même base affinée : **2 joints goudronnés sinueux**, gravillons clairs rares, traces de pneus plus lisses, **bump 0.072** ; voronoï et micro-bruit 980 retirés (coût de rendu) |
| Trottoirs | béton texturé simple | **joints de dalles** tous les 2,6 m + joints longitudinaux + joints de bordure |
| Façades | 7+7 + 3+3, styles variés | 3e immeuble de droite en **brique**, **chaînages d'angle**, **bacs à fleurs** aux fenêtres, **9 réverbères muraux** à globe chaud |
| Végétation | 15 arbres, 3 essences | **30 arbres** (érables, platanes, verts), terre-pleins et bordures ; LOD de feuilles près 1.05 / milieu 0.68 / loin 0.32 (feuilles ×1.65 au loin) |
| Mobilier | lampes Swan, bornes, bancs, colonne, feux | + **terrasse de café** (3 tables, tabourets, 2 jardinières) |
| Skyline | 3 plans | **4 plans** : 2e couche mi-lointaine (18 tours), 4 tours d'axe en plus, flèche landmark à 5 paliers |
| Ciel / lumière | HDRI sat ×1.28, fill 3200 W, mist 48→1750, glare 0.88 / −0.80 | HDRI sat **×1.32** + contraste +0.14 + **dégradé zénith cool**, fill 2800 W non réfléchi, bounce 1300 W, `SKY_COOL` 1500 W, mist **44 → 1650**, haze ×0.40, glare **seuil 1.02 / mix −0.885** |
| Rendu anim | 24 spp, seuil 0.02 min 8, bounces 6/3/4/4/12 | **24 spp**, seuil 0.04 min 6, bounces 4/2/2/2/8, OIDN `RGB_ALBEDO_NORMAL` / `ACCURATE` / `HIGH`, graine fixe 7 |

---

## 3. THE GUIDE — design V4

**Concept.** Ni humain, ni humanoïde, ni robot : un galet de céramique obsidienne
flottant, deux yeux ivoire ambre enchâssés, un anneau orbital orange brûlant et une
quille de lévitation discrète. Silhouette lisible même petite, expression plus retenue
et plus intelligente qu'en V3.

**Palette (contractuelle).**

| Élément | Couleur | Matériau |
|---|---|---|
| Coque | obsidienne `#08090D` | céramique noire, vernis (coat) profond, reflets contrôlés |
| Sclère | ivoire `#F2F0EA` (rendu `#E2DAC9`) | vernis, émission très faible ×0.012 |
| Iris | ambre | dégradé radial `#EC9E3A → #C8731F → #9A4C16 → #5A290D → #200D06`, fibres angulaires, émission ×0.28 |
| Pupille | noir | disque peint dans le matériau, rayon angulaire piloté (`PUPIL_ANGLE`) |
| Anneau | orange brûlant `#FF7417` | bande métal anodisé cuivré (émission ×1.15) + rail de braise intérieur (émission ×2.80) |
| Filets, coutures, clous, colliers, perles | or discret `#D99A52` | métal brossé |
| Quille | acier sombre + or | gunmetal, collerette d'or, lentille émissive |

**Construction 100 % procédurale** (`v4_mascot.py`, bmesh + primitives, aucune texture
externe) :
- coque : sphère UV 96×56 déformée par le profil, léger décalage asymétrique ;
- yeux : collerette lathe + liseré d'or, bille ivoire r 0.068 (centre 18 mm derrière la
  surface), matériau procédural par œil (iris, pupille, fibres), paupières = calottes
  sphériques fines (solidify 5 mm) qui pivotent autour du centre de la bille ;
- anneau : `torus` à arc 34°→338° effilé aux extrémités (320 segments), rail intérieur
  effilé, 3 colliers, 2 perles en contre-rotation lente ;
- quille : lathe gunmetal, collerette d'or, lentille émissive, point `G_GLOW` et spot
  `G_POOL` ;
- détails : 2 filets de latitude, 2 coutures méridiennes arrière, point de braise, 3 clous.

**Rig réutilisable :**

```
GUIDE_ROOT                position + yaw (regard caméra calculé dans channels())
└─ GUIDE_BODY             pitch + roll
   ├─ G_SHELL, G_INLAY_*, G_SEAM_*, G_DOT_EMBER, G_STUD_*
   ├─ G_EYE_R / G_EYE_L
   │   ├─ G_COLLAR_x, G_EYE_RIM_x
   │   ├─ G_GAZE_x     rotation = regard (yaw/pitch, convergence) ; bille G_BALL_x
   │   ├─ G_LIDU_x     paupière haute (rotation X)
   │   └─ G_LIDL_x     paupière basse (rotation X)
   ├─ G_KEEL, G_KEEL_GOLD, G_KEEL_LENS, G_GLOW
   └─ G_RING_TILT → G_RING_SPIN → G_RING_BAND + G_RING_RAIL + colliers
                     └─ G_SAT_SPIN → 2 perles
G_POOL                   enfant de GUIDE_ROOT, 0.48 m sous le centre
```

Le personnage seul est livré dans **`unwritten_guide_v4.blend`** (animation 7,0 s
incluse, 24 i/s, prêt à être lié). `v4_studio.py -- sheet` rend les 4 vues studio
(face, 3/4 avant, 3/4 arrière — coutures et clous —, éclat) ; `v4_mascot.py -- asset` réexporte le `.blend`.

---

## 4. Animation — système procédural

Aucune keyframe posée à la main : `v4_mascot.channels(t)` calcule tous les canaux à
l'instant `t`, `animate_guide()` les pose à chaque frame (interpolation LINÉAIRE sur
des clés Hermite analytiques : vitesse continue, zéro à-coup). Le still est rendu par
la même scène animée (`frame 158`, t = 6,54 s).

**Canaux** : position racine, yaw (verrouillé sur la caméra à partir de 4,85 s), pitch
et roll du corps, regard (yaw, pitch, convergence), paupières haute/basse (asymétrie
fine), clignements, rayon de pupille, tilt et vitesses angulaires de l'anneau et des
perles, gain d'émission de l'anneau, énergies `G_GLOW` et `G_POOL`.

**Principes**
- *Taille stable* : la racine ne s'éloigne plus (8,05 → 7,90 m) ; après l'arrivée, la
  taille apparente ne change que par le push-in final délibéré (≈ 10 %).
- *Flottement* : ± 2,2 cm à 0,42 Hz + micro-oscillation 0,45 cm à 0,97 Hz + dérive
  latérale ± 7 mm ; amorti pendant l'entrée, jamais figé.
- *Regard* : les yeux précèdent la tête ; pupilles qui se resserrent quand il observe,
  se dilatent à l'éclat ; paupières qui se plissent pour la concentration.
- *Verrouillage caméra* : dès 4,85 s, `lock = smooth((t − 4,85) / 0,75)` mélange le yaw
  et le regard vers la direction réelle de l'objectif ; chaque œil converge
  (`conv = atan(EYE_X / distance)`) → erreur angulaire finale **0,00°** (vérifiée par
  `v4_lookcheck.py`, frames 139–168).
- *Anneau* : vitesse intégrée 0,36–0,86 rad/s (jamais frénétique), accélération douce
  à l'éclat, inclinaison qui respire.

**Déroulé (24 i/s, 168 frames)**

| Temps | Beat | Détails |
|---|---|---|
| 0,00–0,85 s | **Ville vide** | plan large sur l'avenue, horizon au milieu, dolly lent, aucun personnage |
| 0,85–2,05 s | **Entrée** | le GUIDE attend hors champ à droite (4,40 ; 10,90 ; 2,80), entre par le bord droit et glisse vers (0,48 ; 8,10 ; 1,86) en décélérant ; la caméra fait un panoramique à droite pour l'attraper puis se recentre ; inclinaison du corps amortie |
| 2,05–2,95 s | **Flottement** | arrivée à (0,44 ; 8,05 ; 1,86) ; regard curieux à droite (yaw +7°, regard +16°) ; petit clignement à 2,56 s ; anneau 0,46 rad/s |
| 3,05–3,90 s | **Observe la ville** | yaw jusqu'à −31° vers la gauche, regard −14°, paupières plissées (−28° / 37°), pupilles 0,092 rad, l'anneau ralentit à 0,36 rad/s |
| 3,86–4,32 s | **Éclat** | montée +6,5 cm (z 1,86 → 1,925), léger recul du buste, paupières ouvertes (−63° / 34°), pupilles 0,148 rad, anneau ×1,3 (0,86 rad/s), halo 14 → 20 W, nappe 150 → 220 W |
| 4,32–4,85 s | **Retombée** | retour souple à z ≈ 1,86, anneau 0,62 rad/s |
| 4,85–5,60 s | **Retour caméra** | yaw −15° → 0°, verrouillage progressif ; les yeux précèdent la tête puis se verrouillent |
| 6,04–6,35 s | **Clignement principal** | paupières 72° / 24°, ~0,31 s |
| 5,60–7,00 s | **Face au spectateur** | regard exact sur l'objectif, pupilles 0,140 rad, paupières −42° / 32°, f/3.3, anneau 0,50 rad/s |

**Caméra** (`v4_mascot.CAM*` + `v4_main.animate_camera`) : 30 mm, capteur vertical 36,
f/4.0 → f/3.3, mise au point sur le GUIDE. Position : x 0,12 → −0,10 → 0,26 ; y 1,95 →
4,62 (2,4 s) → 4,86 ; z 1,46 → 1,57. Le GUIDE est placé à l'écran par `KS`/`KV`
(s 0,64 → 0,50 ; v 0,60 → 0,552). Objectif du plan large : (0,05 ; 26,0 ; 2,92) ;
blend vers le GUIDE entre 0,60 s et 1,40 s. Micro-respiration ±0,07° / 0,08°.

---

## 5. La scène

- **Sol** : chaussée 16 m, trottoirs 4,2 m, passage piéton, lignes, plaques d'égout,
  grilles, feuilles mortes ; `ENV_ASPHALT_CLEAN` V4 (grain fin 420, mottling doux,
  traces de pneus, 2 joints goudronnés, gravillons rares, bump 0.072).
- **Trottoirs** : matériau pavé V3 + joints de dalles (2,6 m), joints longitudinaux,
  joints de bordure.
- **Rangs** : 7 + 7 immeubles (y −12 → 84), 3 + 3 au-delà du carrefour (y 98 → 190) ;
  haussmannien, brique, pierre, béton ; encadrements, volets, vitrines, auvents,
  enseignes, balcons, corniches, mansardes zinc + lucarnes + cheminées ; ajouts V4 :
  brique au 3e immeuble de droite, chaînages d'angle, bacs à fleurs, 9 réverbères muraux.
- **Arbres** : 30 arbres (érables, platanes, verts), branches récursives, feuilles
  bmesh par ton, LOD de feuilles pour le coût de rendu ; terre-pleins + bordures fer.
- **Mobilier** : lampes Swan émissives + 3 lumières réelles, fils aériens, bornes,
  bancs, poubelles, colonne Morris, feux, terrasse de café (3 tables, tabourets, 2
  jardinières) sur le trottoir droit.
- **Skyline** : 4 plans (tours proches, 2e couche mi-lointaine, tours lointaines à
  230–520 m, collines), 4 tours d'axe en plus, flèche landmark à 5 paliers.
- **Lumière** : HDRI `gold.hdr` (rot Z −64°, force 0.82, teinte (1.0, 0.80, 0.61),
  saturation ×1.32, Bright/Contrast +0.14, dégradé zénith cool ×(0.80, 0.90, 1.16)) ;
  soleil 11.0 `#FFAF68` (rot 77,5° / 0 / −148°, angle 2,2°) ; `FILL_CAM` 2800 W,
  `BOUNCE_LEFT` 1300 W, `SKY_COOL` 1500 W (disque 12 m) ; lumières GUIDE qui suivent
  la racine : `GUIDE_KEY` 78 W, `GUIDE_EYE` 16 W (disque 0,20 m), `GUIDE_RIM` 105 W,
  `GUIDE_FILL` 18 W ; lampes 55/28/28 W ; `G_GLOW` 14 W, `G_POOL` 150 W.
- **Compositing** : Mist (start 44, depth 1650) ×0.40 → haze (1.0, 0.68, 0.46) →
  Glare FOG_GLOW (seuil 1.02, taille 6, mix −0.885) → vignette douce 0.70 → 1.0.
- **Color management** : AgX · Punchy · exposition +0.10.

---

## 6. Rendu, échantillonnage, stabilité

| Mesure | Still | Animation |
|---|---|---|
| Résolution | 864×1536 PNG 8 bits | 432×768 JPEG q94 |
| Spp | 64 (seuil adaptatif 0.012, min 16) | **24** (seuil 0.04, min 6) |
| Build scène | 187 s | 151–189 s (reprises anim) ; 105 s pour le `.blend` |
| Temps de rendu | 256 s (1 frame) | 148 frames (21–168) rendus en 3 592 s (24,3 s/frame) après la correction ; 20 frames de ville vide gardées |
| Mémoire pic | 2 742 Mo | 2 005 Mo |
| OIDN | `RGB_ALBEDO_NORMAL`, `ACCURATE`, `HIGH` | idem |

- **Pourquoi 24 spp** : à 432×768, 16, 20 et 24 spp donnent après OIDN le même bruit
  résiduel mesuré (asphalte 0,20–0,22 ; ciel 0,15–0,17, sur 255) ; 24 spp reste la valeur
  de `rules.md` et la marge de sécurité pour les frames chargées (feuillage).
- **Coût de rendu maîtrisé** : LOD de feuilles (près 1.05, milieu 0.68, loin 0.32),
  asphalte simplifié (sans voronoï ni micro-bruit 980), bounces 4 / 2 / 2 / 2 / 8,
  seuil adaptatif 0.04, données persistantes, graine fixe 7 (`use_animated_seed=False`).
- **Grain de l'asphalte** (|I − flou gaussien 2,5| moyen, 0–255, still 64 spp) :
  V3 0,28 → V4 0,28 (patch plat sous le passage piéton).
- **Stabilité temporelle** (frames 52–65, 24 i/s) : bruit HF asphalte
  0,19 / 255 (asphalte 0,17–0,21 ; ciel 0,19 (0,15–0,24)), écart moyen entre frames consécutives
  0,49–1,03 (asphalte), 0,32–0,59 (ciel) / 255 (mouvement de caméra seul) ; aucun papillotement, aucun popping.
- **Taille du GUIDE** (boîte de l'anneau, % du cadre) : 45–51 % de la largeur et 18,4–20,8 % de la hauteur
  entre 3,4 s et 7,0 s (fin de plan : 50,5 % × 20,3 % ; still : 50,3 % × 20,8 % ; V3 : 69 % × 32 %) ;
  le corps reste à ≈ 29 % de la largeur, ≈ 15 % (corps + quille) de la hauteur. Centre de l'anneau : x 0,49–0,54, y 0,45–0,46.
- **Couleur de l'anneau** (pixels orange, frame 166) : (196, 94, 46) en fin de plan — orange braise.
- **Pas de flou, pas de denoise extrême** : le nettoyage vient du matériau, de la
  graine fixe et d'OIDN ; aucun flou ajouté en post.

**Valeurs V4 qui remplacent `rules.md` (rédigé pour V3)** : durée 7,0 s / 168 frames
(au lieu de 6,5 s / 156) ; caméra 30 mm, f/4.0 → 3.3 ; anim 24 spp, seuil adaptatif
0.04, min 6 ; bounces 4 / diffus 2 / glossy 2 / transmission 2 / transparent 8 ;
`FILL_CAM` 2800 W et `BOUNCE_LEFT` 1300 W non réfléchis ; `GUIDE_KEY` 78 W,
`GUIDE_EYE` 16 W, `GUIDE_RIM` 105 W, `GUIDE_FILL` 18 W ; `G_POOL` 150 W ; grain
d'asphalte et stabilité mesurés ci-dessus. Le reste de `rules.md` (palette, principes
d'animation, pas de SFX dans ce test) s'applique toujours.

---

## 7. Reproductibilité

```bash
cd 3d_local_test_v4
./bl45.sh -b --factory-startup -P v4_main.py -- preview 432 768 12 158 test     # aperçu
./bl45.sh -b --factory-startup -P v4_main.py -- frames 432 768 24 k 6 61 158   # frames clés
./bl45.sh -b --factory-startup -P v4_main.py -- still 864 1536 64 158          # still final
./bl45.sh -b --factory-startup -P v4_main.py -- anim 432 768 24 1 168          # anim (reprenable)
./bl45.sh -b --factory-startup -P v4_main.py -- blend                          # scène .blend
./bl45.sh -b --factory-startup -P v4_mascot.py -- asset                        # personnage .blend
./bl45.sh -b --factory-startup -P v4_studio.py -- sheet                        # 4 vues studio
python3 v4_metrics.py still && python3 v4_metrics.py anim && python3 v4_metrics.py guide
python3 v4_deliver.py contact && python3 v4_deliver.py compare && python3 v4_deliver.py model_sheet && python3 v4_deliver.py still_jpg
ffmpeg -framerate 24 -start_number 1 -i out/anim/f_%04d.jpg -c:v libx264 \
       -preset slow -crf 17 -pix_fmt yuv420p -movflags +faststart out/v4_guide_432x768.mp4
```

`bl45.sh` lance Blender 4.5.3 LTS avec les bibliothèques locales (`/tmp/xlibs`).
`./bl45.sh -b --factory-startup -P v4_lookcheck.py` vérifie analytiquement le
verrouillage du regard sur l'objectif. `v4_profile.py` et `v4_sptest.py` sont les
scripts de mesure de coût de rendu.

> Notes de rendu. `anim` est reprenable : il saute les frames déjà écrites (> 3 ko).
> Le premier rendu (168 frames, build 214 s) a été coupé par un redémarrage du runner
> à la frame 36, puis repris (132 frames en 3 174 s, 24,0 s/frame, build 266 s).
> L'audit a ensuite montré que les filets d'or flottaient hors de la coque : rayon
> corrigé, iris agrandi (0,44 → 0,52 rad) et paupières adoucies (fin −42° / 32°).
> Tout a été re-rendu après ce correctif : planche studio (4 vues, 186 s), still
> (256 s), puis frames 21–168 (148 frames en 3 592 s, 24,3 s/frame, build 189 s,
> seconde coupure du runner à la frame 41). Les frames 1–20 (ville vide, GUIDE hors
> champ) sont inchangées. Les 168 frames ont ensuite été encodées en H.264 (CRF 17,
> preset slow) ; le MP4 pèse 2,58 Mo (2,95 Mbit/s), PSNR moyen 43,7 dB par rapport
> aux frames sources. L'hôte a été plus lent que lors de la session V3 (une frame V3
> 24 spp re-mesurée le même jour prend 23,6 s contre 16,8–19,6 s alors) ; V4 a été
> allégé (LOD d'arbres, asphalte simplifié) pour rester à un coût comparable.

---

## 8. Limites connues

- Un seul plan-séquence : les autres angles du GUIDE sont dans la planche de modèle.
- Le GUIDE flotte au-dessus de la chaussée (pas de pieds, par design) : l'ancrage
  repose sur la nappe `G_POOL`, le contre-jour chaud et son reflet dans l'asphalte.
- La terrasse de café, les joints de trottoir et les bacs à fleurs sont hors axe :
  visibles surtout pendant le panoramique d'entrée et dans le still.
- Au-delà du carrefour, les arbres sont en LOD (feuilles plus grandes, moins
  nombreuses) et les tours restent des volumes à fenêtres éclairées.
- L'anneau est un arc ouvert de 304° (l'ouverture du « point d'interrogation ») : il
  passe devant le bas du corps selon l'angle.
- Pas de SFX dans ce test ; pas d'épisode complet.
- `rules.md` n'a pas été modifié : il reste la référence V3 (voir §6 pour V4).

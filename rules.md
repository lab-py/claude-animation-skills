# UNWRITTEN — Règles de production (rendu 3D, animation, SFX)

Ce fichier rassemble tout ce qui a été appris et décidé sur V1 → V3 pour obtenir
un rendu propre, stable et cohérent, et les règles à respecter pour la suite
(épisodes complets). Il sert de référence à relire avant chaque nouveau plan.
Les points marqués **❓ À confirmer** attendent une décision de ta part.

---

## 1. Pipeline et commandes

| Élément | Choix |
|---|---|
| Blender | 4.5.3 LTS (`/tmp/bl/blender-4.5.3-linux-x64/blender`, relancé par `3d_local_test_v3/bl45.sh`) |
| Rendu | Cycles **CPU** uniquement (4 vCPU / 15 Gio, pas de GPU supposé) |
| Débruitage | OpenImageDenoise (OIDN), jamais de flou ajouté en post |
| Image | AgX · look **Punchy** · exposition **+0.10** · gamma 1.0 |
| Format | vertical 9:16 · animation **432×768** · still **864×1536** · 24 i/s |
| Interdits | services payants, rendu cloud automatique, `git push`/commit sans demande |

Commandes types (depuis `3d_local_test_v3/`) :

```bash
./bl45.sh -b --factory-startup -P v3_main.py -- preview 432 768 12 96 tag   # 1 image de contrôle
./bl45.sh -b --factory-startup -P v3_main.py -- frames 432 768 12 tag 46 96 140
./bl45.sh -b --factory-startup -P v3_main.py -- still 864 1536 64 148      # still final PNG
./bl45.sh -b --factory-startup -P v3_main.py -- anim 432 768 24 1 156      # frames JPEG, reprenable
./bl45.sh -b --factory-startup -P v3_main.py -- blend                      # sauvegarde .blend
```

- **Rendu long = processus détaché** (`setsid nohup … > out/x.log 2>&1 < /dev/null &`)
  puis surveillance du log ; une commande terminale est coupée à 5 min.
- **Reprise** : `anim` saute les frames déjà écrites (`out/anim/f_####.jpg` > 3 ko).
  En cas de doute sur une frame, supprimer le fichier puis relancer la plage.
- **Ordre de construction** : voitures → sol/bâtiments → arbres/lampes/fils/mobilier →
  skyline → mascotte → lumières → caméra → compositing (≈ 1 min 30 de build).
- **Toujours** faire un `preview`/`frames` avant le still et l'animation.
- Statistiques écrites dans `out/stats_<tag>.json` (temps de build, rendu, mémoire pic).

## 2. Formats et encodage

- Animation : frames JPEG qualité 94 (`out/anim/f_0001.jpg` …), encodées en
  H.264 `yuv420p`, CRF 17, `preset slow`, `-movflags +faststart` :

```bash
ffmpeg -framerate 24 -start_number 1 -i out/anim/f_%04d.jpg \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -movflags +faststart out/v3_guide.mp4
```

- Nommage : `v3_still_864x1536_64spp.png`, `v3_guide_432x768.mp4`,
  `v3_guide_contact.jpg`, `v3_road_compare.jpg`.
- Livrables finaux **copiés aussi à la racine** du dépôt ; les fichiers de travail
  restent dans `3d_local_test_v3/out/`.
- Les dossiers de tests précédents ne sont jamais supprimés (V1/V2 conservés).

## 3. La mascotte — THE GUIDE (identité à ne jamais casser)

- **Pas** d'humain, d'humanoïde ni de robot classique : entité flottante compacte,
  galet d'obsidienne, **sans bras ni jambes**.
- Palette officielle :
  - obsidienne `#08090D` (corps, céramique/métal sombre),
  - ivoire `#F2F0EA` (yeux),
  - orange brûlant `#FF7417` (anneau orbital),
  - or discret `#D99A52` (filets, satellites, halo sous le corps).
- Silhouette : galet plus large en haut, deux grands yeux ivoire à iris ambre et
  pupille noire, anneau orbital tournant autour (arc de 306° + 3 perles d'or),
  quille sous le corps avec halo émissif.
- **Piège couleur** : AgX Punchy délave l'orange et l'ivoire. Solutions validées :
  - anneau : base `#9A3A00`, émission `#FF5200` × `RING_EMIT 0.50`, rough 0.42, spec 0.30
    (rendu ~ (207, 100, 51)) ;
  - iris : base `#C4741F`, émission `#E0701A` × 0.42 ; pupille `#050608` ;
  - ivoire : base `#F5F2EA`, émission `#F6F0E2` × 0.50 (les yeux restent lumineux dans l'ombre) ;
  - halo : `#C97A30`, émission `#FF8A2C` × 1.15 ; bloom compositing seuil 0.88, mix −0.80 maximum.
- Hiérarchie du rig (réutilisable, procédural) :
  `GUIDE_ROOT` (position/yaw) → `GUIDE_BODY` (pitch/roll) → coque, filets or, yeux
  `G_EYE_R/L` → `G_GAZE_R/L` (rotation du regard + échelle) → bille ivoire, iris, pupille
  (échelle = dilatation) + paupières `G_LIDU/L` ; quille, halo, lumière `G_GLOW` ;
  `G_RING_TILT` → `G_RING_SPIN` (+ `G_SAT_SPIN` pour les perles).
- **Animation** : tout est piloté par `v3_mascot.channels(t)` (courbes Catmull-Rom
  `hermite` + enveloppes `pulse`/`window`), clés posées **à chaque frame** en
  interpolation LINÉAIRE → mouvement analytique exact, aucun à-coup.
  - Le regard (gaze) précède la tête de 0.1–0.2 s ; la tête (yaw) suit ; le corps
    s'incline (pitch avant / roll dans le virage) avec retard.
  - Flottement : ± 3 cm à 0.47 Hz + micro-oscillation 1.03 Hz, **jamais** de position figée.
  - Clignements : `pulse` 0.075/0.03/0.17 s ; jamais pendant une frame clé du still.
  - Surprise : recul (z +0.06 amorti 3.0, 2.3 Hz), yeux ×1.085, pupilles ×0.5,
    paupières ouvertes (lu −71 / ll +67), halo ×4, anneau ×1.55, anneau ralenti avant puis
    emballé (5.4 rad/s).
  - Rotation de l'anneau : vitesse intégrée variable (0.26 → 5.4 rad/s), jamais constante.
  - Yeux fermés si `lid_l − lid_u − 7 ≤ 14°` : vérifier les valeurs aux frames clés.
- **Mise en scène** : la caméra « chevauche » la mascotte (placement écran `KS`/`KV` :
  x ≈ 0.515–0.545, y ≈ 0.52–0.565) ; pendant la surprise elle regarde vers la **gauche**
  (côté caméra) pour que le visage reste visible (un virage à +58° montre le dos).
- Réutiliser `v3_mascot.py` tel quel pour les épisodes ; ne pas modifier la palette
  sans refaire un `v3_studio.py -- preview` (4 vues) pour valider.

## 4. Environnement et matériaux (leçons V2 → V3)

- **Asphalte propre** (`ENV_ASPHALT_CLEAN`) :
  - bruit fin high-frequency (scale 420) à faible contraste, Variation de couleur
    0.72–1.0 × facteur sombre, blancs/verts très bas → pas de « sel et poivre » ;
  - mi-échelle (1.9) et macro (0.22) contenues ; roughness de base ~0.55 ;
    **traces de pneus** à |x| ≈ 2.25 / 3.80 : plus sombre (−19 %) et plus lisse (−0.24) ;
  - quelques gravillons Voronoi **rares** (masqués par bruit blanc) pour l'échelle ;
  - bump **très léger** : 0.085 / distance 0.0016 (jamais de bump fort : c'est lui qui
    donnait l'aspect gravier) ;
  - la brillance spéculaire reste faible pour éviter le scintillement entre frames.
- **Règle générale matériaux** : Variation basse, échelle fine, roughness plausible
  (0.35–0.75), aucune tache aléatoire claire (les points brillants = fireflies).
- **Murs** : textures `*_diff/_nor/_arm` existantes en UV box projeté ; variations par
  bâtiment (plâtre Haussmann, brique, pierre, béton), devantures, auvents, enseignes,
  balcons, corniches, mansardes zinc, cheminées.
- **Voitures** : carrosseries procédurales (loft + subsurf, passages de roues booléens),
  peintures variées, vitres teintées 0.80, intérieurs visibles, phares émissifs pour
  certaines, poussière légère ; 54 véhicules stationnés le long des trottoirs.
- **Feuillage** : branches récursives + quads feuilles en bmesh par ton ; arbres
  « héros » penchés vers la chaussée pour entrer dans le cadre ; ne pas mettre
  d'arbres trop près de la trajectoire de la mascotte (z ≥ 5.5 m pour les couronnes).
- **Skyline** : 3 niveaux (tours proches, tours lointaines, collines), matériau à
  fenêtres allumées procédural ; tours **plus claires** avec la distance (perspective
  aérienne) pour ne pas boucher le fond.
- **Atmosphère** : brume gérée en compositing à partir du pass Mist
  (`mist.start 48`, `depth 1750`, force 0.47, couleur (1.0, 0.66, 0.42)) → aucun
  volume coûteux, aucun bruit supplémentaire.

## 5. Lumière et ciel

- HDRI `gold.hdr` : rotation Z −64°, force 0.83, teinte multipliée (1.0, 0.76, 0.53)
  puis saturation ×1.28 (contraste du ciel et des nuages).
- Soleil : 10.0 W/m², couleur `#FFA85C`, angle 2.4°, rotation (78°, 0, −148°) →
  golden hour rasante à ~12°, lumière venant de la gauche de l'avenue, façades de
  droite éclairées, contre-jour doré sur la mascotte.
- Fill caméra 3200 W `#FFD9B8` (derrière la caméra), bounce 1500 W sur la rangée gauche,
  lampes de rue 28–55 W `#FFC27C`, key mascotte 125 W + rim 130 W `#FFAE70`.
- **Ne pas assombrir la ville** : l'exposition +0.10 et le fill gardent les façades
  lisibles ; le contraste vient du ciel, pas de l'obscurité.
- Compositing : haze mist → Glare FOG_GLOW (seuil 0.88, taille 7, mix −0.80) →
  vignette douce (0.66 → 1.0). Pas de bloom fort (l'orange deviendrait jaune/blanc).

## 6. Cycles : échantillonnage, débruitage, stabilité temporelle

- **Still** : 64–96 spp, seuil adaptatif 0.012, min samples spp/3.
- **Animation** : **24 spp** (ne plus descendre à 16 comme en V2), seuil adaptatif 0.02,
  min samples 8.
- **OIDN** : `RGB_ALBEDO_NORMAL`, prefilter `ACCURATE`, quality `HIGH` — débruitage
  doux, qui préserve les textures ; **interdit** de flouter l'image ou de masquer un
  défaut par du denoise extrême.
- **Graine fixe** : `use_animated_seed = False`, `seed = 7` → le bruit résiduel est
  identique d'une frame à l'autre, donc l'image ne « bout » pas (le seed animé +
  OIDN est la première cause de scintillement).
- **Clamp indirect 4.0**, direct illimité ; caustiques désactivées ; bounces
  6 / diffus 3 / glossy 4 / transmission 4 / transparent 12 ; `blur_glossy 0.6` ;
  light tree activé ; `use_persistent_data = True` (BVH réutilisé entre les frames).
- **Vérification de flicker** (à faire sur 3 frames consécutives d'une zone plane :
  asphalte, mur, vitre) : différence moyenne < ~2/255 après le rendu ; sinon monter
  les spp, baisser le bump, ou vérifier qu'un matériau n'utilise pas `Object Info
  Random`/textures dépendantes de la frame.
- Fireflies : si un point brille anormalement → baisser `sample_clamp_indirect`
  (3.0), réduire l'émission ou la rugosité du matériau fautif.

## 7. Caméra et composition

- 32 mm, capteur 36 mm en `sensor_fit = VERTICAL`, clip 0.1 → 6000 m.
- Profondeur de champ : focus sur la mascotte (objet `CAM_FOCUS`), f/4.2 → f/2.8
  (ouverture qui s'ouvre à la fin) → ville en bokeh progressif, sujet net.
- Trajectoire : dolly avant (y 2.95 → 4.60) + traveling latéral léger ; la caméra
  suit la mascotte via un **cadrage écran** (angles azimut/élévation calculés,
  `KS`/`KV`) avec micro-respiration (0.007–0.010 m) et dérive d'axe (0.1–0.12°) pour
  éviter le côté « caméra sur rails ».
- Composition verticale : horizon ≈ 40 % du bas, mascotte à ~52–55 % de la largeur,
  anneau entier dans le cadre (marge ≥ 15 px à 432×768), ciel 35–40 % en plan large.
- Pas de texte, pas de narration, pas de logo à l'écran dans les tests.

## 8. SFX cohérents — règles (pour quand on sonorise)

> Aucun son n'est intégré dans V3 (test image). Ces règles sont prêtes pour l'épisode.
> **❓ À confirmer** : veut-on des SFX dès le prochain rendu, et dans quel style ?

**Cible technique**
- Loudness : **−14 LUFS intégré** (web/YouTube), True Peak ≤ **−1.0 dBTP**,
  LRA ≤ 7 LU ; mesurer avec `ffmpeg -af loudnorm=print_format=json` ou `bs1770gain`.
- Échantillon : 48 kHz, 24 bits en travail ; AAC 192–256 kb/s (ou PCM) dans le MP4.
- Stems séparés : `voix.wav`, `ambiance.wav`, `sfx_mascotte.wav`, `sfx_monde.wav`,
  `musique.wav` → mix final `mix.wav` (somme contrôlée, pas d'écrasement).

**Palette sonore UNWRITTEN (signature)**
- Mascotte = entité non humaine → **pas de voix humaine** ; sons synthétiques doux,
  organiques et « verre/métal » : bourdonnement de lévitation (nappe ~55–70 Hz +
  harmonique 220 Hz très douce), scintillement cristallin de l'anneau (whoosh léger
  quand il accélère), « tink » doré discret pour les perles, souffle doux pour les
  déplacements (pas de moteur, pas de pas, pas de robotique).
- Monde : ambiance de ville **abandonnée** — vent dans les feuilles, lointains
  oiseaux/corbeaux, grésillement de néon/lampes, aucun trafic, aucune foule.
- Surprise : petit « pop » inversé / corde pincée montante + silence d'1 demi-seconde
  après (le silence fait la blague) ; pas de sons cartoon (boing, cymbales).
- Musique (si utilisée) : nappe/arpeggio discret, jamais au premier plan, −24 LUFS
  sous la voix, filter sweep à la révélation.

**Synchronisation (repères V3, 24 i/s, t = 0 à la frame 1)**
| Événement | Temps | SFX |
|---|---|---|
| Entrée / descente | 0.55 → 1.25 s | whoosh descendant + montée du bourdonnement |
| Arrivée / flottement | 1.25 → 1.80 s | « tink » d'anneau, nappe stable |
| Regard curieux (droite) | 2.0 → 2.6 s | micro-frôlement, perles |
| Repérage des voitures | 2.95 → 3.6 s | nappe qui se tend, ralentissement de l'anneau |
| Surprise | 3.74 → 4.0 s | pop inversé + halo qui monte + silence |
| Retour caméra | 4.6 → 5.5 s | anneau qui repart, souffle doux |
| Clignement / sourire | 5.36 / 6.05 s | « tink » final très léger, fin sur la nappe |

**Règles de mixage**
- Un seul événement sonore principal à la fois ; les SFX soulignent, ils ne doublent
  pas chaque mouvement (max ~1 SFX / 1.5 s).
- Priorité : voix (si un jour) > SFX mascotte > ambiance > musique.
- Niveaux relatifs : voix −18 LUFS short-term, SFX −20, ambiance −28, musique −26.
- Pas de réverbération longue (> 2 s) sauf pour la « grotte de réalité » ;
  l'espace sonore doit correspondre à l'image (rue large, immeubles proches).
- Fondu entrée/sortie 0.5–1 s minimum ; jamais de coupure sèche en fin d'épisode.
- Vérifier la synchro à l'image (à 24 i/s, 1 frame = 41.7 ms) ; caler les attaques
  **sur la frame de l'événement**, pas avant.
- Normaliser le mix seulement à la fin (après le mixage), pas les stems.

## 9. QA / checklist avant de livrer

1. `preview`/`frames` aux instants clés : entrée, regard, surprise, plan final.
2. Visage de la mascotte **ouvert et lisible** sur les frames clés (pas de paupière
   fermée par erreur, pas de clignement sur le still).
3. Anneau entier dans le cadre, pas de bras/arbre coupé bizarrement.
4. Asphalte : pas de moucheture, pas de motif répétitif ; comparer avec V2.
5. Ciel : contraste et couleur OK, pas de ciel brûlé.
6. Rendu : vérifier le log (temps/frame, mémoire pic < ~4 Go pour rester dans 15 Gio).
7. Encodage : `ffprobe` (432×768, 24 fps, durée 6.5 s, yuv420p) ; extraire 3 frames
   du MP4 pour vérifier la stabilité.
8. Contact sheet + README + stats + copie racine.

## 10. Rangement

- `3d_local_test_v3/` = scripts (`v3_*.py`), `assets/`, `bl45.sh`, `out/`.
- `out/anim/` frames de travail ; `out/dbg/` aperçus jetables ; `out/` livrables.
- Racine : `rules.md`, stills et MP4 finaux (copies), V1/V2 intacts.

## 11. Questions ouvertes (❓ à me répondre quand tu veux)

1. **SFX** : on en met dans le prochain rendu ? Style : synthèse organique douce
   (proposé) ou foley réaliste ? Veux-tu un thème sonore récurrent (3–5 sons signature) ?
2. **Voix / narration** : aucune voix (proposé pour l'instant), ou une voix off ?
   Si oui : langue (français/anglais), voix masculine/féminine, ou voix synthétique ?
3. **Musique** : présente en fond (nappe) ou silence + SFX seulement ?
4. **Plateforme & loudness** : YouTube (−14 LUFS) ou autre cible ?
5. **Durée & rythme** : épisodes de 20–40 s ? Le guide ouvre-il chaque vidéo par un
   plan d'entrée comme ici ?
6. **Identité du guide** : on garde le nom « GUIDE » / UNWRITTEN comme nom du
   personnage ? Faut-il une variante de couleur (ex. anneau plus doré selon l'émotion) ?
7. **Texte à l'écran** : titre / sous-titres / logo UNWRITTEN en fin d'épisode ?
8. **Voix des « réalités »** : chaque épisode change de palette de lumière
   (golden hour pour l'instant) — on garde ce preset comme base ?

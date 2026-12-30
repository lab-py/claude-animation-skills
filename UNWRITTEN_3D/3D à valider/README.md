# 3D à valider — objets en attente de validation

Zone de revue UNWRITTEN : **un seul JPEG par objet** en attente de validation du propriétaire
(`<nom>.jpg`, rendu studio 960 × 960, Cycles CPU + OIDN, fond gris neutre).
Pas de sous-dossier et pas de fichier 3D ici : les sources de travail (`.blend`, `.glb`,
rendus bruts) restent dans `../production/build/<nom>/` (hors dépôt, reconstruites en ~1 s).

## Fonctionnement

1. Un nouvel objet est construit et rendu : **seul son JPEG** arrive ici, avec sa fiche dans
   `../production/pending.json` (nom, catégorie, description, dimensions, notes).
2. Le propriétaire regarde le JPEG. Le silence ne vaut pas approbation.
3. **Objet validé** → depuis `../production/` : `python3 pipeline.py approve <nom>`.
   La commande déplace `<nom>.blend` et `<nom>.glb` dans `../3D référence/`, y range le JPEG
   (`<nom>.jpg`, plus une planche `<nom>_views.jpg` si les 4 vues existent), **supprime le JPEG
   de `3D à valider/`**, met à jour `../3D référence/approved.json`, `README.md` et `index.json`.
4. **Objet refusé** → supprimer son JPEG ici et sa fiche dans `../production/pending.json`.
   Il n'entre pas dans `3D référence/`.

## Objets en attente (0)

Aucun objet en attente de validation pour le moment.

---

Régénérer les aperçus et ce README : `python3 UNWRITTEN_3D/production/pipeline.py pending`.
Reconstruire les sources et rendus bruts : `./bl45.sh -b --factory-startup -P pending.py -- all` (dans `UNWRITTEN_3D/production/`).

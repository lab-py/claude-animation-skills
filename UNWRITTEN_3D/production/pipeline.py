"""UNWRITTEN pipeline — catalogue composer (system python3 + PIL/numpy, no Blender).

    python3 pipeline.py pending            # raw studio renders -> <name>.jpg in 3D à valider/ + README
    python3 pipeline.py library            # approved.json -> 3D référence/README.md + index.json
    python3 pipeline.py all
    python3 pipeline.py approve <name>     # owner approval: move the object into 3D référence/

Folder layout (flat files, no folder per object):
  3D référence/            approved reusable assets: <name>.blend, <name>.glb, <name>.jpg, optional <name>_views.jpg
  3D à valider/            ONE JPEG per object waiting for approval: <name>.jpg (+ README.md)
  production/build/        working files, ignored by git: <name>/<name>.blend|glb, raw/*.png, views/*.jpg
  production/pending.json  metadata of the pending objects (written by pending.py)

`pending` reads `production/pending.json` (written by pending.py) and the raw renders in
`production/build/<name>/raw/*.png`, composites them over a neutral studio gradient and writes
the single preview JPEG into `3D à valider/`. Nothing here can approve an asset by itself.
"""
import os
import sys
import json
import shutil
import time
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REF = os.path.join(ROOT, '3D référence')
PEND = os.path.join(ROOT, '3D à valider')
BUILD = os.path.join(HERE, 'build')
MANIFEST = os.path.join(HERE, 'pending.json')
APPROVED = os.path.join(REF, 'approved.json')

F800 = os.path.join(HERE, 'assets', 'fonts', 'inter-tight-800.ttf')
F700 = os.path.join(HERE, 'assets', 'fonts', 'inter-tight-700.ttf')
F600 = os.path.join(HERE, 'assets', 'fonts', 'inter-600.ttf')

BG_TOP = np.array([208.0, 211.0, 216.0])
BG_BOT = np.array([128.0, 131.0, 137.0])
GLOW = np.array([20.0, 20.0, 21.0])

# category keys (single vocabulary for pending + approved objects)
CATEGORIES = [
    ('01_mascot', 'Mascotte'),
    ('02_vehicles', 'Véhicules'),
    ('03_buildings_architecture', 'Bâtiments et architecture'),
    ('04_street_objects', 'Objets de rue'),
    ('05_furniture', 'Mobilier'),
    ('06_trees_vegetation', 'Arbres et végétation'),
    ('07_interior_objects', 'Objets d\'intérieur'),
    ('08_scientific_equipment', 'Équipement scientifique'),
    ('09_technology_machines', 'Technologie et machines'),
    ('10_everyday_objects', 'Objets du quotidien'),
    ('11_environmental_props', 'Accessoires d\'environnement'),
    ('12_scenario_special_objects', 'Objets spécifiques au scénario'),
]

def font(path, size):
    return ImageFont.truetype(path, size)


def make_bg(w, h):
    """Neutral seamless studio gradient: soft vertical ramp + radial glow, no horizon."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    t = y / max(1, h - 1)
    g = t * t * (3.0 - 2.0 * t)
    base = BG_TOP[None, None, :] * (1.0 - g[..., None]) + BG_BOT[None, None, :] * g[..., None]
    r = np.sqrt(((x / w - 0.50) / 0.62) ** 2 + ((y / h - 0.42) / 0.62) ** 2)
    glow = np.exp(-r * r * 2.1)[..., None] * GLOW[None, None, :]
    return np.clip(base + glow, 0, 255)


_BG_CACHE = {}


def composite(raw_path, size):
    """Composite an RGBA raw render (object + caught shadow) over the studio gradient."""
    if (size, size) not in _BG_CACHE:
        _BG_CACHE[(size, size)] = make_bg(size, size)
    bg = _BG_CACHE[(size, size)]
    im = Image.open(raw_path).convert('RGBA')
    if im.size != (size, size):
        im = im.resize((size, size), Image.LANCZOS)
    a = np.asarray(im, dtype=np.float32)
    rgb = a[..., :3]
    al = a[..., 3:4] / 255.0
    out = bg * (1.0 - al) + rgb * al
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGB')


def load_manifest():
    if os.path.exists(MANIFEST):
        with open(MANIFEST) as f:
            return json.load(f)
    return dict(updated=time.strftime('%Y-%m-%d'), root='3D à valider', items={})


def save_manifest(m):
    with open(MANIFEST, 'w') as f:
        json.dump(m, f, indent=2, ensure_ascii=False)


def _rel(p):
    return os.path.relpath(p, ROOT).replace(os.sep, '/')


def _rel_ref(p):
    """Path relative to 3D référence/ (p is repo-relative)."""
    return os.path.relpath(os.path.join(ROOT, p), REF).replace(os.sep, '/')


def build_sheet(name, ent, tiles, out_path):
    """2x2 contact sheet: front / side / back / three-quarter, dark frame, orange accent."""
    W = 1264
    M = 24
    tile = 600
    cap = 30
    head = 104
    foot = 46
    H = head + 2 * (tile + cap) + foot + 8
    BG = (15, 16, 20)
    ORANGE = (255, 116, 23)
    IVORY = (242, 240, 234)
    GREY = (150, 152, 158)
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.rectangle((0, 0, W, 7), fill=ORANGE)
    d.text((M, 24), 'UNWRITTEN 3D · ASSET — ' + name, font=font(F800, 33), fill=IVORY)
    d.text((M, 68), 'Multi-view reference sheet · neutral grey backdrop · Cycles CPU + OIDN · status: approved',
           font=font(F600, 16), fill=GREY)
    order = [('front', 'FACE'), ('side', 'CÔTÉ'), ('back', 'DOS'), ('34', '3/4')]
    for i, (vn, lab) in enumerate(order):
        cx = M + (i % 2) * (tile + 16)
        cy = head + (i // 2) * (tile + cap)
        im = composite(tiles[vn], tile)
        sheet.paste(im, (cx, cy))
        d.text((cx, cy + tile + 7), lab, font=font(F700, 16), fill=(217, 154, 82))
    fy = head + 2 * (tile + cap) + 10
    d.text((M, fy), 'STATUS: APPROVED  ·  3D référence/  ·  reusable reference asset',
           font=font(F700, 16), fill=ORANGE)
    d.text((W - M, fy), 'pending.py · ' + ent.get('created', ''), font=font(F600, 15), fill=GREY, anchor='ra')
    sheet.save(out_path, quality=92, subsampling=0)
    return out_path


def approved_ids():
    if not os.path.exists(APPROVED):
        return set()
    with open(APPROVED) as f:
        return set(a.get('id') for a in json.load(f).get('approved', []))


def approve(name):
    """Owner approval: move a pending object into 3D référence/ and delete its JPEG from 3D à valider/."""
    m = load_manifest()
    assert name in m['items'], 'not a pending object: ' + name
    e = m['items'][name]
    os.makedirs(REF, exist_ok=True)
    bdir = os.path.join(BUILD, name)
    srcs = [os.path.join(bdir, name + ext) for ext in ('.blend', '.glb')]
    if not all(os.path.exists(p) for p in srcs):
        # working files were cleaned: rebuild the sources from code (fast, no render)
        print('sources missing in production/build -> rebuilding sources of', name)
        try:
            subprocess.run(['bash', os.path.join(HERE, 'bl45.sh'), '-b', '--factory-startup',
                            '-P', os.path.join(HERE, 'pending.py'), '--', name, '--source-only'],
                           check=True, cwd=HERE)
        except (OSError, subprocess.CalledProcessError) as exc:
            raise SystemExit('cannot rebuild the sources of %s automatically (%s). '
                             'Check Blender (BLENDER_BIN / BLENDER_XLIBS) and re-run pending.py -- %s --source-only.'
                             % (name, exc, name))
        if not all(os.path.exists(p) for p in srcs):
            raise SystemExit('rebuild of %s finished without .blend/.glb in production/build/%s' % (name, name))
    prev = os.path.join(PEND, name + '.jpg')
    if not os.path.exists(prev):
        raw_hero = os.path.join(bdir, 'raw', 'hero.png')
        assert os.path.exists(raw_hero), 'missing preview for ' + name
        composite(raw_hero, 960).save(prev, quality=93, subsampling=0)
    files = {}
    for ext in ('.blend', '.glb'):
        srcf = os.path.join(bdir, name + ext)
        assert os.path.exists(srcf), 'missing source ' + srcf
        shutil.copy2(srcf, os.path.join(REF, name + ext))
        files[ext[1:]] = _rel(os.path.join(REF, name + ext))
    # the JPEG leaves 3D à valider/ and becomes the approved preview in 3D référence/
    shutil.move(prev, os.path.join(REF, name + '.jpg'))
    files['preview'] = _rel(os.path.join(REF, name + '.jpg'))
    # optional 4-view sheet, built from the raw studio views when they exist
    rawdir = os.path.join(bdir, 'raw')
    raws = {v: os.path.join(rawdir, v + '.png') for v in ('front', 'side', 'back', '34')}
    if all(os.path.exists(p) for p in raws.values()):
        vdir = os.path.join(bdir, 'views')
        os.makedirs(vdir, exist_ok=True)
        tiles = {}
        for v, rp in raws.items():
            tp = os.path.join(vdir, v + '.jpg')
            composite(rp, 640).save(tp, quality=92, subsampling=0)
            tiles[v] = tp
        sheet = build_sheet(name, e, tiles, os.path.join(REF, name + '_views.jpg'))
        files['views'] = _rel(sheet)
    with open(APPROVED) as f:
        ap = json.load(f)
    ap['approved'] = [a for a in ap.get('approved', []) if a.get('id') != name]
    ap['approved'].append(dict(
        id=name, name=name.replace('_', ' ').title(), category=e.get('category', ''),
        approved=time.strftime('%Y-%m-%d'), location='3D référence',
        preview=files['preview'], description=e.get('description', ''), files=files,
        dimensions_m=e.get('dimensions_m', {}), tris=e.get('tris', 0), verts=e.get('verts', 0),
        materials=e.get('materials', []), builder=e.get('builder', ''), notes=e.get('notes', ''),
        created=e.get('created', '')))
    ap['updated'] = time.strftime('%Y-%m-%d')
    with open(APPROVED, 'w') as f:
        json.dump(ap, f, indent=2, ensure_ascii=False)
    m['items'].pop(name)
    m['updated'] = time.strftime('%Y-%m-%d')
    save_manifest(m)
    shutil.rmtree(bdir, ignore_errors=True)
    library()
    pending()
    print('approved -> 3D référence/' + name + '.blend | .glb | .jpg')


def pending():
    """Write one preview JPEG per pending object into 3D à valider/ and refresh its README."""
    os.makedirs(PEND, exist_ok=True)
    m = load_manifest()
    done = approved_ids()
    for k in [k for k in m['items'] if k in done]:
        m['items'].pop(k)
    items = m['items']
    for name, ent in items.items():
        raw_hero = os.path.join(BUILD, name, 'raw', 'hero.png')
        prev = os.path.join(PEND, name + '.jpg')
        if os.path.exists(raw_hero):
            composite(raw_hero, 960).save(prev, quality=93, subsampling=0)
            ent['preview'] = _rel(prev)
            ent['status'] = 'pending'
            ent['preview_render'] = dict(engine='Cycles CPU + OIDN (36 spp, 960x960, AgX Punchy)',
                                         backdrop='neutral grey studio gradient (composited)')
        ent.pop('views_sheet', None)
        ent.pop('views', None)
    # only one JPEG per pending object: remove stray images from the review folder
    wanted = set(n + '.jpg' for n in items) | {'README.md'}
    for fn in os.listdir(PEND):
        if fn not in wanted and os.path.isfile(os.path.join(PEND, fn)):
            os.remove(os.path.join(PEND, fn))
    save_manifest(m)
    write_pending_readme(m)
    print('3D à valider refreshed:', len(items), 'pending object(s)')


def write_pending_readme(m):
    items = m['items']
    cats = {c[0]: c[1] for c in CATEGORIES}
    L = []
    L.append('# 3D à valider — objets en attente de validation')
    L.append('')
    L.append('Zone de revue UNWRITTEN : **un seul JPEG par objet** en attente de validation du propriétaire')
    L.append('(`<nom>.jpg`, rendu studio 960 × 960, Cycles CPU + OIDN, fond gris neutre).')
    L.append('Pas de sous-dossier et pas de fichier 3D ici : les sources de travail (`.blend`, `.glb`,')
    L.append('rendus bruts) restent dans `../production/build/<nom>/` (hors dépôt, reconstruites en ~1 s).')
    L.append('')
    L.append('## Fonctionnement')
    L.append('')
    L.append('1. Un nouvel objet est construit et rendu : **seul son JPEG** arrive ici, avec sa fiche dans')
    L.append('   `../production/pending.json` (nom, catégorie, description, dimensions, notes).')
    L.append('2. Le propriétaire regarde le JPEG. Le silence ne vaut pas approbation.')
    L.append('3. **Objet validé** → depuis `../production/` : `python3 pipeline.py approve <nom>`.')
    L.append('   La commande déplace `<nom>.blend` et `<nom>.glb` dans `../3D référence/`, y range le JPEG')
    L.append('   (`<nom>.jpg`, plus une planche `<nom>_views.jpg` si les 4 vues existent), **supprime le JPEG')
    L.append('   de `3D à valider/`**, met à jour `../3D référence/approved.json`, `README.md` et `index.json`.')
    L.append('4. **Objet refusé** → supprimer son JPEG ici et sa fiche dans `../production/pending.json`.')
    L.append('   Il n\'entre pas dans `3D référence/`.')
    L.append('')
    L.append('## Objets en attente (' + str(len(items)) + ')')
    L.append('')
    if not items:
        L.append('Aucun objet en attente de validation pour le moment.')
        L.append('')
    else:
        order = sorted(items.values(), key=lambda e: (e.get('category', ''), e['name']))
        L.append('| Objet | Catégorie | Aperçu JPEG | Dimensions (m) | Créé le | Statut |')
        L.append('|---|---|---|---|---|---|')
        for e in order:
            nm = e['name']
            dm = e.get('dimensions_m', {})
            L.append('| `%s` | %s | [%s.jpg](%s.jpg) | %.2f × %.2f × %.2f | %s | en attente |' % (
                nm, cats.get(e.get('category', ''), e.get('category', '')), nm, nm,
                dm.get('width', 0), dm.get('depth', 0), dm.get('height', 0), e.get('created', '')))
        L.append('')
        L.append('## Fiches des objets en attente')
        cur = None
        for e in order:
            if e.get('category') != cur:
                cur = e.get('category')
                L.append('')
                L.append('### ' + cats.get(cur, cur))
            nm = e['name']
            dm = e.get('dimensions_m', {})
            L.append('')
            L.append('#### `%s`' % nm)
            L.append('- **Description :** ' + e.get('description', ''))
            L.append('- **Aperçu :** `%s.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, fond studio gris neutre)' % nm)
            L.append('- **Dimensions (m) :** %.2f large × %.2f profondeur × %.2f haut · **triangles :** %d · **matériaux :** %d' % (
                dm.get('width', 0), dm.get('depth', 0), dm.get('height', 0), e.get('tris', 0), len(e.get('materials', []))))
            L.append('- **Construit par :** ' + e.get('builder', ''))
            L.append('- **Notes :** ' + e.get('notes', ''))
            L.append('- **Créé le :** %s · **statut :** en attente de validation' % e.get('created', ''))
        L.append('')
    L.append('---')
    L.append('')
    L.append('Régénérer les aperçus et ce README : `python3 UNWRITTEN_3D/production/pipeline.py pending`.')
    L.append('Reconstruire les sources et rendus bruts : `./bl45.sh -b --factory-startup -P pending.py -- all` (dans `UNWRITTEN_3D/production/`).')
    L.append('')
    with open(os.path.join(PEND, 'README.md'), 'w') as f:
        f.write('\n'.join(L))


def library():
    os.makedirs(REF, exist_ok=True)
    with open(APPROVED) as f:
        ap = json.load(f)
    rows = list(ap.get('approved', []))
    idx = dict(updated=ap.get('updated', ''), policy=ap.get('policy', ''), root='3D référence',
               approved_count=len(rows),
               assets=[dict(id=a['id'], name=a['name'], category=a['category'], approved=a['approved'],
                            location=a.get('location', '3D référence'), preview=a.get('preview'),
                            files=a.get('files', {}), description=a.get('description', '')) for a in rows])
    with open(os.path.join(REF, 'index.json'), 'w') as f:
        json.dump(idx, f, indent=2, ensure_ascii=False)
    cats = {c[0]: c[1] for c in CATEGORIES}
    L = []
    L.append('# 3D référence — UNWRITTEN (objets 3D validés)')
    L.append('')
    L.append('Tous les objets 3D **bien rendus et validés par le propriétaire**, prêts à être réutilisés')
    L.append('dans les prochaines vidéos UNWRITTEN sans les régénérer ni les faire valider à nouveau.')
    L.append('')
    L.append('## Contenu du dossier (fichiers à plat, aucun sous-dossier par objet)')
    L.append('')
    L.append('| Fichier | Rôle |')
    L.append('|---|---|')
    L.append('| `<nom>.blend` | Modèle Blender 4.5.3 de référence (matériaux procéduraux complets, origine au centre de la base, face avant vers −Y). |')
    L.append('| `<nom>.glb` | Export glTF 2.0 (géométrie + PBR simplifié) pour l\'échange et les scènes web. |')
    L.append('| `<nom>.jpg` | Aperçu studio 960 × 960 de l\'objet validé (Cycles CPU + OIDN, fond gris neutre). |')
    L.append('| `<nom>_views.jpg` | Planche 4 vues (face, côté, dos, 3/4) quand elle existe. |')
    L.append('| `approved.json` · `index.json` · `README.md` | Index et documentation du dossier. |')
    L.append('')
    L.append('La mascotte **THE GUIDE** (validée) reste dans son dossier d\'identité dédié `../MASCOT_IDENTITY/`')
    L.append('(`the_guide.blend`, `the_guide.glb`, planche d\'identité, court-métrage de référence, code) ;')
    L.append('elle est indexée ci-dessous avec les autres objets validés.')
    L.append('')
    L.append('## Règles d\'utilisation')
    L.append('')
    L.append('1. Chercher ici **en premier** avant de modéliser quoi que ce soit pour un nouvel épisode.')
    L.append('2. Réutiliser les modèles tels quels ; adapter position, éclairage, matériaux ou animation sans')
    L.append('   modifier les fichiers sources validés.')
    L.append('3. Ne créer un nouvel objet que si aucun objet validé ne convient. Un nouvel objet passe par')
    L.append('   `../3D à valider/` (un seul JPEG) et n\'entre ici qu\'après validation explicite du propriétaire.')
    L.append('4. Ne jamais écraser un objet validé par une version retravaillée : lui donner un nouvel')
    L.append('   identifiant et garder l\'ancien.')
    L.append('5. Chaque objet validé garde : `.blend`, `.glb`, aperçu JPEG, description, dimensions et notes.')
    L.append('')
    L.append('## Objets validés (' + str(len(rows)) + ')')
    L.append('')
    L.append('| Objet | Catégorie | Validé le | Fichiers 3D | Aperçu |')
    L.append('|---|---|---|---|---|')
    for a in rows:
        files = a.get('files', {})
        fl = ' · '.join('[%s](%s)' % (k, _rel_ref(v)) for k, v in files.items() if k in ('blend', 'glb'))
        prev = a.get('preview')
        pv = '[image](%s)' % _rel_ref(prev) if prev else '—'
        L.append('| **%s** | %s | %s | %s | %s |' % (
            a['name'], cats.get(a.get('category', ''), a.get('category', '')), a['approved'], fl or '—', pv))
    L.append('')
    L.append('## Fiches des objets validés')
    for a in rows:
        L.append('')
        L.append('### ' + a['name'])
        L.append('- **id :** `%s` · **catégorie :** %s · **statut :** validé (%s)' % (
            a['id'], cats.get(a.get('category', ''), a.get('category', '')), a['approved']))
        L.append('- **Emplacement :** `%s`' % a.get('location', '3D référence'))
        L.append('- **Description :** ' + a.get('description', ''))
        dm = a.get('dimensions_m', {})
        if dm:
            L.append('- **Dimensions (m) :** %.2f large × %.2f profondeur × %.2f haut · **triangles :** %d · **matériaux :** %d' % (
                dm.get('width', 0), dm.get('depth', 0), dm.get('height', 0), a.get('tris', 0), len(a.get('materials', []))))
        if a.get('builder'):
            L.append('- **Construit par :** ' + a['builder'])
        if a.get('notes'):
            L.append('- **Notes :** ' + a['notes'])
        for k, v in a.get('files', {}).items():
            L.append('- **%s :** `%s`' % (k, v))
    L.append('')
    L.append('## En attente de validation')
    L.append('')
    L.append('Les objets en attente sont dans `../3D à valider/` : **un seul JPEG par objet**.')
    L.append('Ils ne font pas partie de cette référence tant que le propriétaire ne les a pas validés.')
    L.append('')
    L.append('Régénérer `README.md` et `index.json` après une validation ou une modification de `approved.json` :')
    L.append('`python3 UNWRITTEN_3D/production/pipeline.py library`')
    L.append('')
    with open(os.path.join(REF, 'README.md'), 'w') as f:
        f.write('\n'.join(L))
    print('3D référence refreshed:', len(rows), 'approved asset(s)')


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if mode == 'approve':
        assert len(sys.argv) > 2, 'usage: pipeline.py approve <asset_name>'
        approve(sys.argv[2])
        return
    if mode in ('pending', 'all'):
        pending()
    if mode in ('library', 'all'):
        library()


if __name__ == '__main__':
    main()

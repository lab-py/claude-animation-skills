"""UNWRITTEN pipeline — catalogue composer (system python3 + PIL/numpy, no Blender).

    python3 pipeline.py pending    # raw RGBA studio renders -> previews, tiles, 4-view sheets, catalogue README
    python3 pipeline.py library    # approved.json -> 3D_REFERENCE_LIBRARY/README.md + index.json
    python3 pipeline.py all

`pending` reads `3D a valider/_sources/manifest.json` (written by pending.py) and the raw
renders in `_sources/<asset>/raw/*.png`, composites them over a neutral studio gradient and
writes the public previews.  Nothing here can approve an asset: status stays "pending".
"""
import os
import sys
import json
import shutil
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PEND = os.path.join(ROOT, '3D a valider')
SRC = os.path.join(PEND, '_sources')
MANIFEST = os.path.join(SRC, 'manifest.json')
LIB = os.path.join(ROOT, '3D_REFERENCE_LIBRARY')
APPROVED = os.path.join(LIB, 'approved.json')

F800 = os.path.join(HERE, 'assets', 'fonts', 'inter-tight-800.ttf')
F700 = os.path.join(HERE, 'assets', 'fonts', 'inter-tight-700.ttf')
F600 = os.path.join(HERE, 'assets', 'fonts', 'inter-600.ttf')

BG_TOP = np.array([208.0, 211.0, 216.0])
BG_BOT = np.array([128.0, 131.0, 137.0])
GLOW = np.array([20.0, 20.0, 21.0])

# category keys == folder names of 3D_REFERENCE_LIBRARY (single vocabulary for pending + approved)
CATEGORIES = [
    ('01_mascot', 'Mascot'),
    ('02_vehicles', 'Vehicles'),
    ('03_buildings_architecture', 'Buildings and architecture'),
    ('04_street_objects', 'Street objects'),
    ('05_furniture', 'Furniture'),
    ('06_trees_vegetation', 'Trees and vegetation'),
    ('07_interior_objects', 'Interior objects'),
    ('08_scientific_equipment', 'Scientific equipment'),
    ('09_technology_machines', 'Technology and machines'),
    ('10_everyday_objects', 'Everyday objects'),
    ('11_environmental_props', 'Environmental props'),
    ('12_scenario_special_objects', 'Scenario-specific objects'),
]

VIEW_LABELS = {'front': 'FRONT', 'side': 'SIDE', 'back': 'BACK', '34': 'THREE-QUARTER'}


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
    with open(MANIFEST) as f:
        return json.load(f)


def save_manifest(m):
    with open(MANIFEST, 'w') as f:
        json.dump(m, f, indent=2, ensure_ascii=False)


def _rel(p):
    return os.path.relpath(p, ROOT).replace(os.sep, '/')


def build_sheet(name, ent, adir, tiles):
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
    d.text((M, 68), 'Multi-view studio preview · neutral grey backdrop · Cycles CPU + OIDN · status: pending validation',
           font=font(F600, 16), fill=GREY)
    order = [('front', 'FACE'), ('side', 'SIDE'), ('back', 'BACK'), ('34', '3/4')]
    for i, (vn, lab) in enumerate(order):
        cx = M + (i % 2) * (tile + 16)
        cy = head + (i // 2) * (tile + cap)
        im = composite(tiles[vn], tile)
        sheet.paste(im, (cx, cy))
        d.text((cx, cy + tile + 7), lab, font=font(F700, 16), fill=(217, 154, 82))
    fy = head + 2 * (tile + cap) + 10
    d.text((M, fy), 'STATUS: PENDING VALIDATION  ·  3D a valider/  ·  not in the approved library',
           font=font(F700, 16), fill=ORANGE)
    d.text((W - M, fy), 'pending.py · ' + ent.get('created', ''), font=font(F600, 15), fill=GREY, anchor='ra')
    out = os.path.join(PEND, name + '_views.jpg')
    sheet.save(out, quality=92, subsampling=0)
    return out


def approved_ids():
    if not os.path.exists(APPROVED):
        return set()
    with open(APPROVED) as f:
        return set(a.get('id') for a in json.load(f).get('approved', []))


def approve(name):
    """Owner approval: move a pending object into the approved library and update both indexes."""
    m = load_manifest()
    assert name in m['items'], 'not a pending object: ' + name
    e = m['items'][name]
    cat = e['category']
    catdir = os.path.join(LIB, cat)
    assert os.path.isdir(catdir), 'unknown library category folder: ' + cat
    dst = os.path.join(catdir, name)
    adir = os.path.join(SRC, name)
    os.makedirs(dst, exist_ok=True)
    files = {}
    for ext in ('.blend', '.glb'):
        srcf = os.path.join(adir, name + ext)
        assert os.path.exists(srcf), 'missing source ' + srcf
        shutil.copy2(srcf, os.path.join(dst, name + ext))
        files[ext[1:]] = _rel(os.path.join(dst, name + ext))
    prev = os.path.join(PEND, name + '_preview.jpg')
    assert os.path.exists(prev), 'missing preview ' + prev
    shutil.copy2(prev, os.path.join(dst, name + '_preview.jpg'))
    files['preview'] = _rel(os.path.join(dst, name + '_preview.jpg'))
    views_p = os.path.join(PEND, name + '_views.jpg')
    if os.path.exists(views_p):
        shutil.copy2(views_p, os.path.join(dst, name + '_views.jpg'))
        files['views'] = _rel(os.path.join(dst, name + '_views.jpg'))
    dm = e.get('dimensions_m', {})
    rd = ['# %s — approved asset' % name, '',
          '- **id:** `%s` · **category:** `%s` · **status:** approved (%s)' % (name, cat, e.get('approved_on', m.get('updated', ''))),
          '- **Description:** ' + e.get('description', ''),
          '- **Dimensions (m):** %.2f wide × %.2f deep × %.2f high · **triangles:** %d · **materials:** %d' % (
              dm.get('width', 0), dm.get('depth', 0), dm.get('height', 0), e.get('tris', 0), len(e.get('materials', []))),
          '- **Created from:** ' + e.get('builder', ''),
          '- **Notes:** ' + e.get('notes', ''),
          '- **Origin:** `3D a valider/%s` (pending catalogue, created %s)' % (name, e.get('created', '')),
          '- **Files:** `%s.blend` (reference, full materials), `%s.glb` (glTF 2.0 exchange), previews above.' % (name, name), '']
    with open(os.path.join(dst, 'README.md'), 'w') as f:
        f.write('\n'.join(rd))
    files['readme'] = _rel(os.path.join(dst, 'README.md'))
    with open(APPROVED) as f:
        ap = json.load(f)
    ap['approved'] = [a for a in ap.get('approved', []) if a.get('id') != name]
    ap['approved'].append(dict(id=name, name=name.replace('_', ' ').title(), category=cat,
                               approved=e.get('approved_on', m.get('updated', '')),
                               location=_rel(dst), preview=_rel(os.path.join(dst, name + '_preview.jpg')),
                               description=e.get('description', ''), files=files))
    ap['updated'] = time.strftime('%Y-%m-%d')
    with open(APPROVED, 'w') as f:
        json.dump(ap, f, indent=2, ensure_ascii=False)
    m['items'].pop(name)
    save_manifest(m)
    for f_ in (prev, views_p):
        if os.path.exists(f_):
            os.remove(f_)
    shutil.rmtree(adir, ignore_errors=True)
    library()
    pending()
    print('approved ->', _rel(dst))


def pending():
    if not os.path.exists(MANIFEST):
        print('no manifest yet')
        return
    m = load_manifest()
    done = approved_ids()
    for k in [k for k in m['items'] if k in done]:
        m['items'].pop(k)
    items = m['items']
    for name, ent in items.items():
        adir = os.path.join(SRC, name)
        rawdir = os.path.join(adir, 'raw')
        raw_hero = os.path.join(rawdir, 'hero.png')
        prev = os.path.join(PEND, name + '_preview.jpg')
        if os.path.exists(raw_hero):
            composite(raw_hero, 960).save(prev, quality=93, subsampling=0)
            ent['preview'] = _rel(prev)
            ent['preview_render'] = dict(engine='Cycles CPU + OIDN (36 spp, 960x960, AgX Punchy)',
                                         backdrop='neutral grey studio gradient (composited)')
        # multi-view tiles + sheet (only when the 4 raw views exist)
        need = ['front', 'side', 'back', '34']
        raws = {v: os.path.join(rawdir, v + '.png') for v in need}
        if all(os.path.exists(p) for p in raws.values()):
            vdir = os.path.join(adir, 'views')
            os.makedirs(vdir, exist_ok=True)
            tiles = {}
            for v, rp in raws.items():
                tp = os.path.join(vdir, v + '.jpg')
                tiles[v] = tp
                composite(rp, 640).save(tp, quality=92, subsampling=0)
            sheet = build_sheet(name, ent, adir, tiles)
            ent['views_sheet'] = _rel(sheet)
            ent['views'] = ['front', 'side', 'back', '34']
        elif ent.get('views_sheet') and not os.path.exists(os.path.join(ROOT, ent['views_sheet'])):
            ent['views_sheet'] = None
    m['updated'] = m.get('updated') or '2026-12-30'
    save_manifest(m)
    write_pending_readme(m)
    print('pending catalogue refreshed:', len(items), 'objects')


def write_pending_readme(m):
    items = m['items']
    L = []
    L.append('# 3D a valider — pending approval catalogue')
    L.append('')
    L.append('This folder is the **review area** of UNWRITTEN: new reusable 3D objects created for the project,')
    L.append('shown as studio previews and **waiting for explicit approval**. Nothing here belongs to the official')
    L.append('library yet. Silence is not approval.')
    L.append('')
    L.append('- **Approved library:** `../3D_REFERENCE_LIBRARY/` (only assets the owner explicitly approved)')
    L.append('- **How approval works:** the owner reviews the previews below. On explicit approval, run')
    L.append('  `python3 UNWRITTEN_3D/production/pipeline.py approve <asset_name>`: it copies the source asset')
    L.append('  (`.blend` + `.glb`) and the previews to `../3D_REFERENCE_LIBRARY/<category>/<asset_name>/`,')
    L.append('  adds the entry to `../3D_REFERENCE_LIBRARY/approved.json`, removes the object from this')
    L.append('  folder and regenerates the indexes. `pending.py` ignores approved ids. On rejection the')
    L.append('  object stays out of the library.')
    L.append('- **Category keys** are the library folder names (`02_vehicles`, `04_street_objects`, `05_furniture`, ...).')
    L.append('- **Source files:** every preview traces to `_sources/<name>/<name>.blend` (clean asset scene, full')
    L.append('  procedural / textured materials) and `_sources/<name>/<name>.glb` (geometry + base PBR exchange).')
    L.append('  Raw transparent studio renders live in `_sources/<name>/raw/`.')
    L.append('- **Date created:** ' + m.get('updated', '') + ' · **validation status of every object below:** `pending`')
    L.append('')
    L.append('## Catalogue')
    L.append('')
    L.append('| Object | Category | Preview | Views | Source files | Formats | Created | Status |')
    L.append('|---|---|---|---|---|---|---|---|')
    order = sorted(items.values(), key=lambda e: (e.get('category', ''), e['name']))
    for e in order:
        nm = e['name']
        adir = os.path.join(SRC, nm)
        views = '[4 views](%s)' % os.path.basename(e['views_sheet']) if e.get('views_sheet') else '—'
        L.append('| `%s` | %s | [preview](%s_preview.jpg) | %s | [.blend](_sources/%s/%s.blend) · [.glb](_sources/%s/%s.glb) | blend, glb | %s | pending |' % (
            nm, e['category'], nm, views, nm, nm, nm, nm, e.get('created', '')))
    L.append('')
    L.append('## Object notes (modelling and rendering information)')
    cats = {c[0]: c[1] for c in CATEGORIES}
    cur = None
    for e in order:
        if e['category'] != cur:
            cur = e['category']
            L.append('')
            L.append('### ' + cats.get(cur, cur))
        nm = e['name']
        dm = e.get('dimensions_m', {})
        L.append('')
        L.append('#### `%s`' % nm)
        L.append('- **Description:** ' + e.get('description', ''))
        L.append('- **Preview:** `%s_preview.jpg` (960 × 960, Cycles CPU 36 spp + OIDN, neutral grey studio backdrop)' % nm +
                 (' · **views:** `%s_views.jpg` (front, side, back, three-quarter; 640 × 640 per view, 28 spp)' % nm if e.get('views_sheet') else ''))
        L.append('- **Source model:** `_sources/%s/%s.blend` (Blender 4.5.3, clean asset scene, origin at base centre, front faces −Y) · `_sources/%s/%s.glb`' % (nm, nm, nm, nm))
        L.append('- **Available formats:** `.blend`, `.glb` (glTF 2.0 binary; complex procedural shading is simplified in glTF, use the `.blend` as reference)')
        L.append('- **Dimensions (m):** %.2f wide × %.2f deep × %.2f high · **triangles:** %d · **vertices:** %d · **materials:** %d' % (
            dm.get('width', 0), dm.get('depth', 0), dm.get('height', 0), e.get('tris', 0), e.get('verts', 0), len(e.get('materials', []))))
        L.append('- **Created from:** ' + e.get('builder', ''))
        L.append('- **Notes:** ' + e.get('notes', ''))
        L.append('- **Date created:** %s · **Status:** pending validation' % e.get('created', ''))
    L.append('')
    L.append('---')
    L.append('')
    L.append('Regenerate previews, sheets and this README after a new export: `python3 UNWRITTEN_3D/production/pipeline.py pending`.')
    L.append('Rebuild sources and raw renders: `./bl45.sh -b --factory-startup -P pending.py -- all` (in `UNWRITTEN_3D/production/`).')
    L.append('')
    with open(os.path.join(PEND, 'README.md'), 'w') as f:
        f.write('\n'.join(L))


def library():
    os.makedirs(LIB, exist_ok=True)
    with open(APPROVED) as f:
        ap = json.load(f)
    rows = []
    for a in ap.get('approved', []):
        rows.append(a)
    idx = dict(updated=ap.get('updated', ''), policy=ap.get('policy', ''), root='3D_REFERENCE_LIBRARY',
               approved_count=len(rows),
               assets=[dict(id=a['id'], name=a['name'], category=a['category'], approved=a['approved'],
                            location=a['location'], preview=a.get('preview'), files=a.get('files', {}),
                            description=a.get('description', '')) for a in rows])
    with open(os.path.join(LIB, 'index.json'), 'w') as f:
        json.dump(idx, f, indent=2, ensure_ascii=False)
    L = []
    L.append('# UNWRITTEN — 3D Reference Library')
    L.append('')
    L.append('Official library of **approved, reusable 3D assets** for UNWRITTEN episodes. It grows only when the')
    L.append('owner explicitly approves an object from `../3D a valider/`.')
    L.append('')
    L.append('## Rules')
    L.append('')
    L.append('1. Search this library **first** before modelling anything for a new episode.')
    L.append('2. Reuse approved assets directly. Adapt placement, lighting, materials or animation without')
    L.append('   damaging the source file.')
    L.append('3. Create a new model only when no approved asset fits. New objects go to `../3D a valider/` with a')
    L.append('   preview; they enter this library only after explicit approval.')
    L.append('4. Never overwrite an approved asset with a revised version: give it a new id and keep the old one.')
    L.append('5. Every asset keeps: source `.blend`, `.glb`, preview JPG, description, dimensions and originating builder.')
    L.append('')
    L.append('## Approved assets (' + str(len(rows)) + ')')
    L.append('')
    L.append('| Asset | Category | Approved | Files | Preview |')
    L.append('|---|---|---|---|---|')
    for a in rows:
        files = a.get('files', {})
        fl = ' · '.join('[%s](%s)' % (k, os.path.relpath(os.path.join(ROOT, v), LIB).replace(os.sep, '/')) for k, v in files.items())
        prev = a.get('preview')
        pv = '[image](%s)' % os.path.relpath(os.path.join(ROOT, prev), LIB).replace(os.sep, '/') if prev else '—'
        L.append('| **%s** | %s | %s | %s | %s |' % (a['name'], a['category'], a['approved'], fl, pv))
    L.append('')
    for a in rows:
        L.append('### ' + a['name'])
        L.append('- **id:** `%s` · **category:** `%s` · **status:** approved (%s)' % (a['id'], a['category'], a['approved']))
        L.append('- **Location:** `%s`' % os.path.relpath(os.path.join(ROOT, a['location']), LIB).replace(os.sep, '/'))
        L.append('- **Description:** ' + a.get('description', ''))
        for k, v in a.get('files', {}).items():
            L.append('- **%s:** `%s`' % (k, v))
        L.append('')
    L.append('## Empty categories')
    L.append('')
    L.append('Categories reserved for future approved assets (no approved object yet):')
    L.append('')
    used = set(a.get('category', '') for a in rows)
    for folder, label in ap.get('categories', []):
        if folder in used:
            continue
        L.append('- `%s/` — %s' % (folder, label))
    L.append('')
    L.append('## Pending review area')
    L.append('')
    L.append('Objects waiting for approval are listed in `../3D a valider/README.md`. They are **not** part of this library.')
    L.append('')
    L.append('Regenerate `README.md` and `index.json` after adding an approved entry to `approved.json`:')
    L.append('`python3 UNWRITTEN_3D/production/pipeline.py library`')
    L.append('')
    with open(os.path.join(LIB, 'README.md'), 'w') as f:
        f.write('\n'.join(L))
    write_category_readmes(ap, rows)
    print('library index refreshed:', len(rows), 'approved asset(s)')


def write_category_readmes(ap, rows):
    """Refresh the README.md of every category folder from the approved entries."""
    for folder, label in ap.get('categories', []):
        d = os.path.join(LIB, folder)
        if not os.path.isdir(d):
            continue
        mine = [a for a in rows if a.get('category') == folder]
        L = ['# ' + folder + ' — ' + label, '']
        if folder == '01_mascot':
            L += ['The approved UNWRITTEN mascot is stored in its dedicated identity folder:',
                  '`../../MASCOT_IDENTITY/` (model, rig, performance, GLB, identity sheet, reference short, code).',
                  '',
                  '- Reference asset: `UNWRITTEN_3D/MASCOT_IDENTITY/the_guide.blend`',
                  '- Rest-pose GLB: `UNWRITTEN_3D/MASCOT_IDENTITY/the_guide.glb`',
                  '- Preview: `UNWRITTEN_3D/MASCOT_IDENTITY/identity_sheet.jpg`',
                  '- Documentation: `UNWRITTEN_3D/MASCOT_IDENTITY/README.md`',
                  '',
                  'Status: **approved**. Do not change its geometry, proportions, colours, eyes or ring.']
        elif mine:
            L += ['Approved assets in this category (' + str(len(mine)) + '):', '']
            for a in mine:
                rel_dir = os.path.relpath(os.path.join(ROOT, a['location']), d).replace(os.sep, '/')
                prev = os.path.basename(a.get('preview') or '')
                pv = ' · [preview](%s/%s)' % (rel_dir, prev) if prev else ''
                L.append('- **%s** — [description](%s/README.md)%s' % (a['name'], rel_dir, pv))
            L += ['', 'Candidates waiting for approval are listed in `../../3D a valider/README.md`.',
                  'Only an object explicitly approved by the owner is copied here and added to `../approved.json`.']
        else:
            L += ['**No approved asset in this category yet.**', '',
                  'Candidates waiting for approval are listed in `../../3D a valider/README.md`.',
                  'Only an object explicitly approved by the owner is copied here and added to `../approved.json`.']
        with open(os.path.join(d, 'README.md'), 'w') as f:
            f.write('\n'.join(L).rstrip() + '\n')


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

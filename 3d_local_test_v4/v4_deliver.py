"""UNWRITTEN V4 — post-production helpers (run with system python3 + PIL + numpy).

    python3 v4_deliver.py contact      # out/v4_guide_contact.jpg   (contact sheet)
    python3 v4_deliver.py compare      # out/v4_vs_v3.jpg           (V3 vs V4 stills + crops)
    python3 v4_deliver.py model_sheet  # out/v4_guide_model_sheet.jpg (4 studio views)
    python3 v4_deliver.py still_jpg    # out/v4_still_864x1536_64spp.jpg
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
ROOT = os.path.dirname(HERE)
V3OUT = os.path.join(ROOT, '3d_local_test_v3', 'out')
F800 = os.path.join(HERE, 'assets', 'fonts', 'inter-tight-800.ttf')
F600 = os.path.join(HERE, 'assets', 'fonts', 'inter-600.ttf')
INK = (14, 15, 18)
PAPER = (242, 240, 234)
ORANGE = (255, 116, 23)
GOLD = (217, 154, 82)
GREY = (150, 148, 142)


def font(size, bold=True):
    try:
        return ImageFont.truetype(F800 if bold else F600, size)
    except Exception:
        return ImageFont.load_default()


def fit_text(d, xy, text, fnt, fill, anchor='la'):
    d.text(xy, text, font=fnt, fill=fill, anchor=anchor)


def fit_width(d, x, y, text, size, fill, maxw, bold=False):
    while size > 9 and d.textlength(text, font=font(size, bold)) > maxw:
        size -= 1
    fit_text(d, (x, y), text, font(size, bold), fill)


# --------------------------------------------------------------------------------------
# contact sheet (15 key frames, 5 x 3)
# --------------------------------------------------------------------------------------
CONTACT = [
    (6, '0,2 s · l’avenue, ville vide'),
    (27, '1,1 s · le GUIDE entre par la droite'),
    (31, '1,25 s · glisse vers l’avenue'),
    (36, '1,5 s · descente régulière'),
    (42, '1,7 s · approche, la caméra suit'),
    (49, '2,0 s · en place, flottement calme'),
    (61, '2,5 s · regard curieux à droite'),
    (85, '3,5 s · il observe la ville'),
    (94, '3,9 s · pupilles resserrées'),
    (101, '4,2 s · éclat : il s’élève'),
    (110, '4,55 s · retombée douce'),
    (122, '5,05 s · retour vers la caméra'),
    (133, '5,5 s · le regard se verrouille'),
    (149, '6,2 s · clignement posé'),
    (158, '6,55 s · face au spectateur'),
]


def contact():
    cw, ch = 216, 384
    cols, rows = 5, 3
    mx, top, gap, lab = 28, 108, 10, 36
    W = mx * 2 + cols * cw + (cols - 1) * gap
    H = top + rows * (ch + lab) + 30
    sheet = Image.new('RGB', (W, H), INK)
    d = ImageDraw.Draw(sheet)
    d.rectangle((0, 0, W, 6), fill=ORANGE)
    fit_text(d, (mx, 22), 'UNWRITTEN · V4', font(34), PAPER)
    fit_text(d, (mx + 330, 31), 'THE GUIDE — introduction, 7,0 s · 24 i/s · 432×768 · Cycles CPU 24 spp + OIDN',
             font(16, False), GREY)
    missing = []
    for i, (f, caption) in enumerate(CONTACT):
        r, c = divmod(i, cols)
        x = mx + c * (cw + gap)
        y = top + r * (ch + lab)
        p = os.path.join(OUT, 'anim', 'f_%04d.jpg' % f)
        if os.path.exists(p):
            im = Image.open(p).convert('RGB').resize((cw, ch), Image.LANCZOS)
            sheet.paste(im, (x, y))
        else:
            missing.append(f)
            d.rectangle((x, y, x + cw, y + ch), fill=(40, 40, 46))
        d.rectangle((x, y + ch + 4, x + 5, y + ch + 8), fill=ORANGE)
        fit_width(d, x + 10, y + ch + 3, caption, 12, PAPER, cw - 6, bold=False)
    p = os.path.join(OUT, 'v4_guide_contact.jpg')
    sheet.save(p, quality=92)
    print('contact sheet ->', p, sheet.size, 'missing:', missing)


# --------------------------------------------------------------------------------------
# V3 vs V4 comparison
# --------------------------------------------------------------------------------------
def _grain(im, box):
    """Mean high-frequency deviation of a flat asphalt patch (0-255 scale)."""
    import numpy as np
    g = np.asarray(im.convert('L').crop(box), dtype=np.float32)
    bl = np.asarray(im.convert('L').crop(box).filter(ImageFilter.GaussianBlur(2.5)), dtype=np.float32)
    hp = np.abs(g - bl).ravel()
    return float(hp.mean()), float(g.mean())


def _guide_box(im):
    """Bounding box of the orange orbital ring: largest connected orange component
    below the top canopy band (leaves are separate components)."""
    import numpy as np
    from collections import deque
    a = np.asarray(im.convert('RGB'), dtype=np.int16)
    h, w = a.shape[:2]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = (r > 140) & (r - b > 60) & (r - g > 45) & (g > 40) & (g < 175)
    m[:int(0.335 * h), :] = False        # removes the autumn canopy connected to the V3 ring top
    ys, xs = np.where(m)
    pts = set(zip(ys.tolist(), xs.tolist()))
    best = []
    while pts:
        y0, x0 = next(iter(pts))
        dq = deque([(y0, x0)])
        pts.discard((y0, x0))
        pix = []
        while dq:
            y, x = dq.popleft()
            pix.append((y, x))
            for dy in (-2, -1, 0, 1, 2):
                for dx in (-2, -1, 0, 1, 2):
                    q = (y + dy, x + dx)
                    if q in pts:
                        pts.discard(q)
                        dq.append(q)
        if len(pix) > len(best):
            best = pix
    if len(best) < 50:
        return None
    ys = [p[0] for p in best]
    xs = [p[1] for p in best]
    return min(xs), min(ys), max(xs), max(ys)


def _wrap(d, x, y, text, size, fill, maxw, lh, bold=False):
    """Word-wrap text to maxw pixels; returns the y after the last line."""
    words = text.split()
    line = ''
    for w in words:
        t = (line + ' ' + w).strip()
        if d.textlength(t, font=font(size, bold)) > maxw and line:
            d.text((x, y), line, font=font(size, bold), fill=fill)
            y += lh
            line = w
        else:
            line = t
    if line:
        d.text((x, y), line, font=font(size, bold), fill=fill)
        y += lh
    return y


def compare():
    v3 = Image.open(os.path.join(V3OUT, 'v3_still_864x1536_64spp.png')).convert('RGB')
    v4 = Image.open(os.path.join(OUT, 'v4_still_864x1536_64spp.png')).convert('RGB')
    b3 = _guide_box(v3) or (147, 500, 747, 1004)
    b4 = _guide_box(v4) or (206, 553, 641, 873)

    def crop_char(im, b, pad=0.16):
        x0, y0, x1, y1 = b
        w, h = x1 - x0, y1 - y0
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        hw = w * (0.5 + pad)
        hh = w * (0.5 + pad) * 0.96
        xa, xb = max(0, int(cx - hw)), min(im.size[0], int(cx + hw))
        ya, yb = max(0, int(cy - hh)), min(im.size[1], int(cy + hh))
        return im.crop((xa, ya, xb, yb))

    fw, fh = 372, 661
    zw, zh = 372, 331
    mx, top, gap = 30, 112, 20
    W = mx * 2 + 2 * fw + gap
    H = top + fh + 86 + zh + 48 + 12 + 2 * 22 + 5 * 2 * 19 + 34
    sheet = Image.new('RGB', (W, H), INK)
    d = ImageDraw.Draw(sheet)
    d.rectangle((0, 0, W, 6), fill=ORANGE)
    fit_text(d, (mx, 18), 'UNWRITTEN — V3 / V4', font(32), PAPER)
    fit_text(d, (mx, 64), 'Même avenue, même heure dorée : personnage redessiné, cadrage maîtrisé, ville plus riche.',
             font(15, False), GREY)

    def pct(b, im, axis):
        return (b[2] - b[0]) / im.size[0] if axis == 'w' else (b[3] - b[1]) / im.size[1]
    w3, h3 = pct(b3, v3, 'w'), pct(b3, v3, 'h')
    w4, h4 = pct(b4, v4, 'w'), pct(b4, v4, 'h')

    cols = [
        (v3, b3, 'V3 · anneau : %.0f %% large, %.0f %% haut du cadre' % (w3 * 100, h3 * 100),
         'Anneau épais, yeux « goggles », plan trop serré', (170, 170, 170)),
        (v4, b4, 'V4 · anneau : %.0f %% large, %.0f %% haut du cadre' % (w4 * 100, h4 * 100),
         'Anneau fin, yeux ambre enchâssés, cadre maîtrisé', ORANGE),
    ]
    y = top
    for k, (im, b, l1, l2, col) in enumerate(cols):
        x = mx + k * (fw + gap)
        sheet.paste(im.resize((fw, fh), Image.LANCZOS), (x, y))
        d.rectangle((x, y + fh + 8, x + 5, y + fh + 24), fill=col)
        fit_text(d, (x + 12, y + fh + 7), l1, font(15), PAPER)
        fit_text(d, (x + 12, y + fh + 30), l2, font(13, False), GREY)
    yz = top + fh + 86
    for k, (im, b, lab, col) in enumerate(((v3, b3, 'Zoom — V3', (170, 170, 170)), (v4, b4, 'Zoom — V4', ORANGE))):
        x = mx + k * (zw + gap)
        c = crop_char(im, b)
        sheet.paste(c.resize((zw, zh), Image.LANCZOS), (x, yz))
        d.rectangle((x, yz + zh + 6, x + 5, yz + zh + 20), fill=col)
        fit_text(d, (x + 12, yz + zh + 5), lab, font(14), PAPER)
    g3 = _grain(v3, (40, 1420, 400, 1530))[0]
    g4 = _grain(v4, (120, 1310, 700, 1450))[0]
    yy = yz + zh + 48
    yy = _wrap(d, mx, yy, 'Asphalte, grain HF moyen (0–255, patchs plats de luminance comparable) : V3 %.2f  ->  V4 %.2f (propreté conservée).   Anim : 24 spp, graine fixe, aucun flou ajouté.' % (g3, g4),
               15, GOLD, W - 2 * mx, 22, bold=True) + 10
    lines = [
        'Corps : céramique obsidienne (#08090D) à vernis profond, profil de galet adouci, filets et coutures d’or fins, quille de lévitation discrète.',
        'Yeux : billes ivoire vernies (#F2F0EA) à iris ambre et pupille peints dans le matériau (un seul reflet continu) ; paupières fines, pupilles animées.',
        'Anneau : arc de 304° au rayon 0,52 m, bande métal cuivré + rail de braise (#FF7417), 3 colliers d’or, rotation posée (0,36–0,86 rad/s).',
        'Caméra : 30 mm, travelling contrôlé ; anneau ~ %.0f %% de la largeur et %.0f %% de la hauteur en fin de plan (V3 : %.0f %% × %.0f %%), corps ~ 29 %% de la largeur, horizon conservé, push-in final ~ 10 %%.' % (w4 * 100, h4 * 100, w3 * 100, h3 * 100),
        'Ville : asphalte V3 conservé et affiné (joints goudronnés, gravillons, bump 0,072), dallage à joints, 30 arbres, façades variées (brique, pierre, chaînages, bacs à fleurs, réverbères muraux), terrasse de café, skyline à 4 plans.',
    ]
    for i, ln in enumerate(lines):
        yy = _wrap(d, mx, yy, ln, 13, PAPER if i < 3 else GREY, W - 2 * mx, 19)
    p = os.path.join(OUT, 'v4_vs_v3.jpg')
    sheet.save(p, quality=93)
    print('compare ->', p, sheet.size, 'ring V3 %.2fx%.2f V4 %.2fx%.2f grain %.2f->%.2f' % (w3, h3, w4, h4, g3, g4))


# --------------------------------------------------------------------------------------
# model sheet
# --------------------------------------------------------------------------------------
def model_sheet():
    views = [('front', 'FACE'), ('34', '3/4 AVANT'), ('rear', '3/4 ARRIÈRE'), ('delight', 'ÉCLAT')]
    tiles = []
    for key, lab in views:
        p = os.path.join(OUT, 'dbg', 'guide_sheet_%s.jpg' % key)
        if not os.path.exists(p):
            print('missing', p)
            return
        tiles.append((Image.open(p).convert('RGB'), lab))
    t = 480
    W = 28 * 2 + 2 * t + 14
    H = 118 + 2 * (t + 40) + 26
    sheet = Image.new('RGB', (W, H), INK)
    d = ImageDraw.Draw(sheet)
    d.rectangle((0, 0, W, 6), fill=ORANGE)
    fit_text(d, (28, 20), 'UNWRITTEN · V4 — THE GUIDE, modèle réutilisable', font(30), PAPER)
    fit_width(d, 28, 62, 'Obsidienne #08090D · yeux ivoire #F2F0EA / ambre · anneau orange brûlant #FF7417 · or #D99A52 · ni bras, ni jambes, ni visage humain',
              15, GREY, W - 56)
    for i, (im, lab) in enumerate(tiles):
        r, c = divmod(i, 2)
        x = 28 + c * (t + 14)
        y = 118 + r * (t + 40)
        sheet.paste(im.resize((t, t), Image.LANCZOS), (x, y))
        fit_text(d, (x + 8, y + t + 7), lab, font(17), GOLD)
    p = os.path.join(OUT, 'v4_guide_model_sheet.jpg')
    sheet.save(p, quality=92)
    print('model sheet ->', p, sheet.size)


def still_jpg():
    p = os.path.join(OUT, 'v4_still_864x1536_64spp.png')
    im = Image.open(p).convert('RGB')
    q = os.path.join(OUT, 'v4_still_864x1536_64spp.jpg')
    im.save(q, quality=95, subsampling=0)
    print('still jpg ->', q)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'contact'
    if mode == 'contact':
        contact()
    elif mode == 'compare':
        compare()
    elif mode == 'model_sheet':
        model_sheet()
    elif mode == 'still_jpg':
        still_jpg()

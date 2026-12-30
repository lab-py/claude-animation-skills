"""UNWRITTEN 3D — post-production helpers (run with system python3 + PIL + numpy).

    python3 deliver.py contact      # out/guide_contact_sheet.jpg (contact sheet of the reference short)
    python3 deliver.py model_sheet  # out/guide_model_sheet.jpg   (4 studio views)
    python3 deliver.py still_jpg    # out/guide_still_864x1536_64spp.jpg

Inputs are the renders written by render.py / studio.py in out/ (frames, studio views, still).
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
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
    fit_text(d, (mx, 22), 'UNWRITTEN 3D · THE GUIDE', font(34), PAPER)
    fit_text(d, (mx + 480, 31), 'introduction, 7,0 s · 24 i/s · 432×768 · Cycles CPU 24 spp + OIDN',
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
    p = os.path.join(OUT, 'guide_contact_sheet.jpg')
    sheet.save(p, quality=92)
    print('contact sheet ->', p, sheet.size, 'missing:', missing)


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
    fit_text(d, (28, 20), 'UNWRITTEN 3D — THE GUIDE, modèle réutilisable', font(30), PAPER)
    fit_width(d, 28, 62, 'Obsidienne #08090D · yeux ivoire #F2F0EA / ambre · anneau orange brûlant #FF7417 · or #D99A52 · ni bras, ni jambes, ni visage humain',
              15, GREY, W - 56)
    for i, (im, lab) in enumerate(tiles):
        r, c = divmod(i, 2)
        x = 28 + c * (t + 14)
        y = 118 + r * (t + 40)
        sheet.paste(im.resize((t, t), Image.LANCZOS), (x, y))
        fit_text(d, (x + 8, y + t + 7), lab, font(17), GOLD)
    p = os.path.join(OUT, 'guide_model_sheet.jpg')
    sheet.save(p, quality=92)
    print('model sheet ->', p, sheet.size)


def still_jpg():
    p = os.path.join(OUT, 'guide_still_864x1536_64spp.png')
    im = Image.open(p).convert('RGB')
    q = os.path.join(OUT, 'guide_still_864x1536_64spp.jpg')
    im.save(q, quality=95, subsampling=0)
    print('still jpg ->', q)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'contact'
    if mode == 'contact':
        contact()
    elif mode == 'model_sheet':
        model_sheet()
    elif mode == 'still_jpg':
        still_jpg()

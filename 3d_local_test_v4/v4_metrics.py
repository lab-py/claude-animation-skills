"""UNWRITTEN V4 — measured metrics (system python3 + PIL + numpy).

    python3 v4_metrics.py still     # grain HF on flat asphalt: V3 vs V4 still (64 spp)
    python3 v4_metrics.py anim      # temporal stability (noise + frame-to-frame diff) on frames
    python3 v4_metrics.py guide     # apparent size + mean colour of the ring across the animation
"""
import os
import sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
ROOT = os.path.dirname(HERE)
V3OUT = os.path.join(ROOT, '3d_local_test_v3', 'out')


def hf(im, box):
    g = im.convert('L').crop(box)
    a = np.asarray(g, dtype=np.float32)
    b = np.asarray(g.filter(ImageFilter.GaussianBlur(2.5)), dtype=np.float32)
    return float(np.abs(a - b).mean()), float(a.mean())


def still():
    v3 = Image.open(os.path.join(V3OUT, 'v3_still_864x1536_64spp.png'))
    v4 = Image.open(os.path.join(OUT, 'v4_still_864x1536_64spp.png'))
    # flat asphalt patches (below the zebra crossing, no cars, no leaves)
    # flat patches of comparable luma, no leaves, no markings
    for lab, box in (('V3 asphalt A', (40, 1420, 400, 1530)), ('V3 asphalt B', (60, 1130, 300, 1230))):
        print(lab, box, 'HF %.2f mean %.1f' % hf(v3, box))
    for lab, box in (('V4 asphalt A', (120, 1310, 700, 1450)), ('V4 asphalt B', (90, 1280, 540, 1420))):
        print(lab, box, 'HF %.2f mean %.1f' % hf(v4, box))


def anim():
    boxes = {'road': (140, 610, 300, 720), 'sky': (150, 40, 330, 110)}
    for name, box in boxes.items():
        vals, diffs, means = [], [], []
        prev = None
        for f in range(52, 66):
            p = os.path.join(OUT, 'anim', 'f_%04d.jpg' % f)
            if not os.path.exists(p):
                continue
            im = Image.open(p).convert('RGB')
            n, m = hf(im, box)
            vals.append(n)
            means.append(m)
            cur = np.asarray(im.convert('L').crop(box), dtype=np.float32)
            if prev is not None and prev.shape == cur.shape:
                diffs.append(float(np.abs(cur - prev).mean()))
            prev = cur
        if vals:
            print('%-7s frames 52-65: HF noise mean %.2f (%.2f-%.2f), frame diff mean %.2f (%.2f-%.2f), luma %.1f' % (
                name, np.mean(vals), min(vals), max(vals), np.mean(diffs) if diffs else 0,
                min(diffs) if diffs else 0, max(diffs) if diffs else 0, np.mean(means)))


def orange_mask(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r > 130) & (r - b > 55) & (r - g > 35) & (g > 35) & (g < 180)


def guide():
    """Apparent size of the ring (largest orange component near screen centre)."""
    from collections import deque
    print('frame  t(s)   ring_w(px)  width%  height%   cx     cy     meanRGB(ring)')
    for f in list(range(46, 169, 6)):
        p = os.path.join(OUT, 'anim', 'f_%04d.jpg' % f)
        if not os.path.exists(p):
            continue
        a = np.asarray(Image.open(p).convert('RGB'), dtype=np.int16)
        h, w = a.shape[:2]
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        m = (r > 140) & (r - b > 60) & (r - g > 45) & (g > 40) & (g < 175)
        m[:int(0.30 * h)] = False
        ys, xs = np.where(m)
        pts = set(zip(ys.tolist(), xs.tolist()))
        cands = []
        while pts:
            y0, x0 = next(iter(pts))
            dq = deque([(y0, x0)]); pts.discard((y0, x0)); pix = []
            while dq:
                y, x = dq.popleft(); pix.append((y, x))
                for dy in (-2, -1, 0, 1, 2):
                    for dx in (-2, -1, 0, 1, 2):
                        q = (y + dy, x + dx)
                        if q in pts:
                            pts.discard(q); dq.append(q)
            if len(pix) < 1200:
                continue
            py = [q[0] for q in pix]; px = [q[1] for q in pix]
            cx, cy = (min(px) + max(px)) / 2.0, (min(py) + max(py)) / 2.0
            if 150 <= cx <= 290 and 280 <= cy <= 420 and (max(px) - min(px)) > 150:
                cands.append((len(pix), pix))
        if not cands:
            continue
        cands.sort(key=lambda t: -t[0])
        pix = cands[0][1]
        py = [q[0] for q in pix]; px = [q[1] for q in pix]
        x0, x1, y0, y1 = min(px), max(px), min(py), max(py)
        rgb = a[py, px].mean(axis=0)
        print('%4d   %.2f   %6.1f     %5.1f   %5.1f   %5.1f  %5.1f   (%3.0f,%3.0f,%3.0f)' % (
            f, (f - 1) / 24.0, x1 - x0, (x1 - x0) / w * 100, (y1 - y0) / h * 100, (x0 + x1) / 2, (y0 + y1) / 2, rgb[0], rgb[1], rgb[2]))


def ring():
    for f in (101, 133, 158):
        p = os.path.join(OUT, 'anim', 'f_%04d.jpg' % f)
        if not os.path.exists(p):
            continue
        a = np.asarray(Image.open(p).convert('RGB'), dtype=np.int16)
        m = orange_mask(a)
        rgb = a[m].mean(axis=0)
        print('frame', f, 'ring pixels', int(m.sum()), 'mean RGB (%.0f, %.0f, %.0f)' % tuple(rgb))


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'still'
    {'still': still, 'anim': anim, 'guide': guide}[mode]()

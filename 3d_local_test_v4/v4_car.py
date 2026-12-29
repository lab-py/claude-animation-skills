"""UNWRITTEN V4 — procedural parked cars (lofted body, boolean wheel arches, lathed wheels).

    make_car(col, 'car_01', kind='sedan', paint='#1F3B5A', loc=(6.9, 12.0, 0), rot_z=0.0, seed=3)

Car local frame: +Y = front of the car, origin on the ground at the centre.
After building, every part is baked and joined into one mesh object (fast BVH).
"""
import bpy
import bmesh
import os
import sys
from math import pi, sin, cos, radians, sqrt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4_core import (srgb, simple, loft, lathe, box, cyl, sphere, torus, tube, join, bake, RNG, lerp)

PAINTS = ['#6E1B22', '#1D3554', '#2C4638', '#B9B3A4', '#8A8E93', '#16181B', '#59606B',
          '#7C4A22', '#6B2338', '#2A5964', '#D6D0BE', '#4C5A28', '#9C2A1C', '#33414F',
          '#A8895A', '#21262B']

KINDS = {
    #            L     W    wb    belt  roof  ws_b  rf    rr    rw_b  cab_w  rake
    'sedan': dict(L=4.45, W=1.80, wb=2.68, belt=0.94, roof=1.43, ws=-0.84, rf=-0.36, rr=0.62, rw=1.38, cw=0.86),
    'hatch': dict(L=3.98, W=1.74, wb=2.50, belt=0.95, roof=1.50, ws=-0.74, rf=-0.28, rr=0.86, rw=1.64, cw=0.84),
    'suv':   dict(L=4.68, W=1.90, wb=2.78, belt=1.06, roof=1.72, ws=-0.94, rf=-0.42, rr=1.02, rw=2.00, cw=0.90),
    'van':   dict(L=5.05, W=1.96, wb=3.05, belt=1.12, roof=2.04, ws=-1.30, rf=-0.82, rr=1.90, rw=2.38, cw=0.94),
    'coupe': dict(L=4.34, W=1.82, wb=2.62, belt=0.92, roof=1.31, ws=-0.78, rf=-0.26, rr=0.46, rw=1.36, cw=0.86),
}

_MC = {}


def cmat(key, maker):
    if key not in _MC:
        _MC[key] = maker()
    return _MC[key]


def paint_mat(hexcol, dust=0.35, metal=0.55):
    key = ('paint', hexcol, round(dust, 2), round(metal, 2))
    if key not in _MC:
        rough = 0.24 + 0.22 * dust
        _MC[key] = simple('PAINT_%s_%d' % (hexcol.strip('#'), int(dust * 100)), hexcol, rough=rough,
                          metal=metal, coat=0.55 * (1.0 - 0.6 * dust), coat_rough=0.05, spec=0.5,
                          noise_rough=0.035, noise_scale=22.0)
    return _MC[key]


def glass_mat():
    return cmat('glass', lambda: simple('CAR_GLASS', '#060A0F', rough=0.030, spec=0.65, coat=0.60,
                                        coat_rough=0.02, alpha=0.80))


def rubber_mat():
    return cmat('rubber', lambda: simple('CAR_RUBBER', '#0B0B0D', rough=0.82, spec=0.25))


def trim_mat():
    return cmat('trim', lambda: simple('CAR_TRIM', '#0D0E10', rough=0.5, spec=0.4))


def chrome_mat():
    return cmat('chrome', lambda: simple('CAR_CHROME', '#C9CCD0', rough=0.16, metal=1.0))


def rim_mat(dark=False):
    if dark:
        return cmat('rim_dark', lambda: simple('CAR_RIM_DARK', '#1B1D21', rough=0.32, metal=0.9))
    return cmat('rim', lambda: simple('CAR_RIM', '#B4B8BD', rough=0.24, metal=1.0))


def interior_mat():
    return cmat('interior', lambda: simple('CAR_INTERIOR', '#17181B', rough=0.78, spec=0.3))


def head_mat(on=False):
    if on:
        return cmat('head_on', lambda: simple('CAR_HEAD_ON', '#FFF0D2', rough=0.15, emit='#FFD9A0', emit_strength=4.5))
    return cmat('head_off', lambda: simple('CAR_HEAD_OFF', '#DCD8CA', rough=0.08, metal=0.55, coat=0.6))


def tail_mat(on=False):
    if on:
        return cmat('tail_on', lambda: simple('CAR_TAIL_ON', '#FF2A12', rough=0.2, emit='#FF1E08', emit_strength=4.0))
    return cmat('tail_off', lambda: simple('CAR_TAIL_OFF', '#7A0F0C', rough=0.12, metal=0.25, coat=0.6))


def plate_mat():
    return cmat('plate', lambda: simple('CAR_PLATE', '#E4E1D6', rough=0.45, emit='#FFF8E8', emit_strength=0.08))


def indicator_mat():
    return cmat('indicator', lambda: simple('CAR_INDICATOR', '#D97A12', rough=0.25, emit='#FF8A10', emit_strength=0.6))


def _ring(y, w, zb, zt, n=22, tumble=0.10, pw=4.2):
    """Superellipse cross-section in the XZ plane at depth y."""
    zc = (zt + zb) * 0.5
    h = (zt - zb) * 0.5
    pts = []
    for i in range(n):
        t = 2 * pi * i / n
        c, s = cos(t), sin(t)
        x = w * (abs(c) ** (2.0 / pw)) * (1 if c >= 0 else -1)
        z = zc + h * (abs(s) ** (2.0 / pw)) * (1 if s >= 0 else -1)
        if s > 0:
            x *= (1.0 - tumble * (s ** 1.5))
        pts.append((x, y, z))
    return pts


def _wheel(col, name, r, wdt, mats, dark_rim=False):
    """Wheel in local space, axis along Z, rim face toward +Z (rotate when placing)."""
    objs = []
    tw = wdt * 0.5
    prof = [(r * 0.66, -tw), (r * 0.84, -tw * 1.04), (r * 0.95, -tw * 0.92), (r * 1.0, -tw * 0.60),
            (r * 1.0, tw * 0.60), (r * 0.95, tw * 0.92), (r * 0.84, tw * 1.04), (r * 0.66, tw)]
    tire = lathe(name + '_tire', prof, col, mats['rubber'], segs=26, uv=False, smooth=True)
    objs.append(tire)
    rr = r * 0.66
    # rim barrel + lip
    rim = lathe(name + '_rim', [(0.0, tw * 0.62), (rr * 0.30, tw * 0.62), (rr * 0.36, tw * 0.74),
                                (rr * 0.90, tw * 0.76), (rr * 0.97, tw * 0.68), (rr * 0.97, tw * 0.10)],
                col, mats['rim'], segs=24, uv=False, smooth=True)
    objs.append(rim)
    hub = cyl(name + '_hub', rr * 0.26, 0.05, (0, 0, tw * 0.64), col, mats['rim'], segs=14)
    objs.append(hub)
    for k in range(5):
        a = 2 * pi * k / 5 + 0.31
        sp = box(name + '_spoke%d' % k, (rr * 0.80, 0.052, 0.026), (0, 0, 0), col, mats['rim'],
                 rot=(0, 0, a), bevel=0.006, bseg=1)
        # move along the spoke direction
        sp.location = (cos(a) * rr * 0.50, sin(a) * rr * 0.50, tw * 0.65)
        objs.append(sp)
    # dark disc behind the spokes so you don't see through the wheel
    back = cyl(name + '_back', rr * 0.88, 0.03, (0, 0, tw * 0.18), col, mats['trim'], segs=20)
    objs.append(back)
    return objs


def make_car(col, name, kind='sedan', paint='#B8B4A8', loc=(0, 0, 0), rot_z=0.0, seed=0, lights_on=False,
             taxi=False, dust=0.35, roof_rails=False, dark_rim=False, hatch_open=False, antenna=False):
    K = KINDS[kind]
    L, W, wb, belt, roof, ws, rf, rr, rw, cw = (K['L'], K['W'], K['wb'], K['belt'], K['roof'], K['ws'],
                                               K['rf'], K['rr'], K['rw'], K['cw'])
    rng = RNG(seed * 7919 + 13)
    hw = W * 0.5
    wr = 0.335 if kind in ('sedan', 'hatch', 'coupe') else (0.365 if kind == 'suv' else 0.345)
    P = paint_mat(paint, dust=dust)
    G = glass_mat()
    parts = []

    # ------------------------------------------------------------------ lower body loft
    hl = L * 0.5
    zbot = 0.215
    nose = belt - 0.30
    hood = belt - 0.10
    # (y, halfwidth, z_bottom, z_top)
    prof = [
        (-hl, hw * 0.74, 0.36, nose - 0.10),
        (-hl + 0.07, hw * 0.88, 0.30, nose),
        (-hl + 0.24, hw * 0.97, 0.24, nose + 0.07),
        (-hl + 0.62, hw * 0.995, zbot + 0.02, hood - 0.035),
        (ws - 0.30, hw, zbot, hood),
        (ws - 0.06, hw, zbot, belt - 0.015),
        (ws + 0.55, hw, zbot, belt),
        (rw - 0.55, hw, zbot, belt),
        (rw + 0.06, hw, zbot, belt - 0.01),
        (rw + 0.42, hw * 0.99, zbot + 0.01, belt - 0.045),
        (hl - 0.36, hw * 0.96, zbot + 0.02, belt - 0.14),
        (hl - 0.12, hw * 0.90, 0.28, belt - 0.24),
        (hl, hw * 0.76, 0.35, belt - 0.36),
    ]
    rings = [_ring(y, w, zb, zt, n=30, tumble=0.075, pw=5.2) for (y, w, zb, zt) in prof]
    body = loft(name + '_body', rings, col, P, caps=True, smooth=True, uv=False)
    md = body.modifiers.new('Sub', 'SUBSURF')
    md.levels = 1
    md.render_levels = 1
    bake(body)

    # wheel arch boolean cutters
    cutters = []
    for sy in (-1, 1):
        for sx in (-1, 1):
            c = cyl(name + '_cut', wr * 1.30, hw * 0.62, (sx * (hw - 0.24), sy * wb * 0.5, wr),
                    col, None, segs=32, rot=(0, pi / 2, 0), caps=True)
            cutters.append(c)
    cutter = join(cutters, name + '_arches')
    bm = body.modifiers.new('Arch', 'BOOLEAN')
    bm.operation = 'DIFFERENCE'
    bm.object = cutter
    bm.solver = 'EXACT'
    bake(body)
    bpy.data.objects.remove(cutter, do_unlink=True)
    # smooth shading after boolean
    body.data.polygons.foreach_set('use_smooth', [True] * len(body.data.polygons))
    parts.append(body)

    # ------------------------------------------------------------------ greenhouse (glass loft)
    chw = hw * cw                                   # cabin base half width
    thw = chw * 0.80

    def cab_ring(y, bw, tw_, zb, zt):
        """Rounded trapezoid section: flat glass sides + flat roof, subsurf rounds it."""
        return [(x, y, z) for (x, z) in (
            (-bw, zb), (-bw, zb + (zt - zb) * 0.30), (-bw, zt - 0.17), (-tw_ * 0.97, zt - 0.055),
            (-tw_ * 0.83, zt), (tw_ * 0.83, zt), (tw_ * 0.97, zt - 0.055), (bw, zt - 0.17),
            (bw, zb + (zt - zb) * 0.30), (bw, zb))]

    cf = [  # (y, base_hw, top_hw, z_top)
        (ws, chw * 0.82, chw * 0.60, belt + 0.05),
        (ws + 0.08, chw * 0.93, thw * 0.90, belt + 0.22),
        (rf, chw, thw, roof),
        ((rf + rr) * 0.5, chw, thw, roof + 0.015),
        (rr, chw, thw, roof),
        (rw - 0.10, chw * 0.96, thw * 0.90, belt + 0.20),
        (rw, chw * 0.82, chw * 0.60, belt + 0.05),
    ]
    crings = [cab_ring(y, bw, tw_, belt - 0.06, zt) for (y, bw, tw_, zt) in cf]
    cabin = loft(name + '_cabin', crings, col, G, caps=True, smooth=True, uv=False)
    mdc = cabin.modifiers.new('Sub', 'SUBSURF')
    mdc.levels = 2
    mdc.render_levels = 2
    bake(cabin)
    parts.append(cabin)

    # roof panel (paint) following the roof line
    roof_rings = [cab_ring(y, wdt, wdt, roof - 0.085, zt)
                  for (y, wdt, zt) in ((rf + 0.02, thw + 0.020, roof + 0.030),
                                       ((rf + rr) * 0.5, thw + 0.024, roof + 0.046),
                                       (rr - 0.02, thw + 0.020, roof + 0.030))]
    roofp = loft(name + '_roofpanel', roof_rings, col, P, caps=True, smooth=True, uv=False)
    mdr = roofp.modifiers.new('Sub', 'SUBSURF')
    mdr.levels = 2
    mdr.render_levels = 2
    bake(roofp)
    parts.append(roofp)

    def cab_w(y):
        """(base half-width, top half-width, z_top) of the greenhouse at depth y."""
        if y <= cf[0][0]:
            return cf[0][1], cf[0][2], cf[0][3]
        if y >= cf[-1][0]:
            return cf[-1][1], cf[-1][2], cf[-1][3]
        for i in range(len(cf) - 1):
            y0, y1 = cf[i][0], cf[i + 1][0]
            if y0 <= y <= y1:
                u = (y - y0) / max(1e-5, y1 - y0)
                return (lerp(cf[i][1], cf[i + 1][1], u), lerp(cf[i][2], cf[i + 1][2], u),
                        lerp(cf[i][3], cf[i + 1][3], u))
        return chw, thw, roof

    def side_x(y, z):
        bw, tw_, zt = cab_w(y)
        t = clampf((z - (belt - 0.06)) / max(0.05, zt - (belt - 0.06)), 0, 1.0)
        # trapezoid: widen holds bw up to 75 % of the height, then tapers to tw at the roof
        k = clampf((t - 0.72) / 0.26, 0, 1.0)
        return (bw + (tw_ - bw) * (k * k * (3 - 2 * k))) - 0.004

    for sx in (-1, 1):
        # A pillar (windshield edge)
        yA0, yA1 = ws + 0.11, rf + 0.03
        a0 = (sx * side_x(yA0, belt + 0.10), yA0, belt + 0.10)
        zA1 = cab_w(yA1)[2] - 0.065
        a1 = (sx * side_x(yA1, zA1), yA1, zA1)
        am = ((a0[0] + a1[0]) * 0.5 + sx * 0.012, (yA0 + yA1) * 0.5, (a0[2] + a1[2]) * 0.5 + 0.012)
        parts.append(tube(name + '_Ap', [a0, am, a1], [0.032, 0.030, 0.026], col, P, segs=8))
        # C pillar (rear window edge)
        yC0, yC1 = rr - 0.03, rw - 0.11
        zC0 = cab_w(yC0)[2] - 0.065
        c0 = (sx * side_x(yC0, zC0), yC0, zC0)
        c1 = (sx * side_x(yC1, belt + 0.10), yC1, belt + 0.10)
        cm = ((c0[0] + c1[0]) * 0.5 + sx * 0.012, (yC0 + yC1) * 0.5, (c0[2] + c1[2]) * 0.5 + 0.01)
        parts.append(tube(name + '_Cp', [c0, cm, c1], [0.030, 0.034, 0.036], col, P, segs=8))
        # B pillar (satin black, between the doors)
        yb = (rf + rr) * 0.5 + 0.02
        bw_, tw_, zt_ = cab_w(yb)
        b0 = (sx * side_x(yb, belt + 0.05), yb, belt + 0.05)
        b1 = (sx * side_x(yb, zt_ - 0.065), yb, zt_ - 0.065)
        parts.append(tube(name + '_Bp', [b0, ((b0[0] + b1[0]) * 0.5 + sx * 0.004, yb + 0.02, (b0[2] + b1[2]) * 0.5), b1],
                          [0.036, 0.036, 0.036], col, trim_mat(), segs=8))
        # beltline chrome strip along the window base
        pts = []
        for yy in (ws + 0.14, rf, (rf + rr) * 0.5, rr, rw - 0.14):
            pts.append((sx * (cab_w(yy)[0] + 0.014), yy, belt + 0.012))
        parts.append(tube(name + '_belt', pts, 0.012, col, chrome_mat(), segs=6))

    # ------------------------------------------------------------------ wheels
    wr_place = []
    for sy in (-1, 1):
        for sx in (-1, 1):
            yw = sy * wb * 0.5
            xw = sx * (hw - 0.100)
            wparts = _wheel(col, '%s_w%d%d' % (name, sy + 1, sx + 1), wr, 0.215 if kind != 'van' else 0.235,
                            dict(rubber=rubber_mat(), rim=rim_mat(dark_rim), trim=trim_mat()))
            rot = (0, pi / 2, 0) if sx > 0 else (0, -pi / 2, 0)
            for o in wparts:
                o.location = (0, 0, 0)
                o.rotation_euler = rot
                o.location = (xw, yw, wr)
                parts.append(o)
            # dark wheel well liner
            well = cyl('%s_well%d%d' % (name, sy + 1, sx + 1), wr * 1.14, 0.30, (sx * (hw - 0.36), yw, wr * 1.0),
                       col, trim_mat(), segs=20, rot=(0, pi / 2, 0), caps=True)
            parts.append(well)
            wr_place.append((xw, yw))

    # ------------------------------------------------------------------ front end
    fy = -hl
    def hwide(y):
        return hw * clampf(0.74 + (hl - abs(y)) / 0.72 * 0.26, 0.74, 1.0)
    parts.append(box(name + '_grille', (W * 0.40, 0.06, 0.135), (0, fy + 0.085, nose - 0.07), col, trim_mat(), bevel=0.02))
    parts.append(box(name + '_grillebar', (W * 0.42, 0.035, 0.020), (0, fy + 0.062, nose - 0.01), col, chrome_mat()))
    for sx in (-1, 1):
        parts.append(sphere(name + '_head', 0.098, (sx * hwide(fy + 0.19) * 0.64, fy + 0.155, nose - 0.035), col, head_mat(lights_on),
                            segs=20, rings=10, scale=(1.28, 0.50, 0.56)))
        parts.append(box(name + '_ind', (0.11, 0.05, 0.045), (sx * hwide(fy + 0.21) * 0.88, fy + 0.18, nose - 0.085), col, indicator_mat()))
    parts.append(box(name + '_fbumper', (W * 0.82, 0.10, 0.12), (0, fy + 0.10, 0.36), col, trim_mat(), bevel=0.025))
    parts.append(box(name + '_plate_f', (0.42, 0.02, 0.095), (0, fy + 0.045, 0.44), col, plate_mat()))

    # ------------------------------------------------------------------ rear end
    ry = hl
    for sx in (-1, 1):
        parts.append(box(name + '_tail', (0.36, 0.06, 0.105), (sx * hwide(ry - 0.19) * 0.62, ry - 0.17, belt - 0.25), col,
                         tail_mat(lights_on), bevel=0.022))
    parts.append(box(name + '_rbumper', (W * 0.82, 0.10, 0.13), (0, ry - 0.10, 0.37), col, trim_mat(), bevel=0.025))
    parts.append(box(name + '_plate_r', (0.42, 0.02, 0.095), (0, ry - 0.045, 0.50), col, plate_mat()))

    # ------------------------------------------------------------------ mirrors, handles, trim
    for sx in (-1, 1):
        parts.append(box(name + '_mirror', (0.17, 0.085, 0.075), (sx * (chw + 0.075), ws + 0.025, belt + 0.07),
                         col, P, bevel=0.022, bseg=2))
        parts.append(box(name + '_mirrorg', (0.13, 0.012, 0.05), (sx * (chw + 0.08), ws - 0.02, belt + 0.07),
                         col, G))
        for hy in ((rf + rr) * 0.5 - 0.55, (rf + rr) * 0.5 + 0.55):
            parts.append(box(name + '_handle', (0.022, 0.15, 0.028), (sx * (hw + 0.004), hy, belt - 0.105),
                             col, chrome_mat() if rng.chance(0.6) else trim_mat(), bevel=0.006))
        # lower side skirt shadow line
        parts.append(box(name + '_skirt', (0.035, wb * 0.72, 0.075), (sx * (hw - 0.01), 0.0, 0.245), col, trim_mat()))

    # wipers (thin strips on the windshield)
    if kind != 'van' or True:
        parts.append(box(name + '_wiper', (0.60, 0.02, 0.02), (-0.12, ws + 0.16, belt + 0.045), col, trim_mat(),
                         rot=(radians(-22), 0, radians(4))))

    # ------------------------------------------------------------------ interior silhouettes
    I = interior_mat()
    for sx in (-1, 1):
        parts.append(box(name + '_seat', (0.48, 0.50, 0.62), (sx * 0.36, (rf + rr) * 0.5 - 0.12, belt - 0.10), col, I,
                         bevel=0.06, bseg=1))
    parts.append(box(name + '_bench', (1.25, 0.48, 0.55), (0, rr - 0.18, belt - 0.14), col, I, bevel=0.06, bseg=1))
    parts.append(box(name + '_dash', (1.25, 0.34, 0.20), (0, ws + 0.28, belt - 0.02), col, I, bevel=0.04, bseg=1))
    parts.append(torus(name + '_steer', 0.155, 0.02, col, I, segs=20, tsegs=6, loc=(0.36, ws + 0.20, belt + 0.07),
                       rot=(radians(62), 0, 0)))

    # ------------------------------------------------------------------ extras
    if taxi:
        parts.append(box(name + '_taxisign', (0.56, 0.17, 0.115), (0, (rf + rr) * 0.5, roof + 0.10), col,
                         cmat('taxisign', lambda: simple('CAR_TAXISIGN', '#E8C36A', rough=0.4, emit='#FFC24A',
                                                         emit_strength=1.6)), bevel=0.03, bseg=2))
        parts.append(box(name + '_taxibar', (W * 0.86, 0.02, 0.07), (0, ws + 0.35, belt - 0.085), col, trim_mat()))
    if roof_rails:
        for sx in (-1, 1):
            parts.append(tube(name + '_rail', [(sx * thw * 0.72, rf + 0.10, roof + 0.06), (sx * thw * 0.74, (rf + rr) * 0.5, roof + 0.075),
                                               (sx * thw * 0.72, rr - 0.12, roof + 0.04)], 0.020, col, trim_mat(), segs=6))
    if antenna:
        parts.append(tube(name + '_ant', [(thw * 0.55, rr - 0.25, roof), (thw * 0.60, rr - 0.32, roof + 0.42)],
                          0.007, col, trim_mat(), segs=5))
    if hatch_open and kind in ('hatch', 'sedan', 'suv', 'van'):
        # trunk / tailgate ajar: a paint slab lifted above the rear deck
        hp = box(name + '_trunk', (W * 0.72, 0.045, 0.50), (0, ry - 0.16, belt - 0.08), col, P,
                 rot=(radians(-38), 0, 0), bevel=0.02)
        parts.append(hp)

    # ------------------------------------------------------------------ bake, join, place
    for o in parts:
        if o.modifiers:
            bake(o)
    car = join(parts, name)
    car.location = loc
    car.rotation_euler = (0, 0, rot_z)
    return car


def clampf(x, a, b):
    return a if x < a else (b if x > b else x)

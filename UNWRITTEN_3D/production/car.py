"""UNWRITTEN 3D — procedural parked cars (crisp body, glazed cabin, detailed wheels).

    make_car(col, 'car_sedan_sand', kind='sedan', paint='#A8895A', seed=1)

Four body styles: 'sedan', 'hatch', 'suv', 'van'.  `street_cars.py` stays the film background
traffic builder; this module builds the refined reusable parked cars of the catalogue.

Features:
  - body: crisp rounded-rectangle loft (low stance, squared tail, closed caps), wheel arches
    cut by boolean, dark arch trims following the side surface, subtle shoulder crease;
  - cabin: glass loft with a crowned roof, painted roof cap, flush A/B/C pillar bands,
    tailgate spoiler and rear wiper on the hatch and SUV, painted cargo side + rear doors on
    the van;
  - wheels: large tyres, alloy rim with lip, twin spokes, hub, cap, brake disc + caliper;
  - front/rear: dark lamp bezels with chrome brow, main lens + chrome DRL + amber corner,
    recessed fog lamps, chrome-framed grille with slats, body-colour bumper + dark lip,
    segmented tail lamps, plate frames with characters, exhaust, van vertical tail lamps
    and rear step bumper.
Car local frame: +Y = front of the car, origin on the ground at the centre.
After building, every part is joined into one mesh object.
"""
import bpy
import bmesh
import os
import sys
from math import pi, sin, cos, radians, atan2, sqrt
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import srgb, simple, loft, lathe, box, cyl, sphere, torus, tube, join, bake, lerp, clamp

KINDS = {
    #          L     W    wb    wr    ww    zbot  belt  nose  tdrop  ws     rf     rr     rw    roof  cw    top    panel
    'sedan': dict(L=4.64, W=1.82, wb=2.72, wr=0.335, ww=0.235, zbot=0.190, belt=0.94, nose_z=0.72, tdrop=0.075,
                  ws=-0.76, rf=-0.22, rr=0.78, rw=1.50, roof=1.43, cw=0.93, top=0.86, panel=False),
    'hatch': dict(L=4.02, W=1.76, wb=2.56, wr=0.325, ww=0.225, zbot=0.195, belt=0.95, nose_z=0.76, tdrop=0.040,
                  ws=-0.46, rf=0.02, rr=1.34, rw=1.87, roof=1.50, cw=0.93, top=0.87, panel=False),
    'suv':   dict(L=4.72, W=1.90, wb=2.78, wr=0.380, ww=0.255, zbot=0.255, belt=1.09, nose_z=0.88, tdrop=0.055,
                  ws=-0.82, rf=-0.24, rr=1.32, rw=2.00, roof=1.74, cw=0.95, top=0.88, panel=False),
    'van':   dict(L=5.05, W=1.98, wb=3.05, wr=0.355, ww=0.245, zbot=0.235, belt=1.12, nose_z=0.90, tdrop=0.030,
                  ws=-1.42, rf=-0.98, rr=2.30, rw=2.47, roof=2.03, cw=0.97, top=0.95, panel=True),
}

_MC = {}


def cmat(key, maker):
    if key not in _MC:
        _MC[key] = maker()
    return _MC[key]


def paint_mat(hexcol, dust=0.35, metal=0.55):
    key = ('paint', hexcol, round(dust, 2), round(metal, 2))
    if key not in _MC:
        rough = 0.20 + 0.22 * dust
        _MC[key] = simple('PAINT_%s_%d' % (hexcol.strip('#'), int(dust * 100)), hexcol, rough=rough,
                          metal=metal, coat=0.68 * (1.0 - 0.45 * dust), coat_rough=0.045, spec=0.5,
                          noise_rough=0.03, noise_scale=20.0)
    return _MC[key]


def glass_mat():
    return cmat('glass', lambda: simple('CAR_GLASS', '#070C13', rough=0.115, spec=0.32, coat=0.0, alpha=0.965))


def rubber_mat():
    return cmat('rubber', lambda: simple('CAR_RUBBER', '#0B0B0D', rough=0.88, spec=0.20))


def trim_mat():
    return cmat('trim', lambda: simple('CAR_TRIM', '#0E1013', rough=0.55, spec=0.35))


def chrome_mat():
    return cmat('chrome', lambda: simple('CAR_CHROME', '#C8CCD0', rough=0.12, metal=1.0))


def rim_mat(dark=False):
    if dark:
        return cmat('rim_dark', lambda: simple('CAR_RIM_DARK', '#30343A', rough=0.34, metal=0.62))
    return cmat('rim', lambda: simple('CAR_RIM', '#8C929A', rough=0.34, metal=0.62))


def interior_mat():
    return cmat('interior', lambda: simple('CAR_INTERIOR', '#0D0F12', rough=0.82, spec=0.28))


def head_mat():
    return cmat('head', lambda: simple('CAR_HEAD', '#9FAAB6', rough=0.07, metal=0.70, coat=0.55,
                                       emit='#FFF0D6', emit_strength=0.05))


def tail_mat():
    return cmat('tail', lambda: simple('CAR_TAIL', '#A30F0B', rough=0.09, metal=0.22, coat=0.7,
                                       emit='#D41708', emit_strength=0.30))


def amber_mat():
    return cmat('amber', lambda: simple('CAR_AMBER', '#DA7E12', rough=0.16, emit='#FF8A10', emit_strength=0.30))


def reverse_mat():
    return cmat('reverse', lambda: simple('CAR_REVERSE', '#D9DDE0', rough=0.13, metal=0.25, coat=0.3,
                                          emit='#FFFFFF', emit_strength=0.04))


def plate_mat():
    return cmat('plate', lambda: simple('CAR_PLATE', '#E4E1D8', rough=0.45))


def brake_mat():
    return cmat('brake', lambda: simple('CAR_BRAKE', '#1D2025', rough=0.72, metal=0.25))


def caliper_mat():
    return cmat('caliper', lambda: simple('CAR_CALIPER', '#8A2A1A', rough=0.42, metal=0.30))


# ---------------------------------------------------------------------------------------
# small mesh helpers
# ---------------------------------------------------------------------------------------
def _mesh(name, verts, faces, col, mat, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.materials.append(mat)
    me.update()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def _rrect(w, zb, zt, rb=0.065, rt=0.085, tumble=0.05, ns=4):
    """Closed rounded-rectangle section in XZ: flat bottom, slightly tucked sides, flat top."""
    def xs(z):
        t = (z - zb) / max(1e-4, zt - zb)
        x = w
        if t > 0.55:                       # shoulder tumblehome toward the top
            k = (t - 0.55) / 0.45
            x = w * (1.0 - tumble * (k ** 1.6))
        elif t < 0.22:                     # rocker tuck
            k = (0.22 - t) / 0.22
            x = w * (1.0 - 0.055 * k)
        return x
    xb, xt = xs(zb), xs(zt)
    brc = (xb - rb, zb + rb)
    trc = (xt - rt, zt - rt)
    ring = []
    for i in range(5):                      # bottom-right corner, -90 -> 0
        a = -pi / 2 + (pi / 2) * i / 4
        ring.append((brc[0] + rb * cos(a), brc[1] + rb * sin(a)))
    for i in range(1, ns):                  # right side, up
        z = (zb + rb) + (zt - rt - (zb + rb)) * i / ns
        ring.append((xs(z), z))
    for i in range(5):                      # top-right corner, 0 -> 90
        a = (pi / 2) * i / 4
        ring.append((trc[0] + rt * cos(a), trc[1] + rt * sin(a)))
    for t in (0.25, 0.5, 0.75):             # top edge, right -> left
        ring.append((xt - rt - 2 * (xt - rt) * t, zt))
    for i in range(5):                      # top-left corner, 90 -> 180
        a = pi / 2 + (pi / 2) * i / 4
        ring.append((-trc[0] + rt * cos(a), trc[1] + rt * sin(a)))
    for i in range(ns - 1, 0, -1):          # left side, down
        z = (zb + rb) + (zt - rt - (zb + rb)) * i / ns
        ring.append((-xs(z), z))
    for i in range(5):                      # bottom-left corner, 180 -> 270
        a = pi + (pi / 2) * i / 4
        ring.append((-brc[0] + rb * cos(a), brc[1] + rb * sin(a)))
    for t in (0.75, 0.5, 0.25):             # bottom edge, left -> right
        ring.append((-(xb - rb) + 2 * (xb - rb) * t, zb))
    return ring


def _cab_ring(bw, tw, belt, zt, r=0.050, ns=5, skirt=0.07):
    """Closed rounded-trapezoid section of the greenhouse in XZ."""
    pts = [(bw * 0.96, belt - skirt)]
    for i in range(ns + 1):
        t = i / ns
        pts.append((bw + (tw - bw) * t, belt + (zt - r - belt) * t))
    for i in range(1, 5):
        a = (pi / 2) * i / 4
        pts.append((tw - r + r * cos(a), zt - r + r * sin(a)))
    for t in (1.0 / 3.0, 2.0 / 3.0):
        pts.append(((tw - r) * (1.0 - 2.0 * t), zt))
    for i in range(1, 5):
        a = pi / 2 + (pi / 2) * i / 4
        pts.append((-tw + r + r * cos(a), zt - r + r * sin(a)))
    for i in range(ns, 0, -1):
        t = i / ns
        pts.append((-(bw + (tw - bw) * t), belt + (zt - r - belt) * t))
    pts.append((-bw * 0.96, belt - skirt))
    return pts


def _wheel(col, name, r, w, dark=False):
    """Wheel around Z, rim face toward +Z (rotate when placing)."""
    rim = rim_mat(dark)
    trim = trim_mat()
    parts = []
    tw = w * 0.5
    # tyre: rounded shoulders, wide tread, sidewall bead
    tp = [(r * 0.58, -tw * 0.90), (r * 0.72, -tw * 0.985), (r * 0.88, -tw * 1.00), (r * 0.965, -tw * 0.93),
          (r * 1.00, -tw * 0.72), (r * 1.00, tw * 0.72), (r * 0.965, tw * 0.93), (r * 0.88, tw * 1.00),
          (r * 0.72, tw * 0.985), (r * 0.58, tw * 0.90)]
    parts.append(lathe(name + '_tyre', tp, col, rubber_mat(), segs=36, uv=False))
    # brake disc + caliper behind the spokes
    parts.append(cyl(name + '_disc', r * 0.56, 0.026, (0, 0, tw * 0.42), col, brake_mat(), segs=24))
    parts.append(box(name + '_caliper', (0.10 * r, 0.24 * r, 0.075), (r * 0.34, r * 0.16, tw * 0.55), col,
                     caliper_mat(), bevel=0.010, bseg=1))
    # rim barrel + polished outer lip
    parts.append(lathe(name + '_barrel', [(r * 0.60, tw * 0.20), (r * 0.60, tw * 0.72), (r * 0.63, tw * 0.83),
                                          (r * 0.67, tw * 0.885), (r * 0.72, tw * 0.90), (r * 0.72, tw * 0.84)],
                       col, rim, segs=32, uv=False))
    # 5 twin spokes
    for k in range(5):
        a = 2 * pi * k / 5 + 0.18
        for off in (-0.155, 0.155):
            aa = a + off
            sp = box(name + '_spoke', (r * 0.56, 0.036, 0.022), (0, 0, 0), col, rim, rot=(0, 0, aa), bevel=0.007, bseg=1)
            sp.location = (cos(aa) * r * 0.385, sin(aa) * r * 0.385, tw * 0.845)
            parts.append(sp)
    # hub + dark centre cap
    parts.append(cyl(name + '_hub', r * 0.175, 0.044, (0, 0, tw * 0.858), col, rim, segs=20))
    parts.append(cyl(name + '_cap', r * 0.072, 0.022, (0, 0, tw * 0.888), col, trim, segs=16))
    return parts


def _plate(parts, col, name, x, y, z, w, h, facing, pm, fm):
    """Licence plate: dark frame + light plate + six dark character blocks. facing=-1 front, +1 rear."""
    parts.append(box(name + '_frame', (w + 0.034, 0.020, h + 0.028), (x, y - facing * 0.004, z), col, fm,
                     bevel=0.006, bseg=1))
    parts.append(box(name + '_plate', (w, 0.022, h), (x, y, z), col, pm, bevel=0.005, bseg=1))
    pitch = w / 7.6
    for i in range(6):
        cx = x + (i - 2.5) * pitch
        parts.append(box(name + '_ch', (w * 0.062, 0.006, h * 0.46), (cx, y + facing * 0.012, z), col, trim_mat()))


# ---------------------------------------------------------------------------------------
# main builder
# ---------------------------------------------------------------------------------------
def make_car(col, name, kind='sedan', paint='#A8895A', loc=(0, 0, 0), rot_z=0.0, seed=0,
             dust=0.25, dark_rim=False, roof_rails=False):
    K = KINDS[kind]
    L, W, wb = K['L'], K['W'], K['wb']
    hw, hl = W * 0.5, L * 0.5
    wr, ww = K['wr'], K['ww']
    zbot, belt, nz, tdrop = K['zbot'], K['belt'], K['nose_z'], K['tdrop']
    ws, rf, rr, rw, roof = K['ws'], K['rf'], K['rr'], K['rw'], K['roof']
    cw, top, are_panel = K['cw'], K['top'], K['panel']
    tz = belt - tdrop
    P = paint_mat(paint, dust=dust)
    G = glass_mat()
    TR = trim_mat()
    CH = chrome_mat()
    I = interior_mat()
    HL = head_mat()
    TL = tail_mat()
    AM = amber_mat()
    RV = reverse_mat()
    PL = plate_mat()
    parts = []

    # ------------------------------------------------------------------ lower body
    def hood_z(y):
        # body top from nose to cowl
        if y <= ws - 0.07:
            u = clamp((y - (-hl)) / max(1e-4, (ws - 0.07) - (-hl)), 0.0, 1.0)
            return lerp(nz, belt - 0.02, u ** 1.35)
        return belt
    y_deck0 = rw + 0.10
    y_deck1 = hl - 0.16

    def deck_z(y):
        if y <= y_deck0:
            return belt
        u = clamp((y - y_deck0) / max(1e-4, y_deck1 - y_deck0), 0.0, 1.0)
        return lerp(belt, tz, u ** 1.15)

    stations = []
    # nose block
    stations += [(-hl, 0.90, zbot + 0.055, nz), (-hl + 0.045, 0.955, zbot + 0.032, nz + 0.018),
                 (-hl + 0.16, 0.99, zbot + 0.012, nz + 0.030)]
    # hood
    for f in (0.32, 0.58, 0.80):
        y = lerp(-hl + 0.16, ws - 0.07, f)
        stations.append((y, 1.0, zbot, hood_z(y) + 0.030 * (1 - f)))
    stations.append((ws - 0.07, 1.0, zbot, belt - 0.022))
    stations.append((ws + 0.10, 1.0, zbot, belt))
    stations.append(((rf + rr) * 0.5, 1.0, zbot, belt))
    stations.append((rw - 0.10, 1.0, zbot, belt))
    if are_panel:
        # van: flat cargo box — the body top stays at belt height up to the tail
        stations.append((hl - 0.12, 1.0, zbot, belt))
        stations += [(hl - 0.045, 0.975, zbot + 0.018, belt - 0.014), (hl, 0.955, zbot + 0.030, belt - 0.045)]
    else:
        stations.append((y_deck0, 1.0, zbot, belt - 0.006))
        # deck / tail — squared tail
        for f in (0.35, 0.68):
            y = lerp(y_deck0, y_deck1, f)
            stations.append((y, 1.0, zbot, deck_z(y) + 0.010 * (1 - f)))
        stations += [(y_deck1, 0.995, zbot + 0.008, tz + 0.015), (hl - 0.050, 0.975, zbot + 0.018, tz + 0.008),
                     (hl, 0.955, zbot + 0.030, tz - 0.020)]
    stations.sort(key=lambda s: s[0])

    rings = []
    for (y, wf, zb, zt) in stations:
        rings.append([(x, y, z) for (x, z) in _rrect(hw * wf, zb, zt, rb=0.065, rt=0.085)])
    body = loft(name + '_body', rings, col, P, caps=True, smooth=True, uv=False)

    # wheel arch boolean cuts (radius 1.17 x wheel radius)
    ar = wr * 1.17
    cutters = []
    for sy in (-1, 1):
        for sx in (-1, 1):
            c = cyl(name + '_cut', ar, 0.56, (sx * (hw - 0.10), sy * wb * 0.5, wr),
                    col, None, segs=32, rot=(0, pi / 2, 0), caps=True)
            cutters.append(c)
    cutter = join(cutters, name + '_arches')
    bm_ = body.modifiers.new('Arch', 'BOOLEAN')
    bm_.operation = 'DIFFERENCE'
    bm_.object = cutter
    bm_.solver = 'EXACT'
    bake(body)
    bpy.data.objects.remove(cutter, do_unlink=True)
    me = body.data
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    try:
        me.set_sharp_from_angle(angle=radians(46))
    except Exception:
        pass
    me.update()
    parts.append(body)

    def body_x(z):
        """Half-width of the body side surface at height z (stations with wf = 1)."""
        t = clamp((z - zbot) / max(1e-4, belt - zbot), 0.0, 1.0)
        if t > 0.55:
            k = (t - 0.55) / 0.45
            return hw * (1.0 - 0.05 * (k ** 1.6))
        if t < 0.22:
            k = (0.22 - t) / 0.22
            return hw * (1.0 - 0.055 * k)
        return hw

    # ------------------------------------------------------------------ greenhouse
    def cab_at(y):
        """(bw, tw, zt) of the greenhouse section at depth y."""
        ys = [s[0] for s in cab_st]
        if y <= ys[0]:
            s = cab_st[0]
            return s[1], s[2], s[3]
        if y >= ys[-1]:
            s = cab_st[-1]
            return s[1], s[2], s[3]
        for i in range(len(cab_st) - 1):
            a, b = cab_st[i], cab_st[i + 1]
            if a[0] <= y <= b[0]:
                u = (y - a[0]) / max(1e-5, b[0] - a[0])
                return lerp(a[1], b[1], u), lerp(a[2], b[2], u), lerp(a[3], b[3], u)
        s = cab_st[-1]
        return s[1], s[2], s[3]

    base_w = hw * cw
    slanted_rear = (rw - rr) > 0.35
    end_bf = 0.86 if slanted_rear else 0.975
    rcrown = 0.016 if are_panel else 0.030
    cab_st = []
    cab_st.append((ws, base_w * 0.86, base_w * 0.86 * top, belt + 0.02))
    for f, zf, bf in ((0.10, 0.13, 0.93), (0.42, 0.58, 0.985), (0.80, 0.90, 1.0)):
        y = lerp(ws, rf, f)
        z = lerp(belt + 0.02, roof, zf)
        bw = base_w * bf
        cab_st.append((y, bw, bw * top, z))
    cab_st.append((rf, base_w, base_w * top, roof))
    for f in (0.28, 0.50, 0.72):           # crowned roof
        y = lerp(rf, rr, f)
        cab_st.append((y, base_w, base_w * top, roof + rcrown * (sin(pi * f) ** 0.9)))
    cab_st.append((rr, base_w, base_w * top, roof))
    if are_panel:
        # van: box cargo — roof stays at the top up to the rear doors
        for f in (0.35, 0.70):
            y = lerp(rr, rw, f)
            bw = base_w * lerp(1.0, end_bf, f)
            cab_st.append((y, bw, bw * top, roof + rcrown * 0.05 * (1.0 - f)))
        cab_st.append((rw, base_w * end_bf, base_w * end_bf * top, roof))
    else:
        for f in (0.35, 0.70):
            y = lerp(rr, rw, f)
            z = lerp(roof, belt + 0.02, f ** 1.15)
            bw = base_w * lerp(1.0, end_bf, f)
            cab_st.append((y, bw, bw * top, z))
        cab_st.append((rw, base_w * end_bf, base_w * end_bf * top, belt + 0.02))
    cab_st.sort(key=lambda s: s[0])

    crings = [[(x, s[0], z) for (x, z) in _cab_ring(s[1], s[2], belt, s[3])] for s in cab_st]
    cabin = loft(name + '_cabin', crings, col, G, caps=True, smooth=True, uv=False)
    parts.append(cabin)

    def surf_x(y, z):
        """Cabin side x at (y, z) (radius already included near the roof)."""
        bw, tw, zt = cab_at(y)
        r = 0.050
        if z >= zt - r:
            return tw - r + sqrt(max(0.0, r * r - (z - (zt - r)) ** 2))
        t = clamp((z - belt) / max(1e-4, zt - r - belt), 0.0, 1.0)
        return bw + (tw - bw) * t

    # roof cap (painted) — follows the crowned roof with a small outward offset
    def roof_rings():
        ys = [rf - 0.05, lerp(rf, rr, 0.25), (rf + rr) * 0.5, lerp(rf, rr, 0.75), rr + 0.05]
        if are_panel:
            ys.append(rw + 0.035)
        out = []
        cnt = 13
        for y in ys:
            bw, tw, zt = cab_at(y)
            r = 0.050
            ro = r + 0.006
            pts = []
            pts.append((-(tw - r) - ro, zt - r - 0.015))            # left side start
            for i in range(1, 4):                                   # left arc angles 180 -> 90
                a = pi - (pi / 2) * i / 3
                pts.append((-(tw - r) + ro * cos(a), zt - r + ro * sin(a)))
            for t in (0.25, 0.5, 0.75):                             # top flat, left -> right
                pts.append((-(tw - r) * (1 - 2 * t), zt + ro))
            for i in range(1, 4):                                   # right arc 90 -> 0
                a = pi / 2 - (pi / 2) * i / 3
                pts.append(((tw - r) + ro * cos(a), zt - r + ro * sin(a)))
            pts.append(((tw - r) + ro, zt - r - 0.015))            # right side end
            pts.append((tw * 0.66, zt - 0.110))                    # inner bottom right
            pts.append((-tw * 0.66, zt - 0.110))                   # inner bottom left
            assert len(pts) == cnt, len(pts)
            out.append([(x, y, z) for (x, z) in pts])
        return out

    roofp = loft(name + '_roof', roof_rings(), col, P, caps=True, smooth=True, uv=False)
    # dark headliner: the underside of the roof slab is seen through the windshield/rear glass
    roofp.data.materials.append(I)
    for poly in roofp.data.polygons:
        n = poly.normal
        c = poly.center
        # painted only on the outer top skin; underside + both end caps become dark headliner
        if n.z < -0.30 or (abs(n.y) > 0.45 and (c.y < rf or c.y > rr)):
            poly.material_index = 1
    parts.append(roofp)

    # pillar / trim bands flush on the cabin surface
    def band(tag, sx, quad, mat, thick=0.028, out=0.007):
        vo = [Vector((sx * (surf_x(y, z) + out), y, z)) for (y, z) in quad]
        vi = [Vector((sx * (surf_x(y, z) + out - thick), y, z)) for (y, z) in quad]
        verts = vo + vi
        faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        parts.append(_mesh(name + '_' + tag, verts, faces, col, mat, smooth=False))

    def cband(tag, sx, y0, y1, z0, z1, mat, thick=0.030, out=0.010, ny=10, nz=3):
        """Painted/trim panel that follows the curved cabin surface (grid, not one flat quad)."""
        grid_o, grid_i = [], []
        for iz in range(nz + 1):
            z = lerp(z0, z1, iz / nz)
            ro, ri = [], []
            for iy in range(ny + 1):
                y = lerp(y0, y1, iy / ny)
                x = surf_x(y, z)
                ro.append(Vector((sx * (x + out), y, z)))
                ri.append(Vector((sx * (x + out - thick), y, z)))
            grid_o.append(ro)
            grid_i.append(ri)
        verts = [v for row in grid_o for v in row] + [v for row in grid_i for v in row]
        n = (ny + 1) * (nz + 1)
        def oi(ix, iy):
            return ix * (ny + 1) + iy
        faces = []
        for ix in range(nz):
            for iy in range(ny):
                faces.append((oi(ix, iy), oi(ix, iy + 1), oi(ix + 1, iy + 1), oi(ix + 1, iy)))
                faces.append((n + oi(ix, iy), n + oi(ix + 1, iy), n + oi(ix + 1, iy + 1), n + oi(ix, iy + 1)))
        for ix in range(nz):                       # top + bottom edges
            faces.append((oi(ix + 1, 0), oi(ix, 0), n + oi(ix, 0), n + oi(ix + 1, 0)))
            faces.append((oi(ix, ny), oi(ix + 1, ny), n + oi(ix + 1, ny), n + oi(ix, ny)))
        for iy in range(ny):                       # front + rear edges
            faces.append((oi(0, iy), oi(0, iy + 1), n + oi(0, iy + 1), n + oi(0, iy)))
            faces.append((oi(nz, iy + 1), oi(nz, iy), n + oi(nz, iy), n + oi(nz, iy + 1)))
        parts.append(_mesh(name + '_' + tag, verts, faces, col, mat, smooth=True))

    # door layout: B pillar + rear door seam ahead of the rear wheel arch
    if are_panel:
        yb = rf - 0.02                       # van: front-door window ends at the B pillar
        seam_rear = None
    else:
        yb = rf + 0.34 * (rr - rf)
        seam_rear = min(rw - 0.20, wb * 0.5 - ar - 0.06)
    belt_z = belt + 0.02
    # A pillar
    ay0, ay1 = ws + 0.04, rf + 0.02
    az0, az1 = belt_z, roof - 0.03
    aq = [(ay0, az0), (ay0 + 0.10, az0), (ay1 + 0.085, az1), (ay1, az1)]
    # B pillar
    bq = [(yb - 0.042, belt_z), (yb + 0.042, belt_z), (yb + 0.042, roof - 0.045), (yb - 0.042, roof - 0.045)]
    # C pillar (front edge = rear window edge)
    if slanted_rear:
        cy0, cy1 = rw - 0.11, rr + 0.02
        cq = [(cy0, belt_z), (rw - 0.005, belt_z), (rr + 0.13, roof - 0.03), (cy1, roof - 0.03)]
    else:
        cq = None
    for sx in (-1, 1):
        band('Ap', sx, aq, P, thick=0.030, out=0.008)
        band('Bp', sx, bq, TR if not are_panel else P, thick=0.028, out=0.008)
        if cq:
            band('Cp', sx, cq, P, thick=0.030, out=0.008)
        if are_panel:
            # painted cargo side: covers all glass behind the B pillar
            cband('pSide', sx, yb + 0.050, rw - 0.005, belt_z, roof - 0.030, P, thick=0.036, out=0.012, ny=10, nz=3)
            # sliding-door outline on the cargo panel (two dark seams) + handle on the body side
            for ys_ in (rf + 0.52, rr - 0.16):
                cband('sdseam', sx, ys_, ys_ + 0.018, belt_z + 0.012, roof - 0.055, TR, thick=0.020, out=0.017,
                      ny=1, nz=4)
            cband('sdraw', sx, rf + 0.54, rr - 0.18, roof - 0.082, roof - 0.064, TR, thick=0.020, out=0.017, ny=6, nz=1)
        # belt strip (chrome on the sedan, dark on the other bodies)
        bmat = CH if kind == 'sedan' else TR
        sq = [(ay0 + 0.10, belt + 0.004), (rw - 0.07 if (not are_panel) else yb + 0.050, belt + 0.004),
              (rw - 0.07 if (not are_panel) else yb + 0.050, belt + 0.030), (ay0 + 0.10, belt + 0.030)]
        band('belt', sx, sq, bmat, thick=0.022, out=0.009)

    if are_panel:
        # van rear doors: painted panel on the rear face + seams + handles + hinges
        def face_quad(y, xz, thick=0.030):
            pts = [(x, y, z) for (x, z) in xz]
            back = [(x, y - thick, z) for (x, z) in xz]
            verts = pts + back
            faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
            parts.append(_mesh(name + '_rface', verts, faces, col, P, smooth=False))
        bw_r, tw_r, zt_r = cab_at(rw)
        face_quad(rw + 0.012, [(-(bw_r - 0.03), belt + 0.02), ((bw_r - 0.03), belt + 0.02),
                               ((tw_r - 0.035), roof - 0.035), (-(tw_r - 0.035), roof - 0.035)])
        parts.append(box(name + '_rseam', (0.012, 0.012, (roof - 0.035) - (belt + 0.03)),
                         (0, rw + 0.014, (roof - 0.035 + belt + 0.03) * 0.5), col, TR))
        for sx in (-1, 1):
            parts.append(box(name + '_rh', (0.16, 0.030, 0.035), (sx * 0.36, rw + 0.032, belt + 0.34), col, TR, bevel=0.008))
            for hz in (belt + 0.24, roof - 0.24):
                parts.append(box(name + '_rhg', (0.040, 0.035, 0.075), (sx * (bw_r - 0.10), rw + 0.026, hz), col, TR, bevel=0.008))

    # ------------------------------------------------------------------ wheels + wells
    for sy in (-1, 1):
        for sx in (-1, 1):
            yw = sy * wb * 0.5
            xw = sx * (hw - ww * 0.5 - 0.010)
            wparts = _wheel(col, '%s_w%d%d' % (name, sy + 1, sx + 1), wr, ww, dark=dark_rim)
            rot = (0, pi / 2, 0) if sx > 0 else (0, -pi / 2, 0)
            Mw = Matrix.Translation((xw, yw, wr)) @ Matrix.Rotation(rot[1], 4, 'Y')
            for o in wparts:
                o.matrix_basis = Mw @ o.matrix_basis
                parts.append(o)
            # liner disc: centre raised so its radius never dips below the ground plane (z = 0)
            well = cyl('%s_well%d%d' % (name, sy + 1, sx + 1), wr * 1.145, 0.36, (sx * (hw - 0.26), yw, wr * 1.145),
                       col, TR, segs=28, rot=(0, pi / 2, 0), caps=True)
            parts.append(well)
            # dark wheel-arch trim following the body side surface around the arch
            arc = []
            for i in range(15):
                a = pi * i / 14
                yy = yw + cos(a) * (ar + 0.006)
                zz = wr + sin(a) * (ar + 0.006)
                arc.append((sx * (body_x(zz) + 0.006), yy, zz))
            parts.append(tube(name + '_atrim', arc, 0.032 if kind == 'suv' else 0.024, col, TR, segs=8))

    # ------------------------------------------------------------------ front face
    fy = -hl
    nw = hw * 0.90
    bump_top = nz - 0.32
    bump_bot = zbot + 0.045
    bh = max(0.06, bump_top - bump_bot)
    # body-colour bumper bar + dark lower lip
    parts.append(box(name + '_fbumper', (W * 0.915, 0.17, bh), (0, fy + 0.050, (bump_top + bump_bot) * 0.5), col, P,
                     bevel=0.030, bseg=2, smooth=False))
    parts.append(box(name + '_flip', (W * 0.875, 0.16, 0.070), (0, fy + 0.050, bump_bot - 0.020), col, TR,
                     bevel=0.020, bseg=2))
    # grille: chrome surround + dark mesh + 3 chrome slats
    gw, gh = nw * 0.80, 0.125
    gz = nz - 0.225
    parts.append(box(name + '_gsurr', (gw + 0.045, 0.060, gh + 0.042), (0, fy + 0.030, gz), col, CH, bevel=0.020, bseg=2))
    parts.append(box(name + '_grille', (gw, 0.062, gh), (0, fy + 0.022, gz), col, TR, bevel=0.014, bseg=2))
    for dz in (-0.036, 0.0, 0.036):
        parts.append(box(name + '_gslat', (gw * 0.94, 0.024, 0.011), (0, fy - 0.010, gz + dz), col, CH, bevel=0.003, bseg=1))
    # headlights: dark bezel + chrome brow + clear lens + chrome DRL + amber corner + recessed fog
    hz = nz - 0.090
    bc = min(gw * 0.5 + 0.045 + 0.190, nw - 0.195)
    fz = bump_bot - 0.020
    for sx in (-1, 1):
        cx = sx * bc
        parts.append(box(name + '_hbezel', (0.380, 0.060, 0.130), (cx, fy + 0.012, hz), col, TR, bevel=0.024, bseg=2))
        parts.append(box(name + '_hbrow', (0.350, 0.026, 0.012), (cx, fy - 0.016, hz + 0.050), col, CH, bevel=0.004, bseg=1))
        parts.append(box(name + '_head', (0.205, 0.046, 0.082), (cx + sx * 0.002, fy - 0.006, hz), col, HL,
                         bevel=0.024, bseg=3))
        parts.append(box(name + '_hdrl', (0.058, 0.040, 0.066), (cx - sx * 0.145, fy - 0.004, hz), col, CH,
                         bevel=0.014, bseg=2))
        parts.append(box(name + '_hamb', (0.046, 0.038, 0.086), (cx + sx * 0.150, fy - 0.002, hz), col, AM,
                         bevel=0.012, bseg=1))
        # round fog lamp recessed in the dark lower lip
        fx = sx * (gw * 0.5 + 0.145)
        parts.append(cyl(name + '_fogb', 0.052, 0.050, (fx, fy - 0.018, fz), col, TR, segs=18, rot=(pi / 2, 0, 0)))
        parts.append(cyl(name + '_fog', 0.030, 0.030, (fx, fy - 0.038, fz), col, HL, segs=16, rot=(pi / 2, 0, 0)))
    # lower intake + front plate on the bumper
    parts.append(box(name + '_intake', (W * 0.36, 0.050, 0.046), (0, fy - 0.026, fz), col, TR, bevel=0.010, bseg=2))
    _plate(parts, col, name + '_pf', 0, fy - 0.040, bump_bot + bh * 0.52 + 0.004, 0.43, 0.095, -1, PL, TR)

    # ------------------------------------------------------------------ rear face
    ry = hl
    tzl = tz - 0.095
    if are_panel:
        # van: vertical tail-lamp clusters at the corners of the tail panel
        for sx in (-1, 1):
            cx = sx * (hw * 0.795)
            parts.append(box(name + '_vbezel', (0.115, 0.060, 0.400), (cx, ry - 0.004, belt - 0.300), col, TR,
                             bevel=0.022, bseg=2))
            parts.append(box(name + '_vtail', (0.085, 0.056, 0.260), (cx, ry + 0.012, belt - 0.235), col, TL,
                             bevel=0.020, bseg=2))
            parts.append(box(name + '_vamber', (0.085, 0.050, 0.050), (cx, ry + 0.014, belt - 0.395), col, AM,
                             bevel=0.014, bseg=1))
            parts.append(box(name + '_vrev', (0.085, 0.050, 0.055), (cx, ry + 0.014, belt - 0.465), col, RV,
                             bevel=0.014, bseg=1))
        # rear step bumper: dark step + body-colour upper bar
        parts.append(box(name + '_rbumper', (W * 0.925, 0.100, 0.080), (0, ry + 0.022, zbot + 0.128), col, P,
                         bevel=0.020, bseg=2))
        parts.append(box(name + '_rstep', (W * 0.900, 0.165, 0.050), (0, ry + 0.050, zbot + 0.065), col, TR,
                         bevel=0.014, bseg=2))
        # plate on the left rear door
        _plate(parts, col, name + '_pr', -0.30, rw + 0.018, belt + 0.14, 0.40, 0.092, 1, PL, TR)
        # exhaust tip under the step
        parts.append(cyl(name + '_exh', 0.028, 0.13, (0.48 * hw, ry - 0.02, zbot + 0.012), col, CH, segs=16,
                         rot=(pi / 2, 0, 0)))
    else:
        parts.append(box(name + '_rbumper', (W * 0.915, 0.17, 0.150), (0, ry - 0.060, zbot + 0.120), col, P,
                         bevel=0.030, bseg=2, smooth=False))
        parts.append(box(name + '_rlip', (W * 0.86, 0.15, 0.060), (0, ry - 0.050, zbot + 0.020), col, TR,
                         bevel=0.018, bseg=2))
        for sx in (-1, 1):
            cx = sx * 0.585 * hw
            parts.append(box(name + '_tbezel', (0.400, 0.060, 0.125), (cx, ry - 0.010, tzl), col, TR,
                             bevel=0.024, bseg=2))
            parts.append(box(name + '_trev', (0.060, 0.052, 0.070), (cx - sx * 0.135, ry + 0.004, tzl), col, RV,
                             bevel=0.014, bseg=2))
            parts.append(box(name + '_tail', (0.185, 0.056, 0.088), (cx + sx * 0.005, ry + 0.004, tzl), col, TL,
                             bevel=0.024, bseg=3))
            parts.append(box(name + '_tamb', (0.050, 0.050, 0.088), (cx + sx * 0.150, ry + 0.004, tzl), col, AM,
                             bevel=0.012, bseg=1))
            parts.append(box(name + '_tref', (0.080, 0.040, 0.032), (sx * 0.62 * hw, ry + 0.006, zbot + 0.170), col, TL,
                             bevel=0.010, bseg=1))
        # chrome garnish between the lamps + plate below
        parts.append(box(name + '_rbtrim', (W * 0.30, 0.026, 0.022), (0, ry + 0.010, tzl), col, CH, bevel=0.005, bseg=1))
        _plate(parts, col, name + '_pr', 0, ry + 0.022, tzl - 0.145, 0.43, 0.095, 1, PL, TR)
        # exhaust tip
        parts.append(cyl(name + '_exh', 0.032, 0.16, (0.46 * hw, ry - 0.02, zbot + 0.030), col, CH, segs=16,
                         rot=(pi / 2, 0, 0)))

    # ------------------------------------------------------------------ tailgate extras (hatch / SUV)
    if kind in ('hatch', 'suv'):
        bw_s, tw_s, zt_s = cab_at(rr)
        parts.append(box(name + '_spoiler', (tw_s * 1.86, 0.17, 0.045), (0, rr + 0.055, roof + 0.010), col, P,
                         bevel=0.018, bseg=2, rot=(radians(-7), 0, 0)))
        y_a, z_a = lerp(rr, rw, 0.58), lerp(roof, belt + 0.02, 0.58 ** 1.15)
        y_b, z_b = lerp(rr, rw, 0.86), lerp(roof, belt + 0.02, 0.86 ** 1.15)
        dy, dz = y_b - y_a, z_b - z_a
        nrm = Vector((0.0, -dz, dy)).normalized()
        mid = Vector((0.0, (y_a + y_b) * 0.5, (z_a + z_b) * 0.5)) + nrm * 0.020
        ang = atan2(-nrm.y, nrm.z)
        parts.append(box(name + '_rblade', (0.30, 0.020, 0.022), (-0.05, mid.y, mid.z), col, TR, bevel=0.006, bseg=1,
                         rot=(ang, 0, 0)))
        parts.append(cyl(name + '_rwip', 0.022, 0.030, (-0.05, mid.y, mid.z), col, TR, segs=12, rot=(ang + pi / 2, 0, 0)))

    # ------------------------------------------------------------------ sides: mirrors, seams, handles, trims
    for sx in (-1, 1):
        # door mirror at the base of the A pillar, on the door skin
        my = ws + 0.16
        mx = body_x(belt - 0.01)
        parts.append(box(name + '_marm', (0.085, 0.050, 0.036), (sx * (mx + 0.028), my + 0.01, belt + 0.046), col, TR,
                         bevel=0.010, bseg=1))
        parts.append(box(name + '_mirror', (0.165, 0.088, 0.095), (sx * (mx + 0.098), my, belt + 0.060), col, P,
                         bevel=0.032, bseg=3, smooth=False))
        parts.append(box(name + '_mglass', (0.132, 0.012, 0.070), (sx * (mx + 0.098), my + 0.044, belt + 0.062),
                         col, CH, bevel=0.004, bseg=1))

        # door seams following the body side (no floating fins)
        def strip(tag, yc, z0, z1, mat, width=0.013, out=0.003, thick=0.006, nz=6):
            rows = []
            for iz in range(nz + 1):
                z = lerp(z0, z1, iz / nz)
                xo = body_x(z) + out
                xi = xo - thick
                rows.append([(sx * xo, yc - width * 0.5, z), (sx * xo, yc + width * 0.5, z),
                             (sx * xi, yc + width * 0.5, z), (sx * xi, yc - width * 0.5, z)])
            verts = [v for r in rows for v in r]
            faces = []
            for i in range(nz):
                a, b = i * 4, (i + 1) * 4
                for k in range(4):
                    faces.append((a + k, a + (k + 1) % 4, b + (k + 1) % 4, b + k))
            faces.append((0, 1, 2, 3))
            e = nz * 4
            faces.append((e + 3, e + 2, e + 1, e))
            parts.append(_mesh(name + '_' + tag, verts, faces, col, mat, smooth=False))

        if are_panel:
            seams = [ws - 0.04, rf - 0.06]
        else:
            seams = [ws - 0.04, yb, seam_rear]
        for ysm in seams:
            strip('seam', ysm, zbot + 0.070, belt - 0.045, TR)

        # handles near the rear edge of each door, seated on the body skin
        if are_panel:
            hy = [(rf - 0.26, belt - 0.115), (rf + 0.42, belt - 0.115)]
        else:
            hy = [(yb - 0.19, belt - 0.105), (seam_rear - 0.19, belt - 0.105)]
        for (yh, zh) in hy:
            parts.append(box(name + '_handle', (0.026, 0.155, 0.032), (sx * (body_x(zh) + 0.008), yh, zh),
                             col, CH if kind == 'sedan' else TR, bevel=0.008, bseg=1))

        # subtle painted shoulder crease along the doors
        zc = belt - 0.14
        yc0, yc1 = ws + 0.10, min(rw - 0.12, yb + (0 if are_panel else 1e9))
        if are_panel:
            yc1 = yb + 0.02
        parts.append(box(name + '_line', (0.008, yc1 - yc0, 0.020), (sx * (body_x(zc) + 0.002), (yc0 + yc1) * 0.5, zc),
                         col, P, bevel=0.003, bseg=1))

        # side skirt between the wheels
        sl = max(0.4, (wb - 2 * wr * 1.52))
        zs = zbot + 0.014
        parts.append(box(name + '_skirt', (0.036, sl, 0.070), (sx * (body_x(zs) + 0.004), 0.0, zs), col, TR,
                         bevel=0.012, bseg=1))
        if are_panel:
            # sliding-door handle on the body shoulder
            zhd = belt - 0.135
            parts.append(box(name + '_sdh', (0.026, 0.160, 0.034), (sx * (body_x(zhd) + 0.008), rf + 0.72, zhd),
                             col, TR, bevel=0.008, bseg=1))

    # fuel cap on the left rear quarter, on the body skin
    zfuel = belt - 0.26
    parts.append(cyl(name + '_fuel', 0.055, 0.010, (-(body_x(zfuel) + 0.001), rw - 0.34, zfuel), col, TR, segs=20,
                     rot=(0, pi / 2, 0)))

    # ------------------------------------------------------------------ roof extras
    if roof_rails:
        bw_m, tw_m, zt_m = cab_at((rf + rr) * 0.5)
        for sx in (-1, 1):
            xr = sx * tw_m * 0.80
            parts.append(tube(name + '_rail', [(xr, rf + 0.10, roof + 0.040), (xr, rf + 0.18, roof + 0.095),
                                               (xr, rr - 0.18, roof + 0.095), (xr, rr - 0.10, roof + 0.040)],
                              0.020, col, TR, segs=8))
            for yf in (rf + 0.16, rr - 0.16):
                parts.append(box(name + '_railf', (0.040, 0.10, 0.055), (xr, yf, roof + 0.048), col, TR, bevel=0.010, bseg=1))
    if kind in ('sedan', 'hatch'):
        bw_m, tw_m, zt_m = cab_at(rr - 0.12)
        parts.append(tube(name + '_ant', [(tw_m * 0.55, rr - 0.14, roof + 0.020), (tw_m * 0.58, rr - 0.22, roof + 0.36)],
                          0.007, col, TR, segs=5))

    # ------------------------------------------------------------------ windshield wipers
    wdy, wdz = (rf - ws), (roof - (belt + 0.02))
    wn = Vector((0.0, -wdz, wdy)).normalized()
    wang = atan2(-wn.y, wn.z)
    y_w = lerp(ws, rf, 0.24)
    z_w = cab_at(y_w)[2]
    for sx in (-1, 1):
        c = Vector((sx * 0.30, y_w, z_w + 0.004)) + wn * 0.012
        parts.append(box(name + '_wiper', (0.40, 0.016, 0.014), (c.x, c.y, c.z), col, TR, bevel=0.004, bseg=1,
                         rot=(wang, 0, sx * radians(-6))))

    # ------------------------------------------------------------------ interior silhouettes
    ym = (rf + rr) * 0.5
    for sx in (-1, 1):
        parts.append(box(name + '_seat', (0.44, 0.46, 0.44), (sx * 0.34, ym - 0.12, belt - 0.03), col, I, bevel=0.06, bseg=1))
        parts.append(box(name + '_hrest', (0.22, 0.12, 0.17), (sx * 0.34, ym - 0.26, belt + 0.20), col, I, bevel=0.05, bseg=1))
    parts.append(box(name + '_bench', (1.16, 0.44, 0.36), (0, rr - 0.22 if slanted_rear else rw - 0.55, belt - 0.08), col, I,
                     bevel=0.06, bseg=1))
    parts.append(box(name + '_dash', (1.16, 0.30, 0.13), (0, ws + 0.30, belt - 0.005), col, I, bevel=0.04, bseg=1))
    # dark cabin floor plate over the painted body deck (seen through the glass)
    parts.append(box(name + '_floor', (base_w * 1.86, rw - ws - 0.25, 0.03), (0, (ws + rw) * 0.5 + 0.025, belt + 0.004),
                     col, I))
    parts.append(torus(name + '_steer', 0.135, 0.018, col, I, segs=20, tsegs=6, loc=(0.34, ws + 0.16, belt + 0.085),
                       rot=(radians(68), 0, 0)))

    # ------------------------------------------------------------------ join + place
    for o in parts:
        if o.modifiers:
            bake(o)
    car = join(parts, name)
    car.location = loc
    car.rotation_euler = (0, 0, rot_z)
    return car

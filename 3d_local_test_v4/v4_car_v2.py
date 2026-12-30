"""UNWRITTEN V4.2 — procedural parked cars, rebuilt (crisp body, glazed cabin, detailed wheels).

    make_car(col, 'car_sedan_sand_v2', kind='sedan', paint='#A8895A', seed=1)

Rebuild of v4_car (kept untouched for the V4 film).  Changes that fix the v1 previews:
  - body: crisp rounded-rectangle loft, no global subsurf, wheel arches cut by boolean;
  - cabin: glass loft + painted roof cap + flush A/B/C pillar bands on the surface
    (no floating tubes, no separate roof slab);
  - wheels: proper alloy rims (lip, 10 spokes, hub, brake disc) — grey metal, not white lumps;
  - front/rear: grille with chrome slats, real lens clusters, bumpers, plate, exhaust.
Car local frame: +Y = front of the car, origin on the ground at the centre.
After building, every part is joined into one mesh object.
"""
import bpy
import bmesh
import os
import sys
from math import pi, sin, cos, radians, sqrt
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4_core import srgb, simple, loft, lathe, box, cyl, sphere, torus, tube, join, bake, lerp, clamp

KINDS = {
    #          L     W    wb    wr    ww    zbot  belt  nose  tdrop  ws     rf     rr     rw    roof  cw    top   doors panel
    'sedan': dict(L=4.62, W=1.82, wb=2.72, wr=0.325, ww=0.225, zbot=0.205, belt=0.94, nose_z=0.70, tdrop=0.085,
                  ws=-0.74, rf=-0.26, rr=0.82, rw=1.50, roof=1.42, cw=0.90, top=0.80, doors=2, panel=False),
    'hatch': dict(L=4.02, W=1.76, wb=2.56, wr=0.315, ww=0.215, zbot=0.205, belt=0.95, nose_z=0.74, tdrop=0.045,
                  ws=-0.44, rf=0.04, rr=1.34, rw=1.87, roof=1.49, cw=0.90, top=0.81, doors=2, panel=False),
    'suv':   dict(L=4.72, W=1.90, wb=2.78, wr=0.370, ww=0.245, zbot=0.270, belt=1.09, nose_z=0.86, tdrop=0.060,
                  ws=-0.80, rf=-0.26, rr=1.34, rw=2.00, roof=1.73, cw=0.93, top=0.83, doors=2, panel=False),
    'van':   dict(L=5.05, W=1.98, wb=3.05, wr=0.345, ww=0.235, zbot=0.250, belt=1.12, nose_z=0.88, tdrop=0.030,
                  ws=-1.42, rf=-0.98, rr=2.30, rw=2.47, roof=2.03, cw=0.96, top=0.93, doors=1, panel=True),
}

_MC = {}


def cmat(key, maker):
    if key not in _MC:
        _MC[key] = maker()
    return _MC[key]


def paint_mat(hexcol, dust=0.35, metal=0.55):
    key = ('paint', hexcol, round(dust, 2), round(metal, 2))
    if key not in _MC:
        rough = 0.22 + 0.22 * dust
        _MC[key] = simple('PAINT_%s_%d' % (hexcol.strip('#'), int(dust * 100)), hexcol, rough=rough,
                          metal=metal, coat=0.55 * (1.0 - 0.5 * dust), coat_rough=0.05, spec=0.5,
                          noise_rough=0.03, noise_scale=20.0)
    return _MC[key]


def glass_mat():
    return cmat('glass', lambda: simple('CAR_GLASS', '#080D14', rough=0.065, spec=0.45, coat=0.15,
                                        coat_rough=0.045, alpha=0.90))


def rubber_mat():
    return cmat('rubber', lambda: simple('CAR_RUBBER', '#0C0C0E', rough=0.86, spec=0.22))


def trim_mat():
    return cmat('trim', lambda: simple('CAR_TRIM', '#101215', rough=0.58, spec=0.35))


def chrome_mat():
    return cmat('chrome', lambda: simple('CAR_CHROME', '#C4C8CC', rough=0.14, metal=1.0))


def rim_mat(dark=False):
    if dark:
        return cmat('rim_dark', lambda: simple('CAR_RIM_DARK', '#3C4046', rough=0.38, metal=0.55))
    return cmat('rim', lambda: simple('CAR_RIM', '#949AA2', rough=0.40, metal=0.50))


def interior_mat():
    return cmat('interior', lambda: simple('CAR_INTERIOR', '#0F1114', rough=0.80, spec=0.3))


def head_mat():
    return cmat('head', lambda: simple('CAR_HEAD', '#AAB2BA', rough=0.08, metal=0.80, coat=0.8,
                                       emit='#FFF0D6', emit_strength=0.18))


def tail_mat():
    return cmat('tail', lambda: simple('CAR_TAIL', '#9E0E0A', rough=0.10, metal=0.25, coat=0.7,
                                       emit='#D01606', emit_strength=0.35))


def amber_mat():
    return cmat('amber', lambda: simple('CAR_AMBER', '#D97E14', rough=0.18, emit='#FF8A10', emit_strength=0.35))


def plate_mat():
    return cmat('plate', lambda: simple('CAR_PLATE', '#ECE9E0', rough=0.42))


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
    tp = [(r * 0.60, -tw * 0.92), (r * 0.74, -tw * 0.98), (r * 0.90, -tw * 0.99), (r * 0.985, -tw * 0.86),
          (r * 1.0, -tw * 0.62), (r * 1.0, tw * 0.62), (r * 0.985, tw * 0.86), (r * 0.90, tw * 0.99),
          (r * 0.74, tw * 0.98), (r * 0.60, tw * 0.92)]
    parts.append(lathe(name + '_tyre', tp, col, rubber_mat(), segs=32, uv=False))
    # dark brake / inner disc behind the spokes
    parts.append(cyl(name + '_disc', r * 0.60, 0.03, (0, 0, tw * 0.50), col, cmat('brake', lambda: simple('CAR_BRAKE', '#22252A', rough=0.7, metal=0.2)), segs=24))
    # rim barrel + lip (open ring, visible from outside)
    parts.append(lathe(name + '_barrel', [(r * 0.665, tw * 0.22), (r * 0.665, tw * 0.80), (r * 0.632, tw * 0.845)],
                       col, rim, segs=28, uv=False))
    # 5 twin spokes
    for k in range(5):
        a = 2 * pi * k / 5 + 0.18
        for off in (-0.17, 0.17):
            aa = a + off
            sp = box(name + '_spoke', (r * 0.52, 0.040, 0.024), (0, 0, 0), col, rim, rot=(0, 0, aa), bevel=0.006, bseg=1)
            sp.location = (cos(aa) * r * 0.37, sin(aa) * r * 0.37, tw * 0.845)
            parts.append(sp)
    parts.append(cyl(name + '_hub', r * 0.18, 0.050, (0, 0, tw * 0.845), col, rim, segs=18))
    parts.append(cyl(name + '_cap', r * 0.075, 0.022, (0, 0, tw * 0.880), col, trim, segs=14))
    return parts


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
                 (-hl + 0.16, 0.99, zbot + 0.012, nz + 0.035)]
    # hood
    for f in (0.32, 0.58, 0.80):
        y = lerp(-hl + 0.16, ws - 0.07, f)
        stations.append((y, 1.0, zbot, hood_z(y) + 0.035 * (1 - f)))
    stations.append((ws - 0.07, 1.0, zbot, belt - 0.025))
    stations.append((ws + 0.10, 1.0, zbot, belt))
    stations.append(((rf + rr) * 0.5, 1.0, zbot, belt))
    stations.append((rw - 0.10, 1.0, zbot, belt))
    stations.append((y_deck0, 1.0, zbot, belt - 0.008))
    # deck / tail
    for f in (0.35, 0.68):
        y = lerp(y_deck0, y_deck1, f)
        stations.append((y, 1.0, zbot, deck_z(y) + 0.012 * (1 - f)))
    stations += [(y_deck1, 0.99, zbot + 0.015, tz + 0.02), (hl - 0.05, 0.955, zbot + 0.032, tz),
                 (hl, 0.90, zbot + 0.055, tz - 0.055)]
    stations.sort(key=lambda s: s[0])

    rings = []
    for (y, wf, zb, zt) in stations:
        rings.append([(x, y, z) for (x, z) in _rrect(hw * wf, zb, zt, rb=0.065, rt=0.085)])
    body = loft(name + '_body', rings, col, P, caps=True, smooth=True, uv=False)

    # wheel arch boolean cuts
    cutters = []
    for sy in (-1, 1):
        for sx in (-1, 1):
            c = cyl(name + '_cut', wr * 1.16, 0.56, (sx * (hw - 0.10), sy * wb * 0.5, wr),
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
    cab_st = []
    cab_st.append((ws, base_w * 0.86, base_w * 0.86 * top, belt + 0.02))
    for f, zf, bf in ((0.10, 0.13, 0.93), (0.42, 0.58, 0.985), (0.80, 0.90, 1.0)):
        y = lerp(ws, rf, f)
        z = lerp(belt + 0.02, roof, zf)
        bw = base_w * bf
        cab_st.append((y, bw, bw * top, z))
    cab_st.append((rf, base_w, base_w * top, roof))
    cab_st.append(((rf + rr) * 0.5, base_w, base_w * top, roof + 0.008))
    cab_st.append((rr, base_w, base_w * top, roof))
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

    # roof cap (painted) — follows the roof with a small outward offset
    def roof_rings():
        ys = [rf - 0.05, lerp(rf, rr, 0.25), (rf + rr) * 0.5, lerp(rf, rr, 0.75), rr + 0.05]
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

    yb = (rf + rr) * 0.5 + (0.02 if slanted_rear else 0.0)
    if are_panel:
        yb = rf - 0.02                       # van: front-door window ends at the B pillar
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
        # belt strip (chrome on cars, black on SUV/van)
        bmat = CH if kind in ('sedan', 'hatch') else TR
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
                               ((tw_r - 0.04), roof - 0.08), (-(tw_r - 0.04), roof - 0.08)])
        parts.append(box(name + '_rseam', (0.012, 0.012, (roof - 0.08) - (belt + 0.03)),
                         (0, rw + 0.014, (roof - 0.08 + belt + 0.03) * 0.5), col, TR))
        for sx in (-1, 1):
            parts.append(box(name + '_rh', (0.16, 0.030, 0.035), (sx * 0.24, rw + 0.032, belt + 0.16), col, TR, bevel=0.008))
            for hz in (belt + 0.22, roof - 0.24):
                parts.append(box(name + '_rhg', (0.040, 0.035, 0.075), (sx * (bw_r - 0.10), rw + 0.026, hz), col, TR, bevel=0.008))

    # ------------------------------------------------------------------ wheels + wells
    for sy in (-1, 1):
        for sx in (-1, 1):
            yw = sy * wb * 0.5
            xw = sx * (hw - ww * 0.5 - 0.012)
            wparts = _wheel(col, '%s_w%d%d' % (name, sy + 1, sx + 1), wr, ww, dark=dark_rim)
            rot = (0, pi / 2, 0) if sx > 0 else (0, -pi / 2, 0)
            Mw = Matrix.Translation((xw, yw, wr)) @ Matrix.Rotation(rot[1], 4, 'Y')
            for o in wparts:
                o.matrix_basis = Mw @ o.matrix_basis
                parts.append(o)
            # liner disc: centre raised so its radius never dips below the ground plane (z = 0)
            well = cyl('%s_well%d%d' % (name, sy + 1, sx + 1), wr * 1.14, 0.32, (sx * (hw - 0.22), yw, wr * 1.14),
                       col, TR, segs=28, rot=(0, pi / 2, 0), caps=True)
            parts.append(well)

    # ------------------------------------------------------------------ front face
    fy = -hl
    # body-colour bumper bar + dark lower lip
    bump_top = nz - 0.33
    bump_bot = zbot + 0.035
    bh = max(0.06, bump_top - bump_bot)
    parts.append(box(name + '_fbumper', (W * 0.905, 0.16, bh), (0, fy + 0.045, (bump_top + bump_bot) * 0.5), col, P,
                     bevel=0.035, bseg=2, smooth=False))
    parts.append(box(name + '_flip', (W * 0.86, 0.15, 0.075), (0, fy + 0.050, bump_bot - 0.020), col, TR,
                     bevel=0.022, bseg=2))
    # grille: chrome surround + dark mesh + 2 chrome slats
    gz = nz - 0.235
    gw, gh = W * 0.40, 0.145
    parts.append(box(name + '_gsurr', (gw + 0.05, 0.060, gh + 0.05), (0, fy + 0.030, gz), col, CH, bevel=0.022, bseg=2))
    parts.append(box(name + '_grille', (gw, 0.060, gh), (0, fy + 0.022, gz), col, TR, bevel=0.018, bseg=2))
    for dz in (-0.036, 0.0, 0.036):
        parts.append(box(name + '_gslat', (gw * 0.94, 0.022, 0.014), (0, fy - 0.012, gz + dz), col, CH, bevel=0.004, bseg=1))
    # headlights: dark bezel + lens + amber indicator
    hz = nz - 0.105
    for sx in (-1, 1):
        parts.append(box(name + '_hbezel', (0.39, 0.055, 0.135), (sx * 0.585 * hw, fy + 0.030, hz), col, TR,
                         bevel=0.030, bseg=2))
        parts.append(box(name + '_head', (0.34, 0.070, 0.105), (sx * 0.585 * hw, fy + 0.014, hz), col, HL,
                         bevel=0.032, bseg=3, rot=(0, 0, sx * radians(-5))))
        parts.append(box(name + '_hfog', (0.085, 0.060, 0.030), (sx * 0.72 * hw, fy + 0.016, hz - 0.060), col, AM,
                         bevel=0.010, bseg=1))
        # fog lamp in the lower lip
        parts.append(cyl(name + '_fog', 0.036, 0.045, (sx * 0.70 * hw, fy - 0.030, bump_bot + 0.005), col, HL,
                         segs=16, rot=(pi / 2, 0, 0)))
        parts.append(cyl(name + '_fogb', 0.050, 0.040, (sx * 0.70 * hw, fy - 0.018, bump_bot + 0.005), col, TR,
                         segs=16, rot=(pi / 2, 0, 0)))
    # lower intake
    parts.append(box(name + '_intake', (W * 0.44, 0.05, 0.060), (0, fy - 0.018, bump_bot + 0.005), col, TR, bevel=0.015, bseg=2))
    # front plate on the bumper
    parts.append(box(name + '_plate_f', (0.42, 0.022, 0.095), (0, fy - 0.038, bump_bot + bh * 0.50 + 0.015), col, PL,
                     bevel=0.008, bseg=1))

    # ------------------------------------------------------------------ rear face
    ry = hl
    tzl = tz - 0.105
    parts.append(box(name + '_rbumper', (W * 0.905, 0.16, 0.15), (0, ry - 0.060, zbot + 0.115), col, P,
                     bevel=0.035, bseg=2))
    parts.append(box(name + '_rlip', (W * 0.84, 0.14, 0.065), (0, ry - 0.050, zbot + 0.010), col, TR, bevel=0.020, bseg=2))
    for sx in (-1, 1):
        parts.append(box(name + '_tbezel', (0.39, 0.055, 0.125), (sx * 0.585 * hw, ry - 0.035, tzl), col, TR,
                         bevel=0.028, bseg=2))
        parts.append(box(name + '_tail', (0.345, 0.065, 0.095), (sx * 0.585 * hw, ry - 0.018, tzl), col, TL,
                         bevel=0.028, bseg=3))
        parts.append(box(name + '_tref', (0.10, 0.040, 0.035), (sx * 0.585 * hw, ry - 0.012, zbot + 0.185), col, TL,
                         bevel=0.010, bseg=1))
    parts.append(box(name + '_plate_r', (0.42, 0.022, 0.095), (0, ry - 0.008, tzl - 0.115), col, PL, bevel=0.008, bseg=1))
    parts.append(box(name + '_rbtrim', (W * 0.30, 0.03, 0.022), (0, ry - 0.012, tzl - 0.055), col, CH))
    # exhaust tip
    parts.append(cyl(name + '_exh', 0.028, 0.12, (0.50 * hw, ry - 0.03, zbot + 0.005), col, CH, segs=16,
                     rot=(pi / 2, 0, 0)))
    # rear wiper (hatch / SUV / van)
    if kind in ('hatch', 'suv', 'van'):
        bw_r, tw_r, zt_r = cab_at(rw)
        wy, wz = lerp(rr, rw, 0.70) + 0.035, lerp(roof, belt, 0.40)
        parts.append(box(name + '_rwiper', (0.34, 0.020, 0.020), (-0.06, wy, wz), col, TR,
                         rot=(radians(-38) if slanted_rear else 0.0, 0, 0)))

    # ------------------------------------------------------------------ sides: mirrors, seams, handles, skirt
    for sx in (-1, 1):
        # mirror housing + arm + glass
        my = ws + 0.15
        parts.append(box(name + '_marm', (0.09, 0.050, 0.036), (sx * (hw + 0.000), my + 0.01, belt + 0.040), col, TR,
                         bevel=0.010, bseg=1))
        parts.append(box(name + '_mirror', (0.170, 0.088, 0.095), (sx * (hw + 0.062), my, belt + 0.058), col, P,
                         bevel=0.034, bseg=3, smooth=False))
        parts.append(box(name + '_mglass', (0.136, 0.012, 0.070), (sx * (hw + 0.062), my - 0.046, belt + 0.060),
                         col, CH, bevel=0.004, bseg=1))
        # door seams (dark lines, 4 mm proud of the side)
        if are_panel:
            seams = [ws - 0.04, rf - 0.06]
        else:
            seams = [ws - 0.04, (rf + rr) * 0.5, rw - 0.07]
        for ysm in seams:
            zt_ = (belt - 0.045)
            zb_ = zbot + 0.075
            parts.append(box(name + '_seam', (0.007, 0.011, zt_ - zb_), (sx * (hw + 0.002), ysm, (zt_ + zb_) * 0.5),
                             col, TR))
        # handles
        if are_panel:
            hy = [(rf - 0.26, belt - 0.115), (rf + 0.42, belt - 0.115)]
        else:
            hy = [((rf + rr) * 0.5 - 0.24, belt - 0.105), (rw - 0.07 - 0.24, belt - 0.105)]
        for (yh, zh) in hy:
            parts.append(box(name + '_handle', (0.024, 0.155, 0.032), (sx * (hw + 0.012), yh, zh),
                             col, CH if kind in ('sedan',) else TR, bevel=0.008, bseg=1))
        # side skirt between the wheels
        sl = max(0.4, (wb - 2 * wr * 1.52))
        parts.append(box(name + '_skirt', (0.040, sl, 0.070), (sx * (hw - 0.028), 0.0, zbot + 0.012), col, TR,
                         bevel=0.012, bseg=1))
        if are_panel:
            # sliding-door handle on the body shoulder + lower rail strip
            parts.append(box(name + '_sdh', (0.026, 0.160, 0.034), (sx * (hw - 0.010), rf + 0.72, belt - 0.135),
                             col, TR, bevel=0.008, bseg=1))
        if kind == 'suv':
            # dark wheel-arch cladding strips over the arches (thin curved bands)
            for sy in (-1, 1):
                arc = []
                for i in range(13):
                    a = pi * i / 12
                    arc.append((sx * (hw + 0.004), sy * wb * 0.5 + cos(a) * wr * 1.33, wr * 0.95 + sin(a) * wr * 1.33))
                parts.append(tube(name + '_clad', arc, 0.030, col, TR, segs=6))
    # fuel cap
    parts.append(cyl(name + '_fuel', 0.055, 0.010, (-(hw + 0.001), rw - 0.34, belt - 0.26), col, TR, segs=20,
                     rot=(0, pi / 2, 0)))

    # ------------------------------------------------------------------ roof extras
    if roof_rails:
        bw_m, tw_m, zt_m = cab_at((rf + rr) * 0.5)
        for sx in (-1, 1):
            xr = sx * tw_m * 0.78
            parts.append(tube(name + '_rail', [(xr, rf + 0.10, roof + 0.030), (xr, rf + 0.18, roof + 0.085),
                                               (xr, rr - 0.18, roof + 0.085), (xr, rr - 0.10, roof + 0.030)],
                              0.020, col, TR, segs=8))
            for yf in (rf + 0.16, rr - 0.16):
                parts.append(box(name + '_railf', (0.040, 0.10, 0.050), (xr, yf, roof + 0.040), col, TR, bevel=0.010, bseg=1))
    if kind in ('sedan', 'hatch'):
        bw_m, tw_m, zt_m = cab_at(rr - 0.12)
        parts.append(tube(name + '_ant', [(tw_m * 0.55, rr - 0.14, roof + 0.005), (tw_m * 0.58, rr - 0.22, roof + 0.36)],
                          0.007, col, TR, segs=5))

    # ------------------------------------------------------------------ interior silhouettes
    ym = (rf + rr) * 0.5
    for sx in (-1, 1):
        parts.append(box(name + '_seat', (0.44, 0.46, 0.44), (sx * 0.34, ym - 0.12, belt - 0.03), col, I, bevel=0.06, bseg=1))
        parts.append(box(name + '_hrest', (0.22, 0.12, 0.17), (sx * 0.34, ym - 0.26, belt + 0.20), col, I, bevel=0.05, bseg=1))
    parts.append(box(name + '_bench', (1.16, 0.44, 0.42), (0, rr - 0.22 if slanted_rear else rw - 0.55, belt - 0.04), col, I,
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

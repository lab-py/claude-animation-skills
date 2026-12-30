"""UNWRITTEN 3D — core helpers: scene reset, collections, mesh builders, material builders.

All colours are authored as sRGB hex strings and converted to scene-linear.
Procedural materials use Object coordinates; environment meshes are built at world
coordinates with the object origin at (0, 0, 0) so Object == World for them.
"""
import bpy
import bmesh
import os
import random
import resource
import time
from math import pi, sin, cos, tan, atan, atan2, radians, sqrt, hypot
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'assets')
TEXDIR = os.path.join(ASSETS, 'tex')
HDRIDIR = os.path.join(ASSETS, 'hdri')
FONTDIR = os.path.join(ASSETS, 'fonts')
OUT = os.path.join(HERE, 'out')

MATS = {}
FONTS = {}
IMGS = {}

T0 = time.time()


def outpath(*parts):
    """Absolute path inside out/, creating parent directories."""
    p = os.path.join(OUT, *parts)
    d = p if not os.path.splitext(p)[1] else os.path.dirname(p)
    os.makedirs(d, exist_ok=True)
    return p


def log(*a):
    print('[3d %6.1fs]' % (time.time() - T0), *a, flush=True)


def peak_mb():
    """Peak resident memory of this process in MB."""
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0)


def srgb(hexstr, mul=1.0):
    """sRGB hex string -> linear RGB tuple."""
    if not isinstance(hexstr, str):
        return tuple(hexstr[:3])
    h = hexstr.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        c = c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
        out.append(c * mul)
    return tuple(out)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


class RNG(random.Random):
    """random.Random with a few convenience samplers."""

    def u(self, a, b):
        return self.uniform(a, b)

    def pick(self, seq):
        return seq[int(self.random() * len(seq))]

    def chance(self, p):
        return self.random() < p

    def signed(self, a):
        return self.uniform(-a, a)


def reset(seed=7):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(seed)
    MATS.clear()
    FONTS.clear()
    IMGS.clear()
    return bpy.context.scene


def get_col(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


# --------------------------------------------------------------------------------------
# meshes
# --------------------------------------------------------------------------------------

def apply_box_uv(bm, scale=1.0):
    uvl = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp in f.loops:
            c = lp.vert.co
            if az >= ax and az >= ay:
                lp[uvl].uv = (c.x * scale, c.y * scale)
            elif ax >= ay:
                lp[uvl].uv = (c.y * scale, c.z * scale)
            else:
                lp[uvl].uv = (c.x * scale, c.z * scale)


def obj_from_bm(bm, name, col, mat=None, mats=None, smooth=True, subsurf=0, loc=(0, 0, 0),
                rot=(0, 0, 0), scale=(1, 1, 1), parent=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if mats:
        for m in mats:
            me.materials.append(m)
    elif mat is not None:
        me.materials.append(mat)
    me.update()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.scale = scale
    if parent is not None:
        ob.parent = parent
    if subsurf:
        md = ob.modifiers.new('Sub', 'SUBSURF')
        md.levels = subsurf
        md.render_levels = subsurf
    return ob


def box(name, size, loc, col, mat, rot=(0, 0, 0), bevel=0.0, bseg=2, subsurf=0, uv=False,
        uv_scale=1.0, mats=None, parent=None, smooth=False):
    """Axis-aligned box of given size, centred at loc."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=bseg, profile=0.5,
                        affect='EDGES', clamp_overlap=True)
    if uv:
        bm.normal_update()
        apply_box_uv(bm, uv_scale)
    return obj_from_bm(bm, name, col, mat, mats, smooth, subsurf, loc, rot, parent=parent)


def wbox(name, x0, x1, y0, y1, z0, z1, col, mat, bevel=0.0, bseg=2, subsurf=0, uv=False,
         uv_scale=1.0, mats=None, smooth=False):
    """World-space box from bounds (keeps object origin at 0,0,0)."""
    return box(name, (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)),
               ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5), col, mat,
               bevel=bevel, bseg=bseg, subsurf=subsurf, uv=uv, uv_scale=uv_scale, mats=mats,
               smooth=smooth)


def cyl(name, r, depth, loc, col, mat, segs=24, rot=(0, 0, 0), r2=None, caps=True,
        uv=False, smooth=True, subsurf=0, parent=None, scale=(1, 1, 1), mats=None):
    """Cylinder / cone along local Z, centred at loc."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=segs, radius1=r,
                          radius2=(r if r2 is None else r2), depth=depth)
    bm.normal_update()
    if uv:
        apply_box_uv(bm)
    if smooth:
        for f in bm.faces:
            if len(f.verts) > 4:
                f.smooth = False
    ob = obj_from_bm(bm, name, col, mat, mats, smooth, subsurf, loc, rot, scale, parent)
    return ob


def sphere(name, r, loc, col, mat, segs=32, rings=16, scale=(1, 1, 1), rot=(0, 0, 0),
           subsurf=0, parent=None, uv=False):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    bm.normal_update()
    if uv:
        apply_box_uv(bm)
    return obj_from_bm(bm, name, col, mat, subsurf=subsurf, loc=loc, rot=rot, scale=scale,
                       parent=parent)


def lathe(name, profile, col, mat, segs=36, loc=(0, 0, 0), rot=(0, 0, 0), subsurf=0,
          parent=None, scale=(1, 1, 1), mats=None, smooth=True, uv=True, arc=(0.0, 2 * pi)):
    """Revolve a profile [(radius, z), ...] around Z. Open ends at r == 0 become poles."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new('UVMap') if uv else None
    a0, a1 = arc
    full = abs((a1 - a0) - 2 * pi) < 1e-6
    n = segs if full else segs + 1
    rings = []
    vinfo = {}
    # cumulative profile length for V
    vlen = [0.0]
    for i in range(1, len(profile)):
        vlen.append(vlen[-1] + hypot(profile[i][0] - profile[i - 1][0], profile[i][1] - profile[i - 1][1]))
    for k, (r, z) in enumerate(profile):
        if r <= 1e-6:
            v = bm.verts.new((0, 0, z))
            rings.append([v])
            vinfo[v] = (0.5, vlen[k])
        else:
            ring = []
            for i in range(n):
                a = a0 + (a1 - a0) * i / segs
                v = bm.verts.new((r * cos(a), r * sin(a), z))
                ring.append(v)
                vinfo[v] = (i / segs, vlen[k])
            rings.append(ring)
    for k in range(len(rings) - 1):
        ra, rb = rings[k], rings[k + 1]
        if len(ra) == 1 and len(rb) == 1:
            continue
        for i in range(segs if full else n - 1):
            j = (i + 1) % n if full else i + 1
            if len(ra) == 1:
                vs = [ra[0], rb[j], rb[i]]
            elif len(rb) == 1:
                vs = [ra[i], ra[j], rb[0]]
            else:
                vs = [ra[i], ra[j], rb[j], rb[i]]
            try:
                f = bm.faces.new(vs)
            except ValueError:
                continue
            if uvl is not None:
                for lp in f.loops:
                    u, v = vinfo[lp.vert]
                    if len(ra) == 1 or len(rb) == 1:
                        u = (i + 0.5) / segs
                    lp[uvl].uv = (u, v)
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(bm, name, col, mat, mats, smooth, subsurf, loc, rot, scale, parent)


def loft(name, rings_pts, col, mat, caps=True, subsurf=0, parent=None, loc=(0, 0, 0),
         rot=(0, 0, 0), smooth=True, mats=None, closed=True, uv=True):
    """Skin a list of point rings (each a list of (x,y,z), same count)."""
    bm = bmesh.new()
    n = len(rings_pts[0])
    vrings = [[bm.verts.new(p) for p in ring] for ring in rings_pts]
    uvl = bm.loops.layers.uv.new('UVMap') if uv else None
    for k in range(len(vrings) - 1):
        a, b = vrings[k], vrings[k + 1]
        rng = range(n if closed else n - 1)
        for i in rng:
            j = (i + 1) % n
            try:
                f = bm.faces.new([a[i], a[j], b[j], b[i]])
            except ValueError:
                continue
            if uvl is not None:
                uvs = [(i / n, k), ((i + 1) / n, k), ((i + 1) / n, k + 1), (i / n, k + 1)]
                for lp, uvc in zip(f.loops, uvs):
                    lp[uvl].uv = uvc
    if caps and closed:
        for ring, rev in ((vrings[0], True), (vrings[-1], False)):
            try:
                f = bm.faces.new(ring[::-1] if rev else ring)
            except ValueError:
                pass
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(bm, name, col, mat, mats, smooth, subsurf, loc, rot, parent=parent)


def tube(name, pts, radii, col, mat, segs=10, caps=True, smooth=True, subsurf=0, parent=None,
         loc=(0, 0, 0), rot=(0, 0, 0), uv=True):
    """Sweep a circle of varying radius along a polyline (parallel transport frames)."""
    pts = [Vector(p) for p in pts]
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * len(pts)
    tangents = []
    for i in range(len(pts)):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == len(pts) - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        tangents.append(t.normalized() if t.length > 1e-9 else Vector((0, 0, 1)))
    ref = Vector((0, 0, 1)) if abs(tangents[0].z) < 0.9 else Vector((1, 0, 0))
    nrm = (ref - tangents[0] * ref.dot(tangents[0])).normalized()
    rings = []
    for i, (p, t) in enumerate(zip(pts, tangents)):
        if i > 0:
            # parallel transport
            nrm = nrm - tangents[i - 1] * nrm.dot(tangents[i - 1])
            if nrm.length < 1e-6:
                ref = Vector((1, 0, 0)) if abs(t.z) > 0.9 else Vector((0, 0, 1))
                nrm = ref - t * ref.dot(t)
            nrm.normalize()
            nrm = nrm - t * nrm.dot(t)
            nrm.normalize()
        bn = t.cross(nrm).normalized()
        r = radii[i]
        ring = []
        for s in range(segs):
            a = 2 * pi * s / segs
            ring.append(tuple(p + (nrm * cos(a) + bn * sin(a)) * r))
        rings.append(ring)
    return loft(name, rings, col, mat, caps=caps, smooth=smooth, subsurf=subsurf, parent=parent,
                loc=loc, rot=rot, uv=uv)


def torus(name, R, r, col, mat, segs=64, tsegs=16, loc=(0, 0, 0), rot=(0, 0, 0), parent=None,
          subsurf=0, arc=None, taper=None, scale=(1, 1, 1)):
    """Torus in local XY plane. arc=(a0,a1) makes an open arc; taper(t) scales tube radius."""
    bm = bmesh.new()
    if arc is None:
        a0, a1 = 0.0, 2 * pi
        full = True
        count = segs
    else:
        a0, a1 = arc
        full = False
        count = segs + 1
    rings = []
    for i in range(count):
        t = i / segs
        a = a0 + (a1 - a0) * t
        rr = r * (taper(t) if taper else 1.0)
        cx, cy = R * cos(a), R * sin(a)
        ring = []
        for j in range(tsegs):
            b = 2 * pi * j / tsegs
            ring.append(bm.verts.new((cx + rr * cos(b) * cos(a), cy + rr * cos(b) * sin(a), rr * sin(b))))
        rings.append(ring)
    for i in range(segs):
        a = rings[i]
        b = rings[(i + 1) % count]
        for j in range(tsegs):
            k = (j + 1) % tsegs
            try:
                bm.faces.new([a[j], a[k], b[k], b[j]])
            except ValueError:
                pass
    if not full:
        for ring in (rings[0], rings[-1]):
            try:
                bm.faces.new(ring[::-1] if ring is rings[0] else ring)
            except ValueError:
                pass
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(bm, name, col, mat, smooth=True, subsurf=subsurf, loc=loc, rot=rot,
                       scale=scale, parent=parent)


def quad(name, pts, col, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    bm.faces.new(vs)
    bm.normal_update()
    return obj_from_bm(bm, name, col, mat, smooth=False, loc=loc, rot=rot, parent=parent)


def text(name, body, loc, col, mat, size=0.4, rot=(pi / 2, 0, 0), fontname='inter-tight-800.ttf',
         extrude=0.006, align_x='CENTER', align_y='CENTER', spacing=1.0, scale=(1, 1, 1),
         parent=None, bevel_depth=0.0):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = align_x
    cu.align_y = align_y
    cu.extrude = extrude
    cu.space_character = spacing
    if bevel_depth:
        cu.bevel_depth = bevel_depth
        cu.bevel_resolution = 1
    f = font(fontname)
    if f is not None:
        cu.font = f
    cu.materials.append(mat)
    ob = bpy.data.objects.new(name, cu)
    col.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.scale = scale
    if parent is not None:
        ob.parent = parent
    return ob


def font(name):
    if name not in FONTS:
        p = os.path.join(FONTDIR, name)
        f = bpy.data.fonts.load(p) if os.path.exists(p) else None
        if f is not None:
            try:
                f.pack()          # embed the TTF in the .blend (signs keep their font everywhere)
            except Exception:
                pass
        FONTS[name] = f
    return FONTS[name]


def bake(ob):
    """Apply all modifiers (fast, no operators)."""
    if not ob.modifiers:
        return ob
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    me.name = ob.name
    if old.users == 0:
        bpy.data.meshes.remove(old)
    return ob


def join(obs, name=None, col=None):
    """Join mesh objects into the first one (bmesh merge, keeps materials)."""
    obs = [o for o in obs if o is not None and o.type == 'MESH']
    if not obs:
        return None
    base = obs[0]
    if len(obs) == 1:
        if name:
            base.name = name
        return base
    bm = bmesh.new()
    mats = []
    for o in obs:
        me = o.data
        # objects merged here are unparented parts: matrix_basis is always current
        mw = o.matrix_basis.copy()
        tmp = bmesh.new()
        tmp.from_mesh(me)
        tmp.transform(mw)
        uv_src = tmp.loops.layers.uv.active
        # merge
        remap = {}
        for v in tmp.verts:
            remap[v] = bm.verts.new(v.co)
        uvd = bm.loops.layers.uv.verify()
        idx_map = {m: i for i, m in enumerate(mats)}
        for f in tmp.faces:
            m = me.materials[f.material_index] if me.materials else None
            if m not in idx_map:
                idx_map[m] = len(mats)
                mats.append(m)
            try:
                nf = bm.faces.new([remap[v] for v in f.verts])
            except ValueError:
                continue
            nf.material_index = idx_map[m]
            nf.smooth = f.smooth
            if uv_src is not None:
                for l_new, l_old in zip(nf.loops, f.loops):
                    l_new[uvd].uv = l_old[uv_src].uv
        tmp.free()
        if o != base:
            bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new(name or base.name)
    # material slots must exist before to_mesh(), otherwise face indices are clamped to 0
    for m in mats:
        if m is not None:
            me.materials.append(m)
    bm.to_mesh(me)
    bm.free()
    old = base.data
    base.data = me
    base.modifiers.clear()
    if old.users == 0:
        bpy.data.meshes.remove(old)
    base.location = (0, 0, 0)
    base.rotation_euler = (0, 0, 0)
    base.scale = (1, 1, 1)
    if name:
        base.name = name
    return base


# --------------------------------------------------------------------------------------
# image / texture helpers
# --------------------------------------------------------------------------------------

def img(path, non_color=False):
    key = (path, non_color)
    if key not in IMGS:
        im = bpy.data.images.load(path, check_existing=True)
        if non_color:
            im.colorspace_settings.name = 'Non-Color'
        IMGS[key] = im
    return IMGS[key]


# --------------------------------------------------------------------------------------
# node helpers
# --------------------------------------------------------------------------------------

def _set(node, key, value):
    if key in node.inputs:
        node.inputs[key].default_value = value
        return True
    return False


def _nt(mat):
    nt = mat.node_tree
    nt.nodes.clear()
    return nt


def _newmat(name):
    m = bpy.data.materials.get(name)
    if m is not None:
        MATS[name] = m
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    MATS[name] = m
    return m


def _out(nt):
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    o.location = (600, 0)
    return o


def _principled(nt, loc=(300, 0)):
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    p.location = loc
    return p


def _noise(nt, vec, scale, detail=2.0, rough=0.5, distortion=0.0, loc=(-400, 0)):
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.location = loc
    n.noise_dimensions = '3D'
    _set(n, 'Scale', scale)
    _set(n, 'Detail', detail)
    _set(n, 'Roughness', rough)
    _set(n, 'Distortion', distortion)
    if vec is not None:
        nt.links.new(vec, n.inputs['Vector'])
    return n


def _ramp(nt, fac, p0, p1, c0=(0, 0, 0, 1), c1=(1, 1, 1, 1), loc=(-200, 0)):
    r = nt.nodes.new('ShaderNodeValToRGB')
    r.location = loc
    r.color_ramp.elements[0].position = p0
    r.color_ramp.elements[0].color = c0
    r.color_ramp.elements[1].position = p1
    r.color_ramp.elements[1].color = c1
    if fac is not None:
        nt.links.new(fac, r.inputs['Fac'])
    return r


def _maprange(nt, val, fmin, fmax, tmin=0.0, tmax=1.0, clamp=True, interp='LINEAR', loc=(-200, 0)):
    m = nt.nodes.new('ShaderNodeMapRange')
    m.location = loc
    m.clamp = clamp
    m.interpolation_type = interp
    _set(m, 'From Min', fmin)
    _set(m, 'From Max', fmax)
    _set(m, 'To Min', tmin)
    _set(m, 'To Max', tmax)
    if val is not None:
        nt.links.new(val, m.inputs['Value'])
    return m


def _math(nt, op, a=None, b=None, c=None, clamp=False, loc=(-200, -150)):
    m = nt.nodes.new('ShaderNodeMath')
    m.location = loc
    m.operation = op
    m.use_clamp = clamp
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        else:
            nt.links.new(v, m.inputs[i])
    return m


def _mixrgb(nt, fac, c1=None, c2=None, blend='MIX', loc=(0, 100)):
    m = nt.nodes.new('ShaderNodeMixRGB')
    m.location = loc
    m.blend_type = blend
    if isinstance(fac, (int, float)):
        m.inputs['Fac'].default_value = fac
    elif fac is not None:
        nt.links.new(fac, m.inputs['Fac'])
    for key, v in (('Color1', c1), ('Color2', c2)):
        if v is None:
            continue
        if isinstance(v, (tuple, list)):
            m.inputs[key].default_value = (*v[:3], 1.0)
        else:
            nt.links.new(v, m.inputs[key])
    return m


def _bump(nt, height, strength=0.3, distance=0.01, normal=None, loc=(100, -250)):
    b = nt.nodes.new('ShaderNodeBump')
    b.location = loc
    _set(b, 'Strength', strength)
    _set(b, 'Distance', distance)
    if height is not None:
        nt.links.new(height, b.inputs['Height'])
    if normal is not None:
        nt.links.new(normal, b.inputs['Normal'])
    return b


def _texcoord(nt, loc=(-900, 0)):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    tc.location = loc
    return tc


def _mapping(nt, vec, scale=(1, 1, 1), loc=(-700, 0)):
    m = nt.nodes.new('ShaderNodeMapping')
    m.location = loc
    _set(m, 'Scale', scale)
    if vec is not None:
        nt.links.new(vec, m.inputs['Vector'])
    return m


def _finish_pbsdf(nt, p, out):
    nt.links.new(p.outputs[0], out.inputs['Surface'])
    return p


# --------------------------------------------------------------------------------------
# material builders
# --------------------------------------------------------------------------------------

def simple(name, base, rough=0.5, metal=0.0, spec=0.5, emit=None, emit_strength=0.0, coat=0.0,
           coat_rough=0.04, transmission=0.0, ior=1.45, alpha=1.0, sheen=0.0, sss=0.0,
           bump=0.0, bump_scale=60.0, noise_rough=0.0, noise_scale=8.0, aniso=0.0, scat=0.0):
    """Plain Principled material with optional micro-bump / roughness variation."""
    m = _newmat(name)
    nt = _nt(m)
    out = _out(nt)
    p = _principled(nt)
    _finish_pbsdf(nt, p, out)
    base = srgb(base) if isinstance(base, str) else tuple(base)
    _set(p, 'Base Color', (*base[:3], 1.0))
    _set(p, 'Roughness', rough)
    _set(p, 'Metallic', metal)
    _set(p, 'Specular IOR Level', spec)
    _set(p, 'IOR', ior)
    _set(p, 'Coat Weight', coat)
    _set(p, 'Coat Roughness', coat_rough)
    _set(p, 'Transmission Weight', transmission)
    _set(p, 'Alpha', alpha)
    _set(p, 'Sheen Weight', sheen)
    _set(p, 'Anisotropic', aniso)
    if sss:
        _set(p, 'Subsurface Weight', sss)
        _set(p, 'Subsurface Radius', (0.6, 0.3, 0.15))
        _set(p, 'Subsurface Scale', 0.05)
    if emit is not None and emit_strength > 0:
        e = srgb(emit) if isinstance(emit, str) else tuple(emit)
        _set(p, 'Emission Color', (*e[:3], 1.0))
        _set(p, 'Emission Strength', emit_strength)
    if bump > 0 or noise_rough > 0:
        tc = _texcoord(nt)
        n = _noise(nt, tc.outputs['Object'], bump_scale if bump > 0 else noise_scale, 2.0, 0.55)
        if bump > 0:
            b = _bump(nt, n.outputs['Fac'], strength=bump, distance=0.002)
            nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
        if noise_rough > 0:
            mr = _maprange(nt, n.outputs['Fac'], 0.3, 0.7, rough - noise_rough, rough + noise_rough)
            nt.links.new(mr.outputs['Result'], p.inputs['Roughness'])
    return m


def textured(name, tex, tint=(1.0, 1.0, 1.0), uv_scale=0.25, nstr=0.6, rough_mul=1.0, rough_add=0.0,
             var=0.0, var_scale=1.2, dirt=0.0, dirt_h=1.0, dirt_col=(0.06, 0.055, 0.05),
             coat=0.0, coat_rough=0.06, metal=0.0, micro=0.0, micro_scale=90.0, micro_dist=0.002,
             rotation=0.0, sat=1.0, bright=1.0):
    """PBR texture set (polyhaven *_diff / *_nor / *_arm) with tint, macro variation,
    optional ground dirt gradient (world Z) and micro bump. Expects box-projected UVs
    (uv_scale = texture tiles per metre)."""
    m = _newmat(name)
    nt = _nt(m)
    out = _out(nt)
    p = _principled(nt)
    _finish_pbsdf(nt, p, out)
    tc = _texcoord(nt)
    mp = _mapping(nt, tc.outputs['UV'], (uv_scale, uv_scale, 1.0))
    mp.inputs['Rotation'].default_value = (0.0, 0.0, rotation)
    d = nt.nodes.new('ShaderNodeTexImage')
    d.image = img(os.path.join(TEXDIR, tex + '_diff.jpg'))
    d.location = (-450, 250)
    n = nt.nodes.new('ShaderNodeTexImage')
    n.image = img(os.path.join(TEXDIR, tex + '_nor.jpg'), True)
    n.location = (-450, -50)
    a = nt.nodes.new('ShaderNodeTexImage')
    a.image = img(os.path.join(TEXDIR, tex + '_arm.jpg'), True)
    a.location = (-450, -350)
    for t in (d, n, a):
        nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
    # base colour: diff -> tint multiply -> saturation -> macro variation
    col_out = d.outputs['Color']
    tinted = _mixrgb(nt, 1.0, col_out, tint, 'MULTIPLY', (-150, 250))
    col_out = tinted.outputs['Color']
    if sat != 1.0:
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.location = (0, 260)
        _set(hs, 'Saturation', sat)
        nt.links.new(col_out, hs.inputs['Color'])
        col_out = hs.outputs['Color']
    if bright != 1.0:
        hs2 = nt.nodes.new('ShaderNodeHueSaturation')
        hs2.location = (80, 260)
        _set(hs2, 'Value', bright)
        nt.links.new(col_out, hs2.inputs['Color'])
        col_out = hs2.outputs['Color']
    if var > 0:
        vn = _noise(nt, tc.outputs['Object'], var_scale, 4.0, 0.55, loc=(-450, 600))
        vr = _maprange(nt, vn.outputs['Fac'], 0.34, 0.66, 1.0 - var, 1.0 + var, loc=(-250, 600))
        vm = _mixrgb(nt, 1.0, col_out, vr.outputs['Result'], 'MULTIPLY', (0, 420))
        col_out = vm.outputs['Color']
    if dirt > 0:
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        sep.location = (-650, 800)
        nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])
        g = _maprange(nt, sep.outputs['Z'], 0.0, dirt_h, 1.0, 0.0, True, 'SMOOTHSTEP', (-450, 800))
        dn = _noise(nt, tc.outputs['Object'], 1.6, 5.0, 0.6, loc=(-450, 980))
        dm = _math(nt, 'MULTIPLY', g.outputs['Result'], dn.outputs['Fac'], loc=(-250, 880))
        df = _math(nt, 'MULTIPLY', dm.outputs[0], dirt, True, loc=(-100, 880))
        dc = _mixrgb(nt, df.outputs[0], col_out, dirt_col, 'MIX', (60, 520))
        col_out = dc.outputs['Color']
    nt.links.new(col_out, p.inputs['Base Color'])
    # roughness: ARM.G * mul + add
    sep2 = nt.nodes.new('ShaderNodeSeparateColor')
    sep2.location = (-150, -350)
    nt.links.new(a.outputs['Color'], sep2.inputs['Color'])
    rr = _math(nt, 'MULTIPLY', sep2.outputs['Green'], rough_mul, loc=(20, -350))
    ra = _math(nt, 'ADD', rr.outputs[0], rough_add, loc=(160, -350))
    if coat > 0:
        ra.use_clamp = True
    nt.links.new(ra.outputs[0], p.inputs['Roughness'])
    _set(p, 'Metallic', metal)
    _set(p, 'Coat Weight', coat)
    _set(p, 'Coat Roughness', coat_rough)
    # normal
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nm.location = (150, -100)
    _set(nm, 'Strength', nstr)
    nt.links.new(n.outputs['Color'], nm.inputs['Color'])
    nrm_out = nm.outputs['Normal']
    if micro > 0:
        mn = _noise(nt, tc.outputs['Object'], micro_scale, 2.0, 0.6, loc=(-150, -650))
        mb = _bump(nt, mn.outputs['Fac'], strength=micro, distance=micro_dist, normal=nm.outputs['Normal'], loc=(320, -350))
        nrm_out = mb.outputs['Normal']
    nt.links.new(nrm_out, p.inputs['Normal'])
    return m


def emissive(name, color, strength=1.0, base=None, rough=0.6):
    """Pure emission shader material (signs, windows, glow cores)."""
    m = _newmat(name)
    nt = _nt(m)
    out = _out(nt)
    e = nt.nodes.new('ShaderNodeEmission')
    e.location = (250, 0)
    c = srgb(color) if isinstance(color, str) else tuple(color)
    _set(e, 'Color', (*c[:3], 1.0))
    _set(e, 'Strength', strength)
    nt.links.new(e.outputs[0], out.inputs['Surface'])
    return m

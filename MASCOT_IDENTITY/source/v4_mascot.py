"""UNWRITTEN V4 — THE GUIDE, refined mascot (reusable, procedural, no arms/legs/human anatomy).

Concept
-------
The obsidian pebble (the dot of the question mark) is now a polished dark-ceramic orb
with a thin brushed-metal + ember orbital arc.  Two ivory porcelain eyes are set in
slim sculpted sockets; iris and pupil are drawn procedurally inside one glossy
clear-coated eyeball, so catchlights and reflections run continuously across the eye.

Everything is procedural (bmesh + shader nodes, no external textures).
Units are metres, +Z up, the face looks toward -Y.  The performance and the camera
dolly are analytic functions of time (Catmull-Rom keys + smooth envelopes); one linear
key per frame is written, so curves are smooth by construction and deterministic.

Reusable asset
--------------
    import v4_mascot
    rig = v4_mascot.build_guide(col, loc=(0.40, 8.0, 1.86))
    v4_mascot.animate_guide(rig, fps=24, dur=7.0)

Rig
---
GUIDE_ROOT (position, yaw; spot G_POOL)
└─ GUIDE_BODY (pitch, roll)
   ├─ G_SHELL + inlays + side seams + keel + lens + G_GLOW
   ├─ G_EYE_R / G_EYE_L (socket collar + gold rim, tilted outward)
   │   ├─ G_GAZE_R / G_GAZE_L  (rotation = gaze, ball+iris+pupil)
   │   ├─ G_LIDU_R / G_LIDU_L  (upper lid)
   │   └─ G_LIDL_R / G_LIDL_L  (lower lid)
   └─ G_RING_TILT → G_RING_SPIN → metal band + ember rail + gold collars
                  → G_SAT_SPIN  → 2 gold pearls
"""
import bpy
import bmesh
import os
import sys
from math import pi, sin, cos, exp, radians, degrees, atan2, hypot, sqrt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4_core import (reset, get_col, srgb, clamp, lerp, smooth, simple, obj_from_bm, sphere,
                     torus, lathe, tube, log, outpath, HERE, _newmat, _nt, _out, _principled,
                     _texcoord, _noise, _maprange, _math, _mixrgb, _bump, _set, _finish_pbsdf)

# --------------------------------------------------------------------------------------
# brand palette (sRGB hex)
# --------------------------------------------------------------------------------------
OBSIDIAN = '#08090D'
IVORY = '#F2F0EA'
ORANGE = '#FF7417'
GOLD = '#D99A52'

# --------------------------------------------------------------------------------------
# key dimensions (metres)
# --------------------------------------------------------------------------------------
RX, RY, RZ = 0.300, 0.272, 0.336
EYE_X, EYE_Z = 0.120, 0.040
EYE_R = 0.068
EYE_SINK = 0.018             # ball centre sits 18 mm behind the socket plane (inset lens look)
EYE_TOE = 8.5                # deg, toe-out of each socket (follows the shell curvature)
EYE_TILT_X = -4.0            # deg, sockets look slightly up along the shell normal
EYE_IRIS_ANG = 0.520         # rad (~30 deg) iris angular radius on the eyeball
EYE_PUPIL_BASE = 0.118       # rad (~6.8 deg)
EYE_RIM_R = 0.0632           # socket opening radius (gold hairline rim)

RING_R = 0.520
RING_TUBE = 0.0130
RING_RAIL_R = 0.5060
RING_RAIL_TUBE = 0.0044
RING_ARC = (radians(34.0), radians(338.0))       # 304 deg arc, gap = question-mark hook
RING_EMIT_METAL = 1.15
RING_EMIT_RAIL = 2.80
LENS_EMIT = 2.4

FPS = 24
DUR = 7.0
NF = int(round(FPS * DUR))                       # 168 frames


# --------------------------------------------------------------------------------------
# math helpers
# --------------------------------------------------------------------------------------
def hermite(keys, t):
    """Catmull-Rom interpolation through (time, value) keys (C1, non-uniform)."""
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    n = len(keys)
    for i in range(n - 1):
        t0, v0 = keys[i]
        t1, v1 = keys[i + 1]
        if t0 <= t <= t1:
            if i == 0:
                m0 = (v1 - v0) / (t1 - t0)
            else:
                m0 = (v1 - keys[i - 1][1]) / (t1 - keys[i - 1][0])
            if i + 2 >= n:
                m1 = (v1 - v0) / (t1 - t0)
            else:
                m1 = (keys[i + 2][1] - v0) / (keys[i + 2][0] - t0)
            h = t1 - t0
            s = (t - t0) / h
            h00 = 2 * s ** 3 - 3 * s ** 2 + 1
            h10 = s ** 3 - 2 * s ** 2 + s
            h01 = -2 * s ** 3 + 3 * s ** 2
            h11 = s ** 3 - s ** 2
            return h00 * v0 + h10 * h * m0 + h01 * v1 + h11 * h * m1
    return keys[-1][1]


def window(t, a, b):
    """smooth 0 -> 1 between a and b."""
    return smooth(clamp((t - a) / (b - a)))


def pulse(t, t0, attack, hold, decay):
    """0 -> 1 (attack) -> hold -> 0 (decay) envelope starting at t0."""
    if t < t0:
        return 0.0
    dt = t - t0
    if dt < attack:
        return smooth(dt / attack)
    dt -= attack
    if dt < hold:
        return 1.0
    dt -= hold
    return 1.0 - smooth(dt / decay) if decay > 0 else 0.0


# --------------------------------------------------------------------------------------
# materials
# --------------------------------------------------------------------------------------
def _mat_shell():
    """Obsidian ceramic: deep black, glossy clear coat, slow roughness variation, micro grain."""
    m = _newmat('G_SHELL_CERAMIC_V4')
    nt = _nt(m)
    out = _out(nt)
    p = _principled(nt)
    _finish_pbsdf(nt, p, out)
    _set(p, 'Base Color', (*srgb(OBSIDIAN), 1.0))
    _set(p, 'Specular IOR Level', 0.56)
    _set(p, 'IOR', 1.52)
    _set(p, 'Coat Weight', 1.0)
    _set(p, 'Coat Roughness', 0.028)
    tc = _texcoord(nt)
    n = _noise(nt, tc.outputs['Object'], 5.5, 3.0, 0.55, 0.0, loc=(-520, 240))
    rr = _maprange(nt, n.outputs['Fac'], 0.30, 0.70, 0.125, 0.205, loc=(-300, 240))
    nt.links.new(rr.outputs['Result'], p.inputs['Roughness'])
    n2 = _noise(nt, tc.outputs['Object'], 95.0, 1.0, 0.5, 0.0, loc=(-520, -200))
    b = _bump(nt, n2.outputs['Fac'], strength=0.030, distance=0.0008, loc=(-200, -200))
    nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    return m


def _mat_eye(name):
    """One glossy porcelain eyeball: ivory sclera, amber iris (radial gradient + fibres),
    black pupil.  Iris and pupil are painted procedurally from Object coordinates, so the
    clear coat gives one continuous catchlight across the whole eye.  A Value node named
    PUPIL_ANGLE is keyed by animate_guide (dilation / contraction)."""
    m = _newmat(name)
    nt = _nt(m)
    out = _out(nt)
    p = _principled(nt)
    _finish_pbsdf(nt, p, out)

    tc = _texcoord(nt)
    nrm = nt.nodes.new('ShaderNodeVectorMath')
    nrm.operation = 'NORMALIZE'
    nrm.location = (-980, 80)
    nt.links.new(tc.outputs['Object'], nrm.inputs[0])
    dot = nt.nodes.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    dot.location = (-800, 80)
    dot.inputs[1].default_value = (0.0, -1.0, 0.0)
    nt.links.new(nrm.outputs['Vector'], dot.inputs[0])
    ang = _math(nt, 'ARCCOSINE', dot.outputs['Value'], loc=(-620, 80))

    pup = nt.nodes.new('ShaderNodeValue')
    pup.name = 'PUPIL_ANGLE'
    pup.label = 'Pupil angle (rad)'
    pup.location = (-800, -240)
    pup.outputs[0].default_value = EYE_PUPIL_BASE
    p_lo = _math(nt, 'SUBTRACT', pup.outputs[0], 0.010, loc=(-620, -200))
    p_hi = _math(nt, 'ADD', pup.outputs[0], 0.007, loc=(-620, -320))

    # pupil mask: 1 inside the pupil
    pm = _maprange(nt, ang.outputs[0], 0.0, 1.0, 1.0, 0.0, True, 'SMOOTHSTEP', (-440, 160))
    nt.links.new(p_lo.outputs[0], pm.inputs['From Min'])
    nt.links.new(p_hi.outputs[0], pm.inputs['From Max'])
    # iris mask: 1 inside the iris, soft outer edge
    im = _maprange(nt, ang.outputs[0], EYE_IRIS_ANG - 0.030, EYE_IRIS_ANG + 0.003, 1.0, 0.0,
                   True, 'SMOOTHSTEP', (-440, 20))
    not_pupil = _math(nt, 'SUBTRACT', 1.0, pm.outputs['Result'], clamp=True, loc=(-260, 200))
    imask = _math(nt, 'MULTIPLY', im.outputs['Result'], not_pupil.outputs[0], clamp=True, loc=(-80, 80))
    # limbal darkening near the iris edge
    limb = _maprange(nt, ang.outputs[0], EYE_IRIS_ANG - 0.085, EYE_IRIS_ANG - 0.008, 0.0, 1.0,
                     True, 'SMOOTHSTEP', (-440, -120))
    limb_f = _math(nt, 'MULTIPLY', limb.outputs['Result'], 0.58, loc=(-260, -120))
    limb_f2 = _math(nt, 'SUBTRACT', 1.0, limb_f.outputs[0], clamp=True, loc=(-100, -120))

    # iris colour gradient: warm gold-amber around the pupil -> deep brown -> near-black rim
    grad = _maprange(nt, ang.outputs[0], 0.0, EYE_IRIS_ANG, 0.0, 1.0, True, 'LINEAR', (-440, -300))
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.location = (-260, -300)
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = (*srgb('#EC9E3A'), 1.0)
    cr.elements[1].position = 1.0
    cr.elements[1].color = (*srgb('#200D06'), 1.0)
    for pos, hx in ((0.28, '#C8731F'), (0.56, '#9A4C16'), (0.80, '#5A290D')):
        el = cr.elements.new(pos)
        el.color = (*srgb(hx), 1.0)
    nt.links.new(grad.outputs['Result'], ramp.inputs['Fac'])
    # subtle radial fibres
    fn = _noise(nt, tc.outputs['Object'], 68.0, 2.0, 0.5, 0.0, loc=(-440, -520))
    ff = _maprange(nt, fn.outputs['Fac'], 0.34, 0.66, 0.84, 1.15, loc=(-260, -520))
    fib = _mixrgb(nt, 1.0, ramp.outputs['Color'], (*[0, 0, 0], 1.0), 'MULTIPLY', (-60, -320))
    nt.links.new(ff.outputs['Result'], fib.inputs['Color2'])
    iris_limb = _mixrgb(nt, 1.0, fib.outputs['Color'], (*[0, 0, 0], 1.0), 'MULTIPLY', (110, -300))
    nt.links.new(limb_f2.outputs[0], iris_limb.inputs['Color2'])

    sclera_col = (*srgb('#E2DAC9'), 1.0)
    pupil_col = (0.0015, 0.0018, 0.0025, 1.0)
    mix1 = _mixrgb(nt, imask.outputs[0], sclera_col, None, 'MIX', (280, 120))
    nt.links.new(iris_limb.outputs['Color'], mix1.inputs['Color2'])
    mix2 = _mixrgb(nt, pm.outputs['Result'], None, pupil_col, 'MIX', (440, 120))
    nt.links.new(mix1.outputs['Color'], mix2.inputs['Color1'])
    nt.links.new(mix2.outputs['Color'], p.inputs['Base Color'])

    _set(p, 'Roughness', 0.18)
    _set(p, 'Specular IOR Level', 0.55)
    _set(p, 'IOR', 1.50)
    _set(p, 'Coat Weight', 1.0)
    _set(p, 'Coat Roughness', 0.018)

    # emission: amber iris stays alive in shade; ivory sclera keeps a faint inner glow
    # (kept low so the eye reads as porcelain lit by the scene, not as a lamp)
    em_iris_f = _math(nt, 'MULTIPLY', imask.outputs[0], 0.28, loc=(280, -260))
    vi = nt.nodes.new('ShaderNodeVectorMath')
    vi.operation = 'SCALE'
    vi.location = (440, -240)
    nt.links.new(iris_limb.outputs['Color'], vi.inputs[0])
    nt.links.new(em_iris_f.outputs[0], vi.inputs['Scale'])
    scl_mask_a = _math(nt, 'ADD', imask.outputs[0], pm.outputs['Result'], clamp=True, loc=(100, -460))
    scl_mask = _math(nt, 'SUBTRACT', 1.0, scl_mask_a.outputs[0], clamp=True, loc=(240, -460))
    scl_f = _math(nt, 'MULTIPLY', scl_mask.outputs[0], 0.012, loc=(380, -460))
    vs = nt.nodes.new('ShaderNodeVectorMath')
    vs.operation = 'SCALE'
    vs.location = (520, -400)
    vs.inputs[0].default_value = srgb('#F2EDE0')
    nt.links.new(scl_f.outputs[0], vs.inputs['Scale'])
    vsum = nt.nodes.new('ShaderNodeVectorMath')
    vsum.operation = 'ADD'
    vsum.location = (660, -300)
    nt.links.new(vi.outputs[0], vsum.inputs[0])
    nt.links.new(vs.outputs[0], vsum.inputs[1])
    nt.links.new(vsum.outputs[0], p.inputs['Emission Color'])
    _set(p, 'Emission Strength', 1.0)
    return m


def build_guide_materials():
    m = {}
    m['shell'] = _mat_shell()
    m['satin'] = simple('G_SATIN_OBSIDIAN_V4', '#06070A', rough=0.50, spec=0.28, coat=0.12,
                        coat_rough=0.20, noise_rough=0.04, noise_scale=6.0)
    m['gold'] = simple('G_GOLD_BRUSHED_V4', GOLD, rough=0.23, metal=1.0, coat=0.15, coat_rough=0.08,
                       aniso=0.35, noise_rough=0.045, noise_scale=11.0)
    m['gunmetal'] = simple('G_GUNMETAL_V4', '#252931', rough=0.31, metal=0.92, coat=0.12,
                           coat_rough=0.1, noise_rough=0.06, noise_scale=9.0, aniso=0.25)
    m['ring_metal'] = simple('G_RING_METAL_V4', '#7C2D08', rough=0.26, metal=0.38, spec=0.5,
                             coat=0.35, coat_rough=0.05, emit='#FF5502', emit_strength=RING_EMIT_METAL,
                             aniso=0.2, noise_rough=0.05, noise_scale=13.0)
    m['ring_ember'] = simple('G_RING_EMBER_V4', '#FF7417', rough=0.30, spec=0.42,
                             emit='#FF6A10', emit_strength=RING_EMIT_RAIL)
    m['lens'] = simple('G_KEEL_LENS_V4', '#FF9A3A', rough=0.50, spec=0.20,
                       emit='#FF7A1C', emit_strength=LENS_EMIT)
    m['eye_R'] = _mat_eye('G_EYE_PORCELAIN_R')
    m['eye_L'] = _mat_eye('G_EYE_PORCELAIN_L')
    return m


# --------------------------------------------------------------------------------------
# geometry helpers
# --------------------------------------------------------------------------------------
def _empty(name, col, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), size=0.08):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = size
    e.empty_display_type = 'PLAIN_AXES'
    col.objects.link(e)
    e.parent = parent
    e.location = loc
    e.rotation_euler = rot
    return e


def _shape(x, y, zu):
    """Unit-sphere direction -> pebble surface.  Gentle drop profile + slight asymmetry:
    the crown leans a touch toward +X and back (+Y), the chin comes slightly forward."""
    p = 1.0 + 0.100 * zu - 0.080 * zu * zu
    X = x * RX * p + 0.010 * zu * zu
    Y = y * RY * p + 0.020 * zu * zu - 0.007 * zu ** 3
    Z = zu * RZ
    return (X, Y, Z)


def _surf(az, zu):
    """Point on the pebble at azimuth az (0 = +X, -pi/2 = front -Y) and height zu."""
    rr = sqrt(max(1e-6, 1.0 - zu * zu))
    return _shape(rr * cos(az), rr * sin(az), zu)


def _pebble(col, mat, parent):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=56, radius=1.0)
    for v in bm.verts:
        v.co = _shape(v.co.x, v.co.y, v.co.z)
    for f in bm.faces:
        f.smooth = True
    return obj_from_bm(bm, 'G_SHELL', col, mat=mat, smooth=True, parent=parent)


def _hemisphere(name, r, col, mat, parent, upper=True, zcut=0.10, thickness=0.006):
    """Spherical cap (lid) around +Z (upper) or -Z (lower); rotated later about X."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=28, radius=r)
    lim = zcut * r
    kill = [v for v in bm.verts if (v.co.z < -lim if upper else v.co.z > lim)]
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    for f in bm.faces:
        f.smooth = True
    ob = obj_from_bm(bm, name, col, mat=mat, smooth=True, parent=parent)
    sol = ob.modifiers.new('Sol', 'SOLIDIFY')
    sol.thickness = thickness
    sol.offset = -1.0
    return ob


# --------------------------------------------------------------------------------------
# the guide
# --------------------------------------------------------------------------------------
def build_guide(col, loc=(0.0, 0.0, 0.0), scale=1.0, name='GUIDE'):
    mats = build_guide_materials()
    rig = {'mats': mats}

    root = _empty(name + '_ROOT', col, loc=loc, size=0.25)
    root.scale = (scale, scale, scale)
    body = _empty(name + '_BODY', col, parent=root, size=0.18)
    rig['root'] = root
    rig['body'] = body

    # ---- shell -----------------------------------------------------------------------
    shell = _pebble(col, mats['shell'], body)
    rig['shell'] = shell

    # thin gold latitude inlays hugging the shell (hairlines, not belts)
    for nm, zu, tube_r in (('G_INLAY_CROWN', 0.50, 0.0026), ('G_INLAY_LOW', -0.56, 0.0024)):
        p = 1.0 + 0.100 * zu - 0.080 * zu * zu
        # radius of the shell at this height: RX * p * sqrt(1 - zu^2)  (same rule as _shape/_surf)
        ring = torus(nm, RX * p * sqrt(max(1e-6, 1.0 - zu * zu)) + 0.0002, tube_r, col, mats['gold'], segs=144, tsegs=8, parent=body,
                     loc=(0.010 * zu * zu, 0.020 * zu * zu - 0.007 * zu ** 3, zu * RZ),
                     scale=(1.0, RY / RX, 1.0))
    # two fine meridian seams running from the crown down the rear sides
    for nm, az_d in (('G_SEAM_R', 58.0), ('G_SEAM_L', 122.0)):
        pts = [_surf(radians(az_d), zu) for zu in (0.86, 0.76, 0.62, 0.46, 0.28, 0.10, -0.06)]
        tube(nm, pts, 0.0024, col, mats['gold'], segs=8, uv=False, parent=body)
    # signature ember dot below the eyes (the dot of the question mark)
    ez = -0.60
    px, py, pz = _surf(-pi / 2, ez)
    sphere('G_DOT_EMBER', 0.0125, (px, py - 0.0025, pz), col, mats['gold'], segs=24, rings=14, parent=body,
           scale=(1.0, 0.8, 1.0))
    # three small gold studs on the right temple (subtle asymmetry)
    for k, (zu, radius) in enumerate(((0.30, 0.0060), (0.22, 0.0048), (0.14, 0.0038))):
        px, py, pz = _surf(radians(-18.0), zu)
        sphere('G_STUD_%d' % k, radius, (px * 0.992, py * 0.992, pz), col, mats['gold'],
               segs=16, rings=10, parent=body, scale=(1.0, 0.55, 1.0))

    # ---- eyes ------------------------------------------------------------------------
    # Inset sockets: the eyeball centre sits 18 mm behind the socket plane, so only a
    # clean front cap emerges through a slim collar with a gold hairline rim.  Lids
    # pivot inside the socket and slide across the cap; nothing bulges out in profile.
    collar_prof = [(0.087, -0.028), (0.081, -0.012), (0.075, 0.002), (0.069, 0.009),
                   (0.065, 0.0115), (0.0625, 0.0110)]
    for sx, tag in ((1, 'R'), (-1, 'L')):
        zu = EYE_Z / RZ
        p = 1.0 + 0.100 * zu - 0.080 * zu * zu
        xu = sx * EYE_X / (RX * p)
        yu = -sqrt(max(0.0, 1.0 - zu * zu - xu * xu))
        P = _shape(xu, yu, zu)
        eye = _empty('G_EYE_' + tag, col, parent=body, loc=P,
                     rot=(radians(EYE_TILT_X), 0.0, radians(sx * EYE_TOE)), size=0.10)
        rig['eye_' + tag] = eye
        # sculpted socket collar flaring into the shell + hairline gold rim
        lathe('G_COLLAR_' + tag, collar_prof, col, mats['satin'], segs=64, uv=False, smooth=True,
              rot=(pi / 2, 0, 0), parent=eye)
        torus('G_EYE_RIM_' + tag, EYE_RIM_R, 0.0024, col, mats['gold'], segs=96, tsegs=8,
              loc=(0, -0.0115, 0), rot=(pi / 2, 0, 0), parent=eye)
        # eyeball + lids pivot around the same centre, behind the socket plane
        ctr = (0.0, EYE_SINK, 0.0)
        gaze = _empty('G_GAZE_' + tag, col, parent=eye, loc=ctr, size=0.06)
        rig['gaze_' + tag] = gaze
        ball = sphere('G_BALL_' + tag, EYE_R, (0, 0, 0), col, mats['eye_' + tag], segs=64, rings=40, parent=gaze)
        rig['ball_' + tag] = ball
        lidu = _empty('G_LIDU_' + tag, col, parent=eye, loc=ctr, size=0.05)
        lidl = _empty('G_LIDL_' + tag, col, parent=eye, loc=ctr, size=0.05)
        _hemisphere('G_LIDU_M_' + tag, EYE_R + 0.0032, col, mats['shell'], lidu, upper=True, thickness=0.005)
        _hemisphere('G_LIDL_M_' + tag, EYE_R + 0.0032, col, mats['shell'], lidl, upper=False, thickness=0.005)
        rig['lidu_' + tag] = lidu
        rig['lidl_' + tag] = lidl

    # ---- keel, levitation lens, glow lights ------------------------------------------
    lathe('G_KEEL', [(0.100, -0.300), (0.088, -0.324), (0.072, -0.346), (0.058, -0.368),
                     (0.046, -0.383), (0.038, -0.392), (0.026, -0.398)],
          col, mats['gunmetal'], segs=64, uv=False, smooth=True, parent=body)
    torus('G_KEEL_GOLD', 0.0725, 0.0028, col, mats['gold'], segs=80, tsegs=8, loc=(0, 0, -0.345),
          parent=body)
    sphere('G_KEEL_LENS', 0.026, (0, 0, -0.396), col, mats['lens'], segs=24, rings=14, parent=body,
           scale=(1.0, 1.0, 0.50))

    ld = bpy.data.lights.new('G_GLOW', 'POINT')
    ld.energy = 14.0
    ld.color = srgb('#FF9A48')
    ld.shadow_soft_size = 0.09
    glow = bpy.data.objects.new('G_GLOW', ld)
    col.objects.link(glow)
    glow.parent = body
    glow.location = (0, 0, -0.445)
    rig['glow'] = glow

    # soft warm pool projected on the street under the guide (grounds it in the scene)
    pd = bpy.data.lights.new('G_POOL', 'SPOT')
    pd.energy = 150.0
    pd.color = srgb('#FF9850')
    pd.spot_size = radians(60.0)
    pd.spot_blend = 0.9
    pd.shadow_soft_size = 0.30
    pool = bpy.data.objects.new('G_POOL', pd)
    col.objects.link(pool)
    pool.parent = root
    pool.location = (0, 0, -0.48)             # just below the keel, so the body does not block it
    pool.rotation_euler = (0, 0, 0)          # spots point along local -Z
    rig['pool'] = pool

    # ---- orbital ring: brushed anodised metal band + inlaid ember rail + gold collars --
    tilt = _empty('G_RING_TILT', col, parent=body, size=0.2)
    spin = _empty('G_RING_SPIN', col, parent=tilt, size=0.2)
    rig['ring_tilt'] = tilt
    rig['ring_spin'] = spin

    def taper_band(t):
        e = clamp(min(t, 1.0 - t) / 0.15)
        return (0.20 + 0.80 * (sin(e * pi / 2) ** 0.8)) * (1.0 + 0.09 * sin(pi * t))

    def taper_rail(t):
        e = clamp(min(t, 1.0 - t) / 0.15)
        return (0.06 + 0.94 * sin(e * pi / 2)) * (1.0 + 0.12 * sin(pi * t))

    band = torus('G_RING_BAND', RING_R, RING_TUBE, col, mats['ring_metal'], segs=320, tsegs=14,
                 arc=RING_ARC, taper=taper_band, parent=spin)
    rail = torus('G_RING_RAIL', RING_RAIL_R, RING_RAIL_TUBE, col, mats['ring_ember'], segs=320, tsegs=8,
                 arc=RING_ARC, taper=taper_rail, parent=spin)
    rig['ring_band'] = band
    rig['ring_rail'] = rail
    a0, a1 = RING_ARC
    for k, tt in enumerate((0.24, 0.5, 0.76)):
        a = a0 + (a1 - a0) * tt
        torus('G_RING_COLLAR_%d' % k, RING_TUBE * 1.22, 0.0025, col, mats['gold'], segs=32, tsegs=8,
              loc=(RING_R * cos(a), RING_R * sin(a), 0.0), rot=(pi / 2, 0, a), parent=spin)

    sspin = _empty('G_SAT_SPIN', col, parent=tilt, size=0.12)
    rig['sat_spin'] = sspin
    sphere('G_SAT_1', 0.0125, (0.548 * cos(radians(128)), 0.548 * sin(radians(128)), 0.012),
           col, mats['gold'], segs=28, rings=16, parent=sspin)
    sphere('G_SAT_2', 0.0080, (0.548 * cos(radians(304)), 0.548 * sin(radians(304)), -0.012),
           col, mats['gold'], segs=24, rings=14, parent=sspin)
    return rig


# --------------------------------------------------------------------------------------
# camera dolly (shared by the performance so the guide can lock eyes on the lens)
# --------------------------------------------------------------------------------------
CAMX = [(0.0, 0.12), (0.85, 0.08), (2.05, -0.06), (3.60, -0.10), (5.20, -0.04), (6.50, 0.24), (7.0, 0.26)]
CAMY = [(0.0, 1.95), (0.85, 2.50), (1.20, 3.05), (1.60, 3.90), (2.00, 4.45), (2.40, 4.62), (3.20, 4.62),
        (3.80, 4.66), (4.30, 4.70), (4.90, 4.74), (5.60, 4.80), (6.30, 4.85), (7.0, 4.86)]
CAMZ = [(0.0, 1.46), (0.85, 1.48), (2.00, 1.50), (3.50, 1.52), (5.00, 1.53), (6.50, 1.56), (7.0, 1.57)]


def cam_pos(t):
    return hermite(CAMX, t), hermite(CAMY, t), hermite(CAMZ, t)


# --------------------------------------------------------------------------------------
# performance (7.0 s, 24 fps, 168 frames)
# --------------------------------------------------------------------------------------
T_ENTRY0, T_ENTRY1 = 0.85, 2.05        # glide in from frame right, decelerate into hover
T_LOOKRIGHT = 2.45
T_FOCUS0, T_FOCUS1 = 3.05, 3.70        # looks up-left toward the city, lids narrow
T_DELIGHT0, T_DELIGHT1 = 3.86, 4.30    # quiet spark of delight: lift, pupils dilate, ring warms
T_TURN0, T_TURN1 = 4.85, 5.60          # turns back to camera, eyes lead then lock
T_BLINK = 6.04

# root position keys (x, y, z), metres.  Before 0.85 the guide waits off-frame right.
KX = [(0.0, 4.40), (0.70, 4.40), (0.85, 4.38), (1.05, 4.02), (1.30, 3.22), (1.55, 2.12), (1.80, 1.05),
      (2.05, 0.48), (2.35, 0.44), (2.85, 0.46), (3.35, 0.42), (3.75, 0.36), (4.05, 0.36), (4.35, 0.38),
      (4.55, 0.40), (5.15, 0.42), (5.75, 0.40), (6.35, 0.38), (7.0, 0.37)]
KY = [(0.0, 10.90), (0.70, 10.90), (0.85, 10.88), (1.05, 10.62), (1.30, 10.02), (1.55, 9.35), (1.80, 8.60),
      (2.05, 8.10), (2.35, 8.05), (2.85, 8.06), (3.35, 8.02), (3.75, 8.00), (4.05, 8.02), (4.35, 8.04),
      (4.55, 8.06), (5.15, 8.02), (5.75, 7.96), (6.35, 7.92), (7.0, 7.90)]
KZ = [(0.0, 2.80), (0.70, 2.80), (0.85, 2.79), (1.05, 2.64), (1.30, 2.40), (1.55, 2.16), (1.80, 1.96),
      (2.05, 1.86), (2.35, 1.87), (2.85, 1.885), (3.35, 1.87), (3.75, 1.845), (4.05, 1.89), (4.35, 1.925),
      (4.65, 1.90), (5.15, 1.875), (5.75, 1.86), (6.35, 1.865), (7.0, 1.855)]

# head yaw before the camera lock (deg; 0 = facing -Y, + = toward +X, - = toward -X/camera-left)
KYAW = [(0.0, -18.0), (0.70, -18.0), (0.85, -18.0), (1.20, -13.0), (1.60, -7.0), (2.05, 1.0), (2.45, 7.0),
        (2.85, 3.0), (3.10, -4.0), (3.35, -17.0), (3.62, -29.0), (3.86, -31.0), (4.10, -28.0), (4.35, -26.0),
        (4.60, -23.0), (4.90, -15.0), (5.20, -6.0), (5.45, 0.0), (5.75, 0.0), (7.0, 0.0)]
# body lean (deg): pitch + = forward toward camera; roll + = top toward +X
KPITCH = [(0.0, 6.0), (0.70, 6.0), (0.85, 6.2), (1.25, 8.0), (1.65, 3.0), (2.05, 0.0), (2.45, 1.5),
          (2.90, 0.0), (3.30, 3.5), (3.65, 5.5), (3.90, 4.5), (4.15, 0.0), (4.40, -3.0), (4.70, -1.5),
          (5.20, 0.5), (5.60, -2.0), (6.05, -2.2), (6.50, -1.8), (7.0, -2.0)]
KROLL = [(0.0, -7.0), (0.70, -7.0), (0.85, -7.4), (1.25, -9.0), (1.65, -3.0), (2.05, 0.0), (2.45, 4.0),
         (2.90, 1.0), (3.30, -3.0), (3.65, -5.0), (3.90, -4.0), (4.15, 2.0), (4.40, 5.0), (4.70, 3.0),
         (5.20, 0.5), (5.60, 2.0), (6.05, 3.6), (6.50, 3.0), (7.0, 3.2)]

# gaze relative to the head before the camera lock (deg; + yaw = +X/right, + pitch = down)
KGY = [(0.0, -10.0), (0.85, -10.0), (1.30, -6.0), (1.90, -3.0), (2.20, 2.0), (2.45, 16.0), (2.70, 13.0),
       (2.95, 0.0), (3.15, -14.0), (3.40, -12.0), (3.62, -8.0), (3.84, -5.0), (3.98, 10.0), (4.15, 15.0),
       (4.40, 10.0), (4.65, 7.0), (4.90, 5.0), (5.20, 2.0), (5.60, 0.0), (7.0, 0.0)]
KGP = [(0.0, -1.0), (0.85, -1.0), (1.90, 0.0), (2.45, -1.0), (2.95, 0.0), (3.15, -5.0), (3.40, -6.0),
       (3.62, -5.0), (3.90, -6.0), (4.15, -2.0), (4.40, 0.0), (4.90, 1.0), (5.30, 3.0), (5.60, 4.0), (7.0, 4.0)]

# eyelids (deg): upper covers front for larger values, lower retracts for larger values
KLU = [(0.0, -54.0), (1.60, -52.0), (2.05, -52.0), (2.45, -56.0), (2.75, -50.0), (3.05, -42.0),
       (3.35, -32.0), (3.62, -28.0), (3.90, -34.0), (4.10, -52.0), (4.32, -63.0), (4.55, -58.0),
       (4.85, -52.0), (5.20, -48.0), (5.60, -45.0), (6.05, -43.0), (6.45, -42.0), (7.0, -42.0)]
KLL = [(0.0, 42.0), (2.05, 42.0), (2.60, 41.0), (3.05, 39.0), (3.40, 37.0), (3.65, 37.0), (3.90, 38.0),
       (4.10, 42.0), (4.32, 34.0), (4.55, 36.0), (4.85, 39.0), (5.30, 36.5), (5.65, 33.5), (6.20, 32.2),
       (6.60, 32.0), (7.0, 32.0)]

# pupil angular radius (rad): steady -> contracts to focus -> dilates at delight -> warm & open
KPUP = [(0.0, 0.118), (2.05, 0.116), (2.45, 0.125), (2.95, 0.110), (3.30, 0.094), (3.65, 0.092),
        (3.86, 0.093), (4.08, 0.142), (4.40, 0.148), (4.80, 0.130), (5.30, 0.124), (5.70, 0.134),
        (6.20, 0.142), (7.0, 0.140)]

# ring angular speed (rad/s), integrated every frame.  Calm, never frantic.
K_OMEGA = [(0.0, 0.62), (0.85, 0.62), (1.30, 0.55), (1.80, 0.48), (2.05, 0.46), (2.80, 0.44),
           (3.55, 0.36), (3.86, 0.42), (4.10, 0.82), (4.35, 0.86), (4.75, 0.62), (5.30, 0.52),
           (6.00, 0.50), (7.0, 0.50)]
K_SOMEGA = [(0.0, -0.34), (1.80, -0.30), (2.80, -0.26), (3.86, -0.34), (4.20, -0.44), (4.80, -0.34),
            (6.00, -0.30), (7.0, -0.30)]

RING_START = radians(166.0)
SAT_START = radians(34.0)


def channels(t):
    """All scalar channels of the V4 performance at time t (seconds)."""
    c = {}
    # ---- envelopes -------------------------------------------------------------------
    entry = window(t, T_ENTRY0, T_ENTRY0 + 0.35) * (1.0 - window(t, T_ENTRY1 - 0.45, T_ENTRY1))
    focus = window(t, T_FOCUS0, T_FOCUS0 + 0.32) * (1.0 - window(t, 3.74, 3.98))
    delight = window(t, T_DELIGHT0, T_DELIGHT0 + 0.22) * (1.0 - window(t, 4.52, 4.88))
    warmth = window(t, 5.35, 5.95)
    lock = smooth((t - T_TURN0) / (T_TURN1 - T_TURN0)) if t > T_TURN0 else 0.0
    calm = 0.30 + 0.70 * window(t, 1.55, 2.35)

    # ---- root position ---------------------------------------------------------------
    x = hermite(KX, t) + calm * 0.007 * sin(2 * pi * 0.27 * t + 0.9)
    y = hermite(KY, t)
    z = hermite(KZ, t) + calm * (0.022 * sin(2 * pi * 0.42 * t + 0.5) + 0.0045 * sin(2 * pi * 0.97 * t + 2.0))
    c['pos'] = (x, y, z)

    # ---- body orientation ------------------------------------------------------------
    pitch = hermite(KPITCH, t) + calm * 0.9 * sin(2 * pi * 0.41 * t + 0.3)
    roll = hermite(KROLL, t) + calm * 1.1 * sin(2 * pi * 0.33 * t + 1.7)
    c['pitch'], c['roll'] = pitch, roll

    # ---- camera-aware face lock: from T_TURN0 the head turns to face the lens and the
    # eyes converge on it, so the final look at the viewer is exact ---------------------
    cx, cy, cz = cam_pos(t)
    dx, dy = cx - x, cy - y
    horiz = max(0.4, hypot(dx, dy))
    eye_z = z + 0.035
    yaw_cam = degrees(atan2(dx, -dy))
    pitch_cam = degrees(atan2(eye_z - cz, horiz))
    yaw_head = lerp(hermite(KYAW, t), yaw_cam, lock)
    c['yaw'] = yaw_head
    c['gaze_yaw'] = lerp(hermite(KGY, t), 0.0, lock)
    c['gaze_pitch'] = lerp(hermite(KGP, t), pitch_cam - pitch, lock)
    conv = degrees(atan2(EYE_X, horiz)) * lock          # each eye converges on the lens
    c['conv'] = conv

    # ---- eyelids + blinks ------------------------------------------------------------
    lu, ll = hermite(KLU, t), hermite(KLL, t)
    # right/left asymmetry: left eye narrows a touch more when focusing, right lower lid
    # rises first in delight and in the final warm look (subtle, never a wink)
    lu_l = lu + 2.6 * focus
    lu_r = lu - 0.8 * focus
    ll_r = ll - 2.2 * delight - 1.2 * warmth
    ll_l = ll - 1.4 * delight - 0.8 * warmth
    # blinks: headlights-style soft blink mid-way + main slow blink before the final hold
    b_small = 0.72 * pulse(t, 2.56, 0.060, 0.022, 0.130)
    b_main = pulse(t, T_BLINK, 0.085, 0.035, 0.190)
    b = clamp(b_small + b_main)
    c['lid_u_R'] = lerp(lu_r, 72.0, b)
    c['lid_u_L'] = lerp(lu_l, 72.0, b)
    c['lid_l_R'] = lerp(ll_r, 24.0, b)
    c['lid_l_L'] = lerp(ll_l, 24.0, b)
    c['blink'] = b

    # ---- pupils ----------------------------------------------------------------------
    c['pupil'] = hermite(KPUP, t)

    # ---- ring ------------------------------------------------------------------------
    c['omega'] = hermite(K_OMEGA, t)
    c['somega'] = hermite(K_SOMEGA, t)
    c['tilt_x'] = 50.0 + 2.4 * sin(2 * pi * 0.21 * t + 0.6) + 5.0 * entry - 4.0 * delight
    c['tilt_z'] = 12.0 + 4.2 * sin(2 * pi * 0.16 * t + 1.2) + 3.0 * delight - 2.0 * focus
    c['ring_glow'] = 1.0 - 0.10 * focus + 0.30 * delight + 0.03 * warmth

    # ---- lights ----------------------------------------------------------------------
    c['glow'] = 14.0 + 6.0 * delight + 1.5 * sin(2 * pi * 0.42 * t + 1.0)
    c['pool'] = 150.0 + 70.0 * delight + 6.0 * sin(2 * pi * 0.42 * t + 0.5)
    return c


def gaze_angles(c, sx):
    """Local rotation (pitch, yaw) in degrees for the gaze pivot of eye sx (+1=R, -1=L).
    Removes the socket toe-out/tilt and adds convergence when locked on the camera."""
    yaw = c['gaze_yaw'] - sx * c.get('conv', 0.0) - sx * EYE_TOE
    pitch = c['gaze_pitch'] - EYE_TILT_X
    return pitch, yaw


def set_pose_channels(rig, c):
    """Apply one channel dict statically to the rig (no keyframes)."""
    rig['root'].location = c['pos']
    rig['root'].rotation_euler = (0.0, 0.0, radians(c['yaw']))
    rig['body'].rotation_euler = (radians(c['pitch']), radians(c['roll']), 0.0)
    for sx, tag in ((1, 'R'), (-1, 'L')):
        gp, gy = gaze_angles(c, sx)
        rig['gaze_' + tag].rotation_euler = (radians(gp), 0.0, radians(gy))
        rig['lidu_' + tag].rotation_euler = (radians(c['lid_u_' + tag]), 0.0, 0.0)
        rig['lidl_' + tag].rotation_euler = (radians(c['lid_l_' + tag]), 0.0, 0.0)
        rig['mats']['eye_' + tag].node_tree.nodes['PUPIL_ANGLE'].outputs[0].default_value = c['pupil']
    rig['ring_tilt'].rotation_euler = (radians(c['tilt_x']), 0.0, radians(c['tilt_z']))
    rig['glow'].data.energy = c['glow']
    rig['pool'].data.energy = c['pool']
    for k, base in (('ring_metal', RING_EMIT_METAL), ('ring_ember', RING_EMIT_RAIL)):
        bs = rig['mats'][k].node_tree.nodes.get('Principled BSDF')
        if bs:
            bs.inputs['Emission Strength'].default_value = base * c['ring_glow']


def animate_guide(rig, fps=FPS, dur=DUR, t0=0.0, frames=None):
    """Key the complete performance on the rig.  t0 shifts it in time (seconds)."""
    nframes = int(round(dur * fps)) if frames is None else frames
    dt = 1.0 / fps
    root, body = rig['root'], rig['body']
    ang = RING_START
    sang = SAT_START
    mat_nodes = []
    for k in ('ring_metal', 'ring_ember'):
        bs = rig['mats'][k].node_tree.nodes.get('Principled BSDF')
        mat_nodes.append((rig['mats'][k], bs))
    eye_nodes = [rig['mats']['eye_R'].node_tree.nodes['PUPIL_ANGLE'],
                 rig['mats']['eye_L'].node_tree.nodes['PUPIL_ANGLE']]

    for f in range(1, nframes + 2):
        t = (f - 1) * dt
        c = channels(t)
        fr = t0 * fps + f
        root.location = c['pos']
        root.rotation_euler = (0.0, 0.0, radians(c['yaw']))
        root.keyframe_insert('location', frame=fr)
        root.keyframe_insert('rotation_euler', frame=fr)
        body.rotation_euler = (radians(c['pitch']), radians(c['roll']), 0.0)
        body.keyframe_insert('rotation_euler', frame=fr)
        for sx, tag in ((1, 'R'), (-1, 'L')):
            gp, gy = gaze_angles(c, sx)
            g = rig['gaze_' + tag]
            g.rotation_euler = (radians(gp), 0.0, radians(gy))
            g.keyframe_insert('rotation_euler', frame=fr)
            lu = rig['lidu_' + tag]
            lu.rotation_euler = (radians(c['lid_u_' + tag]), 0.0, 0.0)
            lu.keyframe_insert('rotation_euler', frame=fr)
            ll = rig['lidl_' + tag]
            ll.rotation_euler = (radians(c['lid_l_' + tag]), 0.0, 0.0)
            ll.keyframe_insert('rotation_euler', frame=fr)
        for n in eye_nodes:
            n.outputs[0].default_value = c['pupil']
            n.outputs[0].keyframe_insert('default_value', frame=fr)
        ang += c['omega'] * dt
        sang += c['somega'] * dt
        rig['ring_spin'].rotation_euler = (0.0, 0.0, ang)
        rig['ring_spin'].keyframe_insert('rotation_euler', frame=fr)
        rig['sat_spin'].rotation_euler = (0.0, 0.0, sang)
        rig['sat_spin'].keyframe_insert('rotation_euler', frame=fr)
        rig['ring_tilt'].rotation_euler = (radians(c['tilt_x']), 0.0, radians(c['tilt_z']))
        rig['ring_tilt'].keyframe_insert('rotation_euler', frame=fr)
        rig['glow'].data.energy = c['glow']
        rig['glow'].data.keyframe_insert('energy', frame=fr)
        rig['pool'].data.energy = c['pool']
        rig['pool'].data.keyframe_insert('energy', frame=fr)
        for mat, bs in mat_nodes:
            if bs is None:
                continue
            base = RING_EMIT_METAL if mat.name == 'G_RING_METAL_V4' else RING_EMIT_RAIL
            bs.inputs['Emission Strength'].default_value = base * c['ring_glow']
            bs.inputs['Emission Strength'].keyframe_insert('default_value', frame=fr)

    ids = [root, body, rig['gaze_R'], rig['gaze_L'], rig['lidu_R'], rig['lidu_L'], rig['lidl_R'],
           rig['lidl_L'], rig['ring_spin'], rig['sat_spin'], rig['ring_tilt'], rig['glow'].data,
           rig['pool'].data, rig['mats']['eye_R'].node_tree, rig['mats']['eye_L'].node_tree]
    for mat, _ in mat_nodes:
        ids.append(mat.node_tree)
    for idb in ids:
        _linearize(idb)
    sc = bpy.context.scene
    sc.render.fps = fps
    sc.frame_start = int(round(t0 * fps)) + 1
    sc.frame_end = int(round(t0 * fps)) + nframes
    return nframes


def _linearize(idblock):
    ad = getattr(idblock, 'animation_data', None)
    if not ad or not ad.action:
        return
    act = ad.action
    fcs = []
    try:
        fcs = list(act.fcurves)
    except Exception:
        fcs = []
    if not fcs:
        try:
            for layer in act.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        fcs.extend(cb.fcurves)
        except Exception:
            pass
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'


# --------------------------------------------------------------------------------------
# CLI: blender -b -P v4_mascot.py -- asset
# --------------------------------------------------------------------------------------
def _cli():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    mode = argv[0] if argv else 'asset'
    scene = reset(11)
    col = get_col('GUIDE')
    rig = build_guide(col, loc=(0.37, 7.90, 1.855))
    animate_guide(rig, fps=FPS, dur=DUR, t0=0.0)
    scene.frame_set(158)
    bpy.context.view_layer.update()
    for ob in bpy.data.objects:
        ob.select_set(False)
    rig['root'].select_set(True)
    bpy.context.view_layer.objects.active = rig['root']
    blend = outpath('unwritten_guide_v4.blend')
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    log('saved guide asset:', blend, os.path.getsize(blend) // 1024, 'KB')
    if mode == 'asset':
        log('guide asset ready (rig + 7.0 s performance, no scene, no camera; own G_GLOW/G_POOL)')


if __name__ == '__main__':
    _cli()

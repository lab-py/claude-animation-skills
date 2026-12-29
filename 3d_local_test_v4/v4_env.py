"""UNWRITTEN V4 — the city: clean asphalt, kerbs, pavements, buildings, trees, lamps,
skyline and hills.  Built at world coordinates (object origins at 0,0,0).

Layout (metres): the avenue runs along +Y.  Roadway x in [-8, +8], pavement 4.2 m
wide on each side, facades at x = +/-12.2.  A side street crosses at y = 84..98.
The camera starts around y = 3 looking toward +Y.
"""
import bpy
import bmesh
import os
import sys
from math import pi, sin, cos, radians, sqrt, floor, ceil, atan2
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4_core import (srgb, clamp, lerp, smooth, simple, textured, emissive, box, wbox, cyl, lathe,
                     tube, torus, sphere, loft, quad, text, join, bake, RNG, log, _newmat, _nt, _out,
                     _principled, _texcoord, _noise, _maprange, _math, _mixrgb, _bump, _set,
                     _finish_pbsdf, MATS)

STREET_HALF = 8.0
WALK_W = 4.2
XFACE = 12.2
WALK_Z = 0.14
CROSS0, CROSS1 = 84.0, 98.0
MATS_G = {}

# --------------------------------------------------------------------------------------
# ENVIRONMENT MATERIALS
# --------------------------------------------------------------------------------------

def mat_asphalt():
    """Clean, fine-grained asphalt (V4).  Low-contrast aggregate with an extra micro
    layer, restrained mottling, smoother wheel tracks, two thin sealed seams and a very
    subtle bump.  No high-contrast speckle, no temporal noise source."""
    name = 'ENV_ASPHALT_CLEAN'
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = _newmat(name)
    nt = _nt(m)
    out = _out(nt)
    p = _principled(nt)
    _finish_pbsdf(nt, p, out)
    tc = _texcoord(nt)
    obj = tc.outputs['Object']

    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    sep.location = (-1220, 300)
    nt.links.new(obj, sep.inputs['Vector'])
    ax = _math(nt, 'ABSOLUTE', sep.outputs['X'], loc=(-1040, 380))

    def band(c0, w):
        a = _maprange(nt, ax.outputs[0], c0 - w * 0.62, c0 - w * 0.26, 0.0, 1.0, True, 'SMOOTHSTEP', (-840, 520))
        b = _maprange(nt, ax.outputs[0], c0 + w * 0.26, c0 + w * 0.62, 1.0, 0.0, True, 'SMOOTHSTEP', (-840, 340))
        return _math(nt, 'MULTIPLY', a.outputs['Result'], b.outputs['Result'], loc=(-640, 440))
    tr1 = band(2.25, 0.42)
    tr2 = band(3.80, 0.42)
    tr = _math(nt, 'MAXIMUM', tr1.outputs[0], tr2.outputs[0], loc=(-480, 420))

    # grain layers
    n_fine = _noise(nt, obj, 420.0, 2.0, 0.55, 0.0, loc=(-1020, -120))
    n_mid = _noise(nt, obj, 1.9, 5.0, 0.62, 0.35, loc=(-1020, -440))
    n_macro = _noise(nt, obj, 0.22, 3.0, 0.5, 0.2, loc=(-1020, -600))
    # small light aggregate specks: rare bright grains of the fine noise, gated by white noise
    stone = _maprange(nt, n_fine.outputs['Fac'], 0.705, 0.775, 0.0, 1.0, True, 'SMOOTHSTEP', (-820, 140))
    wn = nt.nodes.new('ShaderNodeTexWhiteNoise')
    wn.location = (-1020, 400)
    wn.noise_dimensions = '3D'
    nt.links.new(obj, wn.inputs['Vector'])
    sp = nt.nodes.new('ShaderNodeSeparateColor')
    sp.location = (-840, 100)
    nt.links.new(wn.outputs['Color'], sp.inputs['Color'])
    gate = _maprange(nt, sp.outputs['Red'], 0.900, 0.975, 0.0, 1.0, True, 'SMOOTHSTEP', (-660, 120))
    speck = _math(nt, 'MULTIPLY', stone.outputs['Result'], gate.outputs['Result'], loc=(-480, 160))

    # two meandering sealed seams along the roadway (hairline tar joints)
    def seam(xc, wob_a, wob_f, ph, width, strength, yloc):
        s1 = _math(nt, 'SINE', _math(nt, 'ADD', _math(nt, 'MULTIPLY', sep.outputs['Y'], wob_f, loc=(-1040, yloc)).outputs[0], ph, loc=(-880, yloc)).outputs[0], loc=(-720, yloc))
        s1m = _math(nt, 'MULTIPLY', s1.outputs[0], wob_a, loc=(-560, yloc))
        xw = _math(nt, 'SUBTRACT', sep.outputs['X'], xc, loc=(-560, yloc + 90))
        off = _math(nt, 'ADD', xw.outputs[0], s1m.outputs[0], loc=(-400, yloc))
        ab = _math(nt, 'ABSOLUTE', off.outputs[0], loc=(-240, yloc))
        return _maprange(nt, ab.outputs[0], width * 0.35, width, strength, 0.0, True, 'SMOOTHSTEP', (-80, yloc))
    seam1 = seam(1.35, 0.26, 0.33, 0.7, 0.020, 0.72, -800)
    seam2 = seam(-4.85, 0.30, 0.27, 2.2, 0.018, 0.58, -1000)
    seams = _math(nt, 'MAXIMUM', seam1.outputs['Result'], seam2.outputs['Result'], clamp=True, loc=(280, -900))

    # colour
    dark = (*srgb('#1C1D20'), 1.0)
    light = (*srgb('#33343A'), 1.0)
    r_f = _maprange(nt, n_fine.outputs['Fac'], 0.34, 0.66, 0.0, 1.0, loc=(-820, -120))
    c1 = _mixrgb(nt, r_f.outputs['Result'], dark, light, 'MIX', (-640, -120))
    r_m = _maprange(nt, n_mid.outputs['Fac'], 0.35, 0.65, 0.91, 1.08, loc=(-820, -440))
    c2 = _mixrgb(nt, 1.0, c1.outputs['Color'], r_m.outputs['Result'], 'MULTIPLY', (-300, -240))
    r_c = _maprange(nt, n_macro.outputs['Fac'], 0.36, 0.64, 0.93, 1.07, loc=(-820, -600))
    c3 = _mixrgb(nt, 1.0, c2.outputs['Color'], r_c.outputs['Result'], 'MULTIPLY', (-140, -300))
    trf = _math(nt, 'MULTIPLY', tr.outputs[0], 0.20, loc=(-140, 420))
    c4 = _mixrgb(nt, trf.outputs[0], c3.outputs['Color'], (*srgb('#1E1F22'), 1.0), 'MIX', (20, -100))
    spf = _math(nt, 'MULTIPLY', speck.outputs[0], 0.42, loc=(-140, 160))
    c5 = _mixrgb(nt, spf.outputs[0], c4.outputs['Color'], (*srgb('#48484A'), 1.0), 'MIX', (180, -80))
    c6 = _mixrgb(nt, seams.outputs[0], c5.outputs['Color'], (*srgb('#111214'), 1.0), 'MIX', (340, -40))
    nt.links.new(c6.outputs['Color'], p.inputs['Base Color'])

    # roughness
    r0 = _maprange(nt, n_mid.outputs['Fac'], 0.32, 0.68, 0.64, 0.52, loc=(-820, -760))
    r1a = _maprange(nt, n_fine.outputs['Fac'], 0.30, 0.70, -0.040, 0.040, loc=(-820, -920))
    r2 = _math(nt, 'ADD', r0.outputs['Result'], r1a.outputs['Result'], loc=(-600, -820))
    r3 = _math(nt, 'ADD', r2.outputs[0], 0.05, loc=(-320, -880))
    r4 = _math(nt, 'MULTIPLY', tr.outputs[0], 0.25, loc=(-320, -1020))
    r5 = _math(nt, 'SUBTRACT', r3.outputs[0], r4.outputs[0], clamp=True, loc=(-160, -920))
    r6 = _math(nt, 'MULTIPLY', seams.outputs[0], 0.20, loc=(-160, -1060))
    r7 = _math(nt, 'SUBTRACT', r5.outputs[0], r6.outputs[0], clamp=True, loc=(0, -960))
    nt.links.new(r7.outputs[0], p.inputs['Roughness'])
    _set(p, 'Specular IOR Level', 0.48)
    _set(p, 'Coat Weight', 0.0)

    # bump: very subtle
    h1 = _math(nt, 'MULTIPLY', n_fine.outputs['Fac'], 0.66, loc=(-640, -1220))
    h4 = _math(nt, 'ADD', h1.outputs[0], speck.outputs[0], loc=(-340, -1260))
    hsm = _math(nt, 'MULTIPLY', seams.outputs[0], 0.5, loc=(-340, -1380))
    h5 = _math(nt, 'SUBTRACT', h4.outputs[0], hsm.outputs[0], loc=(-180, -1280))
    bump = _bump(nt, h5.outputs[0], strength=0.072, distance=0.0014, loc=(40, -300))
    nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    return m


def mat_pave():
    m = textured('ENV_PAVEMENT', 'pavement', tint=(1.15, 1.12, 1.05), uv_scale=0.42, nstr=0.55,
                 rough_mul=0.95, rough_add=0.05, var=0.07, var_scale=0.9, dirt=0.0, micro=0.25,
                 micro_scale=140.0, micro_dist=0.0015, sat=0.55)
    return m


def env_mats():
    M = {}
    M['asphalt'] = mat_asphalt()
    M['pave'] = mat_pave()
    M['curb'] = simple('ENV_CURB_GRANITE', '#8D897F', rough=0.52, bump=0.25, bump_scale=70.0, noise_rough=0.08, noise_scale=4.0)
    M['kerb_dark'] = simple('ENV_KERB_DARK', '#4A4845', rough=0.7)
    M['line'] = simple('ENV_ROAD_PAINT', '#D9D3C2', rough=0.55, spec=0.4, bump=0.2, bump_scale=160.0, noise_rough=0.08)
    M['joint'] = simple('ENV_PAVE_JOINT', '#35332F', rough=0.85, spec=0.25, bump=0.3, bump_scale=120.0)
    M['manhole'] = simple('ENV_MANHOLE', '#1B1B1D', rough=0.5, metal=0.55, bump=0.7, bump_scale=55.0)
    M['soil'] = simple('ENV_SOIL', '#2A231C', rough=0.9, bump=0.5, bump_scale=40.0)
    M['iron'] = simple('ENV_IRON', '#14171A', rough=0.42, metal=0.75, noise_rough=0.08, noise_scale=5.0)
    M['iron_green'] = simple('ENV_IRON_GREEN', '#14211C', rough=0.42, metal=0.6, noise_rough=0.08, noise_scale=5.0)
    M['zinc'] = simple('ENV_ZINC', '#6E7880', rough=0.46, metal=0.8, noise_rough=0.1, noise_scale=6.0)
    M['roof_slate'] = textured('ENV_ROOF_SLATE', 'roof', tint=(0.72, 0.76, 0.84), uv_scale=0.55, nstr=0.6,
                               rough_mul=0.9, rough_add=0.1, var=0.10, var_scale=0.6, micro=0.15)
    M['roof_terracotta'] = simple('ENV_ROOF_TERRA', '#8A4A2E', rough=0.7, bump=0.35, bump_scale=42.0, noise_rough=0.1, noise_scale=1.2)
    M['window_dark'] = simple('ENV_WINDOW_DARK', '#0A0D12', rough=0.08, spec=0.8, coat=0.6, coat_rough=0.02, alpha=0.82)
    M['frame_cream'] = simple('ENV_FRAME_CREAM', '#E3DCCB', rough=0.48, spec=0.4)
    M['frame_white'] = simple('ENV_FRAME_WHITE', '#EAE6DC', rough=0.45, spec=0.4)
    M['frame_green'] = simple('ENV_FRAME_GREEN', '#1E3A30', rough=0.42, spec=0.4)
    M['frame_brown'] = simple('ENV_FRAME_BROWN', '#3A2A1E', rough=0.45, spec=0.4)
    M['shutter'] = simple('ENV_SHUTTER', '#C9C5B8', rough=0.5, bump=0.25, bump_scale=90.0)
    M['shutter_green'] = simple('ENV_SHUTTER_GREEN', '#2B4A3C', rough=0.5, bump=0.25, bump_scale=90.0)
    M['shutter_grey'] = simple('ENV_SHUTTER_GREY', '#7E8894', rough=0.5, bump=0.25, bump_scale=90.0)
    M['shopframe'] = simple('ENV_SHOPFRAME', '#101216', rough=0.4, spec=0.5, metal=0.4)
    M['shopwood'] = simple('ENV_SHOPWOOD', '#1B2C26', rough=0.45, spec=0.45)
    M['bulb'] = simple('ENV_BULB', '#FFE2B0', rough=0.4, emit='#FFC98A', emit_strength=9.0)
    M['soil'] = M['soil']
    M['lamp_off'] = simple('ENV_LAMP_OFF', '#FFE7C4', rough=0.25, emit='#FFD49A', emit_strength=2.2)
    MATS_G.clear()
    MATS_G.update(M)
    return M


WALL_MATS = {}


def wall_mat(kind, variant=0):
    """Wall materials: haussmann limestone (plaster texture), brick, brown stone, concrete."""
    key = (kind, variant)
    if key in WALL_MATS:
        return WALL_MATS[key]
    if kind == 'haussmann':
        tints = [(1.06, 0.99, 0.86), (1.0, 0.94, 0.82), (1.10, 1.02, 0.88), (0.96, 0.90, 0.80)]
        m = textured('WALL_HAUS_%d' % variant, 'plaster', tint=tints[variant % 4], uv_scale=0.33, nstr=0.35,
                     rough_mul=0.82, rough_add=0.12, var=0.07, var_scale=0.35, dirt=0.55, dirt_h=1.5,
                     dirt_col=(0.20, 0.17, 0.13), coat=0.06, micro=0.12, micro_scale=38.0, micro_dist=0.002)
    elif kind == 'stone':
        tints = [(0.92, 0.88, 0.80), (0.84, 0.82, 0.78), (0.98, 0.92, 0.82), (0.78, 0.76, 0.72)]
        m = textured('WALL_STONE_%d' % variant, 'brownbrick', tint=tints[variant % 4], uv_scale=0.42, nstr=0.65,
                     rough_mul=0.90, rough_add=0.10, var=0.08, var_scale=0.35, dirt=0.5, dirt_h=1.5,
                     dirt_col=(0.16, 0.14, 0.12), micro=0.1, micro_scale=34.0)
    elif kind == 'brick':
        tints = [(0.86, 0.62, 0.52), (0.74, 0.55, 0.46), (0.92, 0.70, 0.58), (0.80, 0.66, 0.58)]
        m = textured('WALL_BRICK_%d' % variant, 'brick', tint=tints[variant % 4], uv_scale=0.46, nstr=0.7,
                     rough_mul=0.9, rough_add=0.1, var=0.08, var_scale=0.35, dirt=0.45, dirt_h=1.4,
                     dirt_col=(0.12, 0.10, 0.09), micro=0.1, micro_scale=34.0)
    elif kind == 'modern':
        tints = [(0.62, 0.62, 0.61), (0.72, 0.70, 0.66), (0.52, 0.53, 0.55)]
        m = textured('WALL_MODERN_%d' % variant, 'concretewall', tint=tints[variant % 3], uv_scale=0.36, nstr=0.45,
                     rough_mul=0.9, rough_add=0.1, var=0.05, var_scale=0.3, dirt=0.4, dirt_h=1.5,
                     dirt_col=(0.18, 0.17, 0.15))
    elif kind == 'trim':
        tints = [(1.12, 1.05, 0.92), (1.05, 0.99, 0.88), (0.92, 0.87, 0.78), (0.85, 0.83, 0.80)]
        m = textured('WALL_TRIM_%d' % variant, 'plaster', tint=tints[variant % 4], uv_scale=0.4, nstr=0.3,
                     rough_mul=0.82, rough_add=0.12, var=0.06, var_scale=0.5, dirt=0.35, dirt_h=1.2)
    elif kind == 'distant':
        tints = [(0.86, 0.80, 0.70), (0.74, 0.72, 0.68), (0.80, 0.70, 0.60), (0.66, 0.64, 0.62)]
        m = textured('WALL_DIST_%d' % variant, 'plaster', tint=tints[variant % 4], uv_scale=0.2, nstr=0.2,
                     rough_mul=0.9, rough_add=0.1, var=0.1, var_scale=0.12)
    WALL_MATS[key] = m
    return m


ROOM_MATS = {}


def room_mat(tone, strength, seed=0):
    """Lit or dark interior seen through a window/shop glass."""
    key = (tone, round(strength, 2))
    if key in ROOM_MATS:
        return ROOM_MATS[key]
    m = _newmat('ROOM_%s_%d' % (tone, int(strength * 100)))
    nt = _nt(m)
    out = _out(nt)
    em = nt.nodes.new('ShaderNodeEmission')
    em.location = (300, 0)
    tc = tc2 = nt.nodes.new('ShaderNodeTexCoord')
    tc.location = (-700, 0)
    n = _noise(nt, tc.outputs['Generated'], 2.6, 4.0, 0.6, 0.5, loc=(-480, 120))
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    sep.location = (-480, -160)
    nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
    # brighter near the ceiling lamp, warmer/darker toward the bottom
    grad = _maprange(nt, sep.outputs['Z'], 0.0, 1.0, 0.55, 1.35, True, 'SMOOTHSTEP', (-280, -160))
    mix = _math(nt, 'MULTIPLY', grad.outputs['Result'], 1.0, loc=(-120, -160))
    nf = _maprange(nt, n.outputs['Fac'], 0.3, 0.7, 0.72, 1.22, loc=(-280, 120))
    mm = _math(nt, 'MULTIPLY', mix.outputs[0], nf.outputs['Result'], loc=(40, 0))
    ms = _math(nt, 'MULTIPLY', mm.outputs[0], strength, loc=(180, -120))
    nt.links.new(ms.outputs[0], em.inputs['Strength'])
    col = srgb(tone) if isinstance(tone, str) else tuple(tone)
    _set(em, 'Color', (*col[:3], 1.0))
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    ROOM_MATS[key] = m
    return m


def stripe_mat(name, c1, c2, freq=7.0):
    """Awning canvas with stripes along the building (Object Y coordinate)."""
    m = _newmat(name)
    nt = _nt(m)
    out = _out(nt)
    p = _principled(nt)
    _finish_pbsdf(nt, p, out)
    tc = _texcoord(nt)
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    sep.location = (-700, 0)
    nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])
    s = _math(nt, 'SINE', _math(nt, 'MULTIPLY', sep.outputs['Y'], 2 * pi * freq, loc=(-520, 0)).outputs[0], loc=(-360, 0))
    k = _maprange(nt, s.outputs[0], -0.25, 0.25, 0.0, 1.0, True, 'SMOOTHSTEP', (-200, 0))
    mix = _mixrgb(nt, k.outputs['Result'], (*srgb(c1), 1), (*srgb(c2), 1), 'MIX', (0, 100))
    nt.links.new(mix.outputs['Color'], p.inputs['Base Color'])
    _set(p, 'Roughness', 0.72)
    _set(p, 'Sheen Weight', 0.3)
    _set(p, 'Specular IOR Level', 0.3)
    return m


AWNING = {}


def awning_mat(v):
    if v not in AWNING:
        pal = [('#7A1E20', '#E7DCC6'), ('#1D3A2E', '#E3D8C0'), ('#16283F', '#E4DAC6'), ('#B27B26', '#EDE3CE')]
        c1, c2 = pal[v % 4]
        AWNING[v] = stripe_mat('ENV_AWNING_%d' % v, c1, c2, 7.5)
    return AWNING[v]


# --------------------------------------------------------------------------------------
# GROUND
# --------------------------------------------------------------------------------------

def make_ground(col, M):
    rng = RNG(101)
    # main roadway
    wbox('ROAD', -STREET_HALF, STREET_HALF, -16, 300, -0.30, 0.0, col, M['asphalt'])
    # side street asphalt (left & right arms + through the junction)
    for sx in (-1, 1):
        wbox('SIDE_ROAD_%d' % sx, sx * (XFACE - 0.02), sx * 60, CROSS0, CROSS1, -0.30, 0.0, col, M['asphalt'])
    # pavement + kerbs (split at the junction)
    for sx, tag in ((1, 'R'), (-1, 'L')):
        for (y0, y1) in ((-16, CROSS0), (CROSS1, 300)):
            wbox('WALK_%s_%d' % (tag, int(y0)), sx * (STREET_HALF + 0.26), sx * XFACE, y0, y1, 0.0, WALK_Z, col, M['pave'], uv=True, uv_scale=1.0)
            wbox('CURB_%s_%d' % (tag, int(y0)), sx * STREET_HALF, sx * (STREET_HALF + 0.26), y0, y1, 0.0, WALK_Z + 0.015, col, M['curb'], bevel=0.022, bseg=2)
        for yy in (CROSS0, CROSS1):
            wbox('WALK_END_%s_%d' % (tag, int(yy)), sx * (STREET_HALF + 0.26), sx * 60, yy - 0.02, yy + 0.02, 0.0, WALK_Z, col, M['curb'])

    # ---- pavement slab joints (natural seams across and along the footways) -----------
    jm = M['joint']
    for sx, tag in ((1, 'R'), (-1, 'L')):
        for (y0, y1) in ((-16, CROSS0 - 0.4), (CROSS1 + 0.4, 214)):
            yy = ceil(y0 / 2.6) * 2.6 + 0.8
            while yy < y1:
                wbox('PJOINT_%s_%d' % (tag, int(yy * 10)), sx * (STREET_HALF + 0.27), sx * XFACE, yy - 0.011, yy + 0.011,
                     WALK_Z - 0.002, WALK_Z + 0.0022, col, jm)
                yy += 2.6
        xj = sx * (STREET_HALF + 0.27 + 2.08)
        for (y0, y1) in ((-16, CROSS0 - 0.4), (CROSS1 + 0.4, 214)):
            wbox('PJOINT_L_%s_%d' % (tag, int(y0)), xj - 0.011, xj + 0.011, y0, y1, WALK_Z - 0.002, WALK_Z + 0.0022, col, jm)
        # a few extra kerb-stone joints (short dark slots on the kerb top)
        for yy in range(-8, 210, 4):
            if CROSS0 - 1 < yy < CROSS1 + 1:
                continue
            wbox('KJOINT_%s_%d' % (tag, yy), sx * (STREET_HALF + 0.02), sx * (STREET_HALF + 0.24), yy - 0.012, yy + 0.012,
                 WALK_Z + 0.010, WALK_Z + 0.0165, col, jm)

    # ---- road markings ---------------------------------------------------------------
    zt = 0.004
    # zebra at y = 13.5 .. 16.7 (under the guide's entrance, behind it mid-shot)
    x = -7.05
    i = 0
    while x < 7.0:
        wbox('ZEBRA_%02d' % i, x, x + 0.50, 13.5, 16.7, 0.0, zt + 0.002, col, M['line'], bevel=0.0)
        x += 1.02
        i += 1
    # centre line: 3 m dash / 6 m gap
    y = 20.0
    i = 0
    while y < 82.0:
        wbox('DASH_C_%02d' % i, -0.065, 0.065, y, y + 3.0, 0.0, zt + 0.002, col, M['line'])
        y += 9.0
        i += 1
    # lane / parking separation dashes at |x| = 5.15
    for sx in (-1, 1):
        y = 20.0
        i = 0
        while y < 82.0:
            wbox('DASH_L%d_%02d' % (sx, i), sx * 5.15 - 0.055, sx * 5.15 + 0.055, y, y + 1.6, 0.0, zt + 0.002, col, M['line'])
            y += 3.6
            i += 1
    # stop line before the junction + zebra at the junction
    wbox('STOPLINE', 0.10, 7.6, 82.6, 83.0, 0.0, zt + 0.002, col, M['line'])
    x = -7.05
    i = 0
    while x < 7.0:
        wbox('ZEBRA2_%02d' % i, x, x + 0.50, 80.9, 82.3, 0.0, zt + 0.002, col, M['line'])
        x += 1.02
        i += 1
    # far zebra beyond the junction
    x = -7.05
    i = 0
    while x < 7.0:
        wbox('ZEBRA3_%02d' % i, x, x + 0.50, 99.6, 102.6, 0.0, zt + 0.002, col, M['line'])
        x += 1.02
        i += 1
    # second centre dash stretch beyond the junction
    y = 105.0
    i = 0
    while y < 230.0:
        wbox('DASH_C2_%02d' % i, -0.065, 0.065, y, y + 3.0, 0.0, zt + 0.002, col, M['line'])
        y += 9.0
        i += 1

    # ---- manholes + gutter grates -----------------------------------------------------
    for k, (mx, my) in enumerate(((2.95, 5.6), (-2.6, 24.0), (1.9, 47.0), (-0.8, 67.0), (2.3, 108.0))):
        cyl('MANHOLE_%d' % k, 0.40, 0.014, (mx, my, zt + 0.004), col, M['manhole'], segs=40)
        torus('MANHOLE_RIM_%d' % k, 0.405, 0.016, col, M['iron'], segs=44, tsegs=8, loc=(mx, my, zt + 0.004), scale=(1, 1, 0.45))
    for sx in (-1, 1):
        for k, my in enumerate((9.0, 31.0, 55.0, 73.0, 110.0)):
            wbox('GRATE_%d_%d' % (sx, k), sx * 7.42, sx * 7.86, my, my + 0.42, 0.0, 0.012, col, M['manhole'])

    # ---- fallen leaves on the road edge and pavements ---------------------------------
    leaf_cols = ['#87491F', '#9A5823', '#733A1B', '#9C6A2B', '#6A4A23', '#8A5A24']
    leaf_bms = {}
    for c in leaf_cols:
        leaf_bms[c] = bmesh.new()
    # curb-biased clusters (natural drifts near the gutters and tree pits), sparse centre
    spots = [(5.9, 9.0, 1.0), (6.4, 13.4, 1.2), (-6.2, 10.5, 1.1), (-6.0, 16.0, 1.0), (6.3, 20.5, 1.2),
             (-6.5, 23.0, 1.2), (5.8, 29.0, 1.3), (-6.0, 33.5, 1.2), (6.5, 40.0, 1.4), (-6.4, 43.5, 1.3),
             (5.9, 52.0, 1.3), (-6.2, 57.0, 1.3), (3.2, 19.5, 0.8), (-3.5, 21.5, 0.8), (2.3, 6.4, 0.62),
             (-2.6, 8.2, 0.58), (1.1, 11.0, 0.68), (-1.5, 14.5, 0.62), (2.0, 32.0, 0.66), (-2.2, 39.0, 0.66)]
    leaf_idx = 0
    for (cx, cy, cr) in spots:
        n = int(11 * cr)
        for j in range(n):
            a = rng.u(0, 2 * pi)
            rr = cr * (rng.random() ** 0.7)
            px, py = cx + cos(a) * rr, cy + sin(a) * rr * 1.3
            if abs(px) > XFACE - 0.3:
                continue
            pz = WALK_Z + 0.006 if abs(px) > STREET_HALF + 0.26 else 0.006
            if abs(px) < STREET_HALF + 0.26 and abs(px) > STREET_HALF - 0.05:
                continue
            colhex = rng.pick(leaf_cols)
            bm = leaf_bms[colhex]
            s = rng.u(0.055, 0.105)
            rot = rng.u(0, 2 * pi)
            tilt = rng.signed(0.28)
            cr_, sr_ = cos(rot), sin(rot)
            # 5-point ovate leaf, slightly folded
            pts = [(0.0, -s * 1.0, 0.0), (-s * 0.62, -s * 0.15, s * 0.10), (0.0, s * 1.15, 0.0),
                   (s * 0.62, -s * 0.15, s * 0.10), (0.0, s * 0.05, -s * 0.06)]
            vs = []
            for (lx, ly, lz) in pts:
                wx = lx * cr_ - ly * sr_
                wy = lx * sr_ + ly * cr_
                wz = lz + wy * tilt
                vs.append(bm.verts.new((px + wx, py + wy, pz + abs(wz) * 0.5 + 0.002)))
            try:
                bm.faces.new([vs[0], vs[1], vs[4]])
                bm.faces.new([vs[1], vs[2], vs[4]])
                bm.faces.new([vs[2], vs[3], vs[4]])
                bm.faces.new([vs[3], vs[0], vs[4]])
            except ValueError:
                pass
            leaf_idx += 1
    for c, bm in leaf_bms.items():
        if len(bm.faces):
            bm.normal_update()
            ob = bpy.data.objects.new('LEAVES_%s' % c.strip('#'), bpy.data.meshes.new('LEAVES_%s' % c.strip('#')))
            bm.to_mesh(ob.data); bm.free()
            ob.data.materials.append(simple('ENV_LEAF_%s' % c.strip('#'), c, rough=0.62, spec=0.35))
            col.objects.link(ob)
            ob.data.polygons.foreach_set('use_smooth', [True] * len(ob.data.polygons))
        else:
            bm.free()


# --------------------------------------------------------------------------------------
# BUILDINGS
# --------------------------------------------------------------------------------------
SHOPS = ['LIBRAIRIE', 'CAFÉ DE PARIS', 'PHARMACIE', 'BOULANGERIE', 'GALERIE 9', 'TABAC', 'FLEURISTE',
         'DISQUES', 'HORLOGERIE', 'ÉPICERIE', 'MAISON LUNE', 'LE COMPTOIR', 'PRESSE', 'PÂTISSERIE',
         'ANTIQUITÉS', 'OPTICIEN', 'CAVES & VINS', 'LE PETIT SUD']
SHOP_STYLES = [
    # fascia colour, text colour, frame, interior tone, interior strength, awning
    ('#152E26', '#E4D6B4', 'green', '#FFC98A', 2.3, 1),
    ('#111317', '#F0E6D2', 'black', '#FFB870', 2.0, 0),
    ('#2B1518', '#EAD9B8', 'brown', '#FFC27A', 2.4, 2),
    ('#122238', '#E8DCC0', 'navy', '#FFE0B0', 2.2, None),
    ('#E2D8C2', '#2B2620', 'cream', '#FFD9A0', 1.9, 3),
    ('#3A2A16', '#F2E3C0', 'brown', '#FFCF90', 2.1, 1),
]

STYLE_DEF = {
    # ground floor height, upper floor height, window w/h, spacing, roof, frame
    'haussmann': dict(gh=4.35, fh=3.08, ww=1.16, wh=2.28, sill=0.30, sp=2.72, roof='mansard', frame='cream', balcony=1),
    'stone': dict(gh=4.15, fh=3.02, ww=1.18, wh=1.92, sill=0.86, sp=2.66, roof='cornice', frame='white', balcony=0),
    'brick': dict(gh=4.05, fh=2.92, ww=1.12, wh=1.84, sill=0.88, sp=2.58, roof='cornice', frame='green', balcony=0),
    'modern': dict(gh=4.2, fh=3.25, ww=1.95, wh=1.65, sill=0.80, sp=3.3, roof='flat', frame='black', balcony=0),
}


def make_building(col, name, side, y0, width, depth, style, floors, variant, seed, shop=True,
                  detail=True, ground_shop_units=None):
    """One building.  side=+1 -> right row (facade at +XFACE, body toward +X)."""
    rng = RNG(seed)
    S = STYLE_DEF[style]
    gh, fh = S['gh'], S['fh']
    H = gh + floors * fh
    parts = []
    def X(d):
        return side * (XFACE + d)
    def wb(nm, mat, d0, d1, u0, u1, z0, z1, bevel=0.0, uv=False, uv_scale=1.0, rot=None):
        xa, xb = X(d0), X(d1)
        ob = wbox('%s_%s' % (name, nm), min(xa, xb), max(xa, xb), y0 + u0, y0 + u1, z0, z1, col, mat,
                  bevel=bevel, uv=uv, uv_scale=uv_scale)
        parts.append(ob)
        return ob

    wallm = wall_mat(style, variant)
    trimm = wall_mat('trim', variant)
    frame_name = S['frame']
    framem = {'cream': MATS_G['frame_cream'], 'white': MATS_G['frame_white'], 'green': MATS_G['frame_green'],
              'brown': MATS_G['frame_brown'], 'black': MATS_G['shopframe']}[frame_name]
    wall_t = 0.64

    def P(u, d, z):
        return (X(d), y0 + u, z)

    # ---- facade layout (openings in facade coordinates) ---------------------------------
    openings = []          # (u0, u1, z0, z1, kind, info)
    # upper floors
    nwin = max(1, int(round((width - 1.6) / S['sp'])))
    margin = (width - (nwin - 1) * S['sp'] - S['ww']) * 0.5
    for f in range(floors):
        zf = gh + f * fh
        for i in range(nwin):
            u0 = margin + i * S['sp']
            if style == 'modern':
                ww_, wh_, sill_ = S['ww'], S['wh'], S['sill']
            else:
                ww_, wh_, sill_ = S['ww'], S['wh'], S['sill']
            openings.append((u0, u0 + ww_, zf + sill_, zf + sill_ + wh_, 'win', dict(f=f, i=i, w=ww_, h=wh_)))
    # ground floor: shops or windows + door
    shop_units = []
    if shop:
        nu = ground_shop_units or (2 if width > 9.5 else 1)
        if width > 15.5:
            nu = 3
        uw = width / nu
        for k in range(nu):
            uc = (k + 0.5) * uw
            sw = min(uw - 1.35, 4.4)
            if sw < 2.0:
                sw = uw - 0.9
            u0 = uc - sw * 0.5
            openings.append((u0, u0 + sw, 0.42, 3.05, 'shop', dict(k=k, w=sw, st=rng.pick(SHOP_STYLES))))
            shop_units.append((u0, u0 + sw, k))
            # door beside the window (except narrow units)
            if rng.chance(0.75) and uw - sw > 1.25:
                du = u0 + sw + 0.14 if rng.chance(0.5) else u0 - 1.16
                if du > 0.1 and du + 1.02 < width - 0.1:
                    openings.append((du, du + 1.02, 0.14, 2.46, 'door', dict(k=k)))
    else:
        for i in range(nwin):
            u0 = margin + i * S['sp']
            openings.append((u0, u0 + S['ww'], 1.0, 1.0 + 1.75, 'win', dict(f=0, i=i, w=S['ww'], h=1.75)))
        du = width * 0.5 - 0.62
        openings.append((du, du + 1.24, 0.14, 2.72, 'door', dict(k=0)))

    # ---- wall slab with real openings (boolean) ------------------------------------------
    wall = wbox('%s_WALL' % name, min(X(0), X(wall_t)), max(X(0), X(wall_t)), y0, y0 + width, 0.0, H, col, wallm,
                uv=True, uv_scale=1.0)
    cutters = []
    for (u0, u1, z0, z1, kind, info) in openings:
        cutters.append(wbox('%s_cut' % name, X(-0.10), X(wall_t + 0.10), y0 + u0, y0 + u1, z0, z1, col, None))
    cutter = join(cutters, '%s_CUTTER' % name)
    bmod = wall.modifiers.new('Openings', 'BOOLEAN')
    bmod.operation = 'DIFFERENCE'
    bmod.object = cutter
    bmod.solver = 'EXACT'
    bake(wall)
    bpy.data.objects.remove(cutter, do_unlink=True)
    # re-apply box UVs on the boolean result so textures stay continuous
    try:
        from v4_core import apply_box_uv
        bm = bmesh.new()
        bm.from_mesh(wall.data)
        bm.normal_update()
        # keep existing UV layer but rewrite by projection
        apply_box_uv(bm, 1.0)
        bm.to_mesh(wall.data)
        bm.free()
    except Exception as e:
        log('uv rewrite failed', name, e)
    parts.append(wall)
    glass_m = MATS_G['window_dark']

    # ---- reveal lining + frames + glass + rooms ------------------------------------------
    for (u0, u1, z0, z1, kind, info) in openings:
        ua, ub = y0 + u0, y0 + u1
        ww_ = u1 - u0
        wh_ = z1 - z0
        uc = (ua + ub) * 0.5
        zc = (z0 + z1) * 0.5
        if kind == 'win':
            fr = info.get('f', 0)
            # glass pane at d = 0.42
            parts.append(wbox('%s_gl' % name, min(X(0.42), X(0.44)), max(X(0.42), X(0.44)), ua, ub, z0, z1, col, glass_m))
            # frame: 4 bars + mullions
            fw = 0.075
            fd0, fd1 = 0.36, 0.46
            for (a0, a1, b0, b1) in ((u0, u0 + fw, z0, z1), (u1 - fw, u1, z0, z1), (u0, u1, z0, z0 + fw), (u0, u1, z1 - fw, z1)):
                parts.append(wbox('%s_fr' % name, min(X(fd0), X(fd1)), max(X(fd0), X(fd1)), y0 + a0, y0 + a1, b0, b1, col, framem))
            # mullions: vertical centre + horizontal at 1/3 - 2/3 depending on height
            parts.append(wbox('%s_mv' % name, min(X(fd0 + 0.02), X(fd1 - 0.02)), max(X(fd0 + 0.02), X(fd1 - 0.02)), uc - 0.028, uc + 0.028, z0 + fw, z1 - fw, col, framem))
            if wh_ > 1.6:
                zh = z0 + wh_ * (0.66 if style == 'haussmann' else 0.56)
                parts.append(wbox('%s_mh' % name, min(X(fd0 + 0.02), X(fd1 - 0.02)), max(X(fd0 + 0.02), X(fd1 - 0.02)), ua + fw, ub - fw, zh - 0.030, zh + 0.030, col, framem))
            # sill
            parts.append(wbox('%s_sill' % name, min(X(-0.09), X(0.30)), max(X(-0.09), X(0.30)), ua - 0.12, ub + 0.12, z0 - 0.095, z0 + 0.01, col, trimm, bevel=0.015))
            # lintel moulding
            if detail and style in ('haussmann', 'stone', 'brick'):
                parts.append(wbox('%s_lint' % name, min(X(-0.05), X(0.20)), max(X(-0.05), X(0.20)), ua - 0.10, ub + 0.10, z1, z1 + 0.13, col, trimm, bevel=0.02))
            # shutters (folded open on the wall or closed over the window)
            if detail and style in ('haussmann', 'stone', 'brick') and rng.random() < 0.72:
                shm = {'cream': MATS_G['shutter'], 'white': MATS_G['shutter'], 'green': MATS_G['shutter_green'],
                       'brown': MATS_G['shutter'], 'black': MATS_G['shutter_grey']}[frame_name]
                if rng.random() < 0.24:
                    # closed shutters (two leaves covering the opening)
                    mid = uc
                    parts.append(wbox('%s_shc' % name, min(X(-0.065), X(0.03)), max(X(-0.065), X(0.03)), ua + 0.01, mid - 0.012, z0 + 0.01, z1 - 0.01, col, shm, bevel=0.012))
                    parts.append(wbox('%s_shc' % name, min(X(-0.065), X(0.03)), max(X(-0.065), X(0.03)), mid + 0.012, ub - 0.01, z0 + 0.01, z1 - 0.01, col, shm, bevel=0.012))
                else:
                    for sgn in (-1, 1):
                        if sgn < 0:
                            a0, a1 = u0 - ww_ * 0.5 - 0.02, u0 - 0.02
                        else:
                            a0, a1 = u1 + 0.02, u1 + ww_ * 0.5 + 0.02
                        parts.append(wbox('%s_sho' % name, min(X(-0.055), X(0.02)), max(X(-0.055), X(0.02)),
                                          y0 + a0, y0 + a1, z0 + 0.01, z1 - 0.01, col, shm, bevel=0.012))
            # interior room panel (lit or dark)
            lit = (rng.random() < (0.52 if fi_lit(style) else 0.3))
            if lit:
                tone = rng.pick(['#FFD9A6', '#FFC98A', '#FFE3BC', '#FFB870', '#F7E2C0'])
                rm = room_mat(tone, rng.u(1.1, 2.6))
            else:
                rm = room_mat('#2A3442', 0.06)
            parts.append(wbox('%s_room' % name, min(X(0.90), X(0.92)), max(X(0.90), X(0.92)), ua - 0.22, ub + 0.22, z0 - 0.22, z1 + 0.22, col, rm))
            # silhouettes inside lit rooms (curtains / furniture) for depth
            if lit and rng.random() < 0.6:
                hfrac = rng.u(0.25, 0.55)
                parts.append(wbox('%s_curt' % name, min(X(0.80), X(0.82)), max(X(0.80), X(0.82)), ua, ua + ww_ * hfrac, z0, z1, col, MATS_G['frame_brown']))
            # window flower boxes on some upper floors (greenery / autumn blooms)
            if detail and style in ('haussmann', 'stone', 'brick') and fr >= 1 and rng.random() < 0.24:
                fbm = MATS_G.get('_flowerbox')
                if fbm is None:
                    fbm = simple('ENV_FLOWERBOX', '#2B2622', rough=0.6, spec=0.35, metal=0.2)
                    MATS_G['_flowerbox'] = fbm
                parts.append(wbox('%s_fbox' % name, min(X(-0.30), X(-0.06)), max(X(-0.30), X(-0.06)),
                                  ua + 0.10, ub - 0.10, z0 - 0.26, z0 - 0.10, col, fbm, bevel=0.015))
                fcol = rng.choice(('#536B2C', '#5F7630', '#A8452A', '#B5562E', '#6E7F2E'))
                fm = MATS_G.get('_flower_' + fcol)
                if fm is None:
                    fm = simple('ENV_FLOWER_' + fcol.strip('#'), fcol, rough=0.65, spec=0.25, sss=0.15)
                    MATS_G['_flower_' + fcol] = fm
                for j in range(3):
                    uj = ua + 0.24 + j * ((ub - ua) - 0.48) / 2.0
                    parts.append(sphere('%s_fbloom' % name, rng.uniform(0.075, 0.105),
                                        (X(-0.185) + rng.signed(0.02), uj, z0 - 0.01 + rng.signed(0.02)), col, fm,
                                        segs=10, rings=6, scale=(1.0, 1.25, 0.75)))
        elif kind == 'door':
            fwo = 0.07
            parts.append(wbox('%s_dgl' % name, min(X(0.44), X(0.46)), max(X(0.44), X(0.46)), ua, ub, z0, z1, col, glass_m))
            # door leaf frame
            parts.append(wbox('%s_df' % name, min(X(-0.02), X(0.10)), max(X(-0.02), X(0.10)), u0 - 0.10, u0, z0, z1 + 0.12, col, trimm, bevel=0.015))
            parts.append(wbox('%s_df2' % name, min(X(-0.02), X(0.10)), max(X(-0.02), X(0.10)), u1, u1 + 0.10, z0, z1 + 0.12, col, trimm, bevel=0.015))
            parts.append(wbox('%s_df3' % name, min(X(-0.02), X(0.10)), max(X(-0.02), X(0.10)), u0 - 0.10, u1 + 0.10, z1, z1 + 0.12, col, trimm, bevel=0.015))
            parts.append(wbox('%s_dfr' % name, min(X(0.40), X(0.48)), max(X(0.40), X(0.48)), u0, u1, z0, z1, col, framem))
            parts.append(wbox('%s_dp' % name, min(X(0.38), X(0.42)), max(X(0.38), X(0.42)), ua + 0.12, ub - 0.12, z0 + 0.10, z0 + 1.0, col, MATS_G['frame_green'] if rng.chance(0.5) else framem, bevel=0.01))
            rm = room_mat('#FFD9A6', rng.u(1.0, 1.8)) if rng.random() < 0.55 else room_mat('#2A3442', 0.06)
            parts.append(wbox('%s_droom' % name, min(X(0.88), X(0.90)), max(X(0.88), X(0.90)), ua - 0.15, ub + 0.15, z0, z1 + 0.15, col, rm))
            # step
            parts.append(wbox('%s_step' % name, min(X(-0.34), X(0.3)), max(X(-0.34), X(0.3)), ua - 0.12, ub + 0.12, 0.0, 0.155, col, MATS_G['curb'], bevel=0.02))
        elif kind == 'shop':
            _shop_front(col, parts, rng, name, side, y0, X, wb, u0, u1, gh, info, framem, detail)
            # interior room panel + silhouettes
            st = info['st']
            rm = room_mat(st[3], st[4])
            parts.append(wbox('%s_sroom' % name, min(X(1.75), X(1.77)), max(X(1.75), X(1.77)), ua - 0.3, ub + 0.3, 0.2, 3.3, col, rm))
            for j in range(2 if detail else 0):
                su0 = u0 + rng.u(0.3, max(0.4, (u1 - u0) - 1.0))
                sw_ = rng.u(0.45, 0.95)
                parts.append(wbox('%s_sil' % name, min(X(1.0 + 0.25 * j), X(1.45 + 0.25 * j)), max(X(1.0 + 0.25 * j), X(1.45 + 0.25 * j)),
                                  y0 + su0, y0 + min(su0 + sw_, u1), rng.u(0.45, 0.8), rng.u(1.3, 2.2), col,
                                  room_mat('#1A1612', 0.25)))

    # ---- string courses, cornices, pilasters --------------------------------------------
    if detail:
        # floor string courses
        for f in range(1, floors + 1):
            z = gh + f * fh
            hh = 0.16 if style == 'haussmann' else 0.10
            parts.append(wbox('%s_course' % name, min(X(-0.09), X(0.08)), max(X(-0.09), X(0.08)), y0 - 0.0, y0 + width, z - hh * 0.5, z + hh * 0.5, col, trimm, bevel=0.02))
        # main cornice below the roof
        parts.append(wbox('%s_cornice' % name, min(X(-0.34), X(0.10)), max(X(-0.34), X(0.10)), y0, y0 + width, H - 0.38, H, col, trimm, bevel=0.035, bseg=2))
        parts.append(wbox('%s_cornice2' % name, min(X(-0.18), X(0.10)), max(X(-0.18), X(0.10)), y0, y0 + width, H - 0.62, H - 0.38, col, trimm, bevel=0.02))
        if style in ('haussmann', 'stone', 'modern'):
            # pilasters at both ends
            for uu in (0.16, width - 0.16 - 0.42):
                parts.append(wbox('%s_pil' % name, min(X(-0.075), X(0.04)), max(X(-0.075), X(0.04)), y0 + uu, y0 + uu + 0.42, gh, H - 0.4, col, trimm, bevel=0.02))

    # ---- balconies -----------------------------------------------------------------------
    if detail and S['balcony'] and style == 'haussmann':
        for f in (1, floors - 1):
            if f >= floors:
                continue
            zf = gh + f * fh
            bz = zf + 0.02
            # slab
            parts.append(wbox('%s_bslab' % name, min(X(-0.78), X(0.10)), max(X(-0.78), X(0.10)), y0 + 0.05, y0 + width - 0.05, bz - 0.16, bz, col, trimm, bevel=0.03))
            # console brackets
            nb = max(2, int(width / 2.6))
            for k in range(nb):
                uu = 0.35 + k * (width - 0.7) / max(1, nb - 1)
                parts.append(wbox('%s_bcon' % name, min(X(-0.55), X(-0.02)), max(X(-0.55), X(-0.02)), y0 + uu - 0.07, y0 + uu + 0.07, bz - 0.42, bz - 0.16, col, trimm, bevel=0.02))
            # railing: top rail, bottom rail + balusters
            rd = -0.74
            parts.append(wbox('%s_brail' % name, min(X(rd), X(rd + 0.055)), max(X(rd), X(rd + 0.055)), y0 + 0.06, y0 + width - 0.06, bz + 0.93, bz + 0.99, col, MATS_G['iron']))
            parts.append(wbox('%s_brail2' % name, min(X(rd), X(rd + 0.04)), max(X(rd), X(rd + 0.04)), y0 + 0.06, y0 + width - 0.06, bz + 0.10, bz + 0.14, col, MATS_G['iron']))
            nb2 = int((width - 0.12) / 0.155)
            for k in range(nb2 + 1):
                uu = 0.06 + k * (width - 0.12) / nb2
                parts.append(wbox('%s_bbal' % name, min(X(rd + 0.016), X(rd + 0.040)), max(X(rd + 0.016), X(rd + 0.040)), y0 + uu - 0.012, y0 + uu + 0.012, bz + 0.14, bz + 0.93, col, MATS_G['iron']))
            # end returns
            for uu in (0.06, width - 0.12):
                parts.append(wbox('%s_bret' % name, min(X(-0.74), X(0.02)), max(X(-0.74), X(0.02)), y0 + uu, y0 + uu + 0.055, bz + 0.93, bz + 0.99, col, MATS_G['iron']))
                parts.append(wbox('%s_bret2' % name, min(X(-0.74), X(0.02)), max(X(-0.74), X(0.02)), y0 + uu, y0 + uu + 0.04, bz + 0.10, bz + 0.14, col, MATS_G['iron']))
                for k in range(1, 6):
                    dd = -0.74 + k * 0.125
                    parts.append(wbox('%s_bretb' % name, min(X(dd - 0.012), X(dd + 0.012)), max(X(dd - 0.012), X(dd + 0.012)), y0 + uu, y0 + uu + 0.03, bz + 0.14, bz + 0.93, col, MATS_G['iron']))

    # ---- corner quoins (dressed stone) on haussmann / stone facades ---------------------
    if detail and style in ('haussmann', 'stone') and rng.random() < 0.85:
        qm = wall_mat('trim', variant + 1)
        nq = 2 + floors
        dq = (H - 4.6) / nq
        for k in range(nq):
            zq = 4.2 + k * dq
            hq = dq * 0.52
            for side_u in (0, 1):
                wq = 0.62 if (k % 2 == 0) else 0.42
                ua0, ua1 = (0.0, wq) if side_u == 0 else (width - wq, width)
                parts.append(wbox('%s_quoin' % name, min(X(-0.055), X(0.02)), max(X(-0.055), X(0.02)),
                                  y0 + ua0, y0 + ua1, zq, zq + hq, col, qm, bevel=0.018))

    # ---- roof -------------------------------------------------------------------------
    roof = S['roof']
    if roof == 'mansard':
        mh = 2.55
        setb = 0.42
        # sloped zinc mansard (loft of 2 rectangles) + flat top
        p0 = X(0.0)
        p1 = X(setb)
        p2 = X(depth - 0.5)
        top0 = H
        top1 = H + mh
        # front slope
        parts.append(loft('%s_mslope' % name, [[(p0, y0, top0), (p0, y0 + width, top0), (p0, y0 + width, top0 + 0.0)],
                                              [(p1, y0 + setb, top1), (p1, y0 + width - setb, top1), (p1, y0 + width - setb, top1)]],
                          col, MATS_G['roof_slate'], caps=False, smooth=False, closed=False))
        # simpler: big slanted slab boxes
        parts[-1] = None
        parts = [p for p in parts if p is not None]
        ang = atan2(mh, setb)
        slab = wbox('%s_mslab' % name, min(X(-0.05), X(setb + 0.22)), max(X(-0.05), X(setb + 0.22)), y0 + 0.05, y0 + width - 0.05, H - 0.02, H + 0.34, col, MATS_G['roof_slate'], uv=True)
        # rotate the slab around its front-bottom edge to lean back
        pivot = Vector((X(-0.05), y0 + width * 0.5, H))
        slab.data.transform(__import__('mathutils').Matrix.Translation(-pivot) @ __import__('mathutils').Matrix.Rotation(-side * ang, 4, 'Y') @ __import__('mathutils').Matrix.Translation(pivot))
        parts.append(slab)
        # upper flat part of the mansard (zinc)
        parts.append(wbox('%s_mtop' % name, min(X(setb + 0.14), X(depth - 0.4)), max(X(setb + 0.14), X(depth - 0.4)), y0 + setb - 0.06, y0 + width - setb + 0.06, H + mh - 0.35, H + mh, col, MATS_G['zinc']))
        # top ridge cap
        parts.append(wbox('%s_mcap' % name, min(X(setb), X(setb + 0.30)), max(X(setb), X(setb + 0.30)), y0 + setb - 0.15, y0 + width - setb + 0.15, H + mh - 0.06, H + mh + 0.10, col, MATS_G['zinc']))
        # dormer windows on the slope
        nd = max(1, int(width / 3.4))
        for k in range(nd):
            uc = width * (k + 0.5) / nd
            dz = H + 0.55
            dd = 0.34
            parts.append(wbox('%s_dorm' % name, min(X(dd - 0.55), X(dd + 0.4)), max(X(dd - 0.55), X(dd + 0.4)), y0 + uc - 0.72, y0 + uc + 0.72, dz, dz + 1.35, col, MATS_G['zinc'], bevel=0.03))
            parts.append(wbox('%s_dormg' % name, min(X(dd - 0.575), X(dd - 0.55)), max(X(dd - 0.575), X(dd - 0.55)), y0 + uc - 0.50, y0 + uc + 0.50, dz + 0.16, dz + 1.14, col, MATS_G['window_dark']))
            parts.append(wbox('%s_dormf' % name, min(X(dd - 0.59), X(dd - 0.55)), max(X(dd - 0.59), X(dd - 0.55)), y0 + uc - 0.56, y0 + uc + 0.56, dz + 0.10, dz + 1.20, col, framem, bevel=0.02))
            parts.append(wbox('%s_dormg2' % name, min(X(dd - 0.605), X(dd - 0.59)), max(X(dd - 0.605), X(dd - 0.59)), y0 + uc - 0.44, y0 + uc + 0.44, dz + 0.20, dz + 1.10, col, MATS_G['window_dark']))
            if rng.random() < 0.35:
                parts.append(wbox('%s_dormroom' % name, min(X(dd - 0.606), X(dd - 0.60)), max(X(dd - 0.606), X(dd - 0.60)), y0 + uc - 0.5, y0 + uc + 0.5, dz + 0.15, dz + 1.15, col, room_mat('#FFC98A', rng.u(1.0, 1.8))))
        # chimney stacks with terracotta pots
        nch = max(1, int(width / 7.0))
        for k in range(nch):
            uc = width * (k + 0.5) / nch + rng.signed(0.8)
            uc = clamp(uc, 0.9, width - 0.9)
            cw_ = rng.u(0.75, 1.25)
            ch = rng.u(1.4, 2.2)
            parts.append(wbox('%s_chim' % name, min(X(1.5), X(2.3)), max(X(1.5), X(2.3)), y0 + uc - cw_ * 0.5, y0 + uc + cw_ * 0.5, H + mh - 0.2, H + mh + ch, col, wall_mat('brick', variant + 1) if rng.chance(0.5) else wall_mat('trim', 2)))
            parts.append(wbox('%s_chimcap' % name, min(X(1.44), X(2.36)), max(X(1.44), X(2.36)), y0 + uc - cw_ * 0.55, y0 + uc + cw_ * 0.55, H + mh + ch, H + mh + ch + 0.12, col, trimm, bevel=0.02))
            for q in range(int(cw_ / 0.26)):
                uq = uc - cw_ * 0.5 + 0.16 + q * 0.26
                parts.append(cyl('%s_pot' % name, 0.075, 0.36, (X(1.9), y0 + uq, H + mh + ch + 0.30), col, MATS_G['roof_terracotta'], segs=12, r2=0.06))
    elif roof == 'flat':
        # parapet + recessed roof plant
        parts.append(wbox('%s_parapet' % name, min(X(-0.05), X(0.22)), max(X(-0.05), X(0.22)), y0, y0 + width, H, H + 0.85, col, trimm, bevel=0.03))
        parts.append(wbox('%s_parapet2' % name, min(X(0.22), X(depth)), max(X(0.22), X(depth)), y0, y0 + width, H - 0.2, H + 0.2, col, wall_mat('modern', variant)))
        for k in range(2):
            uu = width * (0.3 + 0.4 * k) + rng.signed(0.8)
            parts.append(wbox('%s_hvac' % name, min(X(2.0), X(3.6)), max(X(2.0), X(3.6)), y0 + uu - 0.9, y0 + uu + 0.9, H + 0.2, H + 1.5, col, MATS_G['zinc'], bevel=0.04))
    else:
        # stone / brick: low pitched terracotta roof behind a cornice + parapet
        parts.append(wbox('%s_parapet' % name, min(X(-0.06), X(0.26)), max(X(-0.06), X(0.26)), y0, y0 + width, H, H + 0.62, col, trimm, bevel=0.025))
        parts.append(wbox('%s_roof' % name, min(X(0.3), X(depth - 0.4)), max(X(0.3), X(depth - 0.4)), y0, y0 + width, H + 0.55, H + 1.15, col, MATS_G['roof_terracotta']))
        nch = max(1, int(width / 8.0))
        for k in range(nch):
            uc = clamp(width * (k + 0.5) / nch + rng.signed(0.7), 0.9, width - 0.9)
            parts.append(wbox('%s_chim' % name, min(X(1.2), X(1.9)), max(X(1.2), X(1.9)), y0 + uc - 0.45, y0 + uc + 0.45, H + 0.5, H + rng.u(2.1, 2.7), col, wall_mat('brick' if style == 'brick' else 'trim', variant)))

    # ---- drainpipes ---------------------------------------------------------------------
    if detail:
        for uu in (0.10, width - 0.10):
            tube('%s_pipe' % name, [P(uu, -0.055, 0.32), P(uu, -0.055, H * 0.5), P(uu, -0.055, H - 0.42), P(uu, -0.20, H - 0.45)],
                 [0.055, 0.055, 0.055, 0.055], col, MATS_G['zinc'], segs=8)

    bld = join(parts, name)
    return bld, H


def fi_lit(style):
    return True


def _shop_front(col, parts, rng, name, side, y0, X, wb, u0, u1, gh, info, framem, detail):
    """Shop window frame, fascia sign, awning and door.  info carries 'k', 'w', 'st'."""
    st = info['st']
    ua, ub = y0 + u0, y0 + u1
    uc = (ua + ub) * 0.5
    # stall riser + frame
    parts.append(wbox('%s_sriser' % name, min(X(0.30), X(0.46)), max(X(0.30), X(0.46)), ua, ub, 0.0, 0.50, col, MATS_G['shopwood'] if st[2] != 'cream' else framem, bevel=0.012))
    parts.append(wbox('%s_sgl' % name, min(X(0.40), X(0.42)), max(X(0.40), X(0.42)), ua, ub, 0.42, 3.05, col, MATS_G['window_dark']))
    fw = 0.085
    fm = MATS_G['shopframe'] if st[2] != 'cream' else framem
    for (a0, a1, b0, b1) in ((u0, u0 + fw, 0.0, 3.05), (u1 - fw, u1, 0.0, 3.05), (u0, u1, 0.42, 0.42 + fw), (u0, u1, 3.05 - fw, 3.05)):
        if b1 <= 0.5 and a1 - a0 > 1.0:
            continue
        parts.append(wbox('%s_sf' % name, min(X(0.30), X(0.47)), max(X(0.30), X(0.47)), y0 + a0, y0 + a1, b0, b1, col, fm, bevel=0.01))
    # transom + centre mullion on wide shops
    parts.append(wbox('%s_st' % name, min(X(0.30), X(0.44)), max(X(0.30), X(0.44)), ua + fw, ub - fw, 2.42, 2.50, col, fm))
    if (u1 - u0) > 3.4:
        parts.append(wbox('%s_sm' % name, min(X(0.32), X(0.44)), max(X(0.32), X(0.44)), uc - 0.035, uc + 0.035, 0.5, 2.42, col, fm))
    # fascia sign
    zf0, zf1 = 3.12, 3.84
    parts.append(wbox('%s_fascia' % name, min(X(-0.10), X(0.44)), max(X(-0.10), X(0.44)), ua - 0.14, ub + 0.14, zf0, zf1, col,
                      simple('ENV_FASCIA_%s' % st[0].strip('#'), st[0], rough=0.42, spec=0.45), bevel=0.02))
    if detail:
        txt = SHOPS[(rng.randint(0, 999) + info['k'] * 5) % len(SHOPS)]
        tsize = min((ub - ua) * 0.115, 0.40)
        tmat = simple('ENV_SIGNTXT_%s' % st[1].strip('#'), st[1], rough=0.35, metal=0.3, emit=st[1], emit_strength=0.35)
        rot = (pi / 2, 0, radians(-90 * side))
        t = text('%s_sign' % name, txt, (X(-0.115), uc, (zf0 + zf1) * 0.5), col, tmat, size=tsize, rot=rot,
                 fontname='inter-tight-800.ttf', extrude=0.018, spacing=1.06, align_x='CENTER', align_y='CENTER')
        parts.append(t)
    # awning
    aw = st[5]
    if aw is not None and detail:
        am = awning_mat(aw)
        dep = 1.35
        z_a, z_b = 3.06, 2.62
        # slanted canopy: build a thin box then shear it via mesh transform
        can = wbox('%s_awn' % name, min(X(-dep), X(0.02)), max(X(-dep), X(0.02)), ua - 0.06, ub + 0.06, 0.0, 0.045, col, am)
        import mathutils
        shear = mathutils.Matrix(((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
        # tilt around the y axis (along the facade): outer edge lower
        ang = atan2(z_a - z_b, dep)
        piv = Vector((X(0.0), uc, z_a))
        can.data.transform(mathutils.Matrix.Translation(-piv) @ mathutils.Matrix.Rotation(side * ang, 4, 'Y') @ mathutils.Matrix.Translation(piv))
        parts.append(can)
        # valance hanging at the outer edge
        parts.append(wbox('%s_awnv' % name, min(X(-dep - 0.02), X(-dep + 0.02)), max(X(-dep - 0.02), X(-dep + 0.02)), ua - 0.06, ub + 0.06, z_b - 0.22, z_b + 0.02, col, am))
        # support arms
        for uu in (u0 + 0.12, u1 - 0.12):
            parts.append(tube('%s_awna' % name, [(X(-0.02), y0 + uu, z_b - 0.30), (X(-dep * 0.96), y0 + uu, z_b - 0.02)], 0.016, col, MATS_G['iron'], segs=6))
    # small hanging sign on some shops (perpendicular to the facade)
    if detail and rng.chance(0.45):
        hs = u1 + 0.02 if rng.chance(0.5) else u0 - 0.02
        parts.append(wbox('%s_hsign' % name, min(X(-0.85), X(-0.10)), max(X(-0.85), X(-0.10)), y0 + hs - 0.03, y0 + hs + 0.03, 3.42, 3.48, col, MATS_G['iron']))
        parts.append(wbox('%s_hsignb' % name, min(X(-0.82), X(-0.10)), max(X(-0.82), X(-0.10)), y0 + hs - 0.05, y0 + hs + 0.05, 2.86, 3.42, col,
                          simple('ENV_HSIGN_%s' % st[0].strip('#'), st[0], rough=0.45, emit='#FFB46A', emit_strength=0.25), bevel=0.03))


# --------------------------------------------------------------------------------------
# BUILDING ROWS
# --------------------------------------------------------------------------------------

def make_rows(col, M):
    global MATS_G
    MATS_G = M
    right = [  # (width, style, floors, variant, shop)
        (15.0, 'haussmann', 5, 1, True), (12.0, 'haussmann', 5, 0, True), (15.5, 'brick', 5, 2, True),
        (10.0, 'stone', 4, 0, True), (13.5, 'haussmann', 5, 3, True), (17.0, 'haussmann', 5, 1, True),
        (13.0, 'stone', 5, 2, True),
    ]
    left = [
        (11.0, 'stone', 5, 1, True), (15.0, 'brick', 4, 0, True), (12.5, 'haussmann', 4, 2, True),
        (16.0, 'brick', 5, 1, True), (10.5, 'stone', 4, 3, True), (14.0, 'brick', 5, 2, True),
        (17.0, 'haussmann', 4, 0, True),
    ]
    out = []
    for side, row, tag in ((1, right, 'R'), (-1, left, 'L')):
        y = -12.0
        for i, (w, style, fl, var, shop) in enumerate(row):
            nm = 'BLD_%s%d' % (tag, i)
            ob, H = make_building(col, nm, side, y, w, 14.0, style, fl, var, seed=100 + i * 7 + (0 if side > 0 else 50), shop=shop)
            out.append((ob, side, y, w, H, style))
            y += w
        assert abs(y - CROSS0) < 0.01, (tag, y)
    # rows beyond the junction (lighter detail, still real buildings)
    far_defs = [
        (16.0, 'stone', 5, 0, False), (13.0, 'modern', 5, 0, False), (18.0, 'brick', 4, 1, False),
        (14.0, 'haussmann', 5, 1, False), (15.0, 'stone', 4, 2, False), (16.0, 'modern', 6, 1, False),
        (14.0, 'brick', 4, 0, False), (18.0, 'stone', 5, 3, False), (15.0, 'haussmann', 5, 0, False),
        (16.0, 'brick', 4, 2, False),
    ]
    far_left = [
        (15.0, 'haussmann', 5, 2, False), (14.0, 'stone', 5, 0, False), (16.0, 'modern', 5, 2, False),
        (13.0, 'brick', 4, 3, False), (17.0, 'stone', 4, 1, False), (14.0, 'brick', 5, 0, False),
        (15.0, 'modern', 6, 0, False), (16.0, 'stone', 5, 2, False), (15.0, 'brick', 4, 1, False),
        (17.0, 'stone', 5, 3, False),
    ]
    for side, row, tag in ((1, far_defs, 'R'), (-1, far_left, 'L')):
        y = CROSS1 + 1.0
        for i, (w, style, fl, var, shop) in enumerate(row):
            nm = 'BLDF_%s%d' % (tag, i)
            ob, H = make_building(col, nm, side, y, w, 14.0, style, fl, var, seed=300 + i * 11 + (0 if side > 0 else 70),
                                  shop=False, detail=False)
            out.append((ob, side, y, w, H, style))
            y += w
    # wall lanterns (warm globes on iron brackets) along the right-hand shop facades
    globe = simple('ENV_SCONCE_GLOBE', '#FFD9A8', rough=0.35, emit='#FFC27C', emit_strength=4.2)
    for y in (6.4, 11.3, 18.6, 24.7, 34.6, 43.2, 50.9, 62.4, 74.6):
        nm = int(y * 10)
        wbox('SCONCE_ARM_%d' % nm, XFACE - 0.38, XFACE - 0.02, y - 0.022, y + 0.022, 4.10, 4.145, col, MATS_G['iron'])
        cyl('SCONCE_CAP_%d' % nm, 0.125, 0.05, (XFACE - 0.35, y, 4.135), col, MATS_G['iron'], segs=14, r2=0.055)
        sphere('SCONCE_GLOBE_%d' % nm, 0.085, (XFACE - 0.35, y, 4.04), col, globe, segs=16, rings=10, scale=(1, 1, 1.15))
    return out


# --------------------------------------------------------------------------------------
# TREES
# --------------------------------------------------------------------------------------
SPECIES = {
    'plane': dict(trunk_r=0.26, trunk_h=4.2, branch_r=0.12, levels=3, leaf=(0.15, 0.24), cluster=24,
                  tones=[('#5F7E2A', 1), ('#7E9231', 1), ('#9E9C38', 1), ('#B08A2C', 1)],
                  bark_tint=(0.95, 0.95, 0.82)),
    'maple': dict(trunk_r=0.15, trunk_h=2.9, branch_r=0.075, levels=3, leaf=(0.11, 0.17), cluster=22,
                  tones=[('#D2581C', 1), ('#E68626', 1), ('#B23A18', 1), ('#EFB02E', 1)],
                  bark_tint=(0.55, 0.48, 0.42)),
    'green': dict(trunk_r=0.17, trunk_h=3.2, branch_r=0.08, levels=3, leaf=(0.12, 0.19), cluster=20,
                  tones=[('#4E6E2A', 1), ('#64842C', 1), ('#3F5C24', 1), ('#86962E', 1)],
                  bark_tint=(0.55, 0.50, 0.42)),
}

LEAF_MATS = {}


def leaf_mats(tones):
    out = []
    for (c, _) in tones:
        if c not in LEAF_MATS:
            # slightly translucent leaf: translucent BSDF mixed with a diffuse/glossy principled
            LEAF_MATS[c] = simple('ENV_LEAFTREE_%s' % c.strip('#'), c, rough=0.52, spec=0.35, sss=0.35)
        out.append(LEAF_MATS[c])
    return out


def make_tree(col, name, x, y, height=10.0, crown=4.2, species='plane', seed=0, lean=(0.0, 0.0), density=1.0, leaf_scale=1.0):
    rng = RNG(seed)
    S = SPECIES[species]
    parts = []
    # --- trunk: gently bent tapered tube
    th = height * 0.46
    base = Vector((x, y, WALK_Z - 0.02))
    lx, ly = lean
    pts = [base, base + Vector((lx * 0.25, ly * 0.25, th * 0.35)), base + Vector((lx * 0.7, ly * 0.7, th * 0.72)),
           base + Vector((lx, ly, th))]
    trunk = tube('%s_trunk' % name, [tuple(p) for p in pts], [S['trunk_r'], S['trunk_r'] * 0.82, S['trunk_r'] * 0.68, S['trunk_r'] * 0.56],
                 col, textured('ENV_BARK_%s' % species, 'bark', tint=S['bark_tint'], uv_scale=0.55, nstr=0.7, rough_mul=1.0, rough_add=0.05, var=0.12, var_scale=0.9), segs=14)
    parts.append(trunk)
    # root flare
    parts.append(cyl('%s_flare' % name, S['trunk_r'] * 1.28, 0.22, (x, y, WALK_Z + 0.06), col, MATS_G['soil'], segs=14, r2=S['trunk_r']))

    # --- leaves accumulator
    lmats = leaf_mats(S['tones'])
    bms = [bmesh.new() for _ in lmats]

    def add_leaves(centre, rad, count):
        for i in range(count):
            # point in a flattened ellipsoid shell
            v = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1) * 0.72))
            if v.length < 1e-4:
                continue
            v.normalize()
            rr = rad * (0.45 + 0.55 * rng.random() ** 0.6)
            p = Vector(centre) + v * rr
            s = rng.u(*S['leaf']) * leaf_scale
            # orient roughly facing outward + random tilt
            n = (v + Vector((rng.signed(0.7), rng.signed(0.7), rng.signed(0.5)))).normalized()
            up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
            t1 = n.cross(up).normalized()
            t2 = n.cross(t1).normalized()
            bm = bms[rng.randint(0, len(bms) - 1) if rng.random() < 0.72 else 0]
            # leaf shape: 4 verts diamond with a lifted tip
            a = p + t1 * s * 0.52 + t2 * s * 0.10
            b = p + t2 * s * 1.0
            c = p - t1 * s * 0.52 + t2 * s * 0.10
            d = p - t2 * s * 0.9 + n * s * 0.16
            e = p - n * s * 0.10
            vs = [bm.verts.new(tuple(q)) for q in (a, b, c, e, d)]
            try:
                bm.faces.new([vs[0], vs[1], vs[4]])
                bm.faces.new([vs[1], vs[2], vs[4]])
                bm.faces.new([vs[2], vs[3], vs[4]])
                bm.faces.new([vs[3], vs[0], vs[4]])
            except ValueError:
                pass

    def grow(p, direction, length, radius, level):
        """Recursive branch; returns end point."""
        d = Vector(direction).normalized()
        segs = 4
        cur = Vector(p)
        pts_ = [tuple(cur)]
        rr = [radius]
        dd = d.copy()
        for k in range(segs):
            dd = (dd + Vector((rng.signed(0.22), rng.signed(0.22), rng.signed(0.12) + 0.06))).normalized()
            cur = cur + dd * (length / segs)
            pts_.append(tuple(cur))
            rr.append(radius * (1.0 - 0.34 * (k + 1) / segs))
        parts.append(tube('%s_br' % name, pts_, rr, col, MATS_G['_bark_' + species], segs=8 if level == 0 else 6))
        if level >= S['levels'] - 1:
            # twig ends carry leaf clusters
            add_leaves(cur, 0.46, int(S['cluster'] * density))
            if level >= S['levels']:
                return cur
        nchild = 3 if level == 0 else 2
        for j in range(nchild):
            ang = rng.u(0.42, 0.82) * (1 if j % 2 == 0 else -1) * (1.0 if j < 2 else 0.4)
            # rotate direction around a random perpendicular axis
            axis = Vector((rng.signed(1), rng.signed(1), rng.signed(0.35))).normalized()
            nd = (dd * cos(ang) + axis.cross(dd) * sin(ang)).normalized()
            nd = (nd + Vector((0, 0, 0.18))).normalized()
            cl = length * rng.u(0.62, 0.80)
            grow(cur, nd, cl, rr[-1] * 0.72, level + 1)
        if level >= S['levels'] - 1:
            add_leaves((cur + Vector((rng.signed(0.3), rng.signed(0.3), 0.2))), 0.40, int(S['cluster'] * 0.55 * density))
        return cur

    MATS_G['_bark_' + species] = trunk.data.materials[0]
    top = pts[-1]
    # main limbs from the top of the trunk
    nlimbs = 4 if species != 'maple' else 5
    for j in range(nlimbs):
        a = 2 * pi * j / nlimbs + rng.signed(0.3)
        spread = rng.u(0.45, 0.85)
        nd = Vector((cos(a) * spread, sin(a) * spread, 1.0)).normalized()
        start = top - Vector((0, 0, rng.u(0.0, 0.5)))
        grow(start, nd, crown * rng.u(0.42, 0.55), S['branch_r'] * rng.u(0.85, 1.1), 0)
    # a few leaves near the trunk top for fullness
    add_leaves(top + Vector((0, 0, 0.3)), crown * 0.42, int(S['cluster'] * 1.2 * density))
    # crown filler blobs at limb ends
    for j in range(10):
        a = rng.u(0, 2 * pi)
        rr = crown * rng.u(0.25, 0.62)
        add_leaves(top + Vector((cos(a) * rr, sin(a) * rr, rng.u(0.0, crown * 0.55))), 0.5, int(S['cluster'] * 0.5 * density))

    for bm, m in zip(bms, lmats):
        if len(bm.faces):
            bm.normal_update()
            me = bpy.data.meshes.new('%s_leaves_%s' % (name, m.name[-4:]))
            bm.to_mesh(me)
            me.materials.append(m)
            me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
            ob = bpy.data.objects.new(me.name, me)
            col.objects.link(ob)
            parts.append(ob)
        bm.free()
    tree = join(parts, name)
    return tree


TREES = [
    # (x, y, height, crown, species, seed, lean_x, lean_y)
    (-10.35, 5.0, 10.8, 5.3, 'maple', 62, 2.2, 0.0),      # left foreground maple (frames the avenue)
    (10.35, 6.8, 9.8, 4.6, 'green', 61, -1.9, 0.0),       # right foreground tree
    (-10.35, 11.8, 11.6, 5.8, 'plane', 3, 2.7, 0.0),      # hero plane tree, left (canopy over the road)
    (10.35, 16.5, 10.4, 5.1, 'maple', 5, -2.3, 0.0),      # autumn maple, right
    (-10.35, 24.0, 10.5, 4.6, 'maple', 8, 1.5, -0.2),
    (10.35, 30.5, 9.8, 4.4, 'plane', 12, -1.4, 0.0),
    (-10.35, 31.2, 10.2, 4.4, 'green', 63, 1.3, 0.0),
    (10.35, 36.5, 9.8, 4.3, 'maple', 64, -1.3, 0.0),
    (-10.35, 38.0, 10.2, 4.4, 'plane', 15, 1.2, 0.1),
    (10.35, 42.5, 9.4, 4.1, 'green', 19, -1.2, -0.1),
    (-10.35, 45.5, 10.2, 4.3, 'plane', 65, 1.1, 0.0),
    (10.35, 50.5, 9.8, 4.1, 'green', 66, -1.1, 0.0),
    (-10.35, 52.0, 10.0, 4.2, 'maple', 22, 1.0, 0.0),
    (10.35, 58.0, 9.5, 3.9, 'maple', 26, -1.0, 0.1),
    (-10.35, 60.0, 9.8, 4.0, 'maple', 67, 1.0, 0.0),
    (10.35, 66.0, 9.4, 3.9, 'plane', 68, -0.9, 0.0),
    (-10.35, 68.0, 9.2, 3.8, 'plane', 29, 0.9, 0.0),
    (10.35, 74.5, 8.8, 3.6, 'green', 33, -0.8, 0.0),
    (-10.35, 78.5, 9.4, 3.9, 'green', 69, 0.8, 0.0),
    (-10.35, 104.0, 9.0, 3.8, 'green', 41, 0.6, 0.0),
    (10.35, 112.0, 9.5, 4.0, 'maple', 44, -0.7, 0.0),
    (-10.35, 118.0, 9.2, 3.9, 'maple', 70, 0.6, 0.0),
    (-10.35, 124.0, 9.5, 4.0, 'plane', 47, 0.6, 0.0),
    (10.35, 124.0, 9.4, 4.0, 'plane', 71, -0.6, 0.0),
    (10.35, 136.0, 9.0, 3.8, 'green', 52, -0.6, 0.0),
    (-10.35, 138.0, 9.2, 3.9, 'green', 72, 0.5, 0.0),
    (10.35, 148.0, 9.2, 3.9, 'maple', 73, -0.5, 0.0),
    (-10.35, 150.0, 9.2, 3.9, 'maple', 74, 0.5, 0.0),
    (-10.35, 162.0, 9.0, 3.8, 'plane', 75, 0.4, 0.0),
    (10.35, 170.0, 9.0, 3.8, 'green', 76, -0.4, 0.0),
]


def make_trees(col, M):
    trees = []
    for i, (x, y, h, cr, sp, seed, lx, ly) in enumerate(TREES):
        # render-cost LOD: near trees keep full leaves; mid/far trees carry fewer, larger leaves
        # (same canopy coverage on screen, far fewer overlapping leaf polygons for Cycles)
        if y < 42:
            density, lsc = 1.05, 1.03
        elif y < 96:
            density, lsc = 0.68, 1.18
        else:
            density, lsc = 0.32, 1.65
        ob = make_tree(col, 'TREE_%02d_%s' % (i, sp), x, y, h, cr, sp, seed, (lx, ly), density, lsc)
        trees.append(ob)
        # tree pit: soil square + iron edging on the pavement
        wbox('PIT_%02d' % i, x - 0.8, x + 0.8, y - 0.8, y + 0.8, WALK_Z - 0.005, WALK_Z + 0.012, col, M['soil'])
        for (a0, a1, b0, b1) in ((x - 0.84, x + 0.84, y - 0.84, y - 0.80), (x - 0.84, x + 0.84, y + 0.80, y + 0.84),
                                 (x - 0.84, x - 0.80, y - 0.80, y + 0.80), (x + 0.80, x + 0.84, y - 0.80, y + 0.80)):
            wbox('PITEDGE_%02d' % i, a0, a1, b0, b1, WALK_Z, WALK_Z + 0.035, col, M['iron'])
    return trees


# --------------------------------------------------------------------------------------
# STREET FURNITURE: lamps, wires, bollards, bins, kiosk
# --------------------------------------------------------------------------------------

def swan_lamp(col, name, x, y, side, lit=True):
    """Swan-neck street lamp leaning over the road.  side=+1 poles on the right pavement."""
    parts = []
    mat = MATS_G['iron_green']
    # base
    parts.append(lathe('%s_base' % name, [(0.19, 0.0), (0.19, 0.10), (0.145, 0.16), (0.13, 0.55), (0.105, 0.80), (0.085, 1.0)],
                       col, mat, segs=18, loc=(x, y, WALK_Z), uv=False))
    hpole = 5.6
    parts.append(tube('%s_pole' % name, [(x, y, WALK_Z + 0.9), (x, y, WALK_Z + 3.2), (x - side * 0.06, y, WALK_Z + hpole)],
                      [0.085, 0.072, 0.062], col, mat, segs=12))
    # swan-neck arc reaching over the road
    pts = []
    rad = 1.55
    for k in range(9):
        a = (k / 8.0) * pi * 0.82
        px = x - side * (rad * (1 - cos(a)))
        pz = WALK_Z + hpole + rad * sin(a) * 0.62
        pts.append((px, y, pz))
    parts.append(tube('%s_neck' % name, pts, [0.052] * len(pts), col, mat, segs=10))
    hx, hy, hz = pts[-1]
    # lamp head (dish shade)
    parts.append(lathe('%s_head' % name, [(0.05, 0.16), (0.14, 0.14), (0.30, 0.06), (0.37, -0.02), (0.36, -0.07), (0.26, -0.03), (0.10, 0.05)],
                       col, mat, segs=28, loc=(hx, hy, hz), uv=False))
    # glowing globe
    parts.append(sphere('%s_globe' % name, 0.125, (hx, hy, hz - 0.10), col, MATS_G['bulb'], segs=20, rings=12, scale=(1, 1, 0.85)))
    parts.append(cyl('%s_cap' % name, 0.075, 0.10, (hx, hy, hz + 0.13), col, mat, segs=14))
    ob = join(parts, name)
    return ob, (hx, hy, hz - 0.10)


LAMPS = [(-8.55, 10.2, -1), (8.55, 25.5, 1), (-8.55, 41.0, -1), (8.55, 57.0, 1), (-8.55, 72.0, -1),
         (8.55, 79.5, 1), (-8.55, 108.0, -1), (8.55, 122.0, 1), (-8.55, 140.0, -1)]


def make_lamps(col, M):
    heads = []
    for i, (x, y, side) in enumerate(LAMPS):
        ob, head = swan_lamp(col, 'LAMP_%02d' % i, x, y, side)
        heads.append(head)
    return heads


def make_wires(col, M):
    mat = MATS_G['iron']
    for k, y in enumerate((18.0, 31.0, 44.5, 59.0, 71.0, 108.0, 126.0)):
        n = 3 + (k % 2)
        for j in range(n):
            z0 = 10.6 + j * 0.32 + (k % 3) * 0.25
            sag = 0.45 + 0.1 * j
            pts = []
            for q in range(13):
                t = q / 12.0
                x = lerp(-XFACE + 0.05, XFACE - 0.05, t)
                z = z0 - sag * 4 * t * (1 - t)
                pts.append((x, y + 0.12 * j, z))
            tube('WIRE_%d_%d' % (k, j), pts, 0.013, col, mat, segs=5, uv=False)


def make_street_furniture(col, M):
    rng = RNG(77)
    # bollards along the kerb near the zebra crossing and the junction
    for sx in (-1, 1):
        for y in (12.2, 12.9, 13.6, 16.8, 17.5, 18.2, 80.2, 81.0, 81.8, 100.2, 101.0, 101.8):
            x = sx * (STREET_HALF + 0.62)
            cyl('BOLLARD_%d_%d' % (sx, int(y * 10)), 0.075, 0.82, (x, y, WALK_Z + 0.41), col, M['iron_green'], segs=12, r2=0.06)
            sphere('BOLLARD_T_%d_%d' % (sx, int(y * 10)), 0.085, (x, y, WALK_Z + 0.86), col, M['iron_green'], segs=12, rings=8)
            cyl('BOLLARD_R_%d_%d' % (sx, int(y * 10)), 0.095, 0.06, (x, y, WALK_Z + 0.03), col, M['iron_green'], segs=12)
    # a couple of benches (wood slats + iron legs) on the right pavement
    bench_m = simple('ENV_BENCHWOOD', '#4A3828', rough=0.6, bump=0.2, bump_scale=40.0)
    for k, (bx, by) in enumerate(((10.4, 8.2), (-10.4, 36.0), (10.4, 62.0))):
        for sl in range(3):
            wbox('BENCH_S%d_%d' % (k, sl), bx - 0.70, bx + 0.70, by - 0.24 + sl * 0.085, by - 0.17 + sl * 0.085, WALK_Z + 0.43, WALK_Z + 0.47, col, bench_m)
        for lx in (bx - 0.58, bx + 0.58):
            wbox('BENCH_L%d_%d' % (k, int(lx * 10)), lx - 0.03, lx + 0.03, by - 0.24, by + 0.02, WALK_Z, WALK_Z + 0.45, col, M['iron'])
    # litter bins
    for k, (bx, by) in enumerate(((8.9, 11.0), (-8.9, 26.5), (8.9, 43.0), (-8.9, 61.0))):
        cyl('BIN_%d' % k, 0.24, 0.86, (bx, by, WALK_Z + 0.43), col, M['iron_green'], segs=16, r2=0.27)
        torus('BIN_R_%d' % k, 0.265, 0.022, col, M['iron'], segs=20, tsegs=6, loc=(bx, by, WALK_Z + 0.86))
    # Morris column (advertising column) on the left pavement
    kx, ky = -10.2, 20.0
    cyl('COLUMN_K', 0.78, 3.05, (kx, ky, WALK_Z + 1.52), col, M['iron_green'], segs=28)
    cyl('COLUMN_BASE', 0.92, 0.45, (kx, ky, WALK_Z + 0.22), col, M['iron_green'], segs=28, r2=0.84)
    lathe('COLUMN_DOME', [(0.86, 0.0), (0.80, 0.16), (0.56, 0.34), (0.18, 0.46), (0.06, 0.52), (0.0, 0.62)], col, M['iron_green'],
          segs=28, loc=(kx, ky, WALK_Z + 3.04), uv=False)
    sphere('COLUMN_FINIAL', 0.075, (kx, ky, WALK_Z + 3.72), col, M['iron_green'], segs=14, rings=10)
    # café terrace on the right pavement (round tables + stools, low-key life on the street)
    table_m = simple('ENV_CAFE_TOP', '#2B2723', rough=0.45, spec=0.5, metal=0.35)
    stool_m = simple('ENV_CAFE_STOOL', '#4A3828', rough=0.55, spec=0.35)
    for k, (tx, ty) in enumerate(((10.95, 18.45), (10.95, 20.05), (10.95, 21.65))):
        cyl('CAFE_T%d_TOP' % k, 0.33, 0.035, (tx, ty, WALK_Z + 0.73), col, table_m, segs=24)
        cyl('CAFE_T%d_STEM' % k, 0.035, 0.70, (tx, ty, WALK_Z + 0.36), col, M['iron_green'], segs=12)
        cyl('CAFE_T%d_BASE' % k, 0.20, 0.03, (tx, ty, WALK_Z + 0.025), col, M['iron_green'], segs=20, r2=0.16)
        for a_deg in ((30.0, 210.0) if k != 1 else (100.0, 280.0)):
            a = radians(a_deg)
            cx_, cy_ = tx + 0.58 * cos(a), ty + 0.58 * sin(a)
            nm = '%d_%d' % (k, int(a_deg))
            cyl('CAFE_ST%s_SEAT' % nm, 0.17, 0.045, (cx_, cy_, WALK_Z + 0.455), col, stool_m, segs=18)
            cyl('CAFE_ST%s_STEM' % nm, 0.028, 0.42, (cx_, cy_, WALK_Z + 0.24), col, M['iron_green'], segs=10)
            cyl('CAFE_ST%s_FOOT' % nm, 0.135, 0.025, (cx_, cy_, WALK_Z + 0.018), col, M['iron_green'], segs=16)
    # two clipped box planters marking the terrace ends
    planter_m = simple('ENV_PLANTER', '#2A2C2B', rough=0.6, spec=0.35)
    shrub_m = simple('ENV_SHRUB', '#3F5A26', rough=0.7, spec=0.25, sss=0.2)
    for k, (px, py) in enumerate(((11.65, 17.25), (11.65, 22.85))):
        wbox('TERRACE_PLANTER_%d' % k, px - 0.32, px + 0.32, py - 0.32, py + 0.32, WALK_Z, WALK_Z + 0.56, col, planter_m, bevel=0.03)
        sphere('TERRACE_SHRUB_%d' % k, 0.36, (px, py, WALK_Z + 0.88), col, shrub_m, segs=18, rings=12, scale=(0.95, 0.95, 0.9))
        sphere('TERRACE_SHRUB_%d_B' % k, 0.24, (px + 0.08, py - 0.06, WALK_Z + 1.13), col, shrub_m, segs=14, rings=10)
    # traffic light at the junction (one on each side, dark / unlit)
    for sx in (-1, 1):
        tx, ty = sx * 8.75, 83.4
        cyl('TL_POLE_%d' % sx, 0.06, 3.3, (tx, ty, WALK_Z + 1.65), col, M['iron'], segs=10, r2=0.05)
        wbox('TL_BOX_%d' % sx, tx - 0.15, tx + 0.15, ty - 0.12, ty + 0.12, WALK_Z + 2.75, WALK_Z + 3.68, col, M['iron'], bevel=0.03)
        for j, cc in enumerate(('#3A0A08', '#3A2A08', '#0A2A12')):
            sphere('TL_L%d_%d' % (sx, j), 0.085, (tx, ty - 0.10, WALK_Z + 3.50 - j * 0.26), col, simple('ENV_TL_%d' % j, cc, rough=0.2, spec=0.7), segs=12, rings=8, scale=(1, 0.4, 1))


# --------------------------------------------------------------------------------------
# SKYLINE + HILLS + TOWER MATERIAL
# --------------------------------------------------------------------------------------

def tower_mat2(name, wall='#5E574E', lit='#FFC27A', ww=3.4, wh=3.5, strength=1.6, lit_frac=0.32, seed=0.0, pane_fill=0.5):
    """Simpler & robust: Emission Colour = lit*strength*glow (vector), Emission Strength = 1."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = _newmat(name)
    nt = _nt(m)
    out = _out(nt)
    p = _principled(nt)
    _finish_pbsdf(nt, p, out)
    tc = _texcoord(nt)
    obj = tc.outputs['Object']
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    sep.location = (-1200, 0)
    nt.links.new(obj, sep.inputs['Vector'])
    u = _math(nt, 'ADD', sep.outputs['X'], sep.outputs['Y'], loc=(-1040, 120))
    cu = _math(nt, 'MULTIPLY', u.outputs[0], 1.0 / ww, loc=(-880, 120))
    cz = _math(nt, 'MULTIPLY', sep.outputs['Z'], 1.0 / wh, loc=(-880, -40))
    flu = _math(nt, 'FLOOR', cu.outputs[0], loc=(-720, 200))
    flz = _math(nt, 'FLOOR', cz.outputs[0], loc=(-720, -20))
    fu = _math(nt, 'SUBTRACT', cu.outputs[0], flu.outputs[0], loc=(-560, 200))
    fz = _math(nt, 'SUBTRACT', cz.outputs[0], flz.outputs[0], loc=(-560, -20))
    m1 = _maprange(nt, fu.outputs[0], 0.20, 0.28, 0.0, 1.0, True, 'SMOOTHSTEP', (-380, 260))
    m2 = _maprange(nt, fu.outputs[0], 0.80, 0.72, 0.0, 1.0, True, 'SMOOTHSTEP', (-380, 140))
    m3 = _maprange(nt, fz.outputs[0], 0.28, 0.36, 0.0, 1.0, True, 'SMOOTHSTEP', (-380, 20))
    m4 = _maprange(nt, fz.outputs[0], 0.84, 0.78, 0.0, 1.0, True, 'SMOOTHSTEP', (-380, -100))
    a = _math(nt, 'MULTIPLY', m1.outputs['Result'], m2.outputs['Result'], loc=(-200, 220))
    b = _math(nt, 'MULTIPLY', m3.outputs['Result'], m4.outputs['Result'], loc=(-200, 80))
    pane = _math(nt, 'MULTIPLY', a.outputs[0], b.outputs[0], loc=(-40, 160))
    comb = nt.nodes.new('ShaderNodeCombineXYZ')
    comb.location = (-540, -240)
    nt.links.new(flu.outputs[0], comb.inputs['X'])
    nt.links.new(flz.outputs[0], comb.inputs['Y'])
    comb.inputs['Z'].default_value = seed
    wn = nt.nodes.new('ShaderNodeTexWhiteNoise')
    wn.location = (-360, -240)
    wn.noise_dimensions = '3D'
    nt.links.new(comb.outputs['Vector'], wn.inputs['Vector'])
    litm = _maprange(nt, wn.outputs['Value'], 1.0 - lit_frac, 1.0 - lit_frac + 0.05, 0.0, 1.0, True, 'SMOOTHSTEP', (-160, -240))
    lvl = _maprange(nt, wn.outputs['Value'], 1.0 - lit_frac, 1.0, 0.45, 1.0, loc=(-160, -400))
    gl = _math(nt, 'MULTIPLY', pane.outputs[0], litm.outputs['Result'], loc=(120, -40))
    gl2 = _math(nt, 'MULTIPLY', gl.outputs[0], lvl.outputs['Result'], loc=(260, -120))
    gl3 = _math(nt, 'MULTIPLY', gl2.outputs[0], strength, loc=(400, -160))
    # base colour
    nvar = _noise(nt, obj, 0.08, 3.0, 0.5, 0.0, loc=(-700, -520))
    vv = _maprange(nt, nvar.outputs['Fac'], 0.3, 0.7, 0.80, 1.14, loc=(-480, -520))
    wallc = _mixrgb(nt, 1.0, (*srgb(wall), 1), vv.outputs['Result'], 'MULTIPLY', (-300, -520))
    f1 = _math(nt, 'MULTIPLY', pane.outputs[0], 0.88, loc=(260, 200))
    basem = _mixrgb(nt, 1.0, wallc.outputs['Color'], (*srgb('#080A0E'), 1), 'MIX', (560, -300))
    nt.links.new(f1.outputs[0], basem.inputs['Fac'])
    nt.links.new(basem.outputs['Color'], p.inputs['Base Color'])
    _set(p, 'Roughness', 0.42)
    _set(p, 'Specular IOR Level', 0.45)
    # emission colour = lit * glow * strength (vector math multiply)
    lc = nt.nodes.new('ShaderNodeVectorMath')
    lc.operation = 'SCALE'
    lc.location = (560, -80)
    lc.inputs[0].default_value = srgb(lit)
    nt.links.new(gl3.outputs[0], lc.inputs['Scale'])
    nt.links.new(lc.outputs[0], p.inputs['Emission Color'])
    _set(p, 'Emission Strength', 1.0)
    return m


def make_skyline(col, M):
    rng = RNG(2024)
    mats_mid = [tower_mat2('TOWER_MID_%d' % i, wall=w, lit=l, ww=rng.u(2.9, 3.8), wh=rng.u(3.2, 3.9),
                           strength=s, lit_frac=lf, seed=i * 3.7, )
                for i, (w, l, s, lf) in enumerate([
                    ('#847B6E', '#FFC684', 1.75, 0.40), ('#77767C', '#FFD096', 1.55, 0.34),
                    ('#8E7E6C', '#FFB870', 1.85, 0.44), ('#70747F', '#FFD9A8', 1.45, 0.30),
                    ('#948A7B', '#FFC684', 1.65, 0.36)])]
    mats_far = [tower_mat2('TOWER_FAR_%d' % i, wall=w, lit=l, ww=rng.u(3.4, 4.6), wh=rng.u(3.6, 4.4),
                           strength=s, lit_frac=lf, seed=40 + i * 2.3)
                for i, (w, l, s, lf) in enumerate([
                    ('#86838A', '#FFD3A0', 0.95, 0.24), ('#908C94', '#FFD9B0', 0.9, 0.20),
                    ('#7E8089', '#FFCC98', 1.0, 0.22)])]
    # mid layer: 30 towers flanking the avenue axis, y 240..560
    n = 0
    for layer, (y0, y1, hmin, hmax, nside) in enumerate(((240.0, 560.0, 24.0, 96.0, 11),)):
        for sx in (-1, 1):
            for i in range(nside):
                y = lerp(y0, y1, (i + rng.u(0.1, 0.9)) / nside)
                x = sx * rng.u(22.0, 150.0) * (0.35 + 0.9 * (i / nside))
                w = rng.u(16, 30)
                d = rng.u(16, 28)
                h = rng.uniform(hmin, hmax) * (0.7 + 0.6 * (i / nside))
                m = rng.pick(mats_mid)
                wbox('SKY_M%d' % n, x - w * 0.5, x + w * 0.5, y, y + d, 0.0, h, col, m)
                if rng.chance(0.62):
                    wbox('SKY_M%d_crown' % n, x - w * 0.3, x + w * 0.3, y + d * 0.15, y + d * 0.85, h, h + rng.u(4, 10), col, m)
                if rng.chance(0.48):
                    cyl('SKY_M%d_ant' % n, 0.35, rng.u(8, 18), (x, y + d * 0.5, h + 12), col, M['zinc'], segs=6)
                n += 1
    # towers on the axis far down the avenue (what the street canyon frames)
    for (x, y, w, d, h, m) in ((15.0, 470, 20, 20, 38, mats_mid[1]), (-27.0, 520, 26, 24, 32, mats_mid[3]),
                               (48.0, 500, 24, 24, 54, mats_mid[0]), (-64.0, 430, 26, 22, 30, mats_mid[2]),
                               (74.0, 420, 24, 22, 46, mats_mid[4])):
        wbox('SKY_AX_%d' % int(x + 100), x - w * 0.5, x + w * 0.5, y, y + d, 0.0, h, col, m)
    # second mid-far layer: fills the gap between the avenue towers and the hazy slabs
    for i in range(18):
        sx = -1 if i % 2 else 1
        y = rng.uniform(560.0, 980.0)
        x = sx * rng.uniform(18.0, 270.0)
        w = rng.uniform(20.0, 40.0)
        d = rng.uniform(18.0, 32.0)
        h = rng.uniform(34.0, 118.0) * (0.7 + 0.5 * (y / 980.0))
        m = rng.pick(mats_far + mats_mid[:2])
        wbox('SKY_MF%02d' % i, x - w * 0.5, x + w * 0.5, y, y + d, 0.0, h, col, m)
        if rng.chance(0.55):
            wbox('SKY_MF%02d_cr' % i, x - w * 0.28, x + w * 0.28, y + d * 0.2, y + d * 0.8, h, h + rng.uniform(5.0, 14.0), col, m)
        if rng.chance(0.4):
            cyl('SKY_MF%02d_ant' % i, 0.30, rng.uniform(8.0, 20.0), (x, y + d * 0.5, h + 10.0), col, M['zinc'], segs=6)
    # extra axis towers behind the first row (depth in the street canyon)
    for (x, y, w, d, h, mi) in ((-14.0, 600.0, 26.0, 24.0, 64.0, 2), (26.0, 660.0, 30.0, 26.0, 78.0, 1),
                                (-40.0, 700.0, 28.0, 24.0, 56.0, 0), (52.0, 760.0, 32.0, 26.0, 96.0, 3)):
        wbox('SKY_AX2_%d' % int(x + 100), x - w * 0.5, x + w * 0.5, y, y + d, 0.0, h, col, mats_far[mi % len(mats_far)])
    # far layer: tall hazy slabs, y 620..1500
    for i in range(34):
        sx = -1 if i % 2 else 1
        y = rng.u(620.0, 1500.0)
        x = sx * rng.u(10.0, 420.0)
        w = rng.u(26, 60)
        d = rng.u(24, 44)
        h = rng.uniform(60.0, 250.0) * (0.6 + 0.5 * (y / 1500.0))
        m = rng.pick(mats_far)
        wbox('SKY_F%02d' % i, x - w * 0.5, x + w * 0.5, y, y + d, 0.0, h, col, m)
        if h > 150:
            wbox('SKY_F%02d_sp' % i, x - 1.0, x + 1.0, y + d * 0.5 - 1.0, y + d * 0.5 + 1.0, h, h + rng.u(18, 48), col, M['zinc'])
    # landmarks: a slender stepped spire on the axis, a pair of slabs
    wbox('LANDMARK_SPIRE_BASE', -12.0, 8.0, 880.0, 906.0, 0.0, 152.0, col, mats_far[0])
    wbox('LANDMARK_SPIRE_MID', -7.5, 3.5, 883.0, 903.0, 152.0, 214.0, col, mats_far[0])
    wbox('LANDMARK_SPIRE_UP', -4.6, 0.6, 886.0, 900.0, 214.0, 264.0, col, mats_far[0])
    wbox('LANDMARK_SPIRE_TOP', -2.8, -1.2, 889.0, 897.0, 264.0, 306.0, col, mats_far[0])
    cyl('LANDMARK_SPIRE_NEEDLE', 0.8, 76.0, (-2.0, 893.0, 344.0), col, mats_far[0], segs=8, r2=0.22)
    wbox('LANDMARK_PAIR_A', -118, -78, 760, 790, 0.0, 205.0, col, mats_far[1])
    wbox('LANDMARK_PAIR_B', 82, 122, 820, 852, 0.0, 180.0, col, mats_far[2])
    wbox('LANDMARK_PAIR_C', -190, -140, 1000, 1030, 0.0, 150.0, col, mats_far[1])

    # hill ridges behind the city (relief for the mist pass)
    hill_mats = [simple('ENV_HILL_0', '#6E5B52', rough=1.0, spec=0.0),
                 simple('ENV_HILL_1', '#7A655A', rough=1.0, spec=0.0),
                 simple('ENV_HILL_2', '#86705F', rough=1.0, spec=0.0)]
    for li, (yd, hmax, wid, seed_) in enumerate(((2100.0, 190.0, 4200.0, 5), (3000.0, 300.0, 6000.0, 9), (4300.0, 430.0, 8000.0, 13))):
        r2 = RNG(seed_)
        pts_top = []
        pts_bot = []
        npts = 60
        for k in range(npts + 1):
            t = k / npts
            x = (t - 0.5) * wid
            env = sin(pi * t) ** 0.6
            h = env * hmax * (0.52 + 0.28 * sin(t * 9.0 + seed_) + 0.16 * sin(t * 23.0 + seed_ * 2) + 0.08 * r2.signed(1))
            pts_top.append((x, yd + 260.0 * sin(t * 4.0 + seed_), max(2.0, h)))
            pts_bot.append((x, yd, 0.0))
        bm = bmesh.new()
        vt = [bm.verts.new(p) for p in pts_top]
        vb = [bm.verts.new(p) for p in pts_bot]
        for k in range(npts):
            bm.faces.new([vb[k], vb[k + 1], vt[k + 1], vt[k]])
        bm.normal_update()
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new('HILL_%d' % li)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(hill_mats[li])
        ob = bpy.data.objects.new('HILL_%d' % li, me)
        col.objects.link(ob)
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))

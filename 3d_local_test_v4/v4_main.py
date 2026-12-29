"""UNWRITTEN V4 — MASCOT REFINEMENT AND CINEMATIC POLISH.

    ./bl45.sh -b --factory-startup -P v4_main.py -- preview 432 768 12 96 [tag]
    ./bl45.sh -b --factory-startup -P v4_main.py -- frames 432 768 12 tag 46 96 140 158
    ./bl45.sh -b --factory-startup -P v4_main.py -- still 864 1536 64 158
    ./bl45.sh -b --factory-startup -P v4_main.py -- anim 432 768 24 1 168
    ./bl45.sh -b --factory-startup -P v4_main.py -- blend

Scene: V3's golden-hour avenue polished further (V4 asphalt, pavement joints, richer
facades, 30 trees, café terrace, deeper skyline) with the refined GUIDE mascot acting a
7.0 s introduction (empty city -> glide in -> float -> look at the city -> delight ->
turn and lock eyes on the viewer).  Camera: 30 mm, controlled dolly, steady subject
size, horizon kept in frame.
"""
import bpy
import os
import sys
import json
import time
import resource
from math import pi, radians, degrees, sin, cos, atan, atan2, tan, hypot

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import v4_core as C
from v4_core import reset, get_col, srgb, simple, box, wbox, log, outpath, peak_mb
import v4_env as E
import v4_car as CAR
import v4_mascot as M
from mathutils import Vector

FPS = 24
DUR = 7.0
NF = int(round(FPS * DUR))          # 168 frames


# --------------------------------------------------------------------------------------
# render settings
# --------------------------------------------------------------------------------------
def setup_render(scene, rx, ry, spp, fmt='JPEG', anim=False):
    r = scene.render
    r.engine = 'CYCLES'
    r.resolution_x = rx
    r.resolution_y = ry
    r.resolution_percentage = 100
    r.fps = FPS
    r.fps_base = 1.0
    r.use_persistent_data = True
    r.image_settings.file_format = fmt
    if fmt == 'JPEG':
        r.image_settings.quality = 94
    else:
        r.image_settings.color_depth = '8'
        r.image_settings.compression = 15
    r.film_transparent = False
    r.use_motion_blur = False
    c = scene.cycles
    c.device = 'CPU'
    c.samples = spp
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.04 if spp < 48 else 0.012
    c.adaptive_min_samples = max(6, spp // 4)
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.denoising_prefilter = 'ACCURATE'
    c.denoising_quality = 'HIGH'
    c.use_light_tree = True
    c.max_bounces = 4
    c.diffuse_bounces = 2
    c.glossy_bounces = 2
    c.transmission_bounces = 2
    c.transparent_max_bounces = 8
    c.volume_bounces = 0
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.sample_clamp_indirect = 4.0
    c.sample_clamp_direct = 0.0
    c.blur_glossy = 0.6
    c.filter_width = 1.5
    c.seed = 7
    c.use_animated_seed = False
    vs = scene.view_settings
    vs.view_transform = 'AgX'
    vs.look = 'AgX - Punchy'
    vs.exposure = 0.10
    vs.gamma = 1.0
    scene.display_settings.display_device = 'sRGB'


# --------------------------------------------------------------------------------------
# world / sky
# --------------------------------------------------------------------------------------
def setup_world(scene, strength=0.82, rotz=-64.0, tint=(1.0, 0.80, 0.61)):
    """Golden-hour HDRI with more sky contrast: slightly cleaner tint, stronger
    saturation, a gentle contrast lift and a cool zenith gradient (warm horizon ->
    deeper blue-grey top of frame)."""
    w = bpy.data.worlds.new('V4_WORLD')
    w.use_nodes = True
    scene.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    out.location = (760, 0)
    bg = nt.nodes.new('ShaderNodeBackground')
    bg.location = (540, 0)
    nt.links.new(bg.outputs[0], out.inputs['Surface'])
    tc = nt.nodes.new('ShaderNodeTexCoord')
    tc.location = (-1000, 0)
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.location = (-820, 0)
    mp.inputs['Rotation'].default_value = (0.0, 0.0, radians(rotz))
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    env = nt.nodes.new('ShaderNodeTexEnvironment')
    env.location = (-600, 0)
    env.image = bpy.data.images.load(os.path.join(C.HDRIDIR, 'gold.hdr'))
    nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMixRGB')
    mix.location = (-360, 0)
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Fac'].default_value = 1.0
    mix.inputs['Color2'].default_value = (*tint, 1.0)
    nt.links.new(env.outputs['Color'], mix.inputs['Color1'])
    hs = nt.nodes.new('ShaderNodeHueSaturation')
    hs.location = (-180, 0)
    hs.inputs['Saturation'].default_value = 1.32
    hs.inputs['Value'].default_value = 1.0
    nt.links.new(mix.outputs['Color'], hs.inputs['Color'])
    bc = nt.nodes.new('ShaderNodeBrightContrast')
    bc.location = (0, 0)
    bc.inputs[1].default_value = 0.0
    bc.inputs[2].default_value = 0.14
    nt.links.new(hs.outputs['Color'], bc.inputs[0])
    # zenith gradient: multiply the sky by a white -> cool blue ramp with elevation
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    sep.location = (-600, -320)
    nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.location = (-420, -320)
    mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value = 0.02
    mr.inputs['From Max'].default_value = 0.58
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.location = (-220, -320)
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (0.80, 0.90, 1.16, 1.0)
    nt.links.new(mr.outputs['Result'], ramp.inputs['Fac'])
    gm = nt.nodes.new('ShaderNodeMixRGB')
    gm.location = (240, 0)
    gm.blend_type = 'MULTIPLY'
    gm.inputs['Fac'].default_value = 1.0
    nt.links.new(bc.outputs['Color'], gm.inputs['Color1'])
    nt.links.new(ramp.outputs['Color'], gm.inputs['Color2'])
    nt.links.new(gm.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    ms = w.mist_settings
    ms.start = 44.0
    ms.depth = 1650.0
    ms.falloff = 'LINEAR'
    return w


# --------------------------------------------------------------------------------------
# lights
# --------------------------------------------------------------------------------------
def area_light(col, name, loc, target, power, color, size, shape='RECTANGLE', size_y=None, spread=None, glossy=True):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = power
    ld.color = srgb(color)
    ld.shape = shape
    ld.size = size
    if size_y is not None and shape == 'RECTANGLE':
        ld.size_y = size_y
    if spread is not None:
        ld.spread = radians(spread)
    ob = bpy.data.objects.new(name, ld)
    col.objects.link(ob)
    ob.location = loc
    if not glossy:
        ob.visible_glossy = False
    if target is not None:
        d = Vector(target) - Vector(loc)
        ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob


def aim_at(ob, target):
    con = ob.constraints.new('TRACK_TO')
    con.target = target
    con.track_axis = 'TRACK_NEGATIVE_Z'
    con.up_axis = 'UP_Y'
    return con


def setup_lights(col, lamp_heads, guide_root):
    # golden-hour sun, 12.5 deg elevation, warm, soft edge
    sd = bpy.data.lights.new('SUN', 'SUN')
    sd.energy = 11.0
    sd.color = srgb('#FFAF68')
    sd.angle = radians(2.2)
    sun = bpy.data.objects.new('SUN', sd)
    col.objects.link(sun)
    sun.rotation_euler = (radians(77.5), 0.0, radians(-148.0))
    # big warm fill behind the camera (lifts the shadows facing the lens)
    area_light(col, 'FILL_CAM', (-2.0, -1.5, 3.4), (0.4, 26.0, 3.0), 2800.0, '#FFDFC6', 4.0, 'RECTANGLE', 3.0, glossy=False)
    # warm bounce onto the left row
    area_light(col, 'BOUNCE_LEFT', (9.0, 22.0, 7.5), (-12.0, 24.0, 5.0), 1300.0, '#FFC694', 5.0, 'RECTANGLE', 4.0, glossy=False)
    # large soft cool sky fill from above (separates the warm stone from cool shadows)
    area_light(col, 'SKY_COOL', (-5.0, 15.0, 19.0), (0.0, 34.0, 2.0), 1500.0, '#A8BEDF', 12.0, 'DISK')
    # hero lights for the guide: soft warm key, crisp little eye light, warm back rim,
    # faint cool fill.  All three track the guide so they stay motivated as it floats.
    key = area_light(col, 'GUIDE_KEY', (-1.7, 4.0, 2.9), None, 78.0, '#FFE8D4', 1.1, 'DISK')
    eye = area_light(col, 'GUIDE_EYE', (-2.25, 3.25, 3.35), None, 16.0, '#FFF4E6', 0.20, 'DISK')
    rim = area_light(col, 'GUIDE_RIM', (1.35, 10.5, 2.9), None, 105.0, '#FFAE70', 0.7, 'DISK')
    fill = area_light(col, 'GUIDE_FILL', (2.2, 4.2, 2.3), None, 18.0, '#A9BEDD', 1.8, 'DISK')
    for lt in (key, eye, rim, fill):
        aim_at(lt, guide_root)
    # street lamps: emissive globes everywhere, real light only for the nearest three
    for i, h in enumerate(lamp_heads):
        if i < 3:
            area_light(col, 'LAMP_L%d' % i, (h[0], h[1], h[2] - 0.02), (h[0] * 0.82, h[1], 0.0),
                       55.0 if i == 0 else 28.0, '#FFC27C', 0.28)


# --------------------------------------------------------------------------------------
# camera
# --------------------------------------------------------------------------------------
# screen placement of the guide once the camera rides with it (0 = left/bottom, 1 = right/top)
KS = [(0.0, 0.64), (0.85, 0.62), (1.15, 0.585), (1.60, 0.56), (2.10, 0.545), (3.0, 0.535), (3.8, 0.535),
      (4.6, 0.53), (5.5, 0.515), (6.4, 0.50), (7.0, 0.50)]
KV = [(0.0, 0.60), (0.85, 0.60), (1.2, 0.60), (1.8, 0.575), (2.2, 0.56), (3.0, 0.552), (3.8, 0.56),
      (4.3, 0.57), (4.8, 0.562), (5.5, 0.555), (6.4, 0.552), (7.0, 0.552)]
# establishing aim: down the avenue, horizon slightly above the middle of the frame
AV_TARGET = (0.05, 26.0, 2.92)


def hermite1(keys, t):
    return M.hermite(keys, t)


def sstep(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def setup_camera(scene, col):
    cd = bpy.data.cameras.new('CAM')
    cd.lens = 30.0
    cd.sensor_fit = 'VERTICAL'
    cd.sensor_height = 36.0
    cd.clip_start = 0.1
    cd.clip_end = 6000.0
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 4.0
    cd.dof.aperture_blades = 7
    cam = bpy.data.objects.new('CAM', cd)
    col.objects.link(cam)
    scene.camera = cam

    tgt = bpy.data.objects.new('CAM_TGT', None)
    tgt.empty_display_size = 0.3
    col.objects.link(tgt)
    foc = bpy.data.objects.new('CAM_FOCUS', None)
    foc.empty_display_size = 0.2
    col.objects.link(foc)
    cd.dof.focus_object = foc
    con = cam.constraints.new('TRACK_TO')
    con.target = tgt
    con.track_axis = 'TRACK_NEGATIVE_Z'
    con.up_axis = 'UP_Y'
    return cam, tgt, foc


def animate_camera(cam, tgt, foc, fps=FPS, nframes=NF):
    """Controlled dolly along the guide's mark (M.CAMX/Y/Z): starts as a wide establishing
    shot of the empty avenue, pans gently right to catch the guide gliding in, then rides
    with it at a steady subject size, ending with a slow deliberate push-in.  The guide's
    screen placement is prescribed (KS/KV); horizon stays near mid-frame throughout."""
    dt = 1.0 / fps
    vf = 18.0 / 30.0                           # tan(half vertical fov), 30 mm / 36 mm sensor
    hf = vf * 9.0 / 16.0                       # tan(half horizontal fov)
    cache = {}
    for f in range(1, nframes + 1):
        t = (f - 1) * dt
        cx, cy, cz = M.cam_pos(t)
        # subtle handheld breathing
        cz += 0.007 * sin(2 * pi * 0.27 * t + 0.7)
        cx += 0.006 * sin(2 * pi * 0.19 * t + 1.9)
        g = M.channels(t)
        mx, my, mz = g['pos']
        mz += 0.02
        # establishing aim
        ax, ay, az = AV_TARGET
        az_av = atan2(ax - cx, ay - cy)
        el_av = atan2(az - cz, hypot(ax - cx, ay - cy))
        # guide aim (screen placement s, v)
        dm = hypot(mx - cx, my - cy)
        az_m = atan2(mx - cx, my - cy)
        el_m = atan2(mz - cz, dm)
        w = sstep((t - 0.60) / 0.80)
        s = hermite1(KS, t)
        v = hermite1(KV, t)
        off_h = atan((2 * s - 1) * hf)
        off_v = atan((2 * v - 1) * vf)
        az_t = az_av * (1 - w) + (az_m - off_h) * w
        el_t = el_av * (1 - w) + (el_m - off_v) * w
        # tiny handheld drift on the aim (much calmer than V3)
        az_t += radians(0.07) * sin(2 * pi * 0.21 * t + 0.4)
        el_t += radians(0.08) * sin(2 * pi * 0.26 * t + 1.1)
        R = 18.0
        tgt.location = (cx + R * sin(az_t) * cos(el_t), cy + R * cos(az_t) * cos(el_t), cz + R * sin(el_t))
        cam.location = (cx, cy, cz)
        tgt.keyframe_insert('location', frame=f)
        cam.keyframe_insert('location', frame=f)
        foc.location = (mx, my - 0.20, mz + 0.01)
        foc.keyframe_insert('location', frame=f)
        cam.data.dof.aperture_fstop = 4.0 - 0.7 * sstep((t - 4.7) / 1.4)
        cam.data.dof.keyframe_insert('aperture_fstop', frame=f)
        cache[f] = (az_t, el_t)
    for idb in (cam, cam.data, tgt, foc):
        M._linearize(idb)
    return cache


# --------------------------------------------------------------------------------------
# compositor
# --------------------------------------------------------------------------------------
def setup_compositor(scene):
    scene.use_nodes = True
    scene.view_layers[0].use_pass_mist = True
    nt = scene.node_tree
    nt.nodes.clear()
    rl = nt.nodes.new('CompositorNodeRLayers')
    rl.location = (-700, 0)
    comp = nt.nodes.new('CompositorNodeComposite')
    comp.location = (760, 0)

    # atmospheric haze driven by the mist pass (no volume, no extra noise)
    ml = nt.nodes.new('CompositorNodeMath')
    ml.operation = 'MULTIPLY'
    ml.location = (-440, -180)
    ml.use_clamp = True
    ml.inputs[1].default_value = 0.40
    nt.links.new(rl.outputs['Mist'], ml.inputs[0])
    haze = nt.nodes.new('CompositorNodeMixRGB')
    haze.location = (-220, 0)
    haze.blend_type = 'MIX'
    haze.inputs[2].default_value = (1.0, 0.68, 0.46, 1.0)
    nt.links.new(ml.outputs[0], haze.inputs[0])
    nt.links.new(rl.outputs['Image'], haze.inputs[1])

    # restrained bloom: the ember rail and the lamps glow softly, the orange stays orange
    gl = nt.nodes.new('CompositorNodeGlare')
    gl.location = (40, 0)
    gl.glare_type = 'FOG_GLOW'
    gl.quality = 'HIGH'
    gl.threshold = 1.02
    gl.size = 6
    gl.mix = -0.885
    nt.links.new(haze.outputs['Image'], gl.inputs['Image'])

    # gentle vignette
    vig = nt.nodes.new('CompositorNodeEllipseMask')
    vig.location = (-220, -420)
    vig.width = 1.05
    vig.height = 1.05
    vig.x = 0.5
    vig.y = 0.5
    bl = nt.nodes.new('CompositorNodeBlur')
    bl.location = (-20, -420)
    bl.filter_type = 'GAUSS'
    bl.size_x = max(8, int(scene.render.resolution_x * 0.30))
    bl.size_y = max(8, int(scene.render.resolution_y * 0.30))
    nt.links.new(vig.outputs[0], bl.inputs[0])
    vfac = nt.nodes.new('CompositorNodeMapRange')
    vfac.location = (180, -420)
    vfac.inputs['From Min'].default_value = 0.0
    vfac.inputs['From Max'].default_value = 1.0
    vfac.inputs['To Min'].default_value = 0.70
    vfac.inputs['To Max'].default_value = 1.0
    nt.links.new(bl.outputs[0], vfac.inputs['Value'])
    vmul = nt.nodes.new('CompositorNodeMixRGB')
    vmul.location = (380, 0)
    vmul.blend_type = 'MULTIPLY'
    vmul.inputs[0].default_value = 1.0
    nt.links.new(gl.outputs['Image'], vmul.inputs[1])
    nt.links.new(vfac.outputs[0], vmul.inputs[2])
    nt.links.new(vmul.outputs['Image'], comp.inputs['Image'])


# --------------------------------------------------------------------------------------
# scene assembly
# --------------------------------------------------------------------------------------
def make_cars(col):
    rng = C.RNG(4242)
    kinds = ['sedan'] * 9 + ['hatch'] * 5 + ['suv'] * 5 + ['coupe'] * 2 + ['van'] * 2
    paints = list(CAR.PAINTS)
    rng.shuffle(paints)
    cars = []
    n = 0
    spots = []
    for sx in (1, -1):
        y = 6.2 + rng.u(0.0, 1.2)
        while y < 79.5:
            L = 4.45
            spots.append((sx, y + L * 0.5))
            y += L + rng.u(0.9, 1.8)
        y = 102.5 + rng.u(0.0, 1.5)
        while y < 190.0:
            spots.append((sx, y + 2.3))
            y += 4.45 + rng.u(1.2, 3.5)
    for i, (sx, yc) in enumerate(spots):
        kind = rng.pick(kinds)
        if n in (5, 17, 33):
            kind = 'sedan'
        paint = paints[(i * 3 + int(rng.u(0, 2))) % len(paints)]
        taxi = (n in (5, 19))
        if taxi:
            paint = '#C9A227'
            kind = 'sedan'
        lights = rng.chance(0.22) and not taxi
        dust = 0.42 if sx < 0 else 0.32
        x = sx * (6.96 + rng.u(-0.06, 0.06))
        rot = (0.0 if sx > 0 else pi) + rng.signed(0.022)
        y = yc + rng.signed(0.22)
        nm = 'CAR_%02d' % n
        try:
            ob = CAR.make_car(col, nm, kind=kind, paint=paint, loc=(x, y, 0.0), rot_z=rot, seed=100 + n,
                              lights_on=lights, taxi=taxi, dust=dust,
                              roof_rails=(kind == 'suv' and rng.chance(0.6)), dark_rim=rng.chance(0.35),
                              hatch_open=(n == 11), antenna=rng.chance(0.25))
            cars.append(ob)
        except Exception as e:
            log('car failed', nm, kind, repr(e))
        n += 1
        if n >= 54:
            break
    log('cars built:', len(cars))
    return cars


def build_scene(rx, ry, spp, fmt='JPEG', anim=False):
    t_build = time.time()
    scene = reset(7)
    C.MATS.clear()
    E.WALL_MATS.clear()
    E.ROOM_MATS.clear()
    E.AWNING.clear()
    E.LEAF_MATS.clear()
    CAR._MC.clear()

    col_env = get_col('ENV')
    col_cars = get_col('CARS')
    col_guide = get_col('GUIDE')
    col_light = get_col('LIGHTS')
    col_cam = get_col('CAMERA')

    setup_render(scene, rx, ry, spp, fmt, anim)
    setup_world(scene)
    Mx = E.env_mats()

    # 1) cars first (cheap while the scene is small), 2) environment, 3) mascot
    cars = make_cars(col_cars)
    log('cars done', round(time.time() - t_build, 1), 's; objects', len(bpy.data.objects))
    E.make_ground(col_env, Mx)
    E.make_rows(col_env, Mx)
    log('ground+rows done', round(time.time() - t_build, 1), 's; objects', len(bpy.data.objects))
    E.make_trees(col_env, Mx)
    heads = E.make_lamps(col_env, Mx)
    E.make_wires(col_env, Mx)
    E.make_street_furniture(col_env, Mx)
    E.make_skyline(col_env, Mx)
    log('env done', round(time.time() - t_build, 1), 's; objects', len(bpy.data.objects))

    rig = M.build_guide(col_guide, loc=(0.40, 8.05, 1.86))
    M.animate_guide(rig, fps=FPS, dur=DUR, t0=0.0)
    log('guide done', round(time.time() - t_build, 1), 's; objects', len(bpy.data.objects))

    setup_lights(col_light, heads, rig['root'])
    cam, tgt, foc = setup_camera(scene, col_cam)
    animate_camera(cam, tgt, foc)
    setup_compositor(scene)
    scene.frame_start = 1
    scene.frame_end = NF
    scene.frame_set(1)
    t_build = time.time() - t_build
    log('build finished in %.1f s; objects %d; materials %d' % (t_build, len(bpy.data.objects), len(bpy.data.materials)))
    return scene, rig, cam, t_build


def save_stats(tag, **kw):
    p = outpath('stats_%s.json' % tag)
    data = {}
    if os.path.exists(p):
        try:
            data = json.load(open(p))
        except Exception:
            data = {}
    data.update(kw)
    json.dump(data, open(p, 'w'), indent=1)
    return p


# --------------------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------------------
def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    mode = argv[0] if argv else 'preview'
    if mode == 'frames':
        rx = int(argv[1]); ry = int(argv[2]); spp = int(argv[3]); tag = argv[4]
        frames = [int(x) for x in argv[5:]]
        scene, rig, cam, tb = build_scene(rx, ry, spp)
        for frame in frames:
            scene.frame_set(frame)
            scene.render.filepath = outpath('dbg', '%s_f%03d.jpg' % (tag, frame))
            t = time.time()
            bpy.ops.render.render(write_still=True)
            log('frame %d: %.1f s; peak %d MB' % (frame, time.time() - t, peak_mb()))
        log('build %.1f s' % tb)
    elif mode == 'preview':
        rx = int(argv[1]) if len(argv) > 1 else 432
        ry = int(argv[2]) if len(argv) > 2 else 768
        spp = int(argv[3]) if len(argv) > 3 else 12
        frame = int(argv[4]) if len(argv) > 4 else 96
        tag = argv[5] if len(argv) > 5 else 'prev'
        scene, rig, cam, tb = build_scene(rx, ry, spp)
        scene.frame_set(frame)
        scene.render.filepath = outpath('dbg', '%s_f%03d.jpg' % (tag, frame))
        t = time.time()
        bpy.ops.render.render(write_still=True)
        rt = time.time() - t
        log('preview frame %d: %.1f s; build %.1f s; peak %d MB' % (frame, rt, tb, peak_mb()))
        save_stats('preview', res=[rx, ry], spp=spp, frame=frame, build_s=round(tb, 1), render_s=round(rt, 1),
                   peak_mb=peak_mb(), file=scene.render.filepath)
    elif mode == 'still':
        rx = int(argv[1]) if len(argv) > 1 else 864
        ry = int(argv[2]) if len(argv) > 2 else 1536
        spp = int(argv[3]) if len(argv) > 3 else 64
        frame = int(argv[4]) if len(argv) > 4 else 158
        scene, rig, cam, tb = build_scene(rx, ry, spp, fmt='PNG')
        scene.frame_set(frame)
        scene.render.filepath = outpath('v4_still_%dx%d_%dspp.png' % (rx, ry, spp))
        t = time.time()
        bpy.ops.render.render(write_still=True)
        rt = time.time() - t
        log('still done: %.1f s; build %.1f s; peak %d MB -> %s' % (rt, tb, peak_mb(), scene.render.filepath))
        save_stats('still', res=[rx, ry], spp=spp, frame=frame, build_s=round(tb, 1), render_s=round(rt, 1),
                   peak_mb=peak_mb(), file=os.path.basename(scene.render.filepath))
    elif mode == 'anim':
        rx = int(argv[1]) if len(argv) > 1 else 432
        ry = int(argv[2]) if len(argv) > 2 else 768
        spp = int(argv[3]) if len(argv) > 3 else 24
        f0 = int(argv[4]) if len(argv) > 4 else 1
        f1 = int(argv[5]) if len(argv) > 5 else NF
        scene, rig, cam, tb = build_scene(rx, ry, spp, fmt='JPEG', anim=True)
        adir = os.path.join(C.OUT, 'anim')
        os.makedirs(adir, exist_ok=True)
        t0 = time.time()
        done = 0
        skipped = 0
        for f in range(f0, f1 + 1):
            fp = os.path.join(adir, 'f_%04d.jpg' % f)
            if os.path.exists(fp) and os.path.getsize(fp) > 3000:
                skipped += 1
                continue
            scene.frame_set(f)
            scene.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            done += 1
            el = time.time() - t0
            log('frame %d/%d  %.1fs (avg %.2f s/frame, %d done) peak %d MB' % (f, f1, el, el / done, done, peak_mb()))
        total = time.time() - t0
        log('anim range %d-%d done: %d rendered (%d skipped) in %.1f s; build %.1f s; peak %d MB' % (
            f0, f1, done, skipped, total, tb, peak_mb()))
        save_stats('anim', res=[rx, ry], spp=spp, range=[f0, f1], frames=NF, rendered=done, skipped=skipped,
                   render_s=round(total, 1), build_s=round(tb, 1), peak_mb=peak_mb())
    elif mode == 'blend':
        scene, rig, cam, tb = build_scene(864, 1536, 64, fmt='PNG')
        scene.frame_set(158)
        p = outpath('unwritten_v4_street.blend')
        bpy.ops.wm.save_as_mainfile(filepath=p, compress=True)
        log('blend saved:', p, os.path.getsize(p) // 1024, 'KB')
    else:
        log('unknown mode', mode)


if __name__ == '__main__':
    main()

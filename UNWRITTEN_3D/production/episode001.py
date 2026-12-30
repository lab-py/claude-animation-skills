"""UNWRITTEN — Episode 001 production (Ethan Carter & THE GUIDE).

Builds every 3D shot of Episode 001 on top of the approved street scene
(`unwritten_street.blend`) and the approved mascot source (`mascot.py`).

    ./bl45.sh -b --factory-startup -P episode001.py -- list
    ./bl45.sh -b --factory-startup -P episode001.py -- still <clip> <frame> [rx ry spp tag]
    ./bl45.sh -b --factory-startup -P episode001.py -- clip <clip> [f0 f1]
    ./bl45.sh -b --factory-startup -P episode001.py -- anim <name> [f0 f1]
    ./bl45.sh -b --factory-startup -P episode001.py -- anim_test <name> <f0> <f1> [rx ry spp tag]

Legacy clips: guide_loop, ethan_door, guide_present, phone_call, dog_hope, rooftop
Legacy stills: still_traffic, still_dusk, still_overgrown, still_rooftop_wide
Animated 3D shots (1080x1920): anim_traffic, anim_dusk, anim_overgrown, anim_rooftop_wide
Frames go to out/ep001/<clip>/f_####.jpg (resumable).
"""
import bpy
import os
import sys
import time
import json
import resource
from math import pi, sin, cos, atan2, hypot, radians, degrees, sqrt, exp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import core as C
from core import (srgb, clamp, lerp, smooth, simple, box, wbox, cyl, sphere, loft, tube, torus,
                  lathe, text, log, RNG, obj_from_bm, quad)
import mascot as M
import render as R
from mathutils import Vector, Euler, Matrix

STREET_BLEND = os.path.join(HERE, 'unwritten_street.blend')
EPDIR = os.path.join(C.OUT, 'ep001')


def ep_out(*parts):
    p = os.path.join(EPDIR, *parts)
    d = p if not os.path.splitext(p)[1] else os.path.dirname(p)
    os.makedirs(d, exist_ok=True)
    return p


def peak_mb():
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0)


# --------------------------------------------------------------------------------------
# base scene
# --------------------------------------------------------------------------------------
def open_base():
    bpy.ops.wm.open_mainfile(filepath=STREET_BLEND)
    sc = bpy.context.scene
    for ob in bpy.data.collections['GUIDE'].objects:
        ob.hide_render = True                      # reference mascot hidden; rebuilt per clip
    for ob in bpy.data.collections['CAMERA'].objects:
        ob.hide_render = True
    bpy.context.view_layer.update()
    return sc


def new_col(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def new_empty(name, col, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), size=0.05):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = size
    e.empty_display_type = 'PLAIN_AXES'
    col.objects.link(e)
    if parent is not None:
        e.parent = parent
    e.location = loc
    e.rotation_euler = rot
    return e


def hide_objects(names):
    for n in names:
        ob = bpy.data.objects.get(n)
        if ob is not None:
            ob.hide_render = True


def hide_cars_near(x0, x1, y0, y1):
    for ob in bpy.data.collections['CARS'].objects:
        lx, ly = ob.location.x, ob.location.y
        if x0 <= lx <= x1 and y0 <= ly <= y1:
            ob.hide_render = True
            log('hidden street car', ob.name, round(lx, 1), round(ly, 1))


def ep_render(scene, rx, ry, spp, jpg=True, exposure=0.10, mist=0.10):
    # the base street file ships a mist-pass haze (0.40 of warm tan over anything
    # beyond ~25 m): keep a light version for the street, drop it for the skyline
    if scene.use_nodes and scene.node_tree is not None:
        for nd in scene.node_tree.nodes:
            if (nd.bl_idname == 'CompositorNodeMath' and nd.operation == 'MULTIPLY' and nd.inputs[0].is_linked
                    and abs(nd.inputs[1].default_value - 0.40) < 1e-3):
                src = nd.inputs[0].links[0].from_node
                if src.bl_idname == 'CompositorNodeRLayers':
                    nd.inputs[1].default_value = mist
    r = scene.render
    r.engine = 'CYCLES'
    r.resolution_x = rx
    r.resolution_y = ry
    r.resolution_percentage = 100
    r.fps = 24
    r.fps_base = 1.0
    r.use_persistent_data = True
    r.image_settings.file_format = 'JPEG' if jpg else 'PNG'
    if jpg:
        r.image_settings.quality = 96
    else:
        r.image_settings.color_depth = '8'
        r.image_settings.compression = 30
    r.film_transparent = False
    r.use_motion_blur = False
    c = scene.cycles
    c.device = 'CPU'
    c.samples = spp
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.08
    c.adaptive_min_samples = 2
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.denoising_prefilter = 'FAST'
    c.denoising_quality = 'BALANCED'
    c.use_light_tree = True
    c.max_bounces = 3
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
    vs.exposure = exposure
    vs.gamma = 1.0
    scene.display_settings.display_device = 'sRGB'


def make_cam(scene, col, name='EP_CAM', lens=30.0, fstop=4.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = 'VERTICAL'
    cd.sensor_height = 36.0
    cd.clip_start = 0.05
    cd.clip_end = 6000.0
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cd.dof.aperture_blades = 7
    cam = bpy.data.objects.new(name, cd)
    col.objects.link(cam)
    scene.camera = cam
    tgt = new_empty(name + '_TGT', col, size=0.3)
    foc = new_empty(name + '_FOC', col, size=0.2)
    cd.dof.focus_object = foc
    con = cam.constraints.new('TRACK_TO')
    con.target = tgt
    con.track_axis = 'TRACK_NEGATIVE_Z'
    con.up_axis = 'UP_Y'
    return cam, tgt, foc


def key_cam(cam, tgt, foc, nframes, cam_fn, aim_fn, foc_fn, fstop_fn=None, lens_fn=None, fps=24):
    for f in range(1, nframes + 1):
        t = (f - 1) / fps
        cam.location = cam_fn(t)
        tgt.location = aim_fn(t)
        foc.location = foc_fn(t)
        if lens_fn is not None:
            cam.data.lens = lens_fn(t)
            cam.data.keyframe_insert('lens', frame=f)
        if fstop_fn is not None:
            cam.data.dof.aperture_fstop = fstop_fn(t)
            cam.data.dof.keyframe_insert('aperture_fstop', frame=f)
        cam.keyframe_insert('location', frame=f)
        tgt.keyframe_insert('location', frame=f)
        foc.keyframe_insert('location', frame=f)
    for idb in (cam, cam.data, tgt, foc):
        M._linearize(idb)


def key_ob(ob, f, loc=None, rot=None, scale=None):
    if loc is not None:
        ob.location = loc
        ob.keyframe_insert('location', frame=f)
    if rot is not None:
        ob.rotation_euler = rot
        ob.keyframe_insert('rotation_euler', frame=f)
    if scale is not None:
        ob.scale = scale
        ob.keyframe_insert('scale', frame=f)


def key_light(ob, f, energy=None, loc=None, rot=None):
    if energy is not None:
        ob.data.energy = energy
        ob.data.keyframe_insert('energy', frame=f)
    if loc is not None:
        ob.location = loc
        ob.keyframe_insert('location', frame=f)
    if rot is not None:
        ob.rotation_euler = rot
        ob.keyframe_insert('rotation_euler', frame=f)


def retarget_guide_lights(root, energy_scale=1.0):
    for n in ('GUIDE_KEY', 'GUIDE_EYE', 'GUIDE_RIM', 'GUIDE_FILL'):
        ob = bpy.data.objects.get(n)
        if ob is None:
            continue
        for con in ob.constraints:
            if con.type == 'TRACK_TO':
                con.target = root
        ob.data.energy *= energy_scale


def add_area(col, name, loc, target, power, color, size, shape='DISK', glossy=True):
    lt = R.area_light(col, name, loc, None, power, color, size, shape, glossy=glossy)
    if target is not None:
        R.aim_at(lt, target)
    return lt


def render_frames(scene, outdir, f0, f1, ext='jpg', force=False):
    os.makedirs(outdir, exist_ok=True)
    sc = scene
    t0 = time.time()
    done = 0
    for f in range(f0, f1 + 1):
        fp = os.path.join(outdir, 'f_%04d.%s' % (f, ext))
        if not force and os.path.exists(fp) and os.path.getsize(fp) > 3000:
            continue
        sc.frame_set(f)
        sc.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        done += 1
        el = time.time() - t0
        log('frame %d/%d  %.1fs (avg %.2f s/frame, %d done) peak %d MB' % (f, f1, el, el / done, done, peak_mb()))
    log('render %s frames %d-%d done: %d rendered in %.1f s' % (os.path.basename(outdir), f0, f1, done, time.time() - t0))


# --------------------------------------------------------------------------------------
# episode materials
# --------------------------------------------------------------------------------------
def mat(name, **kw):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    return simple(name, **kw)


def ep_mats():
    m = {}
    m['skin'] = mat('EP_SKIN', base='#C08A68', rough=0.52, spec=0.42, sss=0.12, bump=0.06, bump_scale=160.0, noise_rough=0.05, noise_scale=14.0)
    m['stubble'] = mat('EP_STUBBLE', base='#9A6E58', rough=0.66, spec=0.28, bump=0.16, bump_scale=240.0, noise_rough=0.06, noise_scale=30.0)
    m['lip'] = mat('EP_LIP', base='#9E6152', rough=0.48, spec=0.42)
    m['mouth'] = mat('EP_MOUTH', base='#5E322A', rough=0.55, spec=0.3)
    m['hair'] = mat('EP_HAIR', base='#261912', rough=0.46, spec=0.45, bump=0.32, bump_scale=150.0, noise_rough=0.10, noise_scale=24.0, aniso=0.3)
    m['eye_white'] = mat('EP_EYE_WHITE', base='#DED6C8', rough=0.22, spec=0.55, coat=0.5, coat_rough=0.03)
    m['iris'] = mat('EP_IRIS', base='#4A2C18', rough=0.22, spec=0.6, coat=0.6, coat_rough=0.03)
    m['pupil'] = mat('EP_PUPIL', base='#050505', rough=0.15, spec=0.6, coat=0.6, coat_rough=0.02)
    m['jacket'] = mat('EP_JACKET', base='#2E4334', rough=0.78, spec=0.32, sheen=0.15, bump=0.22, bump_scale=90.0, noise_rough=0.08, noise_scale=9.0)
    m['jacket_dk'] = mat('EP_JACKET_DK', base='#243528', rough=0.80, spec=0.30, sheen=0.12, bump=0.22, bump_scale=90.0)
    m['tee'] = mat('EP_TEE', base='#111214', rough=0.88, spec=0.28, bump=0.15, bump_scale=120.0, sheen=0.2)
    m['jeans'] = mat('EP_JEANS', base='#1B2334', rough=0.82, spec=0.32, bump=0.20, bump_scale=140.0, noise_rough=0.10, noise_scale=12.0, sheen=0.1)
    m['shoe'] = mat('EP_SHOE', base='#553620', rough=0.52, spec=0.42, coat=0.22, coat_rough=0.25, bump=0.25, bump_scale=70.0, noise_rough=0.12, noise_scale=10.0)
    m['sole'] = mat('EP_SOLE', base='#1B1714', rough=0.8, spec=0.3)
    m['brass'] = mat('EP_BRASS', base='#C9953F', rough=0.28, metal=1.0, spec=0.5, coat=0.1)
    m['door'] = mat('EP_DOOR', base='#1D382D', rough=0.42, spec=0.45, coat=0.35, coat_rough=0.15, noise_rough=0.08, noise_scale=7.0, bump=0.08, bump_scale=30.0)
    m['door_dk'] = mat('EP_DOOR_DK', base='#142A21', rough=0.5, spec=0.4, coat=0.25)
    m['stone'] = mat('EP_STONE', base='#B9A88E', rough=0.78, spec=0.3, bump=0.35, bump_scale=45.0, noise_rough=0.10, noise_scale=5.0)
    m['stone_dk'] = mat('EP_STONE_DK', base='#8E8070', rough=0.8, spec=0.28, bump=0.35, bump_scale=45.0)
    m['hall'] = mat('EP_HALL', base='#2B2420', rough=0.85, spec=0.25)
    m['hall_fl'] = mat('EP_HALL_FLOOR', base='#3A2E26', rough=0.55, spec=0.4)
    m['door_glow'] = mat('EP_HALL_LAMP', base='#FFD9A0', rough=0.4, spec=0.3, emit='#FFC17A', emit_strength=14.0)
    # dog
    m['dog_tan'] = mat('EP_DOG_TAN', base='#BE9566', rough=0.78, spec=0.3, sheen=0.45, bump=0.35, bump_scale=110.0, noise_rough=0.10, noise_scale=16.0)
    m['dog_dark'] = mat('EP_DOG_DARK', base='#73543A', rough=0.80, spec=0.28, sheen=0.40, bump=0.35, bump_scale=110.0)
    m['dog_cream'] = mat('EP_DOG_CREAM', base='#D8BE98', rough=0.78, spec=0.28, sheen=0.45, bump=0.35, bump_scale=110.0)
    m['dog_nose'] = mat('EP_DOG_NOSE', base='#110E0C', rough=0.28, spec=0.6, coat=0.4, coat_rough=0.08)
    m['dog_eye'] = mat('EP_DOG_EYE', base='#120B07', rough=0.18, spec=0.7, coat=0.6, coat_rough=0.03)
    # phone
    m['ph_body'] = mat('EP_PHONE_BODY', base='#23252A', rough=0.3, metal=0.85, spec=0.5, coat=0.3, coat_rough=0.08)
    m['ph_screen'] = mat('EP_PHONE_SCREEN', base='#0B1218', rough=0.18, spec=0.55, emit='#12324A', emit_strength=1.5, coat=0.8, coat_rough=0.03)
    m['ph_ui'] = mat('EP_PHONE_UI', base='#F2F0EA', rough=0.4, emit='#F4F1E8', emit_strength=2.6)
    m['ph_ui2'] = mat('EP_PHONE_UI2', base='#B9C0C8', rough=0.4, emit='#C4CBD4', emit_strength=2.0)
    m['ph_red'] = mat('EP_PHONE_RED', base='#E0503A', rough=0.4, emit='#FF5B45', emit_strength=3.0)
    m['ph_green'] = mat('EP_PHONE_GREEN', base='#3FBF7A', rough=0.4, emit='#52E392', emit_strength=2.6)
    return m


# --------------------------------------------------------------------------------------
# THE GUIDE — Episode 001 performances (reuses mascot.build_guide / mascot.gaze_angles)
# --------------------------------------------------------------------------------------
def _guide_apply_key(rig, c, f):
    root, body = rig['root'], rig['body']
    root.location = c['pos']
    root.rotation_euler = (0.0, 0.0, radians(c['yaw']))
    root.keyframe_insert('location', frame=f)
    root.keyframe_insert('rotation_euler', frame=f)
    body.rotation_euler = (radians(c['pitch']), radians(c['roll']), 0.0)
    body.keyframe_insert('rotation_euler', frame=f)
    for sx, tag in ((1, 'R'), (-1, 'L')):
        gp, gy = M.gaze_angles(c, sx)
        g = rig['gaze_' + tag]
        g.rotation_euler = (radians(gp), 0.0, radians(gy))
        g.keyframe_insert('rotation_euler', frame=f)
        lu = rig['lidu_' + tag]
        lu.rotation_euler = (radians(c['lid_u_' + tag]), 0.0, 0.0)
        lu.keyframe_insert('rotation_euler', frame=f)
        ll = rig['lidl_' + tag]
        ll.rotation_euler = (radians(c['lid_l_' + tag]), 0.0, 0.0)
        ll.keyframe_insert('rotation_euler', frame=f)
        node = rig['mats']['eye_' + tag].node_tree.nodes['PUPIL_ANGLE']
        node.outputs[0].default_value = c['pupil']
        node.outputs[0].keyframe_insert('default_value', frame=f)
    rig['ring_spin'].rotation_euler = (0.0, 0.0, c['ring_angle'])
    rig['ring_spin'].keyframe_insert('rotation_euler', frame=f)
    rig['sat_spin'].rotation_euler = (0.0, 0.0, c['sat_angle'])
    rig['sat_spin'].keyframe_insert('rotation_euler', frame=f)
    rig['ring_tilt'].rotation_euler = (radians(c['tilt_x']), 0.0, radians(c['tilt_z']))
    rig['ring_tilt'].keyframe_insert('rotation_euler', frame=f)
    rig['glow'].data.energy = c['glow']
    rig['glow'].data.keyframe_insert('energy', frame=f)
    rig['pool'].data.energy = c['pool']
    rig['pool'].data.keyframe_insert('energy', frame=f)
    for k, base in (('ring_metal', M.RING_EMIT_METAL), ('ring_ember', M.RING_EMIT_RAIL)):
        bs = rig['mats'][k].node_tree.nodes.get('Principled BSDF')
        if bs:
            bs.inputs['Emission Strength'].default_value = base * c['ring_glow']
            bs.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)


def key_guide_ep(rig, cfunc, nframes, fps=24.0):
    dt = 1.0 / fps
    for f in range(1, nframes + 1):
        t = (f - 1) * dt
        _guide_apply_key(rig, cfunc(t), f)
    ids = [rig['root'], rig['body'], rig['gaze_R'], rig['gaze_L'], rig['lidu_R'], rig['lidu_L'],
           rig['lidl_R'], rig['lidl_L'], rig['ring_spin'], rig['sat_spin'], rig['ring_tilt'],
           rig['glow'].data, rig['pool'].data, rig['mats']['eye_R'].node_tree,
           rig['mats']['eye_L'].node_tree, rig['mats']['ring_metal'].node_tree,
           rig['mats']['ring_ember'].node_tree]
    for idb in ids:
        M._linearize(idb)


GUIDE_G = (0.40, 7.80, 1.86)
LOOP_T = 48.0 / 24.0          # 2.0 s, 48 frames @ 24 fps


def guide_loop_cam(t):
    ph = 2 * pi * t / LOOP_T
    return (0.10 + 0.15 * sin(ph), 4.95 + 0.05 * sin(ph + 0.7), 1.54 + 0.022 * sin(ph + 1.2))


def guide_loop_channels(t):
    """Periodic performance (period LOOP_T): eyes on lens -> looks right -> looks left -> back on lens."""
    T = LOOP_T
    ph = 2 * pi * t / T
    look = sin(ph) * (0.5 - 0.5 * cos(ph))            # 0 at 0, +0.5 at T/4, 0 at T/2, -0.5 at 3T/4
    cx, cy, cz = guide_loop_cam(t)
    gx, gy, gz = GUIDE_G
    yaw_cam = degrees(atan2(cx - gx, -(cy - gy)))
    horiz = hypot(cx - gx, cy - gy)
    yaw = yaw_cam + 28.0 * look + 0.8 * sin(ph)
    blink = M.pulse(t, 1.08, 0.06, 0.025, 0.16)
    lu = -44.0 + 1.2 * sin(ph + 0.3)
    ll = 32.0 - 1.0 * sin(ph + 0.3)
    c = dict(
        pos=(gx + 0.012 * sin(ph + 0.4), gy, gz + 0.020 * sin(ph + 0.4) + 0.004 * sin(2 * ph + 1.0)),
        yaw=yaw,
        pitch=1.2 + 1.3 * sin(ph + 0.5),
        roll=2.2 * sin(ph + 1.0),
        gaze_yaw=10.0 * look + 0.6 * sin(ph),
        gaze_pitch=-2.0 + 0.8 * sin(ph + 0.3),
        conv=min(6.0, degrees(atan2(M.EYE_X, max(0.4, horiz)))),
        lid_u_R=lerp(lu, 72.0, blink), lid_u_L=lerp(lu + 0.6, 72.0, blink),
        lid_l_R=lerp(ll, 24.0, blink), lid_l_L=lerp(ll - 0.4, 24.0, blink),
        pupil=0.132 + 0.006 * sin(ph + 0.7),
        ring_angle=M.RING_START + 0.85 * sin(ph),
        sat_angle=M.SAT_START - 0.55 * sin(ph + 0.6),
        tilt_x=50.0 + 1.8 * sin(ph + 0.4),
        tilt_z=12.0 + 4.5 * sin(ph + 1.1),
        ring_glow=1.0 + 0.07 * sin(ph + 0.8) + 0.06 * look * 2.0,
        glow=14.0 + 1.5 * sin(ph + 1.0),
        pool=150.0 + 6.0 * sin(ph + 0.5),
    )
    return c


def guide_present_cam(t):
    return (0.10 + 0.04 * smooth(t / 1.25), 4.95 - 0.14 * smooth(t / 1.25), 1.50 + 0.02 * smooth(t / 1.25))


def guide_present_channels(t):
    """Watches Ethan off-frame left, turns to the viewer, presents with a soft ring flare and a nod."""
    gx, gy, gz = 0.42, 7.75, 1.86
    cx, cy, cz = guide_present_cam(t)
    yaw_cam = degrees(atan2(cx - gx, -(cy - gy)))
    horiz = hypot(cx - gx, cy - gy)
    turn = smooth((t - 0.16) / 0.46)
    present = M.window(t, 0.42, 0.62) * (1.0 - M.window(t, 0.82, 1.15))
    nod = 3.2 * sin(pi * clamp((t - 0.70) / 0.32))
    blink = M.pulse(t, 0.92, 0.055, 0.02, 0.14)
    lu = lerp(-48.0, -43.0, turn) + 1.5 * present
    ll = lerp(35.0, 30.0, turn) - 2.0 * present
    c = dict(
        pos=(gx, gy, gz + 0.016 * sin(2 * pi * 0.8 * t + 0.5) + 0.018 * M.window(t, 0.30, 0.62)),
        yaw=lerp(-27.0, yaw_cam, turn),
        pitch=lerp(2.6, 1.8, turn) + nod + 0.8 * sin(2 * pi * 0.6 * t),
        roll=lerp(-5.5, 2.2, turn),
        gaze_yaw=lerp(-6.0, 0.0, turn),
        gaze_pitch=lerp(-1.0, 0.0, turn),
        conv=min(6.0, degrees(atan2(M.EYE_X, max(0.4, horiz)))) * smooth((t - 0.05) / 0.30),
        lid_u_R=lerp(lu, 72.0, blink), lid_u_L=lerp(lu + 0.8, 72.0, blink),
        lid_l_R=lerp(ll, 24.0, blink), lid_l_L=lerp(ll - 0.5, 24.0, blink),
        pupil=lerp(0.120, 0.142, turn),
        ring_angle=M.RING_START + 0.55 * t + 0.30 * turn,
        sat_angle=M.SAT_START - 0.35 * t,
        tilt_x=lerp(52.0, 48.0, turn) + 1.5 * sin(2 * pi * 0.7 * t),
        tilt_z=lerp(8.0, 14.0, turn),
        ring_glow=1.0 + 0.24 * present,
        glow=14.0 + 6.0 * present,
        pool=150.0 + 60.0 * present,
    )
    return c

# --------------------------------------------------------------------------------------
# ETHAN CARTER — procedural character (built once, reused in every clip)
# --------------------------------------------------------------------------------------
def _ering(rx, ry, z, cy=0.0, cx=0.0, n=18):
    return [(cx + rx * cos(2 * pi * i / n), cy + ry * sin(2 * pi * i / n), z) for i in range(n)]


def build_ethan(col, loc=(0, 0, 0), yaw=0.0, name='ETH'):
    m = ep_mats()
    rig = {'mats': m}
    root = new_empty(name + '_ROOT', col, loc=loc, rot=(0, 0, radians(yaw)), size=0.25)
    hips = new_empty(name + '_HIPS', col, parent=root, loc=(0, 0, 0.98), size=0.14)
    chest = new_empty(name + '_CHEST', col, parent=hips, loc=(0, 0, 0.14), size=0.14)
    head = new_empty(name + '_HEAD', col, parent=chest, loc=(0, 0, 0.48), size=0.12)
    browR = new_empty(name + '_BROW_R', col, parent=head, loc=(0.011, -0.0875, 0.118), size=0.02)
    browL = new_empty(name + '_BROW_L', col, parent=head, loc=(-0.011, -0.0875, 0.118), size=0.02)
    rig.update(root=root, hips=hips, chest=chest, head=head, browR=browR, browL=browL)

    # ---- jeans pelvis (hips-local: world z = local + 0.98) ----------------------------
    loft(name + '_PELVIS', [_ering(0.148, 0.100, -0.165, 0.004), _ering(0.166, 0.112, -0.105, 0.004),
                            _ering(0.170, 0.114, -0.040, 0.002), _ering(0.164, 0.108, 0.015, 0.0)],
         col, m['jeans'], parent=hips, caps=True)

    # ---- legs ------------------------------------------------------------------------
    for sx, tag in ((1, 'R'), (-1, 'L')):
        hipj = new_empty(name + '_HIP_' + tag, col, parent=hips, loc=(sx * 0.098, 0, -0.05), size=0.10)
        knee = new_empty(name + '_KNEE_' + tag, col, parent=hipj, loc=(0, 0, -0.45), size=0.08)
        ankle = new_empty(name + '_ANKLE_' + tag, col, parent=knee, loc=(0, 0, -0.42), size=0.06)
        rig['hipj_' + tag], rig['knee_' + tag], rig['ankle_' + tag] = hipj, knee, ankle
        loft(name + '_THIGH_' + tag, [_ering(0.088, 0.100, 0.035, 0.0), _ering(0.086, 0.097, -0.12, 0.0),
                                      _ering(0.078, 0.088, -0.30, 0.0), _ering(0.068, 0.076, -0.455, 0.0)],
             col, m['jeans'], parent=hipj, caps=True)
        loft(name + '_SHIN_' + tag, [_ering(0.071, 0.079, 0.015, 0.0), _ering(0.064, 0.072, -0.13, 0.004),
                                     _ering(0.055, 0.062, -0.32, 0.004), _ering(0.052, 0.060, -0.395, 0.004)],
             col, m['jeans'], parent=knee, caps=True)
        # shoe (ankle-local; world z of ankle = 0.06)
        box(name + '_SHOE_' + tag, (0.098, 0.245, 0.074), (0, -0.062, -0.022), col, m['shoe'], bevel=0.025, bseg=3, parent=ankle)
        sphere(name + '_TOE_' + tag, 0.050, (0, -0.178, -0.026), col, m['shoe'], segs=20, rings=12, scale=(0.96, 0.92, 0.72), parent=ankle)
        box(name + '_SOLE_' + tag, (0.104, 0.268, 0.020), (0, -0.060, -0.052), col, m['sole'], bevel=0.008, bseg=2, parent=ankle)
        cyl(name + '_HEEL_' + tag, 0.052, 0.070, (0, 0.004, 0.010), col, m['shoe'], segs=16, parent=ankle)

    # ---- torso: dark green jacket + black tee + lapels -------------------------------
    loft(name + '_JACKET', [_ering(0.184, 0.130, -0.280, 0.005), _ering(0.172, 0.122, -0.180, 0.0),
                            _ering(0.166, 0.118, -0.040, 0.0), _ering(0.178, 0.126, 0.080, 0.0),
                            _ering(0.192, 0.132, 0.200, -0.004), _ering(0.204, 0.134, 0.310, -0.004),
                            _ering(0.192, 0.124, 0.390, 0.0), _ering(0.118, 0.098, 0.438, 0.004)],
         col, m['jacket'], parent=chest, caps=True)
    loft(name + '_TEE', [_ering(0.056, 0.132, -0.272, -0.008), _ering(0.060, 0.128, -0.060, -0.006),
                         _ering(0.062, 0.130, 0.120, -0.005), _ering(0.068, 0.138, 0.300, -0.004),
                         _ering(0.058, 0.110, 0.420, 0.0)],
         col, m['tee'], parent=chest, caps=True)
    torus(name + '_COLLAR', 0.060, 0.013, col, m['tee'], segs=32, tsegs=8, loc=(0, 0.004, 0.440), parent=chest, scale=(1.0, 1.25, 1.4))
    for sx, tag in ((1, 'R'), (-1, 'L')):
        tube(name + '_LAPEL_' + tag, [(sx * 0.092, -0.116, 0.370), (sx * 0.074, -0.132, 0.26),
                                       (sx * 0.048, -0.140, 0.12), (sx * 0.038, -0.142, 0.02)],
             [0.022, 0.022, 0.018, 0.013], col, m['jacket_dk'], segs=10, parent=chest)
        box(name + '_POCKET_' + tag, (0.085, 0.018, 0.028), (sx * 0.118, -0.108, -0.135), col, m['jacket_dk'],
            rot=(0, radians(sx * -8), 0), bevel=0.008, bseg=2, parent=chest)
    # zipper line on the tee front (thin dark seam)
    tube(name + '_ZIP', [(0.0, -0.146, -0.26), (0.0, -0.140, -0.05), (0.0, -0.140, 0.15), (0.0, -0.136, 0.36)],
         0.004, col, m['jacket_dk'], segs=6, parent=chest)

    # neck
    cyl(name + '_NECK', 0.055, 0.150, (0, 0.006, 0.470), col, m['skin'], segs=20, parent=chest, r2=0.050)

    # ---- head (head-local: world z = local + 1.60), faces -Y -------------------------
    hrings = [(-0.036, 0.030, 0.038, -0.018), (-0.026, 0.050, 0.060, -0.020), (-0.008, 0.063, 0.077, -0.012),
              (0.022, 0.071, 0.086, -0.006), (0.055, 0.076, 0.090, -0.002), (0.092, 0.077, 0.091, 0.0),
              (0.130, 0.076, 0.092, 0.004), (0.165, 0.068, 0.083, 0.010), (0.192, 0.046, 0.060, 0.014),
              (0.203, 0.022, 0.030, 0.016)]
    hob = loft(name + '_HEAD_M', [_ering(rx, ry, z, cy, 0.0, 22) for (z, rx, ry, cy) in hrings],
               col, m['skin'], parent=head, caps=True, mats=[m['skin'], m['stubble']])
    for poly in hob.data.polygons:
        c = poly.center
        if c.z < 0.032 and c.y < 0.014:
            poly.material_index = 1
        elif c.z < 0.085 and c.y < 0.02 and abs(c.x) > 0.058:
            poly.material_index = 1
    # nose
    tube(name + '_NOSE', [(0, -0.084, 0.112), (0, -0.102, 0.082), (0, -0.116, 0.056), (0, -0.108, 0.046)],
         [0.008, 0.011, 0.014, 0.011], col, m['skin'], segs=10, parent=head)
    for sx in (1, -1):
        sphere(name + '_NOSTRIL_%d' % sx, 0.010, (sx * 0.012, -0.097, 0.049), col, m['skin'], segs=12, rings=8, scale=(0.85, 1.0, 0.72), parent=head)
    # eyes, lids line, brows
    for sx, tag in ((1, 'R'), (-1, 'L')):
        sphere(name + '_EYE_' + tag, 0.0130, (sx * 0.0315, -0.0752, 0.094), col, m['eye_white'], segs=24, rings=14, parent=head)
        sphere(name + '_IRIS_' + tag, 0.0066, (sx * 0.0315, -0.0845, 0.094), col, m['iris'], segs=18, rings=10, scale=(1, 0.36, 1), parent=head)
        sphere(name + '_PUPIL_' + tag, 0.0032, (sx * 0.0315, -0.0861, 0.094), col, m['pupil'], segs=14, rings=8, scale=(1, 0.3, 1), parent=head)
        tube(name + '_LASH_' + tag, [(sx * 0.0315 - 0.013, -0.0840, 0.1060), (sx * 0.0315, -0.0888, 0.1090),
                                      (sx * 0.0315 + 0.013, -0.0840, 0.1060)], 0.0021, col, m['hair'], segs=6, parent=head)
        # lower lid subtle skin ridge
        tube(name + '_LIDL_' + tag, [(sx * 0.0315 - 0.011, -0.0830, 0.0818), (sx * 0.0315, -0.0870, 0.0800),
                                      (sx * 0.0315 + 0.011, -0.0830, 0.0818)], 0.0022, col, m['skin'], segs=6, parent=head)
        be = bpy.data.objects[name + '_BROW_' + tag]
        box(name + '_BROWM_' + tag, (0.040, 0.010, 0.0072), (sx * 0.019, -0.0010, 0.001), col, m['hair'], bevel=0.0025, bseg=2, parent=be)
    # mouth
    box(name + '_MOUTH', (0.042, 0.0075, 0.0042), (0, -0.0920, 0.0215), col, m['mouth'], bevel=0.0015, bseg=2, parent=head)
    box(name + '_LIPL', (0.030, 0.0085, 0.0062), (0, -0.0912, 0.0125), col, m['lip'], bevel=0.0028, bseg=2, parent=head)
    for sx in (1, -1):
        sphere(name + '_EAR_%d' % sx, 1.0, (sx * 0.0765, 0.010, 0.088), col, m['skin'], segs=16, rings=10, scale=(0.011, 0.020, 0.031), parent=head)
    # short dark-brown hair
    for nm, sc_, lc, rt in (
            ('HAIR_TOP', (0.082, 0.097, 0.058), (0.0, 0.012, 0.168), (0, 0, 0)),
            ('HAIR_BACK', (0.078, 0.060, 0.086), (0.0, 0.042, 0.118), (0, 0, 0)),
            ('HAIR_SR', (0.021, 0.070, 0.050), (0.070, 0.022, 0.108), (0, radians(-6), 0)),
            ('HAIR_SL', (0.021, 0.070, 0.050), (-0.070, 0.022, 0.108), (0, radians(6), 0)),
            ('HAIR_F1', (0.036, 0.030, 0.024), (-0.032, -0.068, 0.162), (radians(14), radians(-16), radians(12))),
            ('HAIR_F2', (0.040, 0.026, 0.022), (0.008, -0.075, 0.166), (radians(12), radians(8), radians(0))),
            ('HAIR_F3', (0.030, 0.028, 0.022), (0.041, -0.064, 0.160), (radians(12), radians(20), radians(-12)))):
        sphere(name + '_' + nm, 1.0, lc, col, m['hair'], segs=20, rings=12, scale=sc_, rot=rt, parent=head)

    # ---- arms ------------------------------------------------------------------------
    for sx, tag in ((1, 'R'), (-1, 'L')):
        sh = new_empty(name + '_SHLD_' + tag, col, parent=chest, loc=(sx * 0.196, 0.0, 0.335), size=0.09)
        el = new_empty(name + '_ELBOW_' + tag, col, parent=sh, loc=(0, 0, -0.30), size=0.07)
        wr = new_empty(name + '_WRIST_' + tag, col, parent=el, loc=(0, 0, -0.27), size=0.06)
        rig['sh_' + tag], rig['el_' + tag], rig['wr_' + tag] = sh, el, wr
        sphere(name + '_SHCAP_' + tag, 0.055, (0, 0, -0.005), col, m['jacket'], segs=20, rings=12, scale=(1.0, 0.95, 0.95), parent=sh)
        loft(name + '_UARM_' + tag, [_ering(0.056, 0.059, 0.020, 0.0), _ering(0.053, 0.056, -0.14, 0.0),
                                      _ering(0.047, 0.050, -0.315, 0.0)], col, m['jacket'], parent=sh, caps=True)
        sphere(name + '_ELB_' + tag, 0.046, (0, 0, 0.0), col, m['jacket'], segs=16, rings=10, parent=el)
        loft(name + '_FARM_' + tag, [_ering(0.045, 0.048, 0.015, 0.0), _ering(0.043, 0.045, -0.12, 0.0),
                                      _ering(0.037, 0.039, -0.245, 0.0), _ering(0.035, 0.037, -0.272, 0.0)],
             col, m['jacket'], parent=el, caps=True)
        torus(name + '_CUFF_' + tag, 0.037, 0.008, col, m['jacket_dk'], segs=20, tsegs=6, loc=(0, 0, -0.262), parent=el)
        # hand (wrist-local; -Z finger direction, front -Y, palm toward body)
        box(name + '_PALM_' + tag, (0.074, 0.030, 0.090), (0, 0, -0.047), col, m['skin'], bevel=0.012, bseg=3, parent=wr)
        for i, fx in enumerate((-0.030, -0.010, 0.010, 0.030)):
            tube(name + '_FING_%s%d' % (tag, i), [(fx, 0.0, -0.085), (fx, -0.010, -0.118), (fx, -0.026, -0.142), (fx, -0.040, -0.150)],
                 [0.0100, 0.0094, 0.0084, 0.0068], col, m['skin'], segs=8, parent=wr)
        tube(name + '_THUMB_' + tag, [(sx * -0.034, -0.006, -0.028), (sx * -0.052, -0.026, -0.052),
                                       (sx * -0.056, -0.046, -0.078)], [0.0125, 0.0110, 0.0088], col, m['skin'], segs=8, parent=wr)
    return rig


ETH_EMPTIES = ('root', 'hips', 'chest', 'head', 'sh_R', 'el_R', 'wr_R', 'sh_L', 'el_L', 'wr_L',
               'hipj_R', 'knee_R', 'ankle_R', 'hipj_L', 'knee_L', 'ankle_L')


def ethan_pose(rig, P):
    root = rig['root']
    root.location = P.get('root', (0, 0, 0))
    root.rotation_euler = (0.0, 0.0, radians(P.get('yaw', 0.0)))
    rig['hips'].location = P.get('hips_loc', (0, 0, 0.98))
    for k in ('hips', 'chest', 'head', 'sh_R', 'el_R', 'wr_R', 'sh_L', 'el_L', 'wr_L',
              'hipj_R', 'knee_R', 'ankle_R', 'hipj_L', 'knee_L', 'ankle_L'):
        rot = P.get(k, (0.0, 0.0, 0.0))
        rig[k].rotation_euler = (radians(rot[0]), radians(rot[1]), radians(rot[2]))
    w = P.get('brow', 0.0)
    rig['browR'].rotation_euler = (0.0, radians(11.0 * w), 0.0)
    rig['browL'].rotation_euler = (0.0, radians(-11.0 * w), 0.0)


def key_ethan(rig, pfunc, nframes, fps=24.0):
    dt = 1.0 / fps
    ids = set()
    for f in range(1, nframes + 1):
        t = (f - 1) * dt
        P = pfunc(t)
        ethan_pose(rig, P)
        ids.add(rig['root'])
        ids.add(rig['hips'])
        rig['root'].keyframe_insert('location', frame=f)
        rig['root'].keyframe_insert('rotation_euler', frame=f)
        rig['hips'].keyframe_insert('location', frame=f)
        for k in ('hips', 'chest', 'head', 'sh_R', 'el_R', 'wr_R', 'sh_L', 'el_L', 'wr_L',
                  'hipj_R', 'knee_R', 'ankle_R', 'hipj_L', 'knee_L', 'ankle_L'):
            rig[k].keyframe_insert('rotation_euler', frame=f)
            ids.add(rig[k])
        for k in ('browR', 'browL'):
            rig[k].keyframe_insert('rotation_euler', frame=f)
            ids.add(rig[k])
    for idb in ids:
        M._linearize(idb)


def ethan_rest_pose(rig):
    """Neutral standing pose (arms relaxed, elbows slightly bent)."""
    P = {'root': (0, 0, 0), 'yaw': 0.0, 'hips_loc': (0, 0, 0.98)}
    P['sh_R'] = (2.0, -5.0, 0.0)
    P['sh_L'] = (2.0, 5.0, 0.0)
    P['el_R'] = (-14.0, 0.0, 0.0)
    P['el_L'] = (-14.0, 0.0, 0.0)
    ethan_pose(rig, P)
    return P


# --------------------------------------------------------------------------------------
# PHONE (screen faces local -Y; readable from -Y)
# --------------------------------------------------------------------------------------
def build_phone(col, parent, mats, mode='call', photo_path=None, name='PHONE'):
    phone = new_empty(name, col, parent=parent, size=0.06)
    rig = {'root': phone}
    box(name + '_BODY', (0.074, 0.0085, 0.152), (0, 0, 0), col, mats['ph_body'], bevel=0.011, bseg=4, parent=phone)
    quad_x, quad_z = 0.0335, 0.0725
    if mode == 'photo' and photo_path and os.path.exists(photo_path):
        pm = bpy.data.materials.get('EP_PHOTO_MAT')
        if pm is None:
            pm = C._newmat('EP_PHOTO_MAT')
            nt = C._nt(pm)
            out = C._out(nt)
            em = nt.nodes.new('ShaderNodeEmission')
            em.inputs['Strength'].default_value = 2.4
            tex = nt.nodes.new('ShaderNodeTexImage')
            tex.image = C.img(photo_path)
            tex.extension = 'EXTEND'
            uv = C._texcoord(nt)
            mp = nt.nodes.new('ShaderNodeMapping')
            mp.inputs['Location'].default_value = (0.0, 0.0, 0.0)
            mp.inputs['Scale'].default_value = (1.0, 1.0, 1.0)
            nt.links.new(uv.outputs['Generated'], mp.inputs['Vector'])
            nt.links.new(mp.outputs['Vector'], tex.inputs['Vector'])
            nt.links.new(tex.outputs['Color'], em.inputs['Color'])
            nt.links.new(em.outputs[0], out.inputs['Surface'])
        for n_ in nt.nodes:
            if n_.type == 'EMISSION':
                n_.inputs['Strength'].default_value = 1.5
        quad(name + '_SCREEN', [(-quad_x, -0.0046, -quad_z), (quad_x, -0.0046, -quad_z),
                                (quad_x, -0.0046, quad_z), (-quad_x, -0.0046, quad_z)], col, pm, parent=phone)
        return rig
    quad(name + '_SCREEN', [(-quad_x, -0.0046, -quad_z), (quad_x, -0.0046, -quad_z),
                            (quad_x, -0.0046, quad_z), (-quad_x, -0.0046, quad_z)], col, mats['ph_screen'], parent=phone)
    # calling group
    g1 = new_empty(name + '_UI_CALL', col, parent=phone, size=0.02)
    torus(name + '_AVATAR', 0.0165, 0.0024, col, mats['ph_ui2'], segs=28, tsegs=6, loc=(0, -0.0056, 0.050), rot=(pi / 2, 0, 0), parent=g1)
    sphere(name + '_AVATAR_HEAD', 0.0046, (0, -0.0060, 0.052), col, mats['ph_ui2'], segs=12, rings=8, parent=g1)
    sphere(name + '_AVATAR_BODY', 0.0072, (0, -0.0060, 0.044), col, mats['ph_ui2'], segs=12, rings=8, scale=(1.15, 0.35, 0.8), parent=g1)
    text(name + '_NAME', 'LILY', (0, -0.0062, 0.020), col, mats['ph_ui'], size=0.017, extrude=0.0004, fontname='inter-tight-800.ttf', parent=g1)
    text(name + '_ST1', 'calling...', (0, -0.0062, -0.008), col, mats['ph_ui2'], size=0.0078, extrude=0.0003, fontname='inter-600.ttf', parent=g1)
    # no-answer group
    g2 = new_empty(name + '_UI_END', col, parent=phone, size=0.02)
    text(name + '_NAME2', 'LILY', (0, -0.0062, 0.020), col, mats['ph_ui'], size=0.017, extrude=0.0004, fontname='inter-tight-800.ttf', parent=g2)
    text(name + '_ST2', 'No answer', (0, -0.0062, -0.008), col, mats['ph_ui2'], size=0.0082, extrude=0.0003, fontname='inter-600.ttf', parent=g2)
    sphere(name + '_REDDOT', 0.0034, (0, -0.0064, -0.026), col, mats['ph_red'], segs=12, rings=8, scale=(1, 0.3, 1), parent=g2)
    rig['ui_call'] = g1
    rig['ui_end'] = g2
    return rig

# --------------------------------------------------------------------------------------
# STRAY DOG - medium tan stray, natural walk / look / tail wag
# --------------------------------------------------------------------------------------
def _xring(rx, rz, y, zc=0.0, cx=0.0, n=16):
    return [(cx + rx * cos(2 * pi * i / n), y, zc + rz * sin(2 * pi * i / n)) for i in range(n)]


def build_dog(col, loc=(0, 0, 0), yaw=0.0, name='DOG'):
    m = ep_mats()
    rig = {'mats': m}
    root = new_empty(name + '_ROOT', col, loc=loc, rot=(0, 0, radians(yaw)), size=0.25)
    body = new_empty(name + '_BODY', col, parent=root, loc=(0, 0, 0.44), size=0.16)
    head = new_empty(name + '_HEAD', col, parent=body, loc=(0, -0.40, 0.235), size=0.10)
    tail = new_empty(name + '_TAIL', col, parent=body, loc=(0, 0.33, 0.07), size=0.07)
    rig.update(root=root, body=body, head=head, tail=tail)

    # torso (body-local)
    loft(name + '_TORSO', [_xring(0.068, 0.078, 0.36, 0.010), _xring(0.096, 0.104, 0.24, 0.005),
                           _xring(0.105, 0.118, 0.08, 0.0), _xring(0.108, 0.128, -0.08, 0.006),
                           _xring(0.096, 0.122, -0.20, 0.020), _xring(0.070, 0.088, -0.275, 0.040)],
         col, m['dog_tan'], parent=body, caps=True)
    sphere(name + '_SADDLE', 1.0, (0.0, 0.09, 0.098), col, m['dog_dark'], segs=22, rings=12, scale=(0.090, 0.185, 0.052), parent=body)
    sphere(name + '_CHESTPATCH', 1.0, (0.0, -0.205, -0.032), col, m['dog_cream'], segs=20, rings=12, scale=(0.082, 0.085, 0.088), parent=body)
    tube(name + '_NECK', [(0, -0.245, 0.07), (0, -0.325, 0.15), (0, -0.395, 0.225)], [0.078, 0.062, 0.054],
         col, m['dog_tan'], segs=14, parent=body)

    # head (head-local, faces -Y)
    sphere(name + '_SKULL', 1.0, (0, 0, 0), col, m['dog_tan'], segs=22, rings=14, scale=(0.064, 0.070, 0.062), parent=head)
    loft(name + '_MUZZLE', [_xring(0.042, 0.040, -0.015, -0.016), _xring(0.037, 0.035, -0.085, -0.017),
                            _xring(0.030, 0.027, -0.145, -0.015)], col, m['dog_cream'], parent=head, caps=True)
    sphere(name + '_NOSE', 0.017, (0, -0.158, -0.012), col, m['dog_nose'], segs=14, rings=10, scale=(1.0, 0.82, 0.82), parent=head)
    sphere(name + '_JAW', 1.0, (0, -0.075, -0.052), col, m['dog_cream'], segs=14, rings=10, scale=(0.036, 0.070, 0.022), parent=head)
    for sx, tag in ((1, 'R'), (-1, 'L')):
        sphere(name + '_D_YE_' + tag, 0.0105, (sx * 0.034, -0.056, 0.024), col, m['dog_eye'], segs=14, rings=10, parent=head)
        sphere(name + '_D_BROW_' + tag, 1.0, (sx * 0.030, -0.050, 0.040), col, m['dog_dark'], segs=12, rings=8, scale=(0.020, 0.022, 0.010), parent=head)
        ear = new_empty(name + '_EAR_' + tag, col, parent=head, loc=(sx * 0.050, 0.012, 0.040), size=0.04)
        rig['ear_' + tag] = ear
        sphere(name + '_EARM_' + tag, 1.0, (sx * 0.014, 0.014, -0.030), col, m['dog_dark'], segs=16, rings=10,
               scale=(0.014, 0.040, 0.060), rot=(radians(-14), radians(sx * 14), 0), parent=ear)
    # tail (tail-local: points up and back)
    tube(name + '_TAILM', [(0, 0, 0), (0, 0.045, 0.055), (0, 0.090, 0.125), (0, 0.112, 0.195)],
         [0.028, 0.031, 0.027, 0.015], col, m['dog_tan'], segs=12, parent=tail)
    sphere(name + '_TAILTIP', 1.0, (0, 0.118, 0.203), col, m['dog_cream'], segs=14, rings=10, scale=(0.030, 0.034, 0.044), parent=tail)

    # legs: FL, FR (chest) / RL, RR (rear)
    for tag, sx, ly in (('FL', -1, -0.17), ('FR', 1, -0.17), ('RL', -1, 0.24), ('RR', 1, 0.24)):
        leg = new_empty(name + '_LEG_' + tag, col, parent=body, loc=(sx * 0.078, ly, -0.045), size=0.07)
        shin = new_empty(name + '_SHIN_' + tag, col, parent=leg, loc=(0, 0, -0.20), size=0.05)
        rig['leg_' + tag] = leg
        rig['shin_' + tag] = shin
        loft(name + '_UPLEG_' + tag, [_ering(0.050, 0.056, 0.030, 0.0, 0.0, 12), _ering(0.043, 0.048, -0.10, 0.0, 0.0, 12),
                                      _ering(0.033, 0.036, -0.205, 0.0, 0.0, 12)], col, m['dog_tan'], parent=leg, caps=True)
        loft(name + '_LOWLEG_' + tag, [_ering(0.030, 0.032, 0.010, 0.0, 0.0, 12), _ering(0.026, 0.028, -0.09, 0.0, 0.0, 12),
                                       _ering(0.024, 0.026, -0.168, 0.0, 0.0, 12)], col, m['dog_tan'], parent=shin, caps=True)
        box(name + '_PAW_' + tag, (0.062, 0.086, 0.032), (0, -0.018, -0.192), col, m['dog_cream'], bevel=0.013, bseg=3, parent=shin)
    return rig


def dog_pose(rig, P):
    rig['root'].location = P.get('root', (0, 0, 0))
    rig['root'].rotation_euler = (0.0, 0.0, radians(P.get('yaw', 0.0)))
    rig['body'].location = P.get('body_loc', (0, 0, 0.44))
    for k in ('body', 'head', 'tail', 'ear_R', 'ear_L'):
        rot = P.get(k, (0.0, 0.0, 0.0))
        rig[k].rotation_euler = (radians(rot[0]), radians(rot[1]), radians(rot[2]))
    for tag in ('FL', 'FR', 'RL', 'RR'):
        rot = P.get('leg_' + tag, (0.0, 0.0, 0.0))
        rig['leg_' + tag].rotation_euler = (radians(rot[0]), radians(rot[1]), radians(rot[2]))
        rot = P.get('shin_' + tag, (0.0, 0.0, 0.0))
        rig['shin_' + tag].rotation_euler = (radians(rot[0]), radians(rot[1]), radians(rot[2]))


def key_dog(rig, pfunc, nframes, fps=24.0):
    dt = 1.0 / fps
    ids = set()
    for f in range(1, nframes + 1):
        P = pfunc((f - 1) * dt)
        dog_pose(rig, P)
        rig['root'].keyframe_insert('location', frame=f)
        rig['root'].keyframe_insert('rotation_euler', frame=f)
        ids.add(rig['root'])
        rig['body'].keyframe_insert('location', frame=f)
        for k in ('body', 'head', 'tail', 'ear_R', 'ear_L', 'leg_FL', 'leg_FR', 'leg_RL', 'leg_RR',
                  'shin_FL', 'shin_FR', 'shin_RL', 'shin_RR'):
            rig[k].keyframe_insert('rotation_euler', frame=f)
            ids.add(rig[k])
    for idb in ids:
        M._linearize(idb)


# --------------------------------------------------------------------------------------
# APARTMENT ENTRANCE (door portal set against the right-hand facade)
# --------------------------------------------------------------------------------------
def build_door_portal(col, mats, xf=12.2, yc=28.10, zw=0.14, name='EP'):
    door_y0, door_y1 = yc - 0.66, yc + 0.66
    e0, e1 = yc - 1.25, yc + 1.25
    top = zw + 2.48
    # stone jambs + lintel + cornice
    wbox(name + '_JAMB_L', xf - 0.34, xf + 0.02, e0, door_y0, zw, top, col, mats['stone'], bevel=0.025)
    wbox(name + '_JAMB_R', xf - 0.34, xf + 0.02, door_y1, e1, zw, top, col, mats['stone'], bevel=0.025)
    wbox(name + '_LINTEL', xf - 0.36, xf + 0.02, e0, e1, top, top + 0.32, col, mats['stone'], bevel=0.025)
    wbox(name + '_CORNICE', xf - 0.46, xf + 0.02, e0 - 0.10, e1 + 0.10, top + 0.32, top + 0.46, col, mats['stone_dk'], bevel=0.03)
    wbox(name + '_TRIM_L', xf - 0.39, xf - 0.34, door_y0 - 0.10, door_y0, zw, top, col, mats['stone_dk'], bevel=0.015)
    wbox(name + '_TRIM_R', xf - 0.39, xf - 0.34, door_y1, door_y1 + 0.10, zw, top, col, mats['stone_dk'], bevel=0.015)
    wbox(name + '_THRESH', xf - 0.42, xf + 0.02, door_y0 - 0.04, door_y1 + 0.04, zw - 0.02, zw + 0.045, col, mats['stone_dk'], bevel=0.02)
    # hall behind the door
    wbox(name + '_HALL_BACK', xf + 0.84, xf + 0.90, door_y0 - 0.06, door_y1 + 0.06, zw, zw + 2.46, col, mats['hall'])
    wbox(name + '_HALL_SL', xf + 0.02, xf + 0.90, door_y0 - 0.06, door_y0, zw, zw + 2.46, col, mats['hall'])
    wbox(name + '_HALL_SR', xf + 0.02, xf + 0.90, door_y1, door_y1 + 0.06, zw, zw + 2.46, col, mats['hall'])
    wbox(name + '_HALL_TOP', xf + 0.02, xf + 0.90, door_y0, door_y1, zw + 2.40, zw + 2.46, col, mats['hall'])
    wbox(name + '_HALL_FL', xf - 0.02, xf + 0.90, door_y0, door_y1, zw - 0.01, zw + 0.03, col, mats['hall_fl'])
    sphere(name + '_HALL_LAMP', 0.060, (xf + 0.45, yc, zw + 2.28), col, mats['door_glow'], segs=16, rings=10, scale=(1, 1, 0.8))
    # brass wall plate with number 12 on the right jamb
    box(name + '_PLATE', (0.012, 0.20, 0.11), (xf - 0.352, yc + 0.95, zw + 1.72), col, mats['brass'], bevel=0.01, bseg=2)
    # doormat
    box(name + '_MAT', (0.50, 0.92, 0.014), (xf - 0.62, yc, zw + 0.007), col, mats['jeans'], bevel=0.004, bseg=1)
    # door on hinge (opens inward)
    hinge = new_empty(name + '_DOOR_HINGE', col, loc=(xf - 0.055, door_y0 + 0.012, zw + 0.05), size=0.12)
    box(name + '_DOOR', (0.055, 1.292, 2.26), (0, 0.646, 1.13), col, mats['door'], bevel=0.008, bseg=2, parent=hinge)
    for i, (pz, ph) in enumerate(((1.64, 0.84), (0.60, 0.62))):
        for j, py in enumerate((0.335, 0.955)):
            box(name + '_PANEL_%d%d' % (i, j), (0.016, 0.46, ph), (-0.030, py, pz), col, mats['door_dk'], bevel=0.006, bseg=2, parent=hinge)
            box(name + '_PANELI_%d%d' % (i, j), (0.012, 0.37, ph - 0.09), (-0.036, py, pz), col, mats['door'], bevel=0.008, bseg=2, parent=hinge)
    cyl(name + '_KNOB_PL', 0.036, 0.010, (-0.032, 1.185, 1.06), col, mats['brass'], segs=18, rot=(0, pi / 2, 0), parent=hinge)
    sphere(name + '_KNOB', 0.031, (-0.072, 1.185, 1.06), col, mats['brass'], segs=20, rings=12, parent=hinge)
    box(name + '_SLOT', (0.014, 0.24, 0.038), (-0.034, 0.92, 0.86), col, mats['brass'], bevel=0.006, bseg=2, parent=hinge)
    box(name + '_KICK', (0.014, 1.16, 0.15), (-0.031, 0.646, 0.115), col, mats['door_dk'], bevel=0.004, bseg=1, parent=hinge)
    return {'hinge': hinge}

# --------------------------------------------------------------------------------------
# ROOFTOP SET + SUNRISE WORLD + EPISODE CITY (for the rooftop clips and stills)
# --------------------------------------------------------------------------------------
def hide_street(scene):
    for cn in ('ENV', 'CARS', 'GUIDE', 'LIGHTS', 'CAMERA'):
        col = bpy.data.collections.get(cn)
        if col is None:
            continue
        for ob in col.objects:
            ob.hide_render = True


def setup_sunrise_world(scene):
    w = bpy.data.worlds.new('EP_SUNRISE_WORLD')
    w.use_nodes = True
    scene.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    out.location = (900, 0)
    bg = nt.nodes.new('ShaderNodeBackground')
    bg.location = (680, 0)
    bg.inputs['Strength'].default_value = 1.0
    nt.links.new(bg.outputs[0], out.inputs['Surface'])
    tc = nt.nodes.new('ShaderNodeTexCoord')
    tc.location = (-1300, 0)
    nrm = nt.nodes.new('ShaderNodeVectorMath')
    nrm.operation = 'NORMALIZE'
    nrm.location = (-1120, 0)
    nt.links.new(tc.outputs['Generated'], nrm.inputs[0])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    sep.location = (-1120, -220)
    nt.links.new(nrm.outputs['Vector'], sep.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.location = (-920, -220)
    mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value = -0.02
    mr.inputs['From Max'].default_value = 0.46
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.location = (-700, -220)
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = (*srgb('#FFAB55'), 1.0)
    cr.elements[1].position = 1.0
    cr.elements[1].color = (*srgb('#16264C'), 1.0)
    for pos, hx in ((0.16, '#F27B45'), (0.36, '#B05E7C'), (0.62, '#3F5288')):
        el = cr.elements.new(pos)
        el.color = (*srgb(hx), 1.0)
    nt.links.new(mr.outputs['Result'], ramp.inputs['Fac'])
    # sun glow + disc
    sun_dir = Vector((-0.21, -0.95, 0.17)).normalized()
    dot = nt.nodes.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    dot.location = (-1120, 240)
    dot.inputs[1].default_value = (sun_dir.x, sun_dir.y, sun_dir.z)
    nt.links.new(nrm.outputs['Vector'], dot.inputs[0])
    mx = nt.nodes.new('ShaderNodeMath')
    mx.operation = 'MAXIMUM'
    mx.location = (-920, 240)
    mx.inputs[1].default_value = 0.0
    nt.links.new(dot.outputs['Value'], mx.inputs[0])
    halo = nt.nodes.new('ShaderNodeMath')
    halo.operation = 'POWER'
    halo.location = (-720, 320)
    halo.inputs[1].default_value = 11.0
    nt.links.new(mx.outputs[0], halo.inputs[0])
    halo_f = nt.nodes.new('ShaderNodeMath')
    halo_f.operation = 'MULTIPLY'
    halo_f.location = (-540, 320)
    halo_f.inputs[1].default_value = 1.05
    nt.links.new(halo.outputs[0], halo_f.inputs[0])
    core = nt.nodes.new('ShaderNodeMath')
    core.operation = 'POWER'
    core.location = (-720, 160)
    core.inputs[1].default_value = 170.0
    nt.links.new(mx.outputs[0], core.inputs[0])
    core_f = nt.nodes.new('ShaderNodeMath')
    core_f.operation = 'MULTIPLY'
    core_f.location = (-540, 160)
    core_f.inputs[1].default_value = 4.2
    nt.links.new(core.outputs[0], core_f.inputs[0])
    disc = nt.nodes.new('ShaderNodeMapRange')
    disc.location = (-720, 0)
    disc.interpolation_type = 'SMOOTHSTEP'
    disc.inputs['From Min'].default_value = 0.99950
    disc.inputs['From Max'].default_value = 0.99980
    disc.inputs['To Min'].default_value = 0.0
    disc.inputs['To Max'].default_value = 1.0
    nt.links.new(dot.outputs['Value'], disc.inputs['Value'])
    a1 = nt.nodes.new('ShaderNodeMixRGB')
    a1.blend_type = 'ADD'
    a1.location = (-280, -60)
    a1.inputs['Color2'].default_value = (*srgb('#FF9E55'), 1.0)
    nt.links.new(ramp.outputs['Color'], a1.inputs['Color1'])
    nt.links.new(halo_f.outputs[0], a1.inputs['Fac'])
    a2 = nt.nodes.new('ShaderNodeMixRGB')
    a2.blend_type = 'ADD'
    a2.location = (-80, -60)
    a2.inputs['Color2'].default_value = (*srgb('#FFD9A0'), 1.0)
    nt.links.new(a1.outputs['Color'], a2.inputs['Color1'])
    nt.links.new(core_f.outputs[0], a2.inputs['Fac'])
    a3 = nt.nodes.new('ShaderNodeMixRGB')
    a3.blend_type = 'ADD'
    a3.location = (120, -60)
    a3.inputs['Color2'].default_value = (*srgb('#FFF3D8'), 1.0)
    nt.links.new(a2.outputs['Color'], a3.inputs['Color1'])
    nt.links.new(disc.outputs['Result'], a3.inputs['Fac'])
    nt.links.new(a3.outputs['Color'], bg.inputs['Color'])
    # camera rays see the bright dawn sky; indirect rays see a dimmer one so the
    # skyline stays a dark silhouette instead of a washed-out pastel block
    lp = nt.nodes.new('ShaderNodeLightPath')
    lp.location = (300, 260)
    srange = nt.nodes.new('ShaderNodeMapRange')
    srange.location = (480, 260)
    srange.inputs['From Min'].default_value = 0.0
    srange.inputs['From Max'].default_value = 1.0
    srange.inputs['To Min'].default_value = 0.28
    srange.inputs['To Max'].default_value = 1.0
    nt.links.new(lp.outputs['Is Camera Ray'], srange.inputs['Value'])
    nt.links.new(srange.outputs['Result'], bg.inputs['Strength'])
    return w


def make_ep_city(col):
    rng = RNG(909)
    darks = [simple('EP_CITY_A', base='#333C5A', rough=0.9, spec=0.2),
             simple('EP_CITY_B', base='#3E4566', rough=0.9, spec=0.2),
             simple('EP_CITY_C', base='#2B3352', rough=0.9, spec=0.2),
             simple('EP_CITY_D', base='#4A4F6E', rough=0.9, spec=0.2)]
    base_z = -32.0
    n = 0
    # layer A: low roofs just below the rooftop (y -14 .. -70)
    for i in range(36):
        x = rng.uniform(-74.0, 74.0)
        if abs(x) < 7.0:
            x += 14.0 if x >= 0 else -14.0
        y = rng.uniform(-14.0, -70.0)
        w = rng.uniform(8.0, 17.0)
        d = rng.uniform(8.0, 15.0)
        h = rng.uniform(-7.0, 8.0) + (-y - 14.0) * 0.05
        m = env_tower('EP_TOWA_%d' % i, wall=rng.pick(['#3D445E', '#343C56', '#474D68', '#2F3750']),
                      lit='#FFC98A', ww=rng.uniform(2.4, 3.2), wh=rng.uniform(2.6, 3.2), strength=1.25,
                      lit_frac=rng.uniform(0.03, 0.10), seed=i * 3.7 + 2.0)
        wbox('EP_CITY_A%02d' % n, x - w * 0.5, x + w * 0.5, y, y - d, base_z, h, col, m)
        if rng.chance(0.45):
            bw = w * rng.uniform(0.2, 0.4)
            wbox('EP_CITY_A%02d_rf' % n, x - bw * 0.5, x + bw * 0.5, y - d * rng.uniform(0.25, 0.7), y - d * 0.5, h, h + rng.uniform(1.2, 3.0), col, m)
        n += 1
    # layer B: mid-distance buildings (y -70 .. -300)
    for i in range(72):
        x = rng.uniform(-160.0, 160.0)
        y = rng.uniform(-70.0, -300.0)
        w = rng.uniform(13.0, 28.0)
        d = rng.uniform(13.0, 24.0)
        h = rng.uniform(-2.0, 22.0) * (0.7 + 0.75 * (-y - 70.0) / 230.0)
        m = env_tower('EP_TOWB_%d' % i, wall=rng.pick(['#3A4160', '#313855', '#434A68', '#2C334E']),
                      lit='#FFC684', ww=rng.uniform(2.8, 3.8), wh=rng.uniform(3.0, 3.8), strength=1.1,
                      lit_frac=rng.uniform(0.02, 0.08), seed=40.0 + i * 2.3)
        wbox('EP_CITY_B%03d' % n, x - w * 0.5, x + w * 0.5, y, y - d, base_z, h, col, m)
        if rng.chance(0.35):
            wbox('EP_CITY_B%03d_cr' % n, x - w * 0.28, x + w * 0.28, y - d * 0.25, y - d * 0.75, h, h + rng.uniform(2.0, 5.0), col, m)
        n += 1
    # layer C: distant skyline silhouettes (y -300 .. -1200)
    for i in range(96):
        x = rng.uniform(-420.0, 420.0)
        y = rng.uniform(-300.0, -1200.0)
        w = rng.uniform(20.0, 50.0)
        d = rng.uniform(18.0, 36.0)
        h = rng.uniform(10.0, 52.0) * (0.7 + 0.6 * (-y - 300.0) / 900.0)
        if rng.chance(0.72):
            m = rng.pick(darks)
        else:
            m = env_tower('EP_TOWC_%d' % i, wall='#4A5170', lit='#FFC080', ww=4.0, wh=4.2, strength=0.85,
                          lit_frac=0.05, seed=90.0 + i * 1.7)
        wbox('EP_CITY_C%03d' % n, x - w * 0.5, x + w * 0.5, y, y - d, base_z, h, col, m)
        n += 1
    # slender landmark spire on the axis
    m_sp = darks[1]
    wbox('EP_CITY_SP0', -4.0, 4.0, -610.0, -600.0, base_z, 46.0, col, m_sp)
    wbox('EP_CITY_SP1', -2.4, 2.4, -607.5, -602.5, 46.0, 64.0, col, m_sp)
    wbox('EP_CITY_SP2', -0.9, 0.9, -605.6, -604.4, 64.0, 84.0, col, m_sp)
    return n


def env_tower(name, **kw):
    import env as E
    return E.tower_mat2(name, **kw)


def build_rooftop(scene, mats):
    hide_street(scene)
    setup_sunrise_world(scene)
    col = new_col('EP_ROOF')
    col_l = new_col('EP_ROOF_LIGHTS')
    tar = mat('EP_ROOF_TAR', base='#2D2B29', rough=0.86, spec=0.3, bump=0.25, bump_scale=40.0, noise_rough=0.08, noise_scale=6.0)
    cop = mat('EP_ROOF_COPING', base='#8B8377', rough=0.75, spec=0.3, bump=0.3, bump_scale=35.0)
    metal = mat('EP_ROOF_METAL', base='#4A4F55', rough=0.5, metal=0.7, spec=0.45)
    wbox('EP_ROOF_FLOOR', -9.5, 9.5, -2.2, 16.5, -0.35, 0.0, col, tar)
    # main parapet (front edge of roof, y = -0.95) + side returns
    wbox('EP_PARAPET', -9.5, 9.5, -1.25, -0.90, 0.0, 0.92, col, cop, bevel=0.02)
    wbox('EP_PARAPET_CAP', -9.5, 9.5, -1.31, -0.84, 0.92, 1.00, col, cop, bevel=0.025)
    wbox('EP_PARAPET_L', -9.5, -9.15, -0.90, 4.0, 0.0, 0.92, col, cop, bevel=0.02)
    wbox('EP_PARAPET_R', 9.15, 9.5, -0.90, 4.0, 0.0, 0.92, col, cop, bevel=0.02)
    # rooftop props for foreground depth
    wbox('EP_TANK', -5.6, -4.0, 2.2, 3.8, 0.0, 1.05, col, metal, bevel=0.04)
    cyl('EP_TANK_TOP', 0.95, 0.55, (-4.8, 3.0, 1.32), col, metal, segs=24)
    cyl('EP_TANK_PIPE', 0.06, 1.5, (-4.15, 3.55, 1.9), col, metal, segs=10)
    wbox('EP_AC1', 3.3, 4.5, 2.9, 3.9, 0.0, 0.85, col, metal, bevel=0.05)
    cyl('EP_AC_FAN', 0.30, 0.03, (3.9, 3.4, 0.87), col, mat('EP_ROOF_DARK', base='#22252A', rough=0.6, metal=0.5), segs=24)
    cyl('EP_VENT', 0.09, 1.15, (-1.65, 4.4, 0.57), col, metal, segs=12)
    cyl('EP_VENT_CAP', 0.16, 0.06, (-1.65, 4.4, 1.18), col, metal, segs=16, r2=0.05)
    wbox('EP_PIPE', 1.9, 2.05, 0.4, 5.5, 0.0, 0.11, col, metal)
    city_col = bpy.data.collections.new('EP_CITY')
    scene.collection.children.link(city_col)
    ncity = make_ep_city(city_col)
    log('rooftop city buildings:', ncity)
    return {'col': col, 'lights': col_l}


def rooftop_lights(col_l, target):
    sd = bpy.data.lights.new('EP_SUN', 'SUN')
    sd.energy = 5.2
    sd.color = srgb('#FF9548')
    sd.angle = radians(1.2)
    sun = bpy.data.objects.new('EP_SUN', sd)
    col_l.objects.link(sun)
    travel = Vector((0.21, 0.95, -0.17)).normalized()
    sun.rotation_euler = travel.to_track_quat('-Z', 'Y').to_euler()
    add_area(col_l, 'EP_ROOF_FILL', (2.6, 8.8, 3.6), target, 360.0, '#FFD6B0', 3.0)
    add_area(col_l, 'EP_ROOF_COOL', (-3.4, 8.0, 6.2), target, 100.0, '#8FA6DC', 5.0)
    add_area(col_l, 'EP_ROOF_RIM', (-1.6, -1.3, 2.4), target, 210.0, '#FFB36E', 1.2)
    return sun


# --------------------------------------------------------------------------------------
# STILL-LIFE PROPS: traffic light + overgrowth
# --------------------------------------------------------------------------------------
def build_traffic_light(col, mats, x, y, z=0.0, name='EP_TL'):
    iron = mat('EP_TL_IRON', base='#1F2723', rough=0.5, spec=0.4, metal=0.6)
    green = mat('EP_TL_GREEN', base='#2FA85C', rough=0.25, spec=0.5, emit='#35F07A', emit_strength=7.0)
    red_off = mat('EP_TL_RED_OFF', base='#3A0C0A', rough=0.2, spec=0.6)
    amb_off = mat('EP_TL_AMB_OFF', base='#3A2C0A', rough=0.2, spec=0.6)
    cyl(name + '_BASE', 0.115, 0.20, (x, y, z + 0.10), col, iron, segs=16, r2=0.085)
    cyl(name + '_POLE', 0.056, 3.20, (x, y, z + 1.70), col, iron, segs=14, r2=0.048)
    wbox(name + '_HEAD', x - 0.16, x + 0.16, y - 0.17, y + 0.05, z + 2.74, z + 3.72, col, iron, bevel=0.035)
    wbox(name + '_BRIM', x - 0.19, x + 0.19, y - 0.24, y + 0.06, z + 3.68, z + 3.75, col, iron, bevel=0.03)
    for j, m in enumerate((red_off, amb_off, green)):
        zc = z + 3.49 - j * 0.27
        sphere(name + '_LENS_%d' % j, 0.088, (x, y - 0.165, zc), col, m, segs=20, rings=12, scale=(1.0, 0.38, 1.0))
        wbox(name + '_VISOR_%d' % j, x - 0.115, x + 0.115, y - 0.27, y - 0.16, zc + 0.095, zc + 0.115, col, iron, bevel=0.015)
    return green


def add_overgrowth(scene, mats):
    import bmesh
    rng = RNG(31)
    col = new_col('EP_OVERGROWTH')
    greens = [mat('EP_GRASS_A', base='#4C6A2E', rough=0.75, spec=0.25, sheen=0.2),
              mat('EP_GRASS_B', base='#5C7A36', rough=0.75, spec=0.25, sheen=0.2),
              mat('EP_GRASS_C', base='#3F5C27', rough=0.78, spec=0.22, sheen=0.2),
              mat('EP_GRASS_DRY', base='#8A8244', rough=0.8, spec=0.2)]
    bms = [bmesh.new() for _ in greens]

    def blade(bm, x, y, z, h, ang, lean, w):
        dx, dy = cos(ang), sin(ang)
        px, py = -dy, dx
        base_l = (x - px * w, y - py * w, z)
        base_r = (x + px * w, y + py * w, z)
        mid_l = (x - px * w * 0.8 + dx * lean * 0.35, y - py * w * 0.8 + dy * lean * 0.35, z + h * 0.58)
        mid_r = (x + px * w * 0.8 + dx * lean * 0.35, y + py * w * 0.8 + dy * lean * 0.35, z + h * 0.58)
        tip = (x + dx * lean, y + dy * lean, z + h)
        vs = [bm.verts.new(p) for p in (base_l, base_r, mid_r, mid_l, tip)]
        bm.faces.new([vs[0], vs[1], vs[2], vs[3]])
        bm.faces.new([vs[3], vs[2], vs[4]])

    def tuft(x, y, z, hmax, n=7, spread=0.16, wmul=1.0):
        for _ in range(n):
            a = rng.u(0, 2 * pi)
            r = rng.u(0, spread)
            h = hmax * rng.u(0.45, 1.0)
            bi = rng.randint(0, 2) if rng.chance(0.82) else 3
            blade(bms[bi], x + cos(a) * r, y + sin(a) * r, z, h, a + rng.signed(0.5), rng.u(0.05, 0.22) * h * 2.2 + 0.04, rng.u(0.016, 0.030) * wmul)

    # kerb gutters, pavement joints, facade foot, around parked cars
    for side in (-1, 1):
        y = 1.0
        while y < 48.0:
            x = side * (8.02 + rng.u(0.0, 0.55))
            tuft(x, y, 0.0, rng.u(0.35, 0.85), 8, 0.22)
            if rng.chance(0.75):
                tuft(side * (8.45 + rng.u(0.0, 0.5)), y + rng.signed(0.4), 0.14, rng.u(0.25, 0.6), 6, 0.16)
            if rng.chance(0.5):
                tuft(side * (12.05 - rng.u(0.0, 0.25)), y + rng.signed(0.4), 0.14, rng.u(0.3, 0.75), 7, 0.15)
            if rng.chance(0.35):
                tuft(side * rng.u(1.2, 6.2), y + rng.signed(0.6), 0.0, rng.u(0.15, 0.42), 5, 0.14)
            y += rng.u(0.75, 1.75)
        for cy in (9.1, 15.1, 20.8, 25.9, 31.3, 37.2, 42.8):
            for _ in range(3):
                tuft(side * 7.0 + rng.signed(1.15), cy + rng.signed(2.0), 0.0, rng.u(0.3, 0.8), 7, 0.18)
    # dense tall growth along the right kerb near the camera (overgrown still)
    y = 9.6
    while y < 23.5:
        tuft(8.06 + rng.u(0.0, 0.55), y, 0.0, rng.u(0.55, 1.05), 10, 0.26)
        tuft(8.40 + rng.u(0.0, 0.55), y + rng.signed(0.3), 0.14, rng.u(0.40, 0.85), 8, 0.20)
        if rng.chance(0.6):
            tuft(7.65 + rng.u(0.0, 0.4), y + rng.signed(0.4), 0.0, rng.u(0.35, 0.75), 8, 0.20)
        if rng.chance(0.45):
            tuft(9.6 + rng.u(0.0, 1.2), y + rng.signed(0.5), 0.14, rng.u(0.3, 0.7), 7, 0.20)
        y += rng.u(0.34, 0.62)
    # foreground wild clumps near the camera (overgrown still)
    for fx, fy, fh in ((5.2, 11.4, 1.0), (5.9, 11.9, 0.85), (4.7, 12.3, 0.7), (6.3, 12.5, 0.9), (5.5, 12.9, 0.75),
                       (4.3, 11.2, 0.6), (6.6, 13.4, 0.8), (3.9, 12.0, 0.55), (5.8, 10.9, 0.7), (4.9, 13.6, 0.65)):
        tuft(fx, fy, 0.0, fh, 22, 0.36, 1.45)
    # flowers on some tufts
    fm = mat('EP_FLOWER', base='#E9D36A', rough=0.5, spec=0.4, emit='#E9D36A', emit_strength=0.15)
    for _ in range(26):
        sx_ = rng.choice((-1, 1))
        fx = sx_ * (8.1 + rng.u(0.0, 0.6))
        fy = rng.u(2.0, 45.0)
        sphere('EP_FL_%d' % _, 0.028, (fx, fy, rng.u(0.35, 0.72)), col, fm, segs=8, rings=6, scale=(1, 1, 0.6))
    # merge grass bmeshes into objects
    for i, bm in enumerate(bms):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new('EP_GRASS_MESH_%d' % i)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new('EP_GRASS_%d' % i, me)
        col.objects.link(ob)
        me.materials.append(greens[i])
    # ivy on the street lamp pole near the cafe + on the parked car roof/kerb
    leaf_m = [mat('EP_IVY_A', base='#486A2C', rough=0.6, spec=0.35, sheen=0.2),
              mat('EP_IVY_B', base='#5E8235', rough=0.6, spec=0.35, sheen=0.2),
              mat('EP_IVY_C', base='#3B5824', rough=0.62, spec=0.3, sheen=0.2)]
    vine_m = mat('EP_VINE', base='#3E3423', rough=0.8, spec=0.25)

    def vine(pts, nleaf, seed, lsize=0.06):
        r2 = RNG(seed)
        tube('EP_VINE_%d' % seed, pts, 0.016, col, vine_m, segs=6)
        for k in range(nleaf):
            t = r2.u(0.02, 0.98) * (len(pts) - 1)
            i = min(int(t), len(pts) - 2)
            f = t - i
            p = Vector(pts[i]).lerp(Vector(pts[i + 1]), f)
            off = Vector((r2.signed(0.30), r2.signed(0.30), r2.signed(0.22)))
            s = r2.u(0.6, 1.25) * lsize
            sphere('EP_IVL_%d_%d' % (seed, k), 1.0, tuple(p + off), col, r2.pick(leaf_m), segs=8, rings=6,
                   scale=(s, s * 0.55, s * 0.16), rot=(r2.signed(1.2), r2.signed(1.2), r2.signed(1.2)))

    # lamp post at (8.55, 25.5) climbs to 4.2 m, spilling over the kerb
    vine([(8.55, 25.5, 0.2), (8.56, 25.48, 1.1), (8.5, 25.55, 2.2), (8.62, 25.42, 3.2), (8.4, 25.62, 4.1)], 90, 5, 0.075)
    vine([(8.5, 25.6, 0.3), (8.1, 25.2, 0.8), (7.9, 24.7, 1.25), (8.2, 24.3, 1.55)], 40, 6, 0.07)
    # car CAR_01 at (6.95, 15.06): ivy over the rear, roof and kerb
    vine([(8.02, 14.6, 0.12), (8.0, 14.1, 0.55), (7.85, 13.5, 0.95), (7.45, 13.05, 1.32), (6.85, 12.88, 1.44), (6.2, 13.25, 1.42), (5.75, 13.9, 1.28)], 150, 11, 0.085)
    vine([(8.0, 15.9, 0.14), (7.98, 15.4, 0.6), (7.8, 14.9, 1.05), (7.35, 14.6, 1.36)], 50, 12, 0.07)
    vine([(8.05, 17.2, 0.2), (8.02, 17.4, 0.45), (7.7, 17.6, 0.7)], 24, 13, 0.06)
    # car CAR_02 at (7.0, 20.71): ivy over the rear wheel and roof
    vine([(8.05, 21.9, 0.15), (8.04, 21.6, 0.6), (7.98, 21.2, 0.95), (7.8, 20.6, 1.22), (7.35, 20.3, 1.34)], 70, 7, 0.07)
    vine([(8.0, 22.6, 0.2), (8.03, 22.3, 0.7), (7.95, 22.05, 1.05)], 30, 8, 0.065)
    return col

# --------------------------------------------------------------------------------------
# CLIPS
# --------------------------------------------------------------------------------------
def clip_guide_loop(sc, rx=432, ry=768, spp=8):
    col = new_col('EP_GUIDE')
    rig = M.build_guide(col, loc=GUIDE_G)
    retarget_guide_lights(rig['root'])
    key_guide_ep(rig, guide_loop_channels, 48)
    cam, tgt, foc = make_cam(sc, col, lens=30.0, fstop=4.0)
    key_cam(cam, tgt, foc, 48, guide_loop_cam,
            lambda t: (GUIDE_G[0], GUIDE_G[1], GUIDE_G[2] + 0.012 * sin(2 * pi * t / LOOP_T + 0.4)),
            lambda t: (GUIDE_G[0], GUIDE_G[1] - 0.30, GUIDE_G[2]))
    sc.frame_start = 1
    sc.frame_end = 48
    ep_render(sc, rx, ry, spp)
    return sc, 48, rx, ry, spp, 'jpg'


def ethan_door_pose(t):
    P = {'hips_loc': (0, 0, 0.98)}
    s = smooth(clamp((t - 0.28) / 1.28))
    x = 12.42 - 1.80 * s
    y = 28.10 - 0.08 * s
    wenv = smooth(clamp((t - 0.28) / 0.24)) * (1.0 - smooth(clamp((t - 1.30) / 0.26)))
    ph = 2 * pi * (t - 0.28) / 0.70
    bob = -0.022 * wenv * abs(sin(ph))
    turn = smooth(clamp((t - 1.42) / 0.55))
    P['root'] = (x, y, 0.14 + bob)
    P['yaw'] = lerp(-90.0, -24.0, turn)
    A = 24.0 * wenv
    P['hipj_R'] = (-A * sin(ph), 0, 0)
    P['hipj_L'] = (A * sin(ph), 0, 0)
    P['knee_R'] = (5.0 + 36.0 * wenv * (0.5 - 0.5 * cos(ph - 0.5)), 0, 0)
    P['knee_L'] = (5.0 + 36.0 * wenv * (0.5 - 0.5 * cos(ph + pi - 0.5)), 0, 0)
    P['ankle_R'] = (-6.0 - 10.0 * wenv * sin(ph + 0.4), 0, 0)
    P['ankle_L'] = (-6.0 + 10.0 * wenv * sin(ph + 0.4), 0, 0)
    P['sh_R'] = (2.0 + 16.0 * wenv * sin(ph), -6.0, 0)
    P['sh_L'] = (2.0 - 16.0 * wenv * sin(ph), 6.0, 0)
    P['el_R'] = (-16.0 - 8.0 * wenv * max(0.0, sin(ph)), 0, 0)
    P['el_L'] = (-16.0 - 8.0 * wenv * max(0.0, -sin(ph)), 0, 0)
    P['chest'] = (3.0 * wenv + 2.0 * turn + 1.0 * sin(2 * pi * 0.45 * t), 0, 0)
    lookL = M.pulse(t, 1.70, 0.14, 0.16, 0.18)
    lookR = M.pulse(t, 2.04, 0.14, 0.14, 0.18)
    P['head'] = (3.0 + 3.0 * turn, 0, 26.0 * lookL - 22.0 * lookR)
    P['brow'] = 0.85 * smooth(clamp((t - 1.50) / 0.45))
    return P


def clip_ethan_door(sc, rx=432, ry=768, spp=8):
    col = new_col('EP_DOOR')
    mats = ep_mats()
    portal = build_door_portal(col, mats)
    eth = build_ethan(col, loc=(12.42, 28.10, 0.14), yaw=-90.0)
    key_ethan(eth, ethan_door_pose, 60)
    pd = bpy.data.lights.new('EP_HALL_LIGHT', 'POINT')
    pd.energy = 55.0
    pd.color = srgb('#FFC27C')
    pd.shadow_soft_size = 0.15
    po = bpy.data.objects.new('EP_HALL_LIGHT', pd)
    col.objects.link(po)
    po.location = (12.62, 28.10, 2.22)
    add_area(col, 'EP_ETH_KEY', (9.0, 25.0, 2.55), eth['chest'], 120.0, '#FFE6CC', 1.2)
    add_area(col, 'EP_DOOR_WARM', (11.55, 28.10, 2.9), eth['chest'], 20.0, '#FFB878', 0.5)
    hinge = portal['hinge']
    for f in range(1, 61):
        t = (f - 1) / 24.0
        hinge.rotation_euler = (0.0, 0.0, radians(-102.0 * smooth(clamp((t - 0.10) / 0.55))))
        hinge.keyframe_insert('rotation_euler', frame=f)
    M._linearize(hinge)
    cam, tgt, foc = make_cam(sc, col, lens=24.0, fstop=4.0)

    def cam_fn(t):
        u = smooth(clamp(t / 2.5))
        return (lerp(9.05, 10.02, u), lerp(24.55, 26.25, u), lerp(1.47, 1.52, u))

    def aim_fn(t):
        w = smooth(clamp((t - 0.60) / 1.45))
        return (lerp(11.00, 10.62, w), lerp(28.50, 28.02, w), lerp(1.42, 1.65, w))

    def foc_fn(t):
        w = smooth(clamp((t - 0.60) / 1.45))
        return (lerp(11.4, 10.62, w), lerp(28.2, 28.02, w), 1.56)

    key_cam(cam, tgt, foc, 60, cam_fn, aim_fn, foc_fn,
            fstop_fn=lambda t: lerp(4.0, 2.6, smooth(clamp(t / 2.5))),
            lens_fn=lambda t: lerp(26.0, 32.0, smooth(clamp(t / 2.5))))
    sc.frame_start = 1
    sc.frame_end = 60
    ep_render(sc, rx, ry, spp, exposure=0.38)
    return sc, 60, rx, ry, spp, 'jpg'


def clip_guide_present(sc, rx=432, ry=768, spp=8):
    col = new_col('EP_GUIDE2')
    rig = M.build_guide(col, loc=(0.42, 7.75, 1.86))
    retarget_guide_lights(rig['root'])
    key_guide_ep(rig, guide_present_channels, 30)
    cam, tgt, foc = make_cam(sc, col, lens=28.0, fstop=4.0)
    key_cam(cam, tgt, foc, 30, guide_present_cam,
            lambda t: (0.42, 7.75, 1.86),
            lambda t: (0.42, 7.45, 1.86))
    sc.frame_start = 1
    sc.frame_end = 30
    ep_render(sc, rx, ry, spp)
    return sc, 30, rx, ry, spp, 'jpg'


PHONE_CALL_POS = (10.391, 27.533, 1.479)


def phone_call_pose(t):
    P = {'root': (10.45, 28.00, 0.14), 'yaw': -8.0, 'hips_loc': (0, 0, 0.98)}
    br = 1.0 * sin(2 * pi * 0.4 * t)
    P['chest'] = (4.0 + 0.6 * br, 0, 0)
    P['head'] = (20.0 + 1.0 * sin(2 * pi * 0.3 * t), 0, 8.0)
    P['sh_R'] = (-32.0, 34.0, 0.0)
    P['el_R'] = (-80.0, 0.0, 0.0)
    P['wr_R'] = (0.0, 0.0, 20.0)
    P['el_L'] = (-14.0, 0.0, 0.0)
    P['brow'] = 0.6
    return P


def clip_phone_call(sc, rx=432, ry=768, spp=8):
    col = new_col('EP_PHONE')
    mats = ep_mats()
    eth = build_ethan(col, loc=(10.45, 28.00, 0.14), yaw=-8.0)
    key_ethan(eth, phone_call_pose, 24)
    ph = build_phone(col, None, mats, mode='call')
    root = ph['root']
    # over-the-shoulder framing: the phone lies on his palm, screen tilted up
    # toward his face and toward the camera behind his right shoulder
    cam0 = Vector((11.55, 28.55, 1.95))
    nvec = (cam0 - Vector(PHONE_CALL_POS)).normalized()
    u0 = Vector((0.0, -0.35, 0.94))
    rvec = u0.cross(nvec).normalized()
    uvec = nvec.cross(rvec)
    # the phone is modelled in its local XZ plane with the screen facing local -Y
    ph_eul = Matrix((rvec, -nvec, uvec)).transposed().to_euler('XYZ')
    for f in range(1, 25):
        t = (f - 1) / 24.0
        buzz = 0.0022 * sin(2 * pi * 22.0 * t) * (1.0 - smooth(clamp((t - 0.42) / 0.08)))
        root.location = (PHONE_CALL_POS[0] + buzz, PHONE_CALL_POS[1], PHONE_CALL_POS[2] + 0.4 * buzz)
        root.rotation_euler = ph_eul
        root.keyframe_insert('location', frame=f)
        root.keyframe_insert('rotation_euler', frame=f)
        sw = smooth(clamp((t - 0.42) / 0.08))
        ph['ui_call'].scale = (max(0.001, 1.0 - sw),) * 3
        ph['ui_end'].scale = (max(0.001, sw),) * 3
        ph['ui_call'].keyframe_insert('scale', frame=f)
        ph['ui_end'].keyframe_insert('scale', frame=f)
    for idb in (root, ph['ui_call'], ph['ui_end']):
        M._linearize(idb)
    add_area(col, 'EP_PH_KEY', (11.0, 28.60, 2.45), ph['root'], 45.0, '#FFE8D2', 0.9)
    cam, tgt, foc = make_cam(sc, col, lens=60.0, fstop=2.2)

    def cam_fn(t):
        u = smooth(clamp(t / 1.0))
        return (lerp(11.55, 11.40, u), lerp(28.55, 28.36, u), lerp(1.95, 1.90, u))

    aim0 = tuple(Vector(PHONE_CALL_POS) + uvec * 0.008)
    key_cam(cam, tgt, foc, 24, cam_fn,
            lambda t: aim0,
            lambda t: PHONE_CALL_POS)
    sc.frame_start = 1
    sc.frame_end = 24
    ep_render(sc, rx, ry, spp, exposure=0.34)
    return sc, 24, rx, ry, spp, 'jpg'

DOG_X = [(0.10, 6.02), (0.45, 5.92), (0.75, 5.60), (1.05, 5.22), (1.35, 4.98), (1.60, 4.82), (2.0, 4.74)]
DOG_Y = [(0.10, 37.50), (0.45, 35.90), (0.75, 34.40), (1.05, 33.20), (1.35, 32.65), (1.60, 32.22), (2.0, 32.02)]


def dog_hope_dog_pose(t):
    x = M.hermite(DOG_X, t)
    y = M.hermite(DOG_Y, t)
    yaw = lerp(0.0, -68.0, smooth(clamp((t - 1.05) / 0.55)))
    pause = 1.0 - 0.72 * M.window(t, 1.02, 1.30) * (1.0 - M.window(t, 1.36, 1.52))
    wenv = smooth(clamp((t - 0.10) / 0.18)) * (1.0 - smooth(clamp((t - 1.86) / 0.12))) * pause
    ph = 2 * pi * (t - 0.10) / 0.44
    A = 24.0 * wenv
    B = 26.0 * wenv
    P = {}
    P['root'] = (x, y, 0.0)
    P['yaw'] = yaw
    P['body_loc'] = (0.0, 0.0, 0.44 + 0.012 * wenv * sin(2 * ph))
    P['body'] = (1.5 * wenv * sin(2 * ph + 0.6), 0.0, 0.0)
    P['leg_FL'] = (-A * sin(ph), 0, 0)
    P['leg_RR'] = (-0.88 * A * sin(ph), 0, 0)
    P['leg_FR'] = (A * sin(ph), 0, 0)
    P['leg_RL'] = (0.88 * A * sin(ph), 0, 0)
    P['shin_FL'] = (B * (0.5 - 0.5 * cos(ph - 0.4)) + 6.0, 0, 0)
    P['shin_RR'] = (0.85 * B * (0.5 - 0.5 * cos(ph - 0.4)) + 6.0, 0, 0)
    P['shin_FR'] = (B * (0.5 - 0.5 * cos(ph + pi - 0.4)) + 6.0, 0, 0)
    P['shin_RL'] = (0.85 * B * (0.5 - 0.5 * cos(ph + pi - 0.4)) + 6.0, 0, 0)
    alert = smooth(clamp((t - 1.0) / 0.35))
    P['head'] = (lerp(4.0, -15.0, alert) + 1.5 * sin(2 * pi * 0.8 * t), 0.0, lerp(0.0, 9.0, alert))
    wag = (0.6 + 0.4 * alert) * 26.0
    P['tail'] = (lerp(6.0, -4.0, alert), 0.0, wag * sin(2 * pi * 3.4 * t))
    P['ear_R'] = (lerp(0.0, -16.0, alert), 0, 0)
    P['ear_L'] = (lerp(0.0, -16.0, alert), 0, 0)
    return P


def dog_hope_ethan_pose(t):
    c = smooth(clamp((t - 0.28) / 0.80))
    yaw = lerp(78.0, 110.0, smooth(clamp((t - 0.15) / 0.60)))
    P = {'hips_loc': (0, 0, 0.98 + 0.022 * c)}
    P['root'] = (3.45, 31.55, -0.55 * c)
    P['yaw'] = yaw
    P['hipj_R'] = (-98.0 * c, 0, -4.0 * c)
    P['hipj_L'] = (-98.0 * c, 0, 4.0 * c)
    P['knee_R'] = (118.0 * c, 0, 0)
    P['knee_L'] = (118.0 * c, 0, 0)
    P['ankle_R'] = (-20.0 * c, 0, 0)
    P['ankle_L'] = (-20.0 * c, 0, 0)
    P['chest'] = (26.0 * c + 1.2 * sin(2 * pi * 0.5 * t), 0, 0)
    P['head'] = (5.0 * c, 0.0, 0.0)
    P['sh_R'] = (-72.0 * c, -8.0 * c, 0.0)
    P['el_R'] = (-14.0 - 8.0 * c, 0, 0)
    P['wr_R'] = (14.0 * c, 0, 0)
    P['sh_L'] = (-30.0 * c + 2.0, 6.0 + 6.0 * c, 0.0)
    P['el_L'] = (-16.0 - 34.0 * c, 0, 0)
    P['brow'] = 0.12
    return P


def clip_dog_hope(sc, rx=432, ry=768, spp=8):
    col = new_col('EP_DOG')
    mats = ep_mats()
    hide_cars_near(5.5, 8.2, 29.0, 40.0)
    import car as CARR
    CARR.make_car(col, 'EP_SUV', kind='suv', paint='#1D3554', loc=(6.92, 34.20, 0.0), rot_z=0.0, seed=3, dust=0.35, roof_rails=True)
    eth = build_ethan(col, loc=(3.45, 31.55, 0.0), yaw=78.0)
    key_ethan(eth, dog_hope_ethan_pose, 48)
    dog = build_dog(col, loc=(6.02, 37.50, 0.0), yaw=0.0)
    key_dog(dog, dog_hope_dog_pose, 48)
    add_area(col, 'EP_DOG_KEY', (2.55, 33.90, 2.35), eth['chest'], 70.0, '#FFE4CC', 1.2)
    tgt2 = new_empty('EP_DOG_TGT', col, loc=(4.5, 32.3, 0.8), size=0.1)
    add_area(col, 'EP_DOG_KEY2', (4.20, 34.60, 1.9), tgt2, 45.0, '#FFE3C8', 1.4)
    cam, tgt, foc = make_cam(sc, col, lens=28.0, fstop=3.2)

    def cam_fn(t):
        u = smooth(clamp(t / 2.0))
        return (lerp(2.10, 2.55, u), lerp(35.45, 34.70, u), lerp(1.05, 0.95, u))

    def aim_fn(t):
        u = smooth(clamp(t / 2.0))
        return (lerp(3.88, 3.96, u), lerp(31.80, 31.95, u), lerp(0.88, 0.84, u))

    key_cam(cam, tgt, foc, 48, cam_fn, aim_fn, lambda t: (3.95, 31.8, 0.86),
            fstop_fn=lambda t: lerp(3.4, 2.8, smooth(clamp(t / 2.0))))
    sc.frame_start = 1
    sc.frame_end = 48
    ep_render(sc, rx, ry, spp, exposure=0.34)
    return sc, 48, rx, ry, spp, 'jpg'


# --------------------------------------------------------------------------------------
# ROOFTOP CLIP
# --------------------------------------------------------------------------------------
PHOTO_PATH = os.path.join(C.ASSETS, 'ep001', 'photo_lily.jpg')
ROOF_PHONE_POS = (0.235, 0.055, 1.405)


def rooftop_pose(t):
    lift = smooth(clamp((t - 0.85) / 0.55))
    P = {'root': (0.0, 0.55, 0.0), 'yaw': 0.0, 'hips_loc': (0, 0, 0.98 + 0.006 * sin(2 * pi * 0.4 * t))}
    P['chest'] = (lerp(4.5, 0.5, lift) + 1.0 * sin(2 * pi * 0.45 * t), 0, 0)
    P['head'] = (lerp(17.0, -4.0, lift), 0.0, lerp(2.0, 0.0, lift))
    P['sh_R'] = (-34.0, -6.0, 4.0)
    P['el_R'] = (-88.0, 0.0, 0.0)
    P['wr_R'] = (0.0, 0.0, 0.0)
    P['sh_L'] = (2.0, 5.0, 0.0)
    P['el_L'] = (-16.0, 0.0, 0.0)
    P['brow'] = lerp(0.20, 0.40, lift)
    return P


def clip_rooftop(sc, rx=432, ry=768, spp=10):
    mats = ep_mats()
    roof = build_rooftop(sc, mats)
    col, col_l = roof['col'], roof['lights']
    eth = build_ethan(col, loc=(0.0, 0.55, 0.0), yaw=0.0)
    key_ethan(eth, rooftop_pose, 48)
    ph = build_phone(col, None, mats, mode='photo', photo_path=PHOTO_PATH)
    droot = ph['root']
    for f in range(1, 49):
        root_z = 0.55 + 0.006 * sin(2 * pi * 0.4 * (f - 1) / 24.0)
        droot.location = ROOF_PHONE_POS
        droot.rotation_euler = (radians(-36.0), 0.0, radians(180.0))
        droot.keyframe_insert('location', frame=f)
        droot.keyframe_insert('rotation_euler', frame=f)
    M._linearize(droot)
    rooftop_lights(col_l, eth['chest'])
    cam, tgt, foc = make_cam(sc, col_l, lens=30.0, fstop=4.5)

    def cam_fn(t):
        u = smooth(clamp(t / 2.0))
        return (lerp(1.00, 2.50, u), lerp(5.60, 14.80, u), lerp(2.05, 5.40, u))

    def aim_fn(t):
        u = smooth(clamp(t / 2.0))
        return (lerp(0.05, 0.0, u), lerp(0.40, -24.0, u), lerp(1.60, 6.60, u))

    key_cam(cam, tgt, foc, 48, cam_fn, aim_fn, lambda t: (0.0, 0.55, 1.55),
            fstop_fn=lambda t: lerp(4.0, 5.6, smooth(clamp(t / 2.0))))
    sc.frame_start = 1
    sc.frame_end = 48
    ep_render(sc, rx, ry, spp, exposure=0.14, mist=0.0)
    return sc, 48, rx, ry, spp, 'jpg'

# --------------------------------------------------------------------------------------
# STILLS
# --------------------------------------------------------------------------------------
def build_still_traffic(sc, rx=648, ry=1152, spp=16):
    col = new_col('EP_TL')
    mats = ep_mats()
    build_traffic_light(col, mats, 7.62, 17.30, 0.0)
    gd = bpy.data.lights.new('EP_TL_GLOW', 'POINT')
    gd.energy = 9.0
    gd.color = srgb('#35E070')
    gd.shadow_soft_size = 0.10
    go = bpy.data.objects.new('EP_TL_GLOW', gd)
    col.objects.link(go)
    go.location = (7.62, 16.95, 2.95)
    cam, tgt, foc = make_cam(sc, col, lens=36.0, fstop=2.6)
    cam.location = (4.30, 11.60, 1.28)
    tgt.location = (7.50, 17.30, 3.05)
    foc.location = (7.62, 17.25, 2.95)
    ep_render(sc, rx, ry, spp, jpg=False, exposure=0.34)
    return sc


def _swap_world_hdri(sc, name, rotz=None, strength=None, tint=None, sat=None, bc=None):
    w = sc.world
    nt = w.node_tree
    for n in nt.nodes:
        if n.type == 'TEX_ENVIRONMENT' and n.image is not None:
            n.image = bpy.data.images.load(os.path.join(C.HDRIDIR, name), check_existing=True)
        elif n.type == 'MAPPING' and rotz is not None:
            n.inputs['Rotation'].default_value = (0.0, 0.0, radians(rotz))
        elif n.type == 'MIX_RGB' and tint is not None and n.blend_type == 'MULTIPLY':
            n.inputs['Color2'].default_value = (tint[0], tint[1], tint[2], 1.0)
        elif n.type == 'HUE_SAT' and sat is not None:
            n.inputs['Saturation'].default_value = sat
        elif n.type == 'BRIGHTCONTRAST' and bc is not None:
            n.inputs[2].default_value = bc
        elif n.type == 'BACKGROUND' and strength is not None:
            n.inputs['Strength'].default_value = strength


def build_still_dusk(sc, rx=648, ry=1152, spp=14):
    _swap_world_hdri(sc, 'gold.hdr', rotz=-28, strength=0.50, tint=(1.10, 0.66, 0.50), sat=1.35, bc=0.05)
    sun = bpy.data.objects.get('SUN')
    if sun is not None:
        sun.data.energy = 2.2
        sun.data.color = srgb('#FF7A42')
        sun.rotation_euler = (radians(85.0), 0.0, radians(-140.0))
    col = new_col('EP_DUSK')
    cam, tgt, foc = make_cam(sc, col, lens=26.0, fstop=4.0)
    cam.location = (0.25, 5.40, 1.48)
    tgt.location = (0.10, 30.0, 3.2)
    foc.location = (0.0, 14.0, 1.5)
    ep_render(sc, rx, ry, spp, jpg=False, exposure=0.28)
    return sc


def build_still_overgrown(sc, rx=648, ry=1152, spp=14):
    _swap_world_hdri(sc, 'rain.hdr', rotz=-40, strength=1.10, tint=(0.95, 1.0, 1.04), sat=1.12)
    sun = bpy.data.objects.get('SUN')
    if sun is not None:
        sun.data.energy = 3.2
        sun.data.color = srgb('#FFE6D2')
        sun.rotation_euler = (radians(58.0), 0.0, radians(-112.0))
    mats = ep_mats()
    add_overgrowth(sc, mats)
    col = new_col('EP_OVER')
    cam, tgt, foc = make_cam(sc, col, lens=30.0, fstop=3.2)
    cam.location = (3.00, 10.60, 1.05)
    tgt.location = (7.30, 16.20, 1.25)
    foc.location = (6.6, 14.6, 1.1)
    ep_render(sc, rx, ry, spp, jpg=False, exposure=0.40)
    return sc


def build_still_rooftop_wide(sc, rx=648, ry=1152, spp=16):
    mats = ep_mats()
    roof = build_rooftop(sc, mats)
    col, col_l = roof['col'], roof['lights']
    eth = build_ethan(col, loc=(0.0, 0.55, 0.0), yaw=0.0)
    ethan_pose(eth, rooftop_pose(1.6))
    ph = build_phone(col, None, mats, mode='photo', photo_path=PHOTO_PATH)
    ph['root'].location = ROOF_PHONE_POS
    ph['root'].rotation_euler = (radians(-36.0), 0.0, radians(180.0))
    rooftop_lights(col_l, eth['chest'])
    cam, tgt, foc = make_cam(sc, col_l, lens=28.0, fstop=5.6)
    cam.location = (3.0, 16.5, 6.0)
    tgt.location = (0.0, -30.0, 8.5)
    foc.location = (0.0, 0.55, 1.5)
    ep_render(sc, rx, ry, spp, jpg=False, exposure=0.08, mist=0.0)
    return sc


CLIPS = {'guide_loop': clip_guide_loop, 'ethan_door': clip_ethan_door, 'guide_present': clip_guide_present,
         'phone_call': clip_phone_call, 'dog_hope': clip_dog_hope, 'rooftop': clip_rooftop}
STILLS = {'still_traffic': build_still_traffic, 'still_dusk': build_still_dusk,
          'still_overgrown': build_still_overgrown, 'still_rooftop_wide': build_still_rooftop_wide}

# --------------------------------------------------------------------------------------
# ANIMATED 3D SHOTS (1080 x 1920, Cycles) replacing the four 2.5D stills
# Rendered at native 1080x1920; Cycles 4 spp + OIDN, adaptive sampling, 2 bounces.
# Each shot is rendered as a short 24 fps move (N frames); the editor receives a
# 60 fps boomerang version (forward + reverse, then motion interpolation).
# --------------------------------------------------------------------------------------
ANIM_RX, ANIM_RY = 1080, 1920
ANIM_SPP = 4
ANIM_N = {'anim_traffic': 40, 'anim_dusk': 36, 'anim_overgrown': 36, 'anim_rooftop_wide': 48}


def ep_render_anim(scene, rx=ANIM_RX, ry=ANIM_RY, spp=ANIM_SPP, exposure=0.10, mist=0.10):
    ep_render(scene, rx, ry, spp, jpg=True, exposure=exposure, mist=mist)
    c = scene.cycles
    c.adaptive_threshold = 0.30
    c.adaptive_min_samples = 1
    c.max_bounces = 2
    c.diffuse_bounces = 1
    c.glossy_bounces = 1
    c.transmission_bounces = 1
    c.transparent_max_bounces = 4
    c.samples = spp


def add_wind(scene, col, names, nframes, strength=0.06, scale=2.0, floor=2.0, span=8.0,
             speed=0.55, name='EP_WIND'):
    """Real 3D wind: a Displace modifier whose noise field is slid by an animated empty.
    The vertex group is weighted by height so bases stay planted and crowns / blades sway."""
    tex = bpy.data.textures.new(name + '_TEX', 'CLOUDS')
    tex.noise_scale = scale
    tex.noise_depth = 2
    emp = new_empty(name + '_FIELD', col, loc=(0.0, 0.0, 0.0), size=0.4)
    for f in range(1, nframes + 1):
        t = (f - 1) / 24.0
        ph = 2 * pi * speed * t
        emp.location = (1.35 * sin(ph), 0.95 * cos(ph * 0.83 + 0.5), 0.55 * sin(ph * 1.31 + 1.0))
        emp.keyframe_insert('location', frame=f)
    M._linearize(emp)
    for nm in names:
        ob = bpy.data.objects.get(nm)
        if ob is None or ob.type != 'MESH' or 'WIND' in ob.vertex_groups:
            continue
        vg = ob.vertex_groups.new(name='WIND')
        buckets = {}
        for v in ob.data.vertices:
            w = clamp((v.co.z - floor) / span)
            if w > 0.002:
                w = w * w * (3.0 - 2.0 * w)
                k = int(round(w * 32.0))
                if k > 0:
                    buckets.setdefault(k, []).append(v.index)
        for k, idx in buckets.items():
            vg.add(idx, k / 32.0, 'REPLACE')
        md = ob.modifiers.new(name, 'DISPLACE')
        md.texture = tex
        md.texture_coords = 'OBJECT'
        md.texture_coords_object = emp
        md.direction = 'X'
        md.strength = strength
        md.mid_level = 0.5
        md.vertex_group = 'WIND'


def add_drift(col, nframes, kind='leaf', count=14, region=(3.6, 8.6, 11.0, 19.5, 0.6, 4.0),
              seed=11, name='EP_DRIFT', size=1.0):
    """Animated 3D leaves / paper sheets fluttering in the wind (real geometry, no billboards)."""
    rng = RNG(seed)
    if kind == 'leaf':
        hm = [simple('EP_LF_A', base='#D9661F', rough=0.6, spec=0.3),
              simple('EP_LF_B', base='#E7A02E', rough=0.6, spec=0.3),
              simple('EP_LF_C', base='#9C4A1C', rough=0.65, spec=0.28),
              simple('EP_LF_D', base='#D8B548', rough=0.6, spec=0.3)]
    else:
        hm = [simple('EP_PAPER_A', base='#B4AC9A', rough=0.85, spec=0.2),
              simple('EP_PAPER_B', base='#8F887A', rough=0.86, spec=0.18),
              simple('EP_PAPER_C', base='#A79D88', rough=0.85, spec=0.2)]
    x0, x1, y0, y1, z0, z1 = region
    for i in range(count):
        cx = rng.u(x0, x1)
        cy = rng.u(y0, y1)
        cz = rng.u(z0, z1)
        if kind == 'leaf':
            s = rng.u(0.055, 0.105) * size
            pts = [(-s, 0, 0.0), (0, -0.48 * s, 0.10 * s), (s, 0, 0.02 * s), (0, 0.48 * s, 0.16 * s)]
            ax, ay, az = rng.u(0.12, 0.45) * size, rng.u(0.10, 0.36) * size, rng.u(0.10, 0.32) * size
        else:
            s = rng.u(0.085, 0.145) * size
            pts = [(-s, -0.75 * s, 0.02 * s), (s, -0.75 * s, -0.02 * s), (s, 0.75 * s, 0.03 * s), (-s, 0.75 * s, -0.01 * s)]
            ax, ay, az = rng.u(0.7, 1.7), rng.u(0.5, 1.3), rng.u(0.015, 0.06)
            cz = min(cz, z0 + 0.10)
        ob = quad('%s_%02d' % (name, i), pts, col, rng.pick(hm))
        p = [rng.u(0, 2 * pi) for _ in range(3)]
        w = [rng.u(0.9, 1.9), rng.u(0.7, 1.6), rng.u(0.8, 2.2)]
        r0 = [rng.u(0, 2 * pi) for _ in range(3)]
        spin = [rng.u(0.5, 1.5), rng.u(0.4, 1.2), rng.u(0.3, 1.0)]
        for f in range(1, nframes + 1):
            t = (f - 1) / 24.0
            ob.location = (cx + ax * sin(w[0] * t + p[0]), cy + ay * sin(w[1] * t + p[1]),
                           cz + az * sin(w[2] * t + p[2]))
            ob.rotation_euler = (r0[0] + spin[0] * t, r0[1] + spin[1] * t, r0[2] + spin[2] * t)
            ob.keyframe_insert('location', frame=f)
            ob.keyframe_insert('rotation_euler', frame=f)
        M._linearize(ob)


def add_birds(col, nframes, count=6, seed=5, name='EP_BIRD'):
    """Distant birds soaring in front of the sunrise (flapping wings, slow arcs)."""
    rng = RNG(seed)
    mb = simple('EP_BIRD_MAT', base='#0B0E17', rough=0.9, spec=0.1)
    T = (nframes - 1) / 24.0
    for i in range(count):
        root = new_empty('%s_%d' % (name, i), col, loc=(0.0, -70.0, 26.0), size=0.6)
        for sx, tag in ((1, 'R'), (-1, 'L')):
            w = quad('%s_%d_W%s' % (name, i, tag),
                     [(0.0, 0.05, 0.0), (sx * 1.25, 0.45, 0.06), (sx * 1.55, -0.05, 0.0), (sx * 0.25, -0.30, 0.02)],
                     col, mb, parent=root)
        cx = rng.u(-26.0, 16.0)
        cy = rng.u(-96.0, -58.0)
        cz = rng.u(20.0, 34.0)
        rx_ = rng.u(10.0, 22.0)
        ry_ = rng.u(4.0, 9.0)
        rz_ = rng.u(1.2, 2.5)
        a0 = rng.u(0, 2 * pi)
        amp = rng.u(0.35, 0.65) * rng.choice((-1, 1))
        sc_ = rng.u(0.62, 0.95)
        fl_ph = rng.u(0, 2 * pi)
        for f in range(1, nframes + 1):
            t = (f - 1) / 24.0
            a = a0 + amp * (0.5 - 0.5 * cos(2 * pi * t / T))   # zero speed at both ends
            root.location = (cx + rx_ * cos(a), cy + ry_ * sin(a), cz + rz_ * sin(2 * a + 0.4))
            root.rotation_euler = (0.0, 0.0, -0.25 * sin(a))
            root.scale = (sc_, sc_, sc_)
            root.keyframe_insert('location', frame=f)
            root.keyframe_insert('rotation_euler', frame=f)
            root.keyframe_insert('scale', frame=f)
            flap = 0.5 - 0.5 * cos(2 * pi * 1.6 * t + fl_ph)
            for sx, tag in ((1, 'R'), (-1, 'L')):
                w = bpy.data.objects['%s_%d_W%s' % (name, i, tag)]
                w.rotation_euler = (0.0, radians(sx * (-10.0 - 24.0 * flap)), 0.0)
                w.keyframe_insert('rotation_euler', frame=f)
        for o in [root] + [bpy.data.objects['%s_%d_W%s' % (name, i, tag)] for tag in ('R', 'L')]:
            M._linearize(o)


def build_anim_traffic(sc, rx=ANIM_RX, ry=ANIM_RY, spp=ANIM_SPP):
    """Empty avenue, green traffic light, autumn leaves in the wind; slow dolly-in on the light."""
    NF = ANIM_N['anim_traffic']
    T = (NF - 1) / 24.0
    col = new_col('EP_ATRAFFIC')
    mats = ep_mats()
    green = build_traffic_light(col, mats, 7.62, 17.30, 0.0)
    gd = bpy.data.lights.new('EP_TL_GLOW', 'POINT')
    gd.energy = 9.0
    gd.color = srgb('#35E070')
    gd.shadow_soft_size = 0.10
    go = bpy.data.objects.new('EP_TL_GLOW', gd)
    col.objects.link(go)
    go.location = (7.62, 16.95, 2.95)
    add_wind(sc, col, ['TREE_00_maple', 'TREE_01_green', 'TREE_02_plane', 'TREE_03_maple'], NF,
             strength=0.085, scale=2.2, floor=2.4, span=7.5, speed=0.62, name='EP_WIND_TRAF')
    add_drift(col, NF, kind='leaf', count=16, region=(3.9, 8.8, 12.4, 19.6, 1.5, 4.6), seed=21,
              size=1.1, name='EP_LF_TRAF')
    bs = green.node_tree.nodes.get('Principled BSDF')
    for f in range(1, NF + 1):
        t = (f - 1) / 24.0
        pl = 0.5 - 0.5 * cos(2 * pi * t / 1.6)
        gd.energy = 8.5 + 4.5 * pl
        gd.keyframe_insert('energy', frame=f)
        if bs:
            bs.inputs['Emission Strength'].default_value = 6.5 + 2.0 * pl
            bs.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    for idb in (gd, green.node_tree):
        M._linearize(idb)
    cam, tgt, foc = make_cam(sc, col, lens=36.0, fstop=2.6)

    def cam_fn(t):
        u = smooth(clamp(t / T))
        return (lerp(4.05, 4.62, u), lerp(10.45, 12.35, u), lerp(1.20, 1.40, u))

    def aim_fn(t):
        u = smooth(clamp(t / T))
        return (lerp(7.40, 7.58, u), 17.30, lerp(3.12, 2.96, u))

    key_cam(cam, tgt, foc, NF, cam_fn, aim_fn,
            lambda t: (7.62, lerp(17.5, 17.2, smooth(clamp(t / T))), 2.95),
            fstop_fn=lambda t: lerp(2.9, 2.4, smooth(clamp(t / T))),
            lens_fn=lambda t: lerp(35.0, 40.0, smooth(clamp(t / T))))
    sc.frame_start = 1
    sc.frame_end = NF
    ep_render_anim(sc, rx, ry, spp, exposure=0.34)
    return sc, NF, rx, ry, spp, 'jpg'


def build_anim_dusk(sc, rx=ANIM_RX, ry=ANIM_RY, spp=ANIM_SPP):
    """Dusk avenue seen from the centre line: slow forward dolly, wind in the trees, papers tumbling."""
    NF = ANIM_N['anim_dusk']
    T = (NF - 1) / 24.0
    _swap_world_hdri(sc, 'gold.hdr', rotz=-28, strength=0.50, tint=(1.10, 0.66, 0.50), sat=1.35, bc=0.05)
    sun = bpy.data.objects.get('SUN')
    if sun is not None:
        sun.data.energy = 2.2
        sun.data.color = srgb('#FF7A42')
        sun.rotation_euler = (radians(85.0), 0.0, radians(-140.0))
    col = new_col('EP_ADUSK')
    add_wind(sc, col, ['TREE_00_maple', 'TREE_01_green', 'TREE_02_plane', 'TREE_03_maple', 'TREE_04_maple'], NF,
             strength=0.080, scale=2.4, floor=2.4, span=7.5, speed=0.55, name='EP_WIND_DUSK')
    add_drift(col, NF, kind='paper', count=8, region=(-3.4, 3.4, 9.0, 24.0, 0.02, 0.14), seed=33,
              size=1.0, name='EP_PAPER_DUSK')
    add_drift(col, NF, kind='leaf', count=8, region=(-4.2, 4.2, 9.5, 21.0, 0.5, 2.4), seed=35,
              size=1.0, name='EP_LF_DUSK')
    cam, tgt, foc = make_cam(sc, col, lens=26.0, fstop=4.0)

    def cam_fn(t):
        u = smooth(clamp(t / T))
        return (lerp(0.25, 0.50, u), lerp(5.40, 8.20, u), lerp(1.48, 1.82, u))

    def aim_fn(t):
        u = smooth(clamp(t / T))
        return (lerp(0.10, 0.0, u), 30.0, lerp(3.20, 3.55, u))

    key_cam(cam, tgt, foc, NF, cam_fn, aim_fn, lambda t: (0.0, 14.0, 1.5),
            fstop_fn=lambda t: lerp(4.2, 3.6, smooth(clamp(t / T))),
            lens_fn=lambda t: lerp(26.0, 27.5, smooth(clamp(t / T))))
    sc.frame_start = 1
    sc.frame_end = NF
    ep_render_anim(sc, rx, ry, spp, exposure=0.28)
    return sc, NF, rx, ry, spp, 'jpg'


def build_anim_overgrown(sc, rx=ANIM_RX, ry=ANIM_RY, spp=ANIM_SPP):
    """Reclaimed street: real wind in the grass and tree crowns, drifting leaves, slow dolly through the growth."""
    NF = ANIM_N['anim_overgrown']
    T = (NF - 1) / 24.0
    _swap_world_hdri(sc, 'rain.hdr', rotz=-40, strength=1.10, tint=(0.95, 1.0, 1.04), sat=1.12)
    sun = bpy.data.objects.get('SUN')
    if sun is not None:
        sun.data.energy = 3.2
        sun.data.color = srgb('#FFE6D2')
        sun.rotation_euler = (radians(58.0), 0.0, radians(-112.0))
    mats = ep_mats()
    add_overgrowth(sc, mats)
    col = new_col('EP_AOVER')
    add_wind(sc, col, ['EP_GRASS_0', 'EP_GRASS_1', 'EP_GRASS_2', 'EP_GRASS_3'], NF,
             strength=0.13, scale=0.9, floor=0.02, span=0.80, speed=0.80, name='EP_WIND_GRASS')
    add_wind(sc, col, ['TREE_01_green', 'TREE_03_maple'], NF,
             strength=0.085, scale=2.2, floor=2.4, span=7.5, speed=0.62, name='EP_WIND_OVT')
    add_drift(col, NF, kind='leaf', count=13, region=(3.6, 8.2, 11.9, 16.6, 0.30, 2.30), seed=41,
              size=1.0, name='EP_LF_OVER')
    cam, tgt, foc = make_cam(sc, col, lens=30.0, fstop=3.2)

    def cam_fn(t):
        u = smooth(clamp(t / T))
        return (lerp(2.35, 3.10, u), lerp(8.95, 10.35, u), lerp(1.22, 1.02, u))

    def aim_fn(t):
        u = smooth(clamp(t / T))
        return (lerp(7.45, 7.10, u), lerp(15.90, 16.50, u), lerp(1.34, 1.15, u))

    key_cam(cam, tgt, foc, NF, cam_fn, aim_fn,
            lambda t: (lerp(6.6, 6.8, smooth(clamp(t / T))), lerp(14.6, 15.2, smooth(clamp(t / T))), 1.1),
            fstop_fn=lambda t: lerp(3.4, 3.0, smooth(clamp(t / T))),
            lens_fn=lambda t: lerp(30.0, 32.5, smooth(clamp(t / T))))
    sc.frame_start = 1
    sc.frame_end = NF
    ep_render_anim(sc, rx, ry, spp, exposure=0.40)
    return sc, NF, rx, ry, spp, 'jpg'


def rooftop_wide_pose(t, T=2.0):
    u = smooth(clamp(t / T))
    P = {'root': (0.0, 0.55, 0.0), 'yaw': 0.0,
         'hips_loc': (0, 0, 0.98 + 0.005 * sin(2 * pi * 0.5 * t + 0.4))}
    P['chest'] = (lerp(5.0, 1.0, u) + 0.9 * sin(2 * pi * 0.5 * t), 0, 0)
    P['head'] = (lerp(16.0, 2.0, u), 0.0, lerp(3.0, -4.0, u))
    P['sh_R'] = (-34.0, -6.0, 4.0)
    P['el_R'] = (-88.0, 0.0, 0.0)
    P['wr_R'] = (0.0, 0.0, 0.0)
    P['sh_L'] = (2.0, 5.0, 0.0)
    P['el_L'] = (-16.0, 0.0, 0.0)
    P['brow'] = lerp(0.20, 0.45, u)
    return P


def build_anim_rooftop_wide(sc, rx=ANIM_RX, ry=ANIM_RY, spp=ANIM_SPP):
    """Sunrise wide shot: camera cranes in on Ethan at the parapet while the sun swells and birds cross the sky."""
    NF = ANIM_N['anim_rooftop_wide']
    T = (NF - 1) / 24.0
    mats = ep_mats()
    roof = build_rooftop(sc, mats)
    col, col_l = roof['col'], roof['lights']
    eth = build_ethan(col, loc=(0.0, 0.55, 0.0), yaw=0.0)
    key_ethan(eth, lambda t: rooftop_wide_pose(t, T), NF)
    ph = build_phone(col, None, mats, mode='photo', photo_path=PHOTO_PATH)
    ph['root'].location = ROOF_PHONE_POS
    ph['root'].rotation_euler = (radians(-36.0), 0.0, radians(180.0))
    sun = rooftop_lights(col_l, eth['chest'])
    # sun swells gently during the push-in (frames 1..NF; the boomerang returns to 5.2)
    for f in range(1, NF + 1):
        t = (f - 1) / 24.0
        u = 0.5 - 0.5 * cos(2 * pi * t / T)
        sun.data.energy = 5.2 + 1.1 * u
        sun.data.keyframe_insert('energy', frame=f)
    M._linearize(sun.data)
    if sc.world is not None and sc.world.node_tree is not None:
        for nd in sc.world.node_tree.nodes:
            if nd.bl_idname == 'ShaderNodeBackground':
                for f in range(1, NF + 1):
                    t = (f - 1) / 24.0
                    u = 0.5 - 0.5 * cos(2 * pi * t / T)
                    nd.inputs['Strength'].default_value = 1.0 + 0.12 * u
                    nd.inputs['Strength'].keyframe_insert('default_value', frame=f)
                M._linearize(sc.world.node_tree)
    add_birds(col_l, NF, count=6, seed=5, name='EP_BIRD')
    cam, tgt, foc = make_cam(sc, col_l, lens=28.0, fstop=5.6)

    def cam_fn(t):
        u = smooth(clamp(t / T))
        return (lerp(3.80, 1.80, u), lerp(18.60, 13.40, u), lerp(6.40, 5.30, u))

    def aim_fn(t):
        u = smooth(clamp(t / T))
        return (lerp(0.0, -0.4, u), lerp(-30.0, -24.0, u), lerp(8.2, 6.0, u))

    key_cam(cam, tgt, foc, NF, cam_fn, aim_fn, lambda t: (0.0, 0.55, 1.55),
            fstop_fn=lambda t: lerp(5.6, 4.8, smooth(clamp(t / T))),
            lens_fn=lambda t: lerp(27.0, 32.5, smooth(clamp(t / T))))
    sc.frame_start = 1
    sc.frame_end = NF
    ep_render_anim(sc, rx, ry, spp, exposure=0.08, mist=0.0)
    return sc, NF, rx, ry, spp, 'jpg'


ANIMS = {'anim_traffic': build_anim_traffic, 'anim_dusk': build_anim_dusk,
         'anim_overgrown': build_anim_overgrown, 'anim_rooftop_wide': build_anim_rooftop_wide}


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    mode = argv[0] if argv else 'list'
    if mode == 'list':
        print('CLIPS', sorted(CLIPS))
        print('STILLS', sorted(STILLS))
        print('ANIMS', sorted(ANIMS))
        return
    if mode == 'still':
        name = argv[1]
        frame = int(argv[2]) if len(argv) > 2 else 1
        rx = int(argv[3]) if len(argv) > 3 else 270
        ry = int(argv[4]) if len(argv) > 4 else 480
        spp = int(argv[5]) if len(argv) > 5 else 4
        tag = argv[6] if len(argv) > 6 else 'test'
        sc = open_base()
        if name in STILLS:
            sc = STILLS[name](sc, rx, ry, spp)
        elif name in CLIPS:
            sc = CLIPS[name](sc, rx, ry, spp)[0]
        else:
            log('unknown clip', name)
            return
        sc.frame_set(frame)
        sc.render.filepath = C.outpath('dbg', 'ep_%s_%s.jpg' % (name, tag))
        t = time.time()
        bpy.ops.render.render(write_still=True)
        log('still %s f%d done in %.1f s -> %s' % (name, frame, time.time() - t, sc.render.filepath))
    elif mode == 'clip':
        name = argv[1]
        f0 = int(argv[2]) if len(argv) > 2 else 1
        f1 = int(argv[3]) if len(argv) > 3 else None
        sc = open_base()
        sc, nframes, rx, ry, spp, ext = CLIPS[name](sc)
        if f1 is None or f1 > nframes:
            f1 = nframes
        render_frames(sc, ep_out(name), f0, f1)
        log('CLIP_DONE', name)
    elif mode == 'still_final':
        name = argv[1]
        rx = int(argv[2]) if len(argv) > 2 else 648
        ry = int(argv[3]) if len(argv) > 3 else 1152
        spp = int(argv[4]) if len(argv) > 4 else 16
        sc = open_base()
        sc = STILLS[name](sc, rx, ry, spp)
        sc.frame_set(1)
        sc.render.filepath = ep_out(name + '.png')
        t = time.time()
        bpy.ops.render.render(write_still=True)
        log('still_final %s done in %.1f s -> %s' % (name, time.time() - t, sc.render.filepath))
    elif mode == 'anim':
        name = argv[1]
        f0 = int(argv[2]) if len(argv) > 2 else 1
        f1 = int(argv[3]) if len(argv) > 3 else None
        sc = open_base()
        sc, nframes, rx, ry, spp, ext = ANIMS[name](sc)
        if f1 is None or f1 > nframes:
            f1 = nframes
        render_frames(sc, ep_out(name), f0, f1)
        log('ANIM_DONE', name, rx, ry, spp)
    elif mode == 'anim_test':
        name = argv[1]
        f0 = int(argv[2]) if len(argv) > 2 else 1
        f1 = int(argv[3]) if len(argv) > 3 else f0
        rx = int(argv[4]) if len(argv) > 4 else 360
        ry = int(argv[5]) if len(argv) > 5 else 640
        spp = int(argv[6]) if len(argv) > 6 else 2
        tag = argv[7] if len(argv) > 7 else 'test'
        sc = open_base()
        sc, nframes, rx, ry, spp, ext = ANIMS[name](sc, rx, ry, spp)
        for f in range(f0, min(f1, nframes) + 1):
            sc.frame_set(f)
            sc.render.filepath = C.outpath('dbg', 'anim_%s_%s_f%03d.jpg' % (name, tag, f))
            t = time.time()
            bpy.ops.render.render(write_still=True)
            log('anim_test %s f%d done in %.1f s' % (name, f, time.time() - t))
    else:
        log('unknown mode', mode)


if __name__ == '__main__':
    main()

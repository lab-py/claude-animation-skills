"""UNWRITTEN V4 — studio views of THE GUIDE (design checks + reusable-asset sheet).

    ./bl45.sh -b --factory-startup -P v4_studio.py -- preview   # 4 quick views (448 px, 24 spp)
    ./bl45.sh -b --factory-startup -P v4_studio.py -- sheet     # 4 hi-res views (768 px, 64 spp)
"""
import bpy
import os
import sys
from math import radians

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4_core import reset, get_col, srgb, simple, box, log, outpath, peak_mb
import v4_mascot as M
from mathutils import Vector


def area(col, name, loc, target, power, color, size):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = power
    ld.color = srgb(color)
    ld.shape = 'DISK'
    ld.size = size
    ob = bpy.data.objects.new(name, ld)
    col.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob


def setup(scene, res=448, spp=24):
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = spp
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.adaptive_min_samples = 8
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    scene.cycles.denoising_prefilter = 'ACCURATE'
    scene.cycles.denoising_quality = 'HIGH'
    scene.cycles.max_bounces = 6
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 4
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.cycles.sample_clamp_indirect = 4.0
    scene.cycles.use_light_tree = True
    scene.cycles.seed = 7
    scene.cycles.use_animated_seed = False
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Punchy'
    scene.view_settings.exposure = 0.15
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 92
    scene.render.film_transparent = False

    world = bpy.data.worlds.new('ST_WORLD')
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground')
    # studio surround: dark, with a large soft warm-to-cool gradient so the ceramic has
    # something believable to reflect
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (*srgb('#3B2A22'), 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (*srgb('#1A2030'), 1.0)
    mapn = nt.nodes.new('ShaderNodeMapRange')
    mapn.inputs['From Min'].default_value = -1.0
    mapn.inputs['From Max'].default_value = 1.0
    nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
    nt.links.new(sep.outputs['Z'], mapn.inputs['Value'])
    nt.links.new(mapn.outputs['Result'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.45
    nt.links.new(bg.outputs[0], out.inputs['Surface'])
    scene.world = world

    col = get_col('STUDIO')
    m_bg = simple('ST_BACKDROP', '#14151A', rough=0.55, spec=0.3)
    box('ST_FLOOR', (16, 16, 0.1), (0, 1.0, -0.30), col, m_bg)
    box('ST_WALL', (16, 0.1, 10), (0, 3.2, 3.0), col, m_bg)

    area(col, 'ST_KEY', (-1.5, -1.9, 1.9), (0, 0, 1.02), 240.0, '#FFE4C8', 1.3)
    area(col, 'ST_RIM', (1.9, 1.6, 2.2), (0, 0, 1.05), 400.0, '#FFB27A', 0.8)
    area(col, 'ST_FILL', (2.4, -1.2, 1.2), (0, 0, 1.0), 34.0, '#C9D2F2', 2.0)
    area(col, 'ST_TOP', (0.0, 0.6, 3.0), (0, 0, 1.1), 70.0, '#FFFFFF', 1.1)
    area(col, 'ST_EYE', (-0.75, -2.05, 1.62), (0, 0, 1.06), 15.0, '#FFF6EA', 0.20)

    cam_d = bpy.data.cameras.new('ST_CAM')
    cam_d.sensor_fit = 'VERTICAL'
    cam_d.sensor_height = 36
    cam_d.dof.use_dof = True
    cam_d.dof.aperture_fstop = 5.6
    cam = bpy.data.objects.new('ST_CAM', cam_d)
    col.objects.link(cam)
    scene.camera = cam
    return cam


def aim(cam, loc, target, lens):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.data.dof.focus_distance = d.length


def set_pose(rig, yaw=0.0, pitch=-2.0, roll=3.0, gaze=(0.0, 4.0), lid_u=-45.0, lid_l=26.0, lid_u_l=None,
             lid_l_r=None, pupil=0.135, ring=166.0, sat=34.0, tilt=(50.0, 12.0), glow=14.0, pool=20.0):
    rig['root'].rotation_euler = (0, 0, radians(yaw))
    rig['body'].rotation_euler = (radians(pitch), radians(roll), 0)
    lu_l = lid_u if lid_u_l is None else lid_u_l
    ll_r = lid_l if lid_l_r is None else lid_l_r
    for sx, tag in ((1, 'R'), (-1, 'L')):
        gp = gaze[1] - M.EYE_TILT_X
        gy = gaze[0] - sx * M.EYE_TOE
        rig['gaze_' + tag].rotation_euler = (radians(gp), 0, radians(gy))
        rig['lidu_' + tag].rotation_euler = (radians(lid_u if tag == 'R' else lu_l), 0, 0)
        rig['lidl_' + tag].rotation_euler = (radians(lid_l if tag == 'L' else ll_r), 0, 0)
        rig['mats']['eye_' + tag].node_tree.nodes['PUPIL_ANGLE'].outputs[0].default_value = pupil
    rig['ring_spin'].rotation_euler = (0, 0, radians(ring))
    rig['sat_spin'].rotation_euler = (0, 0, radians(sat))
    rig['ring_tilt'].rotation_euler = (radians(tilt[0]), 0, radians(tilt[1]))
    rig['glow'].data.energy = glow
    rig['pool'].data.energy = pool
    for k, base in (('ring_metal', M.RING_EMIT_METAL), ('ring_ember', M.RING_EMIT_RAIL)):
        bs = rig['mats'][k].node_tree.nodes.get('Principled BSDF')
        if bs:
            bs.inputs['Emission Strength'].default_value = base


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    mode = argv[0] if argv else 'preview'
    res, spp = (448, 24) if mode == 'preview' else (768, 64)
    if len(argv) > 1 and argv[1].isdigit():
        res = int(argv[1])
    scene = reset(11)
    rig = M.build_guide(get_col('GUIDE'), loc=(0.0, 0.0, 1.02))
    cam = setup(scene, res, spp)

    views = [
        ('front', dict(yaw=0, pitch=-2, roll=3, gaze=(0, 4), lid_u=-51, lid_l=33, lid_u_l=-50, lid_l_r=32,
                       pupil=0.142, ring=166, sat=34, tilt=(50, 12), glow=14, pool=24),
         (0.24, -2.45, 1.10), (0.0, 0.0, 1.01), 60),
        ('34', dict(yaw=-17, pitch=2, roll=-3, gaze=(-4, 3), lid_u=-33, lid_l=37, lid_u_l=-30, lid_l_r=36,
                    pupil=0.100, ring=212, sat=110, tilt=(50, 9), glow=13, pool=22),
         (1.02, -2.42, 1.17), (0.0, -0.05, 1.00), 60),
        # rear three-quarter view: shows the two fine meridian seams, the temple studs,
        # the smooth pebble silhouette and the ring sweeping behind the body
        ('rear', dict(yaw=0, pitch=-1, roll=2, gaze=(0, 0), lid_u=-40, lid_l=36, lid_u_l=-40, lid_l_r=36,
                      pupil=0.12, ring=330, sat=20, tilt=(48, 10), glow=13, pool=22),
         (1.28, 2.28, 1.16), (0.02, 0.0, 1.00), 60),
        ('delight', dict(yaw=12, pitch=-5, roll=5, gaze=(-2, 0), lid_u=-64, lid_l=35, lid_u_l=-62, lid_l_r=33,
                         pupil=0.148, ring=282, sat=250, tilt=(46, 16), glow=20, pool=40),
         (0.32, -1.92, 1.13), (0.0, 0.0, 1.06), 62),
    ]
    only = argv[1] if len(argv) > 1 and not argv[1].isdigit() else None
    for name, pose, loc, tgt, lens in views:
        if only and name != only:
            continue
        extra = None
        if name == 'rear':
            # soft frontal fill from behind-left so the rear seams and studs read clearly
            extra = area(get_col('STUDIO'), 'ST_REAR_FILL', (-1.0, 3.0, 2.3), (0.0, 0.0, 1.05), 240.0, '#FFE8D0', 1.6)
        set_pose(rig, **pose)
        aim(cam, loc, tgt, lens)
        path = outpath('dbg', 'guide_%s_%s.jpg' % (mode, name))
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        log('studio view', name, '->', path, 'peak', peak_mb(), 'MB')
        if extra is not None:
            bpy.data.objects.remove(extra, do_unlink=True)


if __name__ == '__main__':
    main()

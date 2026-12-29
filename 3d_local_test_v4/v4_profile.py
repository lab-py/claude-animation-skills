"""V4 render-cost profiling: build once, render frame 61 at 8 spp under several variants."""
import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import v4_main as M
import v4_core as C

def run(tag, scene):
    scene.frame_set(61)
    scene.render.filepath = M.outpath('dbg', 'prof_%s.jpg' % tag)
    t = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t
    M.log('PROFILE %-14s %.1f s' % (tag, dt))
    return dt

scene, rig, cam, tb = M.build_scene(432, 768, 8, fmt='JPEG', anim=True)
scene.frame_set(61)
c = scene.cycles
run('0_base', scene)

# 1 DOF off
cam.data.dof.use_dof = False
run('1_nodof', scene)
cam.data.dof.use_dof = True

# 2 hide all trees
trees = [o for o in bpy.data.objects if o.name.startswith('TREE_')]
for o in trees:
    o.hide_render = True
run('2_notrees', scene)

# 3 hide only far trees (index >= 19)
import re
for o in trees:
    m = re.match(r'TREE_(\d+)_', o.name)
    if m and int(m.group(1)) >= 19:
        o.hide_render = False
run('3_far_trees', scene)
for o in trees:
    o.hide_render = False

# 4 plain asphalt (swap the procedural asphalt for a constant Principled)
plain = bpy.data.materials.new('PROF_PLAIN_ASPHALT')
plain.use_nodes = True
bs = plain.node_tree.nodes.get('Principled BSDF')
bs.inputs['Base Color'].default_value = (0.035, 0.034, 0.036, 1.0)
bs.inputs['Roughness'].default_value = 0.72
road_obs = [o for o in bpy.data.objects if o.type == 'MESH' and any(m and m.name.startswith('ENV_ASPHALT_CLEAN') for m in o.data.materials)]
M.log('asphalt objects:', len(road_obs), [o.name for o in road_obs][:6])
saved = {}
for o in road_obs:
    saved[o.name] = [m for m in o.data.materials]
    for i, m in enumerate(o.data.materials):
        if m and m.name.startswith('ENV_ASPHALT_CLEAN'):
            o.data.materials[i] = plain
run('4_plain_road', scene)
for o in road_obs:
    o.data.materials.clear()
    for m in saved[o.name]:
        o.data.materials.append(m)

# 5 minimal bounces
c.glossy_bounces = 1
c.diffuse_bounces = 1
c.transmission_bounces = 1
c.max_bounces = 2
run('5_bounces2', scene)
c.glossy_bounces = 2
c.diffuse_bounces = 2
c.transmission_bounces = 2
c.max_bounces = 4

# 6 baseline again (warm cache)
run('6_base_again', scene)
M.log('PROFILE DONE build %.1f s' % tb)

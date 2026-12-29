"""V4 sample-count / adaptive test: build once, render frames 61 and 158 at three settings."""
import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import v4_main as M

scene, rig, cam, tb = M.build_scene(432, 768, 24, fmt='JPEG', anim=True)
c = scene.cycles
VARIANTS = [('A24_t08_m4', 24, 0.08, 4), ('B20_t05_m6', 20, 0.05, 6), ('C16_t06_m4', 16, 0.06, 4)]
for tag, spp, thr, mn in VARIANTS:
    c.samples = spp
    c.adaptive_threshold = thr
    c.adaptive_min_samples = mn
    for f in (61, 158):
        scene.frame_set(f)
        scene.render.filepath = M.outpath('dbg', 'sp_%s_f%03d.jpg' % (tag, f))
        t = time.time()
        bpy.ops.render.render(write_still=True)
        M.log('SPTEST %-12s frame %3d: %.1f s' % (tag, f, time.time() - t))
M.log('SPTEST DONE build %.1f s' % tb)

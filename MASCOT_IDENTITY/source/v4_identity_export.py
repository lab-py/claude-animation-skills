"""Export the approved V4 mascot as a clean, rest-pose GLB for the identity folder.

    ./bl45.sh -b --factory-startup -P v4_identity_export.py

Builds THE GUIDE from the original v4_mascot.py at the origin (no animation, no scene),
prints its stats and writes `MASCOT_IDENTITY/unwritten_guide_v4.glb`.
The reference `.blend` (rig + baked 7.0 s performance) is `out/unwritten_guide_v4.blend`
from `v4_mascot.py -- asset`, copied unchanged into `MASCOT_IDENTITY/`.
"""
import bpy
import os
import sys
import json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import v4_mascot as M
from v4_core import reset, get_col, log
from mathutils import Vector

OUT = os.path.join(ROOT, 'MASCOT_IDENTITY')


def main():
    os.makedirs(OUT, exist_ok=True)
    reset(11)
    col = get_col('GUIDE')
    rig = M.build_guide(col, loc=(0.0, 0.0, 0.0))
    bpy.context.view_layer.update()
    meshes = [o for o in col.objects if o.type == 'MESH']
    tris = 0
    pts = []
    for o in meshes:
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
        pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    stats = dict(objects=len(col.objects), meshes=len(meshes), tris=tris,
                 width=round(max(xs) - min(xs), 3), depth=round(max(ys) - min(ys), 3), height=round(max(zs) - min(zs), 3),
                 z_min=round(min(zs), 3), z_max=round(max(zs), 3),
                 materials=sorted(m.name for m in bpy.data.materials))
    for o in bpy.data.objects:
        o.select_set(False)
    for o in col.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = rig['root']
    glb = os.path.join(OUT, 'unwritten_guide_v4.glb')
    bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True,
                              export_apply=True, export_yup=True, export_animations=False)
    log('identity GLB ->', glb, os.path.getsize(glb) // 1024, 'KB', stats)
    with open(os.path.join(OUT, '_glb_stats.json'), 'w') as f:
        json.dump(stats, f, indent=2)


if __name__ == '__main__':
    main()

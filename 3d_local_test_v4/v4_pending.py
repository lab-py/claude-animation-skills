"""UNWRITTEN V4 — pending-asset catalogue builder (objects awaiting approval).

Builds reusable V4 objects one by one from the *original* V4 builders (v4_car,
v4_env), saves a clean source .blend and a .glb, renders a neutral studio preview
JPG and, for key objects, a 4-view sheet source.  Nothing is written to the
approved library: outputs go to `3D a valider/` and `3D a valider/_sources/`.

    ./bl45.sh -b --factory-startup -P v4_pending.py -- all --probe     # build only, print stats
    ./bl45.sh -b --factory-startup -P v4_pending.py -- all              # build + export + render
    ./bl45.sh -b --factory-startup -P v4_pending.py -- car_sedan_sand_v2 tree_maple_autumn_v1
    ./bl45.sh -b --factory-startup -P v4_pending.py -- all --force      # redo existing outputs
    ./bl45.sh -b --factory-startup -P v4_pending.py -- all --hero-only  # skip 4-view tiles

Existing outputs are skipped (resumable).  The manifest is refreshed after each asset;
run `python3 v4_pipeline.py pending` afterwards to write the catalogue README and sheets.
"""
import bpy
import os
import sys
import json
import time
import subprocess
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from v4_core import reset, get_col, srgb, simple, box, join, log, peak_mb
import v4_car
import v4_car_v2
import v4_env as E

PEND = os.path.join(ROOT, '3D a valider')
SRC = os.path.join(PEND, '_sources')
MANIFEST = os.path.join(SRC, 'manifest.json')
TODAY = '2026-12-29'

# order = catalogue order
ORDER = ['car_sedan_sand_v2', 'car_hatch_crimson_v2', 'car_suv_navy_v2', 'car_van_cream_v2',
         'tree_plane_street_v1', 'tree_maple_autumn_v1', 'tree_green_avenue_v1',
         'street_lamp_swan_v1', 'bench_park_v1', 'litter_bin_v1', 'bollard_kerb_v1',
         'morris_column_v1', 'cafe_table_stools_v1', 'cafe_planter_box_v1', 'traffic_light_v1']


def cfg(name, **kw):
    d = dict(
        name=name, category='', description='', builder='', notes='',
        hero=(0.95, -1.15, 0.50),              # camera direction from target (front = -Y)
        views=None,                            # dict of 4 named view directions for a sheet
        lens=55.0,
    )
    d.update(kw)
    return d


SHEET_STD = {
    'front': (0.0, -1.0, 0.14),
    'side': (1.0, -0.06, 0.14),
    'back': (0.0, 1.0, 0.16),
    '34': (0.95, -1.15, 0.50),
}

CONFIG = {}


def add(c):
    CONFIG[c['name']] = c


add(cfg('car_sedan_sand_v2', category='02_vehicles',
        description='Four-door saloon rebuilt (v2): crisp sand-gold body, chrome-window glazed cabin, alloy wheels, full lamp clusters.',
        builder="v4_car_v2.make_car(kind='sedan', paint='#A8895A', dust=0.25, seed=1)",
        hero=(0.92, -1.20, 0.36), views=SHEET_STD,
        notes='Replaces car_sedan_sand_v1 (v1 rejected on 2026-12-30). 4.62 m, wheelbase 2.72 m, cut wheel arches, 10-spoke alloys.'))
add(cfg('car_hatch_crimson_v2', category='02_vehicles',
        description='Compact five-door hatchback rebuilt (v2): deep crimson paint, steep tailgate, dark alloy wheels.',
        builder="v4_car_v2.make_car(kind='hatch', paint='#9C2A1C', dust=0.30, seed=2, dark_rim=True)",
        hero=(0.92, -1.20, 0.36), views=SHEET_STD,
        notes='Replaces car_hatch_crimson_v1 (v1 rejected on 2026-12-30). 4.02 m, wheelbase 2.56 m, rear wiper.'))
add(cfg('car_suv_navy_v2', category='02_vehicles',
        description='Family SUV rebuilt (v2): navy blue paint, roof rails, dark wheel-arch cladding, larger wheels.',
        builder="v4_car_v2.make_car(kind='suv', paint='#1D3554', dust=0.35, seed=3, roof_rails=True)",
        hero=(0.92, -1.20, 0.36), views=SHEET_STD,
        notes='Replaces car_suv_navy_v1 (v1 rejected on 2026-12-30). 4.72 m, wheelbase 2.78 m, roof rails, arch cladding.'))
add(cfg('car_van_cream_v2', category='02_vehicles',
        description='Panel van rebuilt (v2): cream-white paint, glazed front doors, painted cargo sides and double rear doors.',
        builder="v4_car_v2.make_car(kind='van', paint='#D6D0BE', dust=0.40, seed=4)",
        hero=(0.92, -1.20, 0.36), views=SHEET_STD,
        notes='Replaces car_van_cream_v1 (v1 rejected on 2026-12-30). 5.05 m, high roof 2.04 m, sliding door rail, rear door seam + handles.'))

add(cfg('tree_plane_street_v1', category='06_trees_vegetation',
        description='London plane street tree, early-autumn crown (olive green to gold), bent trunk, near-cinema leaf density.',
        builder="v4_env.make_tree(height=10.2, crown=4.4, species='plane', seed=12, density=1.05, leaf_scale=1.03)",
        hero=(0.95, -1.10, 0.28), lens=45.0, views=None,
        notes='Full-detail LOD (near camera). Joined mesh: trunk + branches + leaf cards, 5 materials. Base at z=0.'))
add(cfg('tree_maple_autumn_v1', category='06_trees_vegetation',
        description='Autumn maple, orange and ember crown, slender trunk; the signature warm foliage of the V4 avenue.',
        builder="v4_env.make_tree(height=10.0, crown=4.2, species='maple', seed=26, density=1.05, leaf_scale=1.03)",
        hero=(0.95, -1.10, 0.28), lens=45.0, views=SHEET_STD,
        notes='Full-detail LOD; maple palette (#D2581C, #E68626, #B23A18, #EFB02E).'))
add(cfg('tree_green_avenue_v1', category='06_trees_vegetation',
        description='Green avenue tree with a dense rounded crown and bright green foliage.',
        builder="v4_env.make_tree(height=10.2, crown=4.4, species='green', seed=63, density=1.05, leaf_scale=1.03)",
        hero=(0.95, -1.10, 0.28), lens=45.0, views=None,
        notes='Full-detail LOD; green palette (#4E6E2A, #64842C, #3F5C24, #86962E).'))

add(cfg('street_lamp_swan_v1', category='04_street_objects',
        description='Parisian swan-neck street lamp: dark green cast-iron base and pole, curved neck, dish shade and warm glowing globe.',
        builder="v4_env.swan_lamp(side=+1, lit=True) after v4_env.env_mats()",
        hero=(0.55, -1.25, 0.30), lens=50.0, views=SHEET_STD,
        notes='Height 8.4 m; the neck reaches 1.55 m over the road; globe uses ENV_BULB emissive material (9 W).'))
add(cfg('bench_park_v1', category='05_furniture',
        description='Park bench: three dark wood slats resting on two flat iron legs.',
        builder="v4_env.make_street_furniture() -> BENCH_S0_*, BENCH_L0_*",
        hero=(0.95, -1.10, 0.42),
        notes='1.40 m wide, seat height 0.47 m. Three wood slats + two flat iron leg plates.'))
add(cfg('litter_bin_v1', category='04_street_objects',
        description='Open-top public litter bin, dark green cast-iron body with iron rim ring.',
        builder="v4_env.make_street_furniture() -> BIN_0, BIN_R_0",
        hero=(0.95, -1.10, 0.42),
        notes='0.86 m tall, 0.54 m top diameter.'))
add(cfg('bollard_kerb_v1', category='04_street_objects',
        description='Kerb bollard: tapered dark green iron post with ball finial and base ring.',
        builder="v4_env.make_street_furniture() -> BOLLARD_1_122, BOLLARD_T_1_122, BOLLARD_R_1_122",
        hero=(0.95, -1.10, 0.40),
        notes='0.88 m tall, 0.15 m diameter.'))
add(cfg('morris_column_v1', category='04_street_objects',
        description='Morris advertising column: dark green cylinder, moulded base, domed crown with finial.',
        builder="v4_env.make_street_furniture() -> COLUMN_K, COLUMN_BASE, COLUMN_DOME, COLUMN_FINIAL",
        hero=(0.95, -1.10, 0.28),
        notes='3.80 m tall, 1.56 m diameter; plain green surface (poster strips can be added per episode).'))
add(cfg('cafe_table_stools_v1', category='05_furniture',
        description='Café terrace set: round bistro table with two stools (dark top, green iron stem and feet).',
        builder="v4_env.make_street_furniture() -> CAFE_T0_*, CAFE_ST0_*",
        hero=(0.95, -1.15, 0.46), views=SHEET_STD,
        notes='Table top 0.66 m, height 0.75 m; stools 0.48 m high; table + two stools in one mesh.'))
add(cfg('cafe_planter_box_v1', category='11_environmental_props',
        description='Terrace planter: dark box with two clipped box-shrub balls.',
        builder="v4_env.make_street_furniture() -> TERRACE_PLANTER_0, TERRACE_SHRUB_0, TERRACE_SHRUB_0_B",
        hero=(0.95, -1.10, 0.42),
        notes='Box 0.64 x 0.64 x 0.56 m, shrub balls to 0.88 m.'))
add(cfg('traffic_light_v1', category='04_street_objects',
        description='Junction traffic light: iron pole, three-lamp head with dark red/amber/green lenses (unlit).',
        builder="v4_env.make_street_furniture() -> TL_POLE_-1, TL_BOX_-1, TL_L-1_0..2",
        hero=(0.95, -1.10, 0.30),
        notes='3.8 m tall; lenses are separate materials (ENV_TL_0..2) for switching colours per episode.'))


# ---------------------------------------------------------------------------------------
# asset builders (reuse the original V4 code paths)
# ---------------------------------------------------------------------------------------

def recenter(ob):
    """Move the mesh so its bounding box is centred on X/Y with its base at z=0."""
    bpy.context.view_layer.update()
    mw = ob.matrix_world
    pts = [mw @ Vector(c) for c in ob.bound_box]
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    zs = [p.z for p in pts]
    off = Vector((-(min(xs) + max(xs)) * 0.5, -(min(ys) + max(ys)) * 0.5, -min(zs)))
    me = ob.data
    me.transform(ob.matrix_world)
    me.transform(Matrix.Translation(off))
    ob.matrix_world.identity()
    ob.location = (0, 0, 0)
    bpy.context.view_layer.update()


def extract(col, name, pred):
    sel = [o for o in list(col.objects) if o.type == 'MESH' and pred(o.name)]
    assert sel, 'no object matched for ' + name
    ob = join(sel, name)
    for o in list(bpy.data.objects):
        if o is not ob and o.type == 'MESH':
            bpy.data.objects.remove(o, do_unlink=True)
    return ob


def clear_caches():
    """reset() wipes bpy data; the module-level material caches must be wiped too."""
    for d in (v4_car._MC, v4_car_v2._MC, E.MATS_G, E.WALL_MATS, E.ROOM_MATS, E.AWNING, E.LEAF_MATS):
        d.clear()


def build(name):
    c = CONFIG[name]
    scene = reset(11 + ORDER.index(name))
    clear_caches()
    col = get_col('ASSET')
    if name.startswith('car_'):
        spec = {
            'car_sedan_sand_v2': dict(kind='sedan', paint='#A8895A', dust=0.25, seed=1),
            'car_hatch_crimson_v2': dict(kind='hatch', paint='#9C2A1C', dust=0.30, seed=2, dark_rim=True),
            'car_suv_navy_v2': dict(kind='suv', paint='#1D3554', dust=0.35, seed=3, roof_rails=True),
            'car_van_cream_v2': dict(kind='van', paint='#D6D0BE', dust=0.40, seed=4),
        }[name]
        ob = v4_car_v2.make_car(col, name, loc=(0.0, 0.0, 0.0), rot_z=0.0, **spec)
        recenter(ob)
    elif name.startswith('tree_'):
        E.env_mats()
        spec = {
            'tree_plane_street_v1': dict(height=10.2, crown=4.4, species='plane', seed=12),
            'tree_maple_autumn_v1': dict(height=10.0, crown=4.2, species='maple', seed=26),
            'tree_green_avenue_v1': dict(height=10.2, crown=4.4, species='green', seed=63),
        }[name]
        ob = E.make_tree(col, name, 0.0, 0.0, density=1.05, leaf_scale=1.03, **spec)
        recenter(ob)
    elif name == 'street_lamp_swan_v1':
        E.env_mats()
        ob, head = E.swan_lamp(col, name, 0.0, 0.0, 1, lit=True)
        recenter(ob)
    else:
        M = E.env_mats()
        E.make_street_furniture(col, M)
        if name == 'bench_park_v1':
            pred = lambda n: n.startswith('BENCH_S0_') or n.startswith('BENCH_L0_')
        elif name == 'litter_bin_v1':
            pred = lambda n: n in ('BIN_0', 'BIN_R_0')
        elif name == 'bollard_kerb_v1':
            pred = lambda n: n in ('BOLLARD_1_122', 'BOLLARD_T_1_122', 'BOLLARD_R_1_122')
        elif name == 'morris_column_v1':
            pred = lambda n: n.startswith('COLUMN_')
        elif name == 'cafe_table_stools_v1':
            pred = lambda n: n.startswith('CAFE_T0_') or n.startswith('CAFE_ST0_')
        elif name == 'cafe_planter_box_v1':
            pred = lambda n: n in ('TERRACE_PLANTER_0', 'TERRACE_SHRUB_0', 'TERRACE_SHRUB_0_B')
        elif name == 'traffic_light_v1':
            pred = lambda n: n.startswith('TL_') and ('-1' in n)
        else:
            raise ValueError(name)
        ob = extract(col, name, pred)
        recenter(ob)
    ob.select_set(False)
    return scene, col, ob


def stats(ob):
    me = ob.data
    me.calc_loop_triangles()
    bpy.context.view_layer.update()
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    dims = [round(max(xs) - min(xs), 2), round(max(ys) - min(ys), 2), round(max(zs) - min(zs), 2)]
    return dict(dimensions_m=dict(width=dims[0], depth=dims[1], height=dims[2]),
                tris=len(me.loop_triangles), verts=len(me.vertices),
                materials=[m.name if m else None for m in me.materials])


# ---------------------------------------------------------------------------------------
# neutral studio for previews (same rig for every object = comparable catalogue)
# ---------------------------------------------------------------------------------------

def _area(col, name, loc, target, power, color, size):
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


def studio(scene, target, radius):
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 36
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.adaptive_min_samples = 12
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
    scene.view_settings.exposure = 0.0
    scene.render.resolution_x = 960
    scene.render.resolution_y = 960
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.use_persistent_data = False
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.color_depth = '8'
    scene.render.image_settings.compression = 20

    # neutral grey cyclorama: soft vertical gradient (top light grey -> horizon darker)
    world = bpy.data.worlds.new('ST_WORLD')
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.40
    ramp.color_ramp.elements[0].color = (*srgb('#A6A9AF'), 1.0)
    ramp.color_ramp.elements[1].position = 0.80
    ramp.color_ramp.elements[1].color = (*srgb('#D6D9DE'), 1.0)
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = -1.0
    mr.inputs['From Max'].default_value = 1.0
    nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 1.0
    nt.links.new(bg.outputs[0], out.inputs['Surface'])
    scene.world = world

    st = get_col('STUDIO')
    R = max(radius, 0.25)
    m_floor = simple('ST_FLOOR_MAT', '#B0B2B6', rough=0.85, spec=0.2)
    floor = box('ST_FLOOR', (R * 60.0, R * 60.0, 0.02), (0, 0, -0.011 * R - 0.002), st, m_floor)
    floor.is_shadow_catcher = True      # shadow only; the backdrop gradient is added in post
    # overhead softbox (emissive panel) for clean speculars on car paint / glass
    m_soft = simple('ST_SOFTBOX', '#FFFFFF', rough=0.9, emit='#FFFFFF', emit_strength=1.5)
    sb = box('ST_SOFTBOX', (R * 3.2, R * 2.2, 0.02), (0.0, 0.0, R * 3.4), st, m_soft)
    sb.visible_camera = False
    sb.visible_glossy = False       # no hard softbox rectangle reflected in car glass / paint

    k = 34.0 * R * R          # key power scales with object size^2
    tx, ty, tz = target
    _area(st, 'ST_KEY', (tx - R * 1.20, ty - R * 1.35, tz + R * 1.55), target, k, '#FFF3E4', R * 1.25)
    _area(st, 'ST_RIM', (tx + R * 1.55, ty + R * 1.25, tz + R * 1.35), target, k * 0.75, '#FFEAD6', R * 0.9)
    _area(st, 'ST_FILL', (tx + R * 1.65, ty - R * 1.10, tz + R * 0.75), target, k * 0.25, '#E4ECFA', R * 1.6)

    cam_d = bpy.data.cameras.new('ST_CAM')
    cam_d.sensor_fit = 'VERTICAL'
    cam_d.sensor_height = 36
    cam_d.dof.use_dof = False
    cam = bpy.data.objects.new('ST_CAM', cam_d)
    st.objects.link(cam)
    scene.camera = cam
    return cam


def fit_camera(scene, cam, pts, target, direction, lens):
    """Place the camera along direction so every bbox point fits in the square frame."""
    from bpy_extras.object_utils import world_to_camera_view
    cam.data.lens = lens
    d = Vector(direction).normalized()
    tgt = Vector(target)
    pts = [Vector(p) for p in pts]

    def fits(dist, margin):
        cam.location = tgt + d * dist
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.view_layer.update()
        for p in pts:
            v = world_to_camera_view(scene, cam, p)
            if v.z <= 0.0 or v.x < margin or v.x > 1.0 - margin or v.y < margin or v.y > 1.0 - margin:
                return False
        return True

    M = 0.05
    lo, hi = 0.05, 1.0
    while not fits(hi, M) and hi < 1e5:
        hi *= 1.6
    for _ in range(26):
        mid = 0.5 * (lo + hi)
        if fits(mid, M):
            hi = mid
        else:
            lo = mid
    fits(hi, M)
    return hi


# ---------------------------------------------------------------------------------------
# manifest
# ---------------------------------------------------------------------------------------

def load_manifest():
    if os.path.exists(MANIFEST):
        with open(MANIFEST) as f:
            return json.load(f)
    return dict(updated=TODAY, root='3D a valider', items={})


def save_manifest(m):
    os.makedirs(SRC, exist_ok=True)
    with open(MANIFEST, 'w') as f:
        json.dump(m, f, indent=2, ensure_ascii=False)


def rel(p):
    return os.path.relpath(p, ROOT).replace(os.sep, '/')


# ---------------------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------------------

def process(name, force=False, probe=False, hero_only=False):
    c = CONFIG[name]
    t0 = time.time()
    scene, col, ob = build(name)
    st = stats(ob)
    bpy.context.view_layer.update()
    pts = [ob.matrix_world @ Vector(p) for p in ob.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    center = Vector(((min(xs) + max(xs)) * 0.5, (min(ys) + max(ys)) * 0.5, (min(zs) + max(zs)) * 0.5))
    radius = max((p - center).length for p in pts)
    verts = ob.data.vertices
    step = max(1, len(verts) // 2500)
    fit_pts = [ob.matrix_world @ verts[i].co for i in range(0, len(verts), step)] + list(pts)
    log('[pending] %s built in %.1fs: %s tris=%d verts=%d mats=%d radius=%.2f' % (
        name, time.time() - t0, st['dimensions_m'], st['tris'], st['verts'], len(st['materials']), radius))
    if probe:
        return

    adir = os.path.join(SRC, name)
    os.makedirs(adir, exist_ok=True)
    blend_p = os.path.join(adir, name + '.blend')
    glb_p = os.path.join(adir, name + '.glb')
    prev_p = os.path.join(PEND, name + '_preview.jpg')
    m = load_manifest()
    ent = m['items'].get(name, {})
    ent.update(dict(
        name=name, category=c['category'], description=c['description'], builder=c['builder'],
        notes=c['notes'], created=ent.get('created', TODAY), status='pending',
        source_blend=rel(blend_p), source_glb=rel(glb_p),
        preview=rel(prev_p), views_sheet=None, formats=['blend', 'glb'],
        dimensions_m=st['dimensions_m'], tris=st['tris'], verts=st['verts'],
        materials=st['materials'],
        preview_render=dict(engine='Cycles CPU + OIDN', samples=36, resolution='960x960',
                            background='neutral grey studio', color='AgX Punchy'),
    ))
    have_blend = os.path.exists(blend_p) and os.path.exists(glb_p) and not force
    if not have_blend:
        bpy.ops.wm.save_as_mainfile(filepath=blend_p, check_existing=False, compress=True)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.gltf(filepath=glb_p, export_format='GLB', use_selection=True,
                                  export_apply=True, export_yup=True)
        ob.select_set(False)
        log('[pending] saved', rel(blend_p), os.path.getsize(blend_p) // 1024, 'KB ;', rel(glb_p), os.path.getsize(glb_p) // 1024, 'KB')

    # ---- previews: raw RGBA renders, composited later by v4_pipeline.py (pending)
    rawdir = os.path.join(adir, 'raw')
    os.makedirs(rawdir, exist_ok=True)
    raw_hero = os.path.join(rawdir, 'hero.png')
    need_hero = force or not os.path.exists(raw_hero)
    sheet_views = c['views'] if (c['views'] and not hero_only) else None
    need_tiles = []
    if sheet_views:
        for vn, vd in sheet_views.items():
            rp = os.path.join(rawdir, vn + '.png')
            if force or not os.path.exists(rp):
                need_tiles.append((vn, rp, vd))
    if need_hero or need_tiles:
        cam = studio(scene, center, radius)
        if need_hero:
            fit_camera(scene, cam, fit_pts, center, c['hero'], c['lens'])
            scene.render.filepath = raw_hero
            bpy.ops.render.render(write_still=True)
            log('[pending] raw hero ->', rel(raw_hero), 'peak', peak_mb(), 'MB')
        if need_tiles:
            scene.render.resolution_x = 640
            scene.render.resolution_y = 640
            scene.cycles.samples = 28
            scene.cycles.adaptive_min_samples = 10
            lens = 50.0 if c['lens'] < 50 else c['lens']
            for vn, rp, vd in need_tiles:
                fit_camera(scene, cam, fit_pts, center, vd, lens)
                scene.render.filepath = rp
                bpy.ops.render.render(write_still=True)
                log('[pending] raw view', vn, '->', rel(rp))
    m['items'][name] = ent
    m['updated'] = TODAY
    save_manifest(m)
    # composite previews, tiles, sheet and refresh the catalogue README (system python3 + PIL)
    subprocess.run(['python3', os.path.join(HERE, 'v4_pipeline.py'), 'pending'], check=False)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    flags = set(a for a in argv if a.startswith('--'))
    args = [a for a in argv if not a.startswith('--')]
    force = '--force' in flags
    probe = '--probe' in flags
    hero_only = '--hero-only' in flags
    names = ORDER if (not args or args == ['all']) else []
    for a in args:
        if a != 'all':
            assert a in CONFIG, 'unknown asset ' + a
            names.append(a)
    # never rebuild or re-list an object that has been approved into the library
    app = os.path.join(ROOT, '3D_REFERENCE_LIBRARY', 'approved.json')
    if os.path.exists(app):
        with open(app) as f:
            done = set(a.get('id') for a in json.load(f).get('approved', []))
        names = [n for n in names if n not in done]
    os.makedirs(SRC, exist_ok=True)
    for n in names:
        t0 = time.time()
        process(n, force=force, probe=probe, hero_only=hero_only)
        log('[pending] %s done in %.1fs' % (n, time.time() - t0))
    log('[pending] ALL DONE')


if __name__ == '__main__':
    main()

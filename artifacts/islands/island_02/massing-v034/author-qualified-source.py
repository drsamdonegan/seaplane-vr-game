"""Blender MCP: preserve checked qualified closure geometry in a complete versioned terrain bundle pending native comparison."""
from pathlib import Path
import hashlib
import json
import math
import shutil
import bpy
import bmesh
import numpy as np

ROOT = Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT = ROOT / 'artifacts/islands/island_02/massing-v034'
PRIOR = ROOT / 'artifacts/islands/island_02/massing-v033'
NAMES = [f'SM_Island02_Sector_{i:02d}' for i in range(16)] + ['SM_Island02_LagoonFloor', 'SM_Island02_EntranceArch']

def sha(p):
    with Path(p).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def write(p, value):
    p.write_text(json.dumps(value, indent=2) + '\n')

def array(collection, attribute, width, dtype):
    a = np.empty(len(collection) * width, dtype)
    collection.foreach_get(attribute, a)
    return a.reshape(-1, width) if width > 1 else a

def signature(o):
    m = o.data
    h = hashlib.sha256()
    for collection, attribute, width, dtype in [
        (m.vertices, 'co', 3, np.float32), (m.loops, 'vertex_index', 1, np.int32),
        (m.polygons, 'loop_start', 1, np.int32), (m.polygons, 'loop_total', 1, np.int32),
        (m.polygons, 'material_index', 1, np.int32), (m.polygons, 'use_smooth', 1, np.bool_),
        (m.corner_normals, 'vector', 3, np.float32),
    ]:
        h.update(array(collection, attribute, width, dtype).tobytes())
    for layer in m.uv_layers:
        h.update(layer.name.encode())
        h.update(array(layer.data, 'uv', 2, np.float32).tobytes())
    sharp = m.attributes.get('sharp_edge')
    if sharp:
        h.update(array(sharp.data, 'value', 1, np.bool_).tobytes())
    return dict(geometry_uv_sharp_corner_normals_sha256=h.hexdigest(),
                materials=[x.name for x in m.materials], matrix=[list(r) for r in o.matrix_world],
                vertices=len(m.vertices), triangles=len(m.polygons),
                attributes=[(x.name, x.data_type, x.domain) for x in m.attributes])

def controls(o, p):
    m = o.data
    centres = np.array([f.center[:] for f in m.polygons])
    normals = np.array([f.normal[:] for f in m.polygons])
    relative = centres - np.array(p['collision_origin_local_m']) * [1, -1, 1]
    radii = np.linalg.norm(relative[:, :2], axis=1)
    facing = np.sum(normals[:, :2] * relative[:, :2], axis=1) / np.maximum(radii, 1e-9)
    t = p['terrain']; sector = int(o.name[-2:])
    angle = math.radians(-90 + t['entrance_half_angle_deg'] + (360 - 2*t['entrance_half_angle_deg']) * (sector + .5) / t['sectors'])
    heading = np.arctan2(-relative[:, 1], relative[:, 0])
    gap = np.abs(np.arctan2(np.sin(heading-angle), np.cos(heading-angle)))
    chosen = []
    for side in (-1, 1):
        eligible = np.flatnonzero((side*facing > .65) & (gap < .04) & (centres[:, 2] > 4) & (np.abs(normals[:, 2]) < .7))
        assert len(eligible) >= 3, o.name
        for z in p['collision_heights_m']:
            chosen.append(int(eligible[np.argmin(np.abs(centres[eligible, 2]-z) + gap[eligible]*30)]))
    return dict(collision_points_cm=centres[chosen]*[100, -100, 100], collision_normals=normals[chosen]*[1, -1, 1])

def run():
    p = json.loads((OUT/'authoring-config.json').read_text())
    q = p['qualified_snapshot']; source = ROOT/q['source']; target = OUT/p['blend_name']
    assert not target.exists() and not (OUT/'manifest.json').exists()
    assert sha(source) == q['source_sha256']
    assert Path(bpy.data.filepath).resolve() == source.resolve() and not bpy.data.is_dirty
    assert len(bpy.data.objects) == 840
    assert sorted(o.name for o in bpy.data.objects if o.name.startswith('SM_Island02_')) == sorted(NAMES)
    before = {name: signature(bpy.data.objects[name]) for name in NAMES}
    # This is a dedicated derivative source. The checked qualified closure file remains untouched.
    for o in list(bpy.data.objects):
        if o.name not in NAMES:
            bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        if m.users == 0:
            bpy.data.meshes.remove(m)
    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)
    for name in NAMES:
        bpy.data.objects[name].data.name = name
    assert len(bpy.data.objects) == 18
    assert {name: signature(bpy.data.objects[name]) for name in NAMES} == before
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(target), use_scripts=False, load_ui=False)
    assert not bpy.data.is_dirty and {name: signature(bpy.data.objects[name]) for name in NAMES} == before
    source_sha = sha(target)
    records = []
    for name in NAMES:
        o = bpy.data.objects[name]; m = o.data
        v = array(m.vertices, 'co', 3, np.float32)
        f = array(m.loops, 'vertex_index', 1, np.int32).reshape(-1, 3)
        assert all(len(poly.vertices) == 3 for poly in m.polygons)
        old = np.load(PRIOR/(name+'.npz'))
        changed = name in q['changed_meshes']
        if not changed:
            assert np.array_equal(v, old['blender_vertices_m']) and np.array_equal(f, old['triangles'])
        bm = bmesh.new(); bm.from_mesh(m)
        manifold = all(e.is_manifold and e.is_contiguous for e in bm.edges)
        volume = bm.calc_volume(signed=True); min_area = min(face.calc_area() for face in bm.faces)
        bm.free()
        assert manifold and volume > 0 and min_area > 1e-10
        if changed:
            np.savez_compressed(OUT/(name+'.npz'), blender_vertices_m=v,
                                unreal_vertices_cm=v*np.array([100, -100, 100], np.float32), triangles=f, **(controls(o, p) if name.startswith('SM_Island02_Sector_') else {}))
            try:
                bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
                m.vertices.foreach_set('co', (v*100).ravel()); m.update(); bpy.context.scene.unit_settings.scale_length=.01
                bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')), use_selection=True, object_types={'MESH'},
                    global_scale=1, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', use_mesh_modifiers=False,
                    mesh_smooth_type='FACE', use_tspace=True, add_leaf_bones=False, bake_anim=False,
                    axis_forward='X', axis_up='Z', use_space_transform=False, bake_space_transform=False,
                    path_mode='STRIP', embed_textures=False)
            finally:
                bpy.ops.wm.open_mainfile(filepath=str(target), use_scripts=False, load_ui=False)
            assert signature(bpy.data.objects[name]) == before[name] and sha(target) == source_sha
        else:
            for extension in ('.npz', '.fbx'):
                src = PRIOR/(name+extension); dst = OUT/(name+extension)
                assert not dst.exists(); shutil.copyfile(src, dst); assert sha(src)==sha(dst)
        native = v*np.array([100, -100, 100])
        records.append(dict(name=name, vertices=len(v), triangles=len(f), manifold=manifold,
                            volume_m3=volume, minimum_area_m2=min_area,
                            bounds_unreal_cm=[native.min(axis=0).tolist(), native.max(axis=0).tolist()],
                            fbx_sha256=sha(OUT/(name+'.fbx')), copied_exact_v33=not changed))
    assert sum(r['triangles'] for r in records) == 1981118
    assert {name: signature(bpy.data.objects[name]) for name in NAMES} == before and not bpy.data.is_dirty
    report = dict(result=p['source_result'], feature=p['feature_id'], revision=p['revision'], source=str(target),
                  source_sha256=source_sha, config_sha256=sha(OUT/'authoring-config.json'), author_sha256=sha(Path(__file__)),
                  geometry_sha256=sha(ROOT/'artifacts/islands/island_02/lagoon-shape-v002/author.py'),
                  meshes=records, qualified_source_sha256=q['source_sha256'],
                  scope='Exact qualified LagoonShapeV2 terrain snapshot including UV, sharp and evaluated corner-normal signatures. Fourteen FBXs re-exported under canonical names; other four FBXs/arrays copied from V33 after exact geometry comparison. Native integration remains separate.')
    write(OUT/'source-readback.json', dict(result='QUALIFIED_TERRAIN_SAVE_REOPEN_EXACT', source_sha256=source_sha,
                                          qualified_source_sha256=q['source_sha256'], object_count=18, signatures=before,
                                          geometry_changes_from_qualified_source=0, canonical_data_names=True))
    write(OUT/'manifest.json', report)
    assert sha(source)==q['source_sha256']
    return dict(result=report['result'], source_sha256=source_sha, meshes=len(records),
                triangles=sum(r['triangles'] for r in records), closed=True, saved_reopened_exact=True)

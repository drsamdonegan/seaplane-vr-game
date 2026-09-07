"""Replace distorted reduced bark with retained original branches, through Blender MCP.

This prepares a source correction only. The parked native pilot is never imported or applied.
"""
from pathlib import Path
import hashlib
import json

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'artifacts/environment/pine-branch-repair-v1'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def capture(mesh, ids, xyz=None, normal_scale=None):
    layer = mesh.uv_layers.active.data
    positions = np.asarray([tuple(v.co) for v in mesh.vertices]) if xyz is None else xyz
    normals = np.asarray([tuple(n.vector) for n in mesh.corner_normals])
    if normal_scale is not None:
        normals = normals/normal_scale
        normals /= np.linalg.norm(normals, axis=1)[:, None]
    rows = []
    for index in ids:
        p = mesh.polygons[index]
        rows.append({'role': p.material_index, 'smooth': p.use_smooth,
                     'vertex_ids': list(p.vertices), 'positions': positions[list(p.vertices)].tolist(),
                     'uv': [list(layer[i].uv) for i in p.loop_indices],
                     'normals': normals[list(p.loop_indices)].tolist()})
    return rows


def append_geometry(rows, vertices, faces, roles, smooth, uvs, normals):
    remap = {}
    for row in rows:
        f = []
        for ident, pos in zip(row['vertex_ids'], row['positions']):
            if ident not in remap:
                remap[ident] = len(vertices)
                vertices.append(pos)
            f.append(remap[ident])
        faces.append(f)
        roles.append(row['role'])
        smooth.append(row['smooth'])
        uvs.extend(row['uv'])
        normals.extend(row['normals'])


def verify_rows(mesh, rows):
    actual = capture(mesh, range(len(mesh.polygons)))
    assert len(actual) == len(rows)
    max_normal_error = 0
    by_role = {}
    for got, want in zip(actual, rows):
        assert got['role'] == want['role'] and got['smooth'] == want['smooth']
        # Blender stores vertex and UV coordinates as float32.
        assert np.max(np.abs(np.asarray(got['positions'])-want['positions'])) < 5e-7
        assert np.max(np.abs(np.asarray(got['uv'])-want['uv'])) < 1e-7
        error = float(np.max(np.abs(np.asarray(got['normals'])-want['normals'])))
        max_normal_error = max(max_normal_error, error)
        by_role[got['role']] = max(by_role.get(got['role'], 0), error)
    assert max_normal_error < .002, 'Normal storage differs beyond the established conversion bound: '+str(by_role)
    return max_normal_error


def main():
    assert not OUT.exists() and not bpy.data.is_dirty
    p = read(ROOT/'scripts/game/environment_pine_derivative.json')
    diagnosis = read(ROOT/'gates/canopy-source-comparison/branch-geometry.json')
    original = ROOT/p['source_blend']
    rejected = ROOT/p['source_directory']/'PineDerivative.blend'
    pins = {str(path): sha(path) for path in (original, rejected)}
    assert pins == diagnosis['source_pins']
    bpy.ops.wm.open_mainfile(filepath=str(original), use_scripts=False, load_ui=False)
    mesh = bpy.data.objects[p['source_object']].data
    scale = np.asarray(p['prototype_scale_xyz'])
    source_xyz = np.asarray([tuple(v.co) for v in mesh.vertices])
    ground = source_xyz[:, 2].min()
    xyz = (source_xyz-[0, 0, ground])*scale
    components = diagnosis['source_bark_components']
    assert len(components) == 250 and sum(r['triangles'] for r in components) == 14046
    # Match the previous source-space retention ranking, but retain each chosen
    # branch's complete topology instead of collapsing it into spanning triangles.
    for row in components:
        ids = sorted({v for i in row['faces'] for v in mesh.polygons[i].vertices})
        pts = source_xyz[ids]
        row['source_diagonal_m'] = float(np.linalg.norm(pts.max(0)-pts.min(0)))
    components.sort(key=lambda r: (-r['source_diagonal_m'], r['first_vertex']))
    branches = {}
    for keep in sorted(set(p['wood_branch_keep'])):
        ids = sorted(i for row in components[:keep] for i in row['faces'])
        branches[keep] = capture(mesh, ids, xyz, scale)
    bpy.ops.wm.open_mainfile(filepath=str(rejected), use_scripts=False, load_ui=False)
    before_images = {i.name: i.filepath for i in bpy.data.images}
    material_names = [m.name for m in bpy.data.objects[p['asset_name']].data.materials]
    made, reports, expected_rows = [], [], {}
    for lod in range(4):
        old_name = p['asset_name']+('_LOD'+str(lod) if lod else '')
        obj = bpy.data.objects[old_name]
        old = obj.data
        retained = capture(old, [f.index for f in old.polygons if f.material_index != 0])
        branch_rows = branches[p['wood_branch_keep'][lod]]
        vertices, faces, roles, smooth, uvs, normals = [], [], [], [], [], []
        append_geometry(retained, vertices, faces, roles, smooth, uvs, normals)
        append_geometry(branch_rows, vertices, faces, roles, smooth, uvs, normals)
        name = 'SM_PineBranchRepair_B'+('_LOD'+str(lod) if lod else '')
        new = bpy.data.meshes.new(name)
        new.from_pydata(vertices, [], faces)
        new.update()
        for mat in old.materials:
            new.materials.append(mat)
        uv = new.uv_layers.new(name='UVMap')
        for f, role, sm in zip(new.polygons, roles, smooth):
            f.material_index = role
            f.use_smooth = sm
        for target, coord in zip(uv.data, uvs):
            target.uv = coord
        # Blender's free custom normals retain float vectors directly. The older
        # tangent-fan encoding lost precision on these branch surfaces.
        custom = new.attributes.new('custom_normal', 'FLOAT_VECTOR', 'CORNER')
        custom.data.foreach_set('vector', np.asarray(normals, dtype=np.float32).ravel())
        new.update()
        rows = retained+branch_rows
        normal_error = verify_rows(new, rows)
        new.calc_loop_triangles()
        xyz_here = np.asarray(vertices)
        report = {'lod': lod, 'name': name, 'source_branches_retained': p['wood_branch_keep'][lod],
                  'triangles': len(new.loop_triangles),
                  'bark_triangles': sum(len(f.vertices)-2 for f in new.polygons if f.material_index == 0),
                  'preserved_other_polygons': len(retained), 'max_corner_normal_component_error': normal_error,
                  'bounds_blender_m': [xyz_here.min(0).tolist(), xyz_here.max(0).tolist()]}
        assert len(new.uv_layers) == 1 and [m.name for m in new.materials] == material_names
        obj.data = new
        bpy.data.meshes.remove(old)
        obj.name = name
        made.append(obj)
        reports.append(report)
        expected_rows[name] = rows
    assert before_images == {i.name: i.filepath for i in bpy.data.images}
    OUT.mkdir(parents=True)
    source_file = OUT/'PineBranchRepair.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(source_file))
    # Copy Blender's evaluated loop-triangle membership and corner data explicitly.
    # This keeps the free normals through export without an obsolete modifier flag.
    for obj in made:
        name = obj.name
        obj.name = 'AUTHORING_'+name
        obj.data.name = 'AUTHORING_'+name
        source_mesh = obj.data
        source_mesh.calc_loop_triangles()
        triangles = list(source_mesh.loop_triangles)
        temp_mesh = bpy.data.meshes.new(name)
        temp_mesh.from_pydata([tuple(v.co*100) for v in source_mesh.vertices], [],
                             [list(t.vertices) for t in triangles])
        for mat in source_mesh.materials:
            temp_mesh.materials.append(mat)
        for face, tri in zip(temp_mesh.polygons, triangles):
            face.material_index = tri.material_index
            face.use_smooth = source_mesh.polygons[tri.polygon_index].use_smooth
        uv = temp_mesh.uv_layers.new(name='UVMap')
        loops = [i for tri in triangles for i in tri.loops]
        source_uv = source_mesh.uv_layers.active.data
        for target, i in zip(uv.data, loops):
            target.uv = source_uv[i].uv
        custom = temp_mesh.attributes.new('custom_normal', 'FLOAT_VECTOR', 'CORNER')
        normal_values = np.asarray([tuple(n.vector) for n in source_mesh.corner_normals], dtype=np.float32)
        custom.data.foreach_set('vector', normal_values[loops].ravel())
        temp_mesh.update()
        temp = bpy.data.objects.new(name, temp_mesh)
        bpy.context.scene.collection.objects.link(temp)
        bpy.ops.object.select_all(action='DESELECT')
        temp.select_set(True)
        bpy.context.view_layer.objects.active = temp
        bpy.context.scene.unit_settings.scale_length = .01
        bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')), use_selection=True,
                                object_types={'MESH'}, global_scale=1, apply_unit_scale=True,
                                apply_scale_options='FBX_SCALE_UNITS', use_mesh_modifiers=False,
                                mesh_smooth_type='FACE', use_tspace=True, add_leaf_bones=False,
                                bake_anim=False, axis_forward='X', axis_up='Z',
                                use_space_transform=False, bake_space_transform=False,
                                path_mode='STRIP', embed_textures=False)
        data = temp.data
        bpy.data.objects.remove(temp, do_unlink=True)
        bpy.data.meshes.remove(data)
        obj.name = name
        obj.data.name = name
    bpy.ops.wm.open_mainfile(filepath=str(source_file), use_scripts=False, load_ui=False)
    for report in reports:
        verify_rows(bpy.data.objects[report['name']].data, expected_rows[report['name']])
    assert all(sha(Path(path)) == digest for path, digest in pins.items()) and not bpy.data.is_dirty
    result = {'result': 'SOURCE_BRANCH_REPAIR_SAVED', 'source_pins': pins, 'lods': reports,
              'materials_changed': False, 'source_bark_rule': 'Whole original branches; no new bark surface triangles',
              'other_geometry_uvs_normals_preserved': True, 'native_pilot_status': 'PARKED_3_OF_3_UNCHANGED',
              'normal_storage': 'custom_normal FLOAT_VECTOR CORNER',
              'native_imported': False, 'visually_reviewed': False, 'AAA_accepted': False,
              'files': {f.name: sha(f) for f in OUT.iterdir() if f.is_file()}}
    (OUT/'manifest.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    return result

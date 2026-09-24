"""Export the crown's evaluated triangles and original per-corner UVs/normals."""
from pathlib import Path
import hashlib
import json

import bpy
import numpy as np
from mathutils import Matrix

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / 'scripts/game/new_island_crown_prototype_v1.json'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def arrays(mesh):
    mesh.calc_loop_triangles()
    loops = np.asarray([tuple(t.loops) for t in mesh.loop_triangles], dtype=np.int32)
    return dict(vertices_cm=np.asarray([tuple(v.co) for v in mesh.vertices], dtype=np.float32),
                faces=np.asarray([tuple(t.vertices) for t in mesh.loop_triangles], dtype=np.int32),
                material_indices=np.asarray([t.material_index for t in mesh.loop_triangles], dtype=np.int32),
                corner_normals=np.asarray([tuple(n.vector) for n in mesh.corner_normals], dtype=np.float32)[loops],
                corner_uvs=np.asarray([tuple(uv.uv) for uv in mesh.uv_layers.active.data], dtype=np.float32)[loops])


def main(config_path=None, export_folder='export-2'):
    cfg = json.loads(Path(config_path or CONFIG).read_text())
    out = ROOT / cfg['source_directory']
    manifest = json.loads((out / 'manifest.json').read_text())
    source = out / cfg['blend_name']
    assert Path(bpy.data.filepath).resolve() == source.resolve() and not bpy.data.is_dirty
    assert sha(source) == manifest['blend_sha256']
    export = out / export_folder
    assert not export.exists()
    export.mkdir()
    rows = []
    try:
        if 'export_material_roles' in cfg:
            original_materials = list(bpy.data.objects[manifest['lods'][0]['name']].data.materials)
            assert len(original_materials) == len(cfg['export_material_roles'])
            for mat, role in zip(original_materials, cfg['export_material_roles']):
                occupied = bpy.data.materials.get(role)
                if occupied and occupied != mat:
                    occupied.name = 'PRESERVED_EXPORT_' + role
                mat.name = role
                assert mat.name == role
        for row in manifest['lods']:
            original = bpy.data.objects[row['name']]
            before = arrays(original.data)
            assert np.linalg.norm(before['corner_normals'], axis=2).min() > 0.99
            base = next(v['name'] for v in cfg['variants'] if v['replaces'] == row['replaces'])
            path = export / f'LOD{row["lod"]}' / (base + '.fbx')
            path.parent.mkdir(exist_ok=True)
            assert not path.exists() and not path.with_suffix('.npz').exists()
            scene = bpy.context.scene
            temp = bpy.data.scenes.new('TEMP_CROWN_EXPORT')
            bpy.context.window.scene = temp
            temp.unit_settings.system = 'METRIC'
            temp.unit_settings.scale_length = 0.01
            occupied = bpy.data.objects.get(base)
            occupied_mesh = bpy.data.meshes.get(base)
            if occupied:
                occupied.name = 'PRESERVED_' + base
            if occupied_mesh:
                occupied_mesh.name = 'PRESERVED_' + base
            mesh = bpy.data.meshes.new(base)
            mesh.from_pydata((before['vertices_cm'] * 100).tolist(), [], before['faces'].tolist())
            for material in original.data.materials:
                mesh.materials.append(material)
            mesh.polygons.foreach_set('material_index', before['material_indices'])
            mesh.polygons.foreach_set('use_smooth', np.ones(len(mesh.polygons), dtype=bool))
            mesh.uv_layers.new(name='UVMap').data.foreach_set('uv', before['corner_uvs'].ravel())
            mesh.attributes.new('custom_normal', 'FLOAT_VECTOR', 'CORNER').data.foreach_set('vector', before['corner_normals'].ravel())
            mesh.update()
            clone = bpy.data.objects.new(base, mesh)
            temp.collection.objects.link(clone)
            clone.matrix_world = Matrix.Identity(4)
            try:
                clone.data.update()
                actual = arrays(clone.data)
                assert len(actual['faces']) == row['triangles']
                assert np.array_equal(actual['vertices_cm'], before['vertices_cm'] * 100)
                for key in ('faces', 'material_indices', 'corner_uvs'):
                    assert np.array_equal(actual[key], before[key]), key
                normal_delta = float(np.max(np.abs(actual['corner_normals']-before['corner_normals'])))
                assert normal_delta < 0.0001 and np.linalg.norm(actual['corner_normals'], axis=2).min() > 0.99
                clone.select_set(True)
                temp.view_layers[0].objects.active = clone
                bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True, object_types={'MESH'},
                    global_scale=1, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS',
                    axis_forward='X', axis_up='Z', use_mesh_modifiers=False, mesh_smooth_type='FACE',
                    use_tspace=True, colors_type='LINEAR', use_space_transform=False,
                    bake_space_transform=False, path_mode='STRIP', embed_textures=False,
                    add_leaf_bones=False, bake_anim=False)
                np.savez_compressed(path.with_suffix('.npz'), **actual)
                rows.append(dict(name=base, lod=row['lod'], fbx=str(path.relative_to(ROOT)),
                    fbx_sha256=sha(path), arrays=str(path.with_suffix('.npz').relative_to(ROOT)),
                    arrays_sha256=sha(path.with_suffix('.npz')), triangles=row['triangles'],
                    source_normal_error=normal_delta, zero_normals=0,
                    materials=[m.name for m in clone.data.materials], bounds_unreal_cm=row['bounds_unreal_cm']))
            finally:
                data = clone.data
                bpy.data.objects.remove(clone, do_unlink=True)
                bpy.data.meshes.remove(data)
                bpy.data.scenes.remove(temp)
                bpy.context.window.scene = scene
                if occupied:
                    occupied.name = base
                if occupied_mesh:
                    occupied_mesh.name = base
        result = dict(result='CROWN_PROTOTYPE_EXPORTED', blend_sha256=sha(source),
                      exporter_sha256=sha(__file__), rows=rows)
        (export / 'manifest.json').write_text(json.dumps(result, indent=2) + '\n')
        return dict(result=result['result'], files=len(rows), blend_sha256=result['blend_sha256'])
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False)
        assert not bpy.data.is_dirty and sha(source) == manifest['blend_sha256']

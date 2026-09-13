"""Connected Blender MCP export with corner UVs and normals retained for readback."""
from pathlib import Path
import hashlib
import json

import bpy
import bmesh
import numpy as np
from mathutils import Matrix

ROOT = Path(__file__).resolve().parents[2]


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


def main():
    cfg_path = ROOT / 'scripts/game/new_island_tree_prototypes_v3.json'
    cfg = json.loads(cfg_path.read_text(encoding='utf-8-sig'))
    out = ROOT / cfg['source_directory']
    manifest = json.loads((out / 'manifest.json').read_text())
    source = out / cfg['blend_name']
    assert Path(bpy.data.filepath).resolve() == source.resolve() and not bpy.data.is_dirty
    assert sha(source) == manifest['blend_sha256']
    export = out / 'export-1'
    assert not export.exists(), 'Preserve previous export'
    export.mkdir()
    rows = []
    try:
        for row in manifest['lods']:
            original = bpy.data.objects[row['name']]
            base = next(v['name'] for v in cfg['variants'] if v['replaces'] == row['replaces'])
            path = export / f'LOD{row["lod"]}' / (base + '.fbx')
            path.parent.mkdir(exist_ok=True)
            scene = bpy.context.scene
            temp = bpy.data.scenes.new('TEMP_TREE_EXPORT')
            bpy.context.window.scene = temp
            temp.unit_settings.system = 'METRIC'
            temp.unit_settings.scale_length = 0.01
            occupied = bpy.data.objects.get(base)
            occupied_mesh = bpy.data.meshes.get(base)
            if occupied:
                occupied.name = 'PRESERVED_' + base
            if occupied_mesh:
                occupied_mesh.name = 'PRESERVED_' + base
            clone = bpy.data.objects.new(base, original.data.copy())
            clone.data.name = base
            temp.collection.objects.link(clone)
            clone.data.transform(Matrix.Scale(100, 4))
            clone.matrix_world = Matrix.Identity(4)
            try:
                bm = bmesh.new()
                bm.from_mesh(clone.data)
                bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3],
                                      quad_method='FIXED', ngon_method='EAR_CLIP')
                bm.to_mesh(clone.data)
                bm.free()
                clone.data.update()
                actual = arrays(clone.data)
                assert len(actual['faces']) == row['triangles']
                assert np.isfinite(actual['corner_uvs']).all() and len(clone.data.uv_layers) == 1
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
                                 materials=[m.name for m in clone.data.materials],
                                 bounds_unreal_cm=row['bounds_unreal_cm']))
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
        result = dict(result='TREE_PROTOTYPES_EXPORTED', blend_sha256=sha(source),
                      exporter_sha256=sha(__file__), rows=rows)
        (export / 'manifest.json').write_text(json.dumps(result, indent=2) + '\n')
        return dict(result=result['result'], export=str(export), files=len(rows), blend_sha256=result['blend_sha256'])
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False)
        assert not bpy.data.is_dirty and sha(source) == manifest['blend_sha256']

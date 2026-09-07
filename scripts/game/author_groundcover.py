"""Preserve source blade geometry, UVs and corner normals while thinning distant LODs."""
from pathlib import Path
import hashlib, json
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p = json.loads((ROOT/'scripts/game/environment_groundcover.json').read_text())
    source = ROOT/p['source']
    manifest = json.loads((source.parent/'provenance.json').read_text())
    for name, row in manifest['files'].items():
        assert sha(source.parent/name) == row['sha256']
    out = ROOT/p['source_directory']
    assert not out.exists(), 'Preserve previous source candidate'
    out.mkdir(parents=True)
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
    made, rows = [], []
    for variant in p['variants']:
        src = bpy.data.objects['grass_medium_02_'+variant].data
        assert len(src.materials) == 1 and src.materials[0].name == 'grass_medium_02'
        src.calc_loop_triangles()
        xyz = np.array([tuple(v.co) for v in src.vertices])
        triangles = np.array([tuple(t.vertices) for t in src.loop_triangles])
        loops = np.array([tuple(t.loops) for t in src.loop_triangles])
        uv = np.array([tuple(v.uv) for v in src.uv_layers.active.data])
        normals = np.array([tuple(n.vector) for n in src.corner_normals])
        parent = list(range(len(xyz)))
        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        for e in src.edges:
            a, b = [root(i) for i in e.vertices]
            parent[max(a,b)] = min(a,b)
        groups = {}
        for index in range(len(xyz)):
            groups.setdefault(root(index), []).append(index)
        # Retain the silhouette extrema in every LOD; other whole blades use a stable hash rank.
        extrema = {root(int(np.argmin(xyz[:,k]))) for k in range(3)} | {root(int(np.argmax(xyz[:,k]))) for k in range(3)}
        ranks = {g: int.from_bytes(hashlib.sha256((variant+':'+str(g)).encode()).digest()[:4], 'big')/4294967296 for g in groups}
        tri_groups = np.array([root(int(t[0])) for t in triangles])
        assert all(root(int(t[0])) == root(int(t[1])) == root(int(t[2])) for t in triangles)
        lods = []
        for lod, fraction in enumerate(p['blade_fraction_by_lod']):
            retained = {g for g in groups if g in extrema or ranks[g] < fraction}
            keep = np.array([g in retained for g in tri_groups])
            faces = triangles[keep]
            source_loops = loops[keep]
            used = np.unique(faces)
            remap = np.zeros(len(xyz), dtype=int)
            remap[used] = np.arange(len(used))
            verts, faces = xyz[used], remap[faces]
            name = 'SM_ShoreGrass_'+variant.upper()+('_LOD'+str(lod) if lod else '')
            mesh = bpy.data.meshes.new(name)
            mesh.from_pydata(verts.tolist(), [], faces.tolist())
            mesh.update()
            mesh.materials.append(src.materials[0])
            layer = mesh.uv_layers.new(name='UVMap')
            values = uv[source_loops].reshape(-1,2)
            for item, tex in zip(layer.data, values):
                item.uv = tex
            for polygon in mesh.polygons:
                polygon.use_smooth = True
            mesh.normals_split_custom_set(normals[source_loops].reshape(-1,3).tolist())
            obj = bpy.data.objects.new(name, mesh)
            bpy.context.scene.collection.objects.link(obj)
            obj.hide_render = lod != 0
            made.append(obj)
            mesh.calc_loop_triangles()
            assert len(mesh.loop_triangles) == int(keep.sum())
            assert np.array_equal(np.array([tuple(v.uv) for v in layer.data]), values)
            cm = verts*[100,-100,100]
            lods.append({'name': name, 'lod': lod, 'vertices': len(verts), 'triangles': len(faces),
                         'whole_blades': len(retained), 'bounds_unreal_cm': [cm.min(0).tolist(),cm.max(0).tolist()],
                         'source_triangles_retained_sha256': hashlib.sha256(triangles[keep].tobytes()).hexdigest(),
                         'uv_exact': True, 'corner_normal_source_error': float(np.max(np.abs(np.array([tuple(n.vector) for n in mesh.corner_normals])-normals[source_loops].reshape(-1,3))))})
        assert lods[0]['triangles'] == len(triangles)
        rows.append({'variant': variant, 'source_vertices': len(xyz), 'source_triangles': len(triangles), 'source_blades': len(groups), 'lods': lods})
    for obj in list(bpy.data.objects):
        if obj not in made:
            bpy.data.objects.remove(obj, do_unlink=True)
    for img in bpy.data.images:
        path = source.parent/'textures'/Path(img.filepath.replace('\\','/')).name
        if path.is_file():
            img.filepath = str(path)
            img.reload()
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'ShoreGrass.blend'))
    for obj in made:
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        for v in obj.data.vertices:
            v.co *= 100
        bpy.context.scene.unit_settings.scale_length = .01
        bpy.ops.export_scene.fbx(filepath=str(out/(obj.name+'.fbx')),use_selection=True,object_types={'MESH'},
            global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,
            mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',
            use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        for v in obj.data.vertices:
            v.co *= .01
    result = {'result': 'BLENDER_GROUNDCOVER_SAVED', 'source_sha256': sha(source), 'variants': rows,
              'files': {f.name: sha(f) for f in out.iterdir() if f.is_file()}, 'AAA_accepted': False}
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(out/'ShoreGrass.blend'),use_scripts=False,load_ui=False)
    for row in rows:
        for lod in row['lods']:
            mesh = bpy.data.objects[lod['name']].data
            mesh.calc_loop_triangles()
            assert len(mesh.loop_triangles) == lod['triangles']
    assert sha(source) == manifest['files'][source.name]['sha256']
    return result

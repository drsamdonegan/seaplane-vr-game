"""Increase coverage of the natural branch crown without spherical foliage lobes."""
from pathlib import Path
import importlib.util
import json

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('density_helpers', ROOT/'scripts/game/author_new_island_cluster_tree.py')
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
A = C.A


def main(config_path):
    config_path = Path(config_path)
    cfg = json.loads(config_path.read_text())
    source = ROOT/cfg['source_blend']
    out = ROOT/cfg['source_directory']
    assert Path(bpy.data.filepath).resolve() == source.resolve() and not bpy.data.is_dirty
    assert A.sha(source) == cfg['source_sha256'] and not out.exists()
    placement = json.loads((ROOT/cfg['placement_recipe']).read_text())
    variant = cfg['variants'][0]
    allowed = np.asarray(next(r['bounds_cm'] for r in placement['prototypes'] if r['name'] == variant['replaces']))
    bounds = allowed*[.01,-.01,.01]
    low, high = bounds.min(0), bounds.max(0)
    originals = [bpy.data.objects[variant['name']+(f'_LOD{i}' if i else '')] for i in range(4)]
    for image in bpy.data.images:
        if image.source == 'FILE':
            image.filepath = str(Path(bpy.path.abspath(image.filepath)).resolve())
            assert Path(image.filepath).is_file()
    materials = [originals[0].data.materials[0].copy()]
    materials.append(C.leaf_material('IndividualLeaves',bpy.data.images['island_tree_02_leaves_diff.png'],
        bpy.data.images['island_tree_02_leaves_nor_gl.png'],bpy.data.images['island_tree_02_leaves_alpha.png'],cfg['leaf_tint']))
    branch = C.leaf_material('ClusterBranches',bpy.data.images['island_tree_02_branches_diff.png'],
        bpy.data.images['island_tree_02_branches_nor_gl.png'],None,cfg['branch_tint'])
    bsdf = next(n for n in branch.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled')
    for link in list(bsdf.inputs['Alpha'].links):
        branch.node_tree.links.remove(link)
    bsdf.inputs['Alpha'].default_value = 1
    materials.append(branch)
    out.mkdir(parents=True)
    rows, made = [], []
    for lod, original in enumerate(originals):
        mesh = original.data
        name = original.name
        original.name = 'PARENT_ONLY_'+name
        data = A.empty()
        scales = []
        protected = {str(role): C.role_signature(mesh,role) for role in (0,2)}
        for face in mesh.polygons:
            xyz = np.asarray([tuple(mesh.vertices[i].co) for i in face.vertices])
            normals = np.asarray([tuple(mesh.corner_normals[i].vector) for i in face.loop_indices])
            uv = [tuple(mesh.uv_layers.active.data[i].uv) for i in face.loop_indices]
            if face.material_index == 1:
                center = xyz.mean(0)
                delta = xyz-center
                positive = np.where(delta>1e-12,(high-center)/np.maximum(delta,1e-12),np.inf)
                negative = np.where(delta<-1e-12,(low-center)/np.minimum(delta,-1e-12),np.inf)
                scale = min(cfg['leaf_scale'],float(positive.min()),float(negative.min()))
                assert scale >= .9999
                xyz = center+delta*scale
                scales.append(scale)
            A.append_face(data,xyz,normals,uv,face.material_index)
        obj = A.make_mesh(name,data,materials)
        obj.hide_render = bool(lod)
        obj['island_feature'] = 'island_02'
        obj['source_prototype'] = variant['replaces']
        obj['lod'] = lod
        mesh = obj.data
        # Face reconstruction must preserve the complete wood/branch geometry.
        assert protected == {str(role):C.role_signature(mesh,role) for role in (0,2)}
        xyz = np.asarray([tuple(v.co) for v in mesh.vertices])
        native = xyz*[100,-100,100]
        assert np.all(native.min(0)>=allowed[0]-.001) and np.all(native.max(0)<=allowed[1]+.001)
        tri = np.asarray([tuple(t.vertices) for t in mesh.loop_triangles])
        area = np.linalg.norm(np.cross(xyz[tri[:,1]]-xyz[tri[:,0]],xyz[tri[:,2]]-xyz[tri[:,0]]),axis=1)
        normals = np.asarray([tuple(n.vector) for n in mesh.corner_normals])
        assert area.min()>1e-12 and np.linalg.norm(normals,axis=1).min()>.99
        rows.append(dict(name=name,replaces=variant['replaces'],lod=lod,triangles=len(tri),
            materials=[m.name for m in materials],unchanged_roles=protected,zero_normals=0,zero_area_triangles=0,
            bounds_unreal_cm=[native.min(0).tolist(),native.max(0).tolist()],allowed_bounds_cm=allowed.tolist(),
            leaf_faces=len(scales),leaf_scale_min=min(scales),leaf_scale_mean=float(np.mean(scales)),
            requested_leaf_scale=cfg['leaf_scale']))
        made.append(obj)
    for obj in list(bpy.data.objects):
        if obj not in made:
            bpy.data.objects.remove(obj,do_unlink=True)
    for image in bpy.data.images:
        if image.source == 'FILE':
            image.filepath = bpy.path.relpath(image.filepath,start=str(out))
    dest = out/cfg['blend_name']
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False)
    result = dict(result='ISLAND02_NATURAL_CROWN_DENSITY_SAVED',blend_sha256=A.sha(dest),
        source_sha256=A.sha(source),recipe_sha256=A.sha(config_path),author_sha256=A.sha(__file__),
        lods=rows,runtime_rollout=False,AAA_accepted=False)
    (out/'authoring-config.json').write_bytes(config_path.read_bytes())
    (out/'authoring-script.py').write_bytes(Path(__file__).read_bytes())
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False)
    assert not bpy.data.is_dirty and sorted(bpy.data.objects.keys()) == sorted(r['name'] for r in rows)
    return result

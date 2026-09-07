"""Author a licensed pine derivative in the inspected Blender MCP session."""
from pathlib import Path
import hashlib, json, runpy
import bpy, bmesh, numpy as np

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p = json.loads((ROOT / 'scripts/game/environment_pine_derivative.json').read_text())
    out = ROOT / p['source_directory']
    assert not out.exists(), 'Preserve prior authoring candidates'
    assert Path(bpy.data.filepath).resolve() == (ROOT / p['source_blend']).resolve(), 'Inspected original source file required'
    assert len(bpy.data.objects) == 62, 'Original source object inventory changed'
    source = bpy.data.objects[p['source_object']]
    assert len(source.data.vertices) == 200715 and sum(len(f.vertices)-2 for f in source.data.polygons) == 267343
    mats = list(source.data.materials)
    names = ['pine_tree_01_bark', 'pine_tree_01_trunk_b', 'pine_tree_01_twig', 'pine_tree_01_dead_branches']
    assert [m.name for m in mats] == names, 'Original source material roles required'
    parts = runpy.run_path(str(ROOT / 'scripts/game/pine_foliage_cards.py'))['inspect'](source.data, 2, p['maximum_card_fit_error_m'])
    assert not parts['preserved_faces'] and len(parts['cards']) == 6665, 'Reviewed source card scope changed'
    scale = np.asarray(p['prototype_scale_xyz'])
    ground = min(v.co.z for v in source.data.vertices)
    out.mkdir(parents=True)
    atlas = runpy.run_path(str(ROOT/'scripts/game/bake_pine_card_atlas.py'))['bake'](
        source.data, parts['cards'], (ROOT/p['source_blend']).parent/'textures', out/'textures',
        p['atlas_size'], p['atlas_cell_size'], p['atlas_padding'])
    # The derivative's Blender material uses the same atlas as the native shader.
    leaf = mats[2]
    leaf.node_tree.nodes.clear()
    bsdf = leaf.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
    output = leaf.node_tree.nodes.new('ShaderNodeOutputMaterial')
    leaf.node_tree.links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])
    for kind, socket in [('Base', 'Base Color'), ('Rough', 'Roughness'), ('Alpha', 'Alpha'), ('Normal', 'Normal')]:
        node = leaf.node_tree.nodes.new('ShaderNodeTexImage')
        node.image = bpy.data.images.load(str(out/'textures'/('T_Pine_Leaves_'+kind+'.png')), check_existing=False)
        node.image.colorspace_settings.name = 'sRGB' if kind == 'Base' else 'Non-Color'
        if kind == 'Normal':
            normal = leaf.node_tree.nodes.new('ShaderNodeNormalMap')
            leaf.node_tree.links.new(node.outputs['Color'], normal.inputs['Color'])
            leaf.node_tree.links.new(normal.outputs['Normal'], bsdf.inputs[socket])
        else:
            leaf.node_tree.links.new(node.outputs['Color'], bsdf.inputs[socket])
    made, rows = [], []
    for lod in range(4):
        obj = source.copy()
        obj.data = source.data.copy()
        bpy.context.scene.collection.objects.link(obj)
        obj.location = (0, 0, 0)
        obj.rotation_euler = (0, 0, 0)
        obj.scale = (1, 1, 1)
        wood = bmesh.new()
        wood.from_mesh(obj.data)
        bmesh.ops.delete(wood, geom=[f for f in wood.faces if f.material_index == 2], context='FACES')
        bmesh.ops.delete(wood, geom=[v for v in wood.verts if not v.link_faces], context='VERTS')
        # Distant wood keeps the trunk and the largest source branches. Decimation
        # alone bottoms out on hundreds of disconnected small branch fragments.
        seen, components = set(), []
        for vertex in wood.verts:
            if vertex in seen:
                continue
            todo, faces, vertices = [vertex], set(), []
            seen.add(vertex)
            while todo:
                current = todo.pop()
                vertices.append(current)
                faces.update(current.link_faces)
                for edge in current.link_edges:
                    other = edge.other_vert(current)
                    if other not in seen:
                        seen.add(other)
                        todo.append(other)
            roles_here = {face.material_index for face in faces}
            assert len(roles_here) == 1, 'One source wood role per connected component required'
            diameter = sum((max(v.co[k] for v in vertices)-min(v.co[k] for v in vertices))**2 for k in range(3))**.5
            components.append((next(iter(roles_here)), diameter, vertices))
        for role, keep in [(0, p['wood_branch_keep'][lod]), (3, p['wood_dead_keep'][lod])]:
            ordered = sorted([r for r in components if r[0] == role], key=lambda r: r[1], reverse=True)
            removed = [v for row in ordered[keep:] for v in row[2]]
            if removed:
                bmesh.ops.delete(wood, geom=removed, context='VERTS')
        wood.to_mesh(obj.data)
        wood.free()
        vertices, faces, roles, uvs = [], [], [], []
        for role in (0, 1, 3):
            part = obj.copy()
            part.data = obj.data.copy()
            bpy.context.scene.collection.objects.link(part)
            bm = bmesh.new()
            bm.from_mesh(part.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != role], context='FACES')
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
            bm.to_mesh(part.data)
            bm.free()
            count = sum(len(f.vertices)-2 for f in part.data.polygons)
            assert count > 0, 'Every inspected wood role must remain before reduction'
            bpy.ops.object.select_all(action='DESELECT')
            part.select_set(True)
            bpy.context.view_layer.objects.active = part
            mod = part.modifiers.new('Wood role LOD reduction', 'DECIMATE')
            mod.ratio = min(1.0, max(p['wood_reduction'][lod], p['wood_role_minimum_triangles'][str(role)] / count))
            bpy.ops.object.modifier_apply(modifier=mod.name)
            mesh = part.data
            assert mesh.polygons and {f.material_index for f in mesh.polygons} == {role}, 'Wood section vanished'
            offset = len(vertices)
            vertices.extend(tuple(v.co) for v in mesh.vertices)
            faces.extend(tuple(offset+i for i in f.vertices) for f in mesh.polygons)
            roles.extend(f.material_index for f in mesh.polygons)
            uvs.extend([[tuple(mesh.uv_layers.active.data[i].uv) for i in f.loop_indices] for f in mesh.polygons])
            bpy.data.objects.remove(part, do_unlink=True)
            bpy.data.meshes.remove(mesh)
        wood_triangles = sum(len(f)-2 for f in faces)
        for index, card in enumerate(parts['cards']):
            if ((index * 2654435761) & 0xffffffff) % p['twig_stride'][lod]:
                continue
            xyz = np.asarray(card['vertices'])
            xyz = (xyz - xyz.mean(0)) * p['twig_size'][lod] + xyz.mean(0)
            offset = len(vertices)
            vertices.extend(xyz.tolist())
            faces.append(tuple(range(offset, offset+4)))
            roles.append(2)
            uvs.append(card['uvs'])
        xyz = (np.asarray(vertices) - [0, 0, ground]) * scale
        name = p['asset_name'] + ('_LOD' + str(lod) if lod else '')
        final = bpy.data.meshes.new(name)
        final.from_pydata(xyz.tolist(), [], faces)
        final.update()
        for mat in mats:
            final.materials.append(mat)
        layer = final.uv_layers.new(name='UVMap')
        for face, role, uv in zip(final.polygons, roles, uvs):
            face.material_index = role
            face.use_smooth = role != 2
            for loop, value in zip(face.loop_indices, uv):
                layer.data[loop].uv = value
        old = obj.data
        obj.data = final
        bpy.data.meshes.remove(old)
        obj.name = name
        final.name = name
        final.calc_loop_triangles()
        points = xyz * [100, -100, 100]
        triangles = np.asarray([tuple(t.vertices) for t in final.loop_triangles])
        areas = np.linalg.norm(np.cross(xyz[triangles[:, 1]] - xyz[triangles[:, 0]], xyz[triangles[:, 2]] - xyz[triangles[:, 0]]), axis=1) * .5
        assert np.isfinite(xyz).all() and np.min(areas) > 1e-12, 'Invalid derivative geometry'
        assert set(roles) == {0, 1, 2, 3}, 'Every LOD must preserve all four material roles'
        rows.append({'name': name, 'lod': lod, 'triangles': len(final.loop_triangles), 'wood_triangles': wood_triangles,
                     'twig_cards': roles.count(2), 'bounds_unreal_cm': [points.min(0).tolist(), points.max(0).tolist()],
                     'minimum_triangle_area_m2': float(np.min(areas)),
                     'triangles_by_material': {str(i): sum(1 for t in final.loop_triangles if t.material_index == i) for i in range(4)}})
        made.append(obj)
    for obj in list(bpy.data.objects):
        if obj not in made:
            bpy.data.objects.remove(obj, do_unlink=True)
    textures = (ROOT / p['source_blend']).parent / 'textures'
    for img in bpy.data.images:
        file = textures / Path(img.filepath).name
        if file.is_file():
            img.filepath = str(file)
            img.reload()
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1
    for obj in made:
        obj.hide_render = obj != made[0]
    bpy.ops.wm.save_as_mainfile(filepath=str(out / 'PineDerivative.blend'))
    for obj, row in zip(made, rows):
        temporary = obj.copy()
        temporary.data = obj.data.copy()
        bpy.context.scene.collection.objects.link(temporary)
        original_name = obj.name
        obj.name = 'AUTHORING_' + original_name
        temporary.name = original_name
        for vertex in temporary.data.vertices:
            vertex.co *= 100
        bpy.ops.object.select_all(action='DESELECT')
        temporary.select_set(True)
        bpy.context.view_layer.objects.active = temporary
        bpy.context.scene.unit_settings.scale_length = .01
        bpy.ops.export_scene.fbx(filepath=str(out / (row['name']+'.fbx')), use_selection=True, object_types={'MESH'},
            global_scale=1, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', use_mesh_modifiers=False,
            mesh_smooth_type='FACE', use_tspace=True, add_leaf_bones=False, bake_anim=False, axis_forward='X', axis_up='Z',
            use_space_transform=False, bake_space_transform=False, path_mode='STRIP', embed_textures=False)
        mesh = temporary.data
        bpy.data.objects.remove(temporary, do_unlink=True)
        bpy.data.meshes.remove(mesh)
        obj.name = original_name
    result = {'result': 'BLENDER_PINE_DERIVATIVE_SAVED', 'source_sha256': sha(ROOT / p['source_blend']), 'atlas': atlas,
              'card_fit': parts['summary'], 'source_ground_z_m': ground, 'lods': rows,
              'files': {f.relative_to(out).as_posix(): sha(f) for f in out.rglob('*') if f.is_file()}, 'AAA_accepted': False}
    (out / 'manifest.json').write_text(json.dumps(result, indent=2) + '\n')
    bpy.ops.wm.open_mainfile(filepath=str(out / 'PineDerivative.blend'), use_scripts=False)
    return result

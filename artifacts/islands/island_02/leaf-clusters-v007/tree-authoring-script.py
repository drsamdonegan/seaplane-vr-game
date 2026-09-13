"""Assemble a volumetric, atlas-backed crown on the inspected existing crown lobes."""
from pathlib import Path
import importlib.util
import json
import math

import bpy
import numpy as np
from mathutils import Vector, Quaternion

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('cluster_atlas_author', ROOT/'scripts/game/author_new_island_leaf_clusters.py')
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)


def lobes(mesh):
    parent = list(range(len(mesh.vertices)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for edge in mesh.edges:
        a, b = map(find, edge.vertices)
        parent[b] = a
    groups = {}
    for vertex in mesh.vertices:
        groups.setdefault(find(vertex.index), []).append(vertex.index)
    result = []
    for key, ids in groups.items():
        faces = [f for f in mesh.polygons if find(f.vertices[0]) == key]
        if len(ids) != 42 or any(f.material_index == 1 for f in faces):
            continue
        xyz = np.asarray([tuple(mesh.vertices[i].co) for i in ids])
        result.append(dict(center=(xyz.min(0)+xyz.max(0))*0.5, radius=(xyz.max(0)-xyz.min(0))*0.5,
                           role=faces[0].material_index))
    assert len(result) == 51
    return result


def leaf_material(name, base, normal, alpha, tint):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    output = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = base
    gain = nodes.new('ShaderNodeMixRGB')
    gain.blend_type = 'MULTIPLY'
    gain.inputs[0].default_value = 1
    gain.inputs[2].default_value = tint
    links.new(tex.outputs['Color'], gain.inputs[1])
    links.new(gain.outputs[0], bsdf.inputs['Base Color'])
    if alpha:
        mask = nodes.new('ShaderNodeTexImage')
        mask.image = alpha
        links.new(mask.outputs['Color'], bsdf.inputs['Alpha'])
    else:
        links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    tex_normal = nodes.new('ShaderNodeTexImage')
    tex_normal.image = normal
    normal_map = nodes.new('ShaderNodeNormalMap')
    links.new(tex_normal.outputs['Color'], normal_map.inputs['Color'])
    links.new(normal_map.outputs['Normal'], bsdf.inputs['Normal'])
    bsdf.inputs['Roughness'].default_value = .85
    bsdf.inputs['Specular IOR Level'].default_value = .15
    bsdf.inputs['IOR'].default_value = 1.4
    return mat


def append_wood(data, mesh):
    mesh.calc_loop_triangles()
    for face in mesh.polygons:
        if face.material_index != 0:
            continue
        A.append_face(data, [tuple(mesh.vertices[i].co) for i in face.vertices],
            [tuple(mesh.corner_normals[i].vector) for i in face.loop_indices],
            [tuple(mesh.uv_layers.active.data[i].uv) for i in face.loop_indices], 0)


def role_signature(mesh, role, include_normals=True):
    """Hash actual triangle-corner position/normal/UV data for an unchanged role."""
    import hashlib
    mesh.calc_loop_triangles()
    values = []
    for tri in mesh.loop_triangles:
        if tri.material_index == role:
            for vertex, loop in zip(tri.vertices, tri.loops):
                values.append([*mesh.vertices[vertex].co,
                               *(mesh.corner_normals[loop].vector if include_normals else []),
                               *mesh.uv_layers.active.data[loop].uv])
    return hashlib.sha256(np.asarray(values, dtype=np.float32).tobytes()).hexdigest()


def frame(normal, angle=0):
    n = Vector(normal).normalized()
    u = n.cross(Vector((0, 0, 1)) if abs(n.z) < .9 else Vector((0, 1, 0))).normalized()
    u = Quaternion(n, angle) @ u
    return np.array(u), np.array(n.cross(u).normalized()), np.array(n)


def card(data, lobe, normal, angle, tile, bend, normal_lift=None):
    u, v, n = frame(normal, angle)
    center, radius = lobe['center'], lobe['radius']
    count = 8
    # Octagonal contour omits transparent square corners. UV padding is baked.
    ring = np.array([[math.cos(i*math.tau/count), math.sin(i*math.tau/count)] for i in range(count)])
    directions = ring[:, 0, None]*u + ring[:, 1, None]*v
    xyz = np.vstack([center+n*bend, center+directions*radius])
    if normal_lift is None:
        normals = np.vstack([n, n+directions*bend]) / radius
    else:
        # All crossing cards share one outward/upward normal field. This changes
        # shading only; card positions, UVs and atlas detail remain unchanged.
        normals = (xyz-center)/radius + np.array([0,0,normal_lift])
        normals /= radius
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    uv_center = np.array([tile%2*.5+.25, tile//2*.5+.25])
    uv = np.vstack([uv_center, uv_center+ring*.235])
    for i in range(count):
        ids = [0, i+1, (i+1)%count+1]
        A.append_face(data, xyz[ids], normals[ids], uv[ids], 1)


def radical_inverse(index, base):
    value, place = 0.0, 1.0/base
    while index:
        index, digit = divmod(index, base)
        value += digit*place
        place /= base
    return value


def foliage_spray(lobe, lobe_index, spray_index, settings):
    """Stable nested sprays: lower LODs retain a prefix, never redistribute it."""
    index = spray_index+1
    z = 1-2*radical_inverse(index, 2)
    azimuth = math.tau*radical_inverse(index, 3)+lobe_index*2.399963229728653
    offset_direction = np.array([math.sqrt(1-z*z)*math.cos(azimuth),
                                 math.sqrt(1-z*z)*math.sin(azimuth), z])
    low, high = settings['radius_scale_range']
    scale = low+(high-low)*radical_inverse(index+lobe_index*7, 5)
    offset = (1-scale)*settings['offset_fraction']
    spray = dict(center=lobe['center']+offset_direction*lobe['radius']*offset,
                 radius=lobe['radius']*scale)
    normal_z = 1-2*radical_inverse(index, 7)
    normal_angle = math.tau*radical_inverse(index, 5)+lobe_index
    normal = [math.sqrt(1-normal_z*normal_z)*math.cos(normal_angle),
              math.sqrt(1-normal_z*normal_z)*math.sin(normal_angle), normal_z]
    return spray, normal


def append_branch(data, start, end, sides, segments, base_radius, tip_radius):
    delta = end-start
    length = np.linalg.norm(delta)
    if length < base_radius*2:
        return
    u, v, n = frame(delta)
    centers = [start+delta*(i/segments)+np.array([0,0,.06*length*math.sin(math.pi*i/segments)]) for i in range(segments+1)]
    rings, normals = [], []
    for i, center in enumerate(centers):
        t = i/segments
        radius = base_radius*(1-t)+tip_radius*t
        ring_n = np.asarray([u*math.cos(j*math.tau/sides)+v*math.sin(j*math.tau/sides) for j in range(sides)])
        rings.append(center+ring_n*radius)
        normals.append(ring_n)
    for i in range(segments):
        for j in range(sides):
            next_j = (j+1)%sides
            xyz = [rings[i][j],rings[i][next_j],rings[i+1][next_j],rings[i+1][j]]
            ns = [normals[i][j],normals[i][next_j],normals[i+1][next_j],normals[i+1][j]]
            uv = [[j/sides,i/segments*length],[(j+1)/sides,i/segments*length],[(j+1)/sides,(i+1)/segments*length],[j/sides,(i+1)/segments*length]]
            A.append_face(data, xyz, ns, uv, 3)


def main(config_path=None):
    config_path = Path(config_path) if config_path else A.CONFIG
    cfg = json.loads(config_path.read_text())
    out = ROOT/cfg['source_directory']
    atlas_out = ROOT/cfg.get('atlas_directory', cfg['source_directory'])
    atlas_manifest = json.loads((atlas_out/'atlas-manifest.json').read_text())
    start = ROOT/cfg['start_blend'] if 'start_blend' in cfg else out/'LeafClusterAtlasSource.blend'
    assert Path(bpy.data.filepath).resolve() == start.resolve() and not bpy.data.is_dirty
    assert A.sha(start) == cfg.get('start_sha256', atlas_manifest['atlas_source_sha256'])
    unchanged = {}
    unchanged_geometry = {}
    if cfg.get('compare_unchanged_roles'):
        for obj in bpy.data.objects:
            if obj.type == 'MESH' and obj.get('island_feature') == 'island_02':
                unchanged[obj.name] = {role:role_signature(obj.data,role) for role in cfg['compare_unchanged_roles']}
        assert len(unchanged) == 4
    if cfg.get('compare_unchanged_geometry_roles'):
        for obj in bpy.data.objects:
            if obj.type == 'MESH' and obj.get('island_feature') == 'island_02':
                unchanged_geometry[obj.name] = {role:role_signature(obj.data,role,False) for role in cfg['compare_unchanged_geometry_roles']}
        assert len(unchanged_geometry) == 4
    assert A.sha(atlas_out/'LeafClusterAtlasSource.blend') == atlas_manifest['atlas_source_sha256']
    assert cfg.get('atlas_recipe_sha256', A.sha(config_path)) == atlas_manifest['recipe_sha256']
    if out != atlas_out:
        out.mkdir(parents=True, exist_ok=False)
        (out/'authoring-config.json').write_bytes(config_path.read_bytes())
    dest = out/cfg['blend_name']
    assert not dest.exists()
    for row in atlas_manifest['maps']:
        assert A.sha(atlas_out/row['file']) == row['sha256']
    source = ROOT/cfg['source_blend']
    guide_source = ROOT/cfg['guide_blend']
    assert A.sha(source) == cfg['source_sha256'] and A.sha(guide_source) == cfg['guide_sha256']
    # The previous saved revision supplies verified images, not object names.
    # Remove its objects before creating successors to avoid Blender's .001 suffixes.
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    source_names = [cfg['source_object']+(f'_LOD{i}' if i else '') for i in (0, 2, 3)]
    with bpy.data.libraries.load(str(source), link=False) as (available, selected):
        assert all(name in available.objects for name in source_names)
        selected.objects = source_names
    sources = {obj.name: obj for obj in selected.objects}
    with bpy.data.libraries.load(str(guide_source), link=False) as (available, selected):
        selected.objects = [cfg['guide_object']]
    guide = selected.objects[0]
    canopy = lobes(guide.data)
    templates = A.leaf_templates(sources[cfg['source_object']].data)
    for image in bpy.data.images:
        if image.source == 'FILE':
            image.filepath = str(Path(bpy.path.abspath(image.filepath)).resolve())
            assert Path(image.filepath).is_file(), image.filepath
    albedo = bpy.data.images.load(str(atlas_out/'LeafCluster_ALBEDO.png'), check_existing=True)
    normal = bpy.data.images.load(str(atlas_out/'LeafCluster_NORMAL.png'), check_existing=True)
    normal.colorspace_settings.name = 'Non-Color'
    crown = cfg['crown']
    material = leaf_material('Island02_LeafClusters', albedo, normal, None, crown['leaf_tint'])
    fine_material = leaf_material('Island02_IndividualLeaves', bpy.data.images['island_tree_02_leaves_diff.png'],
        bpy.data.images['island_tree_02_leaves_nor_gl.png'], bpy.data.images['island_tree_02_leaves_alpha.png'], crown['leaf_tint'])
    trunk = sources[cfg['source_object']].data.materials[0].copy()
    trunk.name = 'Island02_ClusterBark'
    materials = [trunk, material, fine_material]
    if 'branch_sides' in crown:
        branch = leaf_material('Island02_ClusterBranches', bpy.data.images['island_tree_02_branches_diff.png'],
            bpy.data.images['island_tree_02_branches_nor_gl.png'], None, crown['branch_tint'])
        # Bark is opaque; discard the leaf helper's image-alpha connection.
        bsdf = next(n for n in branch.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled')
        for link in list(bsdf.inputs['Alpha'].links):
            branch.node_tree.links.remove(link)
        bsdf.inputs['Alpha'].default_value = 1
        materials.append(branch)
    placement = json.loads((ROOT/cfg['placement_recipe']).read_text())
    variant = cfg['variants'][0]
    allowed = np.asarray(next(p for p in placement['prototypes'] if p['name'] == variant['replaces'])['bounds_cm'])
    b = allowed*[.01,-.01,.01]
    low, high = b.min(0), b.max(0)
    for lobe in canopy:
        # Outermost lobes stay within the established route envelope, including
        # the added individual leaves. Interior lobes can merge more naturally.
        available = np.minimum(high-lobe['center'], lobe['center']-low)-crown.get('lobe_boundary_margin_m',crown['fine_leaf_length_m']*.5)
        lobe['radius'] = np.minimum(lobe['radius']*crown.get('lobe_growth',1), np.maximum(available,.01))
    made, rows = [], []
    golden = math.pi*(3-math.sqrt(5))
    for lod in range(4):
        data = A.empty()
        wood = sources[cfg['source_object']+f'_LOD{crown["wood_source_lod"][lod]}'].data
        append_wood(data, wood)
        if 'branch_sides' in crown:
            wood_points = np.asarray(data['vertices'])
            for lobe in canopy:
                candidates = wood_points[wood_points[:,2] < lobe['center'][2]]
                assert len(candidates)
                distance = np.linalg.norm(candidates-lobe['center'],axis=1)
                start_point = candidates[int(np.argmin(distance))]
                append_branch(data, start_point, lobe['center'], crown['branch_sides'][lod], crown['branch_segments'][lod],
                              crown['branch_base_radius_m'], crown['branch_tip_radius_m'])
        for j, lobe in enumerate(canopy):
            count = crown['core_cards_per_lobe'][lod]
            for k in range(count):
                if 'sprays' in crown:
                    card_lobe, direction = foliage_spray(lobe, j, k, crown['sprays'])
                else:
                    card_lobe = lobe
                    z = 1-2*(k+.5)/count
                    direction = [math.sqrt(1-z*z)*math.cos(k*golden+j), math.sqrt(1-z*z)*math.sin(k*golden+j), z]
                card(data, card_lobe, direction, j*golden+k*1.11, (j+k)%4, crown['card_bend_m'][lod],crown.get('card_normal_lift'))
            for k in range(crown['fine_leaves_per_lobe'][lod]):
                count = crown['fine_leaves_per_lobe'][lod]
                z = 1-2*(k+.5)/count
                direction = np.array([math.sqrt(1-z*z)*math.cos(k*golden+j), math.sqrt(1-z*z)*math.sin(k*golden+j), z])
                template = templates[(j*7+k*11)%len(templates)]
                rotation = np.asarray(Vector((0, 0, 1)).rotation_difference(Vector(direction)).to_matrix())
                center = lobe['center'] + direction*lobe['radius']*.8
                A.append_face(data, template['xyz'] @ rotation.T*crown['fine_leaf_length_m']+center,
                              template['normals'] @ rotation.T, template['uv'], 2)
        xyz = np.asarray(data['vertices'])
        native = xyz * [100, -100, 100]
        assert np.all(native.min(0) >= allowed[0]-.001) and np.all(native.max(0) <= allowed[1]+.001), [native.min(0), native.max(0)]
        name = variant['name']+(f'_LOD{lod}' if lod else '')
        obj = A.make_mesh(name, data, materials)
        assert obj.name == name, (name, obj.name)
        obj.hide_render = bool(lod)
        obj['island_feature'] = 'island_02'
        obj['source_prototype'] = variant['replaces']
        obj['lod'] = lod
        mesh = obj.data
        unchanged_proof = {role:role_signature(mesh,role) for role in cfg.get('compare_unchanged_roles', [])}
        if unchanged:
            assert unchanged_proof == unchanged[name], (name, 'Protected core/wood geometry changed')
        geometry_proof = {role:role_signature(mesh,role,False) for role in cfg.get('compare_unchanged_geometry_roles', [])}
        if unchanged_geometry:
            assert geometry_proof == unchanged_geometry[name], (name, 'Protected card geometry/UV changed')
        triangles = np.asarray([tuple(t.vertices) for t in mesh.loop_triangles])
        xyz = np.asarray([tuple(v.co) for v in mesh.vertices])
        double_area = np.linalg.norm(np.cross(xyz[triangles[:,1]]-xyz[triangles[:,0]], xyz[triangles[:,2]]-xyz[triangles[:,0]]),axis=1)
        normals = np.asarray([tuple(n.vector) for n in mesh.corner_normals])
        assert double_area.min() > 1e-12 and np.linalg.norm(normals, axis=1).min() > .99
        native = xyz*[100, -100, 100]
        rows.append(dict(name=name, replaces=variant['replaces'], lod=lod, triangles=len(triangles),
            triangles_per_material={str(i):sum(t.material_index==i for t in mesh.loop_triangles) for i in range(len(materials))},
            lobes=len(canopy), cards=len(canopy)*crown['core_cards_per_lobe'][lod],
            fine_leaves=len(canopy)*crown['fine_leaves_per_lobe'][lod],
            bounds_unreal_cm=[native.min(0).tolist(), native.max(0).tolist()], allowed_bounds_cm=allowed.tolist(),
            zero_normals=0, zero_area_triangles=0, materials=[m.name for m in materials],
            unchanged_roles=unchanged_proof, unchanged_geometry_roles=geometry_proof))
        made.append(obj)
    for obj in list(bpy.data.objects):
        if obj not in made:
            bpy.data.objects.remove(obj, do_unlink=True)
    for image in bpy.data.images:
        if image.source == 'FILE':
            image.filepath = bpy.path.relpath(image.filepath, start=str(out))
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1
    bpy.ops.wm.save_as_mainfile(filepath=str(dest), relative_remap=False)
    result = dict(result='ISLAND02_LEAF_CLUSTER_TREE_SAVED', blend_sha256=A.sha(dest), source_sha256=A.sha(source),
        guide_sha256=A.sha(guide_source), atlas_source_sha256=atlas_manifest['atlas_source_sha256'],
        author_sha256=A.sha(__file__), recipe_sha256=A.sha(config_path), lods=rows, runtime_rollout=False, AAA_accepted=False)
    (out/'tree-authoring-script.py').write_bytes(Path(__file__).read_bytes())
    (out/'manifest.json').write_text(json.dumps(result, indent=2)+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(dest), use_scripts=False)
    assert not bpy.data.is_dirty
    assert sorted(bpy.data.objects.keys()) == sorted(row['name'] for row in rows)
    return result

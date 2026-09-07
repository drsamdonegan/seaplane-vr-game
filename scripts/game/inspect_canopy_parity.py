"""Read exact source shader sockets and normals through a coordinated Blender MCP session."""
from pathlib import Path
import hashlib
import json
import os

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def value(v):
    if v is None or isinstance(v, (str, bool, int, float)):
        return v
    if hasattr(v, 'name'):
        return {'name': v.name, 'type': type(v).__name__}
    try:
        return [value(x) for x in v]
    except TypeError:
        return str(v)


def sockets(collection):
    return [{'index': i, 'name': s.name, 'identifier': s.identifier,
             'linked': s.is_linked, 'enabled': s.enabled,
             'default': value(getattr(s, 'default_value', None))}
            for i, s in enumerate(collection)]


def graph(tree, observed, key, seen):
    identity = tree.as_pointer()
    if identity in seen:
        return seen[identity]
    seen[identity] = key
    row = {'nodes': [], 'links': []}
    observed[key] = row
    for n in tree.nodes:
        props = {k: value(getattr(n, k)) for k in (
            'operation', 'blend_type', 'vector_type', 'attribute_name', 'attribute_type',
            'uv_map', 'space', 'interpolation', 'extension', 'projection', 'distribution',
            'subsurface_method', 'is_active_output', 'target') if hasattr(n, k)}
        item = {'name': n.name, 'type': n.bl_idname, 'mute': n.mute,
                'inputs': sockets(n.inputs), 'outputs': sockets(n.outputs), 'properties': props}
        if n.type == 'TEX_IMAGE' and n.image:
            image = n.image
            item['image'] = {'name': image.name, 'path': bpy.path.abspath(image.filepath),
                             'size': list(image.size), 'colorspace': image.colorspace_settings.name,
                             'alpha_mode': image.alpha_mode}
        if getattr(n, 'node_tree', None):
            item['group'] = graph(n.node_tree, observed, key+'/'+n.name, seen)
        row['nodes'].append(item)
    for link in tree.links:
        row['links'].append({'from_node': link.from_node.name,
                            'from_socket': list(link.from_node.outputs).index(link.from_socket),
                            'to_node': link.to_node.name,
                            'to_socket': list(link.to_node.inputs).index(link.to_socket),
                            'valid': link.is_valid, 'muted': link.is_muted})
    return key


def mesh_facts(obj):
    mesh = obj.data
    mesh.calc_loop_triangles()
    corners = np.asarray([tuple(n.vector) for n in mesh.corner_normals])
    rows = []
    for role, mat in enumerate(mesh.materials):
        polygons = [p for p in mesh.polygons if p.material_index == role]
        loops = [i for p in polygons for i in p.loop_indices]
        face_normals = np.asarray([tuple(p.normal) for p in polygons for _ in p.loop_indices])
        if loops:
            dots = np.clip(np.sum(corners[loops] * face_normals, axis=1), -1, 1)
            angles = np.degrees(np.arccos(dots))
            row = {'role': role, 'material': mat.name, 'polygons': len(polygons),
                   'triangles': sum(len(p.vertices)-2 for p in polygons),
                   'smooth_polygons': sum(p.use_smooth for p in polygons),
                   'corner_to_face_angle_degrees': dict(zip(('min', 'median', 'p90', 'p99', 'max'),
                                                          np.quantile(angles, (0, .5, .9, .99, 1)).tolist())),
                   'corners_over_5_degrees': int((angles > 5).sum()), 'corners': len(loops)}
            rows.append(row)
    return {'object': obj.name, 'mesh': mesh.name, 'dimensions_m': list(obj.dimensions),
            'scale': list(obj.scale), 'vertices': len(mesh.vertices),
            'has_custom_normals': mesh.has_custom_normals,
            'uv_layers': [x.name for x in mesh.uv_layers],
            'attributes': [{'name': x.name, 'type': x.data_type, 'domain': x.domain} for x in mesh.attributes],
            'roles': rows}


def main(output_name='source-audit-2.json'):
    assert output_name in ('source-audit-2.json',), 'Use the corrected, distinct observation path'
    out = ROOT/'gates/canopy-parity'/output_name
    assert not out.exists(), 'Preserve previous source observations'
    assert not bpy.data.is_dirty, 'Inspect clean owned Blender session before opening sources'
    sources = [
        ('artifacts/environment/polyhaven-source/pine_tree_01/pine_tree_01_1k.blend', 'pine_tree_01_b_LOD2'),
        ('artifacts/environment/pine-derivative-v4/PineDerivative.blend', 'SM_PineCanopy_B'),
        ('artifacts/environment/polyhaven-source/island_tree_01/island_tree_01_2k.blend', 'island_tree_01_LOD1'),
    ]
    result = {'pid': os.getpid(), 'blender_version': bpy.app.version_string,
              'scope': 'Read-only source shader and shading-normal observation; no native visual acceptance',
              'sources': []}
    for rel, obj_name in sources:
        path = ROOT/rel
        before = digest(path)
        bpy.ops.wm.open_mainfile(filepath=str(path), use_scripts=False, load_ui=False)
        obj = bpy.data.objects.get(obj_name)
        assert obj and obj.type == 'MESH', obj_name
        graphs, seen, material_graphs = {}, {}, {}
        for mat in obj.data.materials:
            if mat.node_tree:
                material_graphs[mat.name] = graph(mat.node_tree, graphs, 'material/'+mat.name, seen)
        result['sources'].append({'file': rel, 'sha256': before, 'object_count': len(bpy.data.objects),
                                  'mesh': mesh_facts(obj), 'graphs': graphs, 'material_graphs': material_graphs,
                                  'dirty_after': bpy.data.is_dirty})
        assert not bpy.data.is_dirty and digest(path) == before, 'Source changed during read-only audit'
    out.parent.mkdir(exist_ok=True, parents=True)
    out.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    return {'result': 'SOURCE_OBSERVED', 'pid': os.getpid(), 'sources': len(result['sources']),
            'receipt': str(out), 'dirty': bpy.data.is_dirty}

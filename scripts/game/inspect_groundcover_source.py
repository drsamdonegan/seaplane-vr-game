"""Read the grass source, its live geometry nodes and material contract through MCP."""
from pathlib import Path
import hashlib, json
import bpy

ROOT = Path(__file__).resolve().parents[2]


def value(v):
    if isinstance(v, (bool, int, float, str)) or v is None:
        return v
    if hasattr(v, 'name'):
        return v.name
    try:
        return list(v)
    except TypeError:
        return str(v)


def main():
    source = ROOT / 'artifacts/environment/polyhaven-source/grass_medium_02/grass_medium_02_2k.blend'
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
    objects = []
    for obj in bpy.data.objects:
        row = {'name': obj.name, 'type': obj.type, 'location': list(obj.location), 'scale': list(obj.scale),
               'dimensions': list(obj.dimensions), 'hide_render': obj.hide_render}
        if obj.type == 'MESH':
            mesh = obj.data
            mesh.calc_loop_triangles()
            row.update(vertices=len(mesh.vertices), triangles=len(mesh.loop_triangles), materials=[m.name for m in mesh.materials])
        row['modifiers'] = [{'name': m.name, 'type': m.type,
                             'inputs': {s.identifier: value(getattr(m.properties.inputs, s.identifier)) for s in m.properties.inputs.bl_rna.properties if s.identifier != 'rna_type'} if m.type == 'NODES' else {},
                             'group': m.node_group.name if m.type == 'NODES' and m.node_group else None} for m in obj.modifiers]
        objects.append(row)
    materials = {}
    for mat in bpy.data.materials:
        if mat.node_tree:
            materials[mat.name] = {
                'nodes': [{'name': n.name, 'type': n.bl_idname, 'image': n.image.filepath if n.type == 'TEX_IMAGE' and n.image else None,
                           'operation': getattr(n, 'operation', None), 'inputs': {s.name: value(s.default_value) for s in n.inputs if hasattr(s, 'default_value')}} for n in mat.node_tree.nodes],
                'links': [[l.from_node.name, l.from_socket.name, l.to_node.name, l.to_socket.name] for l in mat.node_tree.links]}
    groups = {g.name: {'nodes': [(n.name, n.bl_idname) for n in g.nodes],
                       'inputs': [{'name': s.name, 'id': s.identifier, 'value': value(getattr(s, 'default_value', None))} for s in g.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT']}
              for g in bpy.data.node_groups}
    result = {'source_sha256': digest, 'objects': objects, 'materials': materials, 'node_groups': groups,
              'images': [{'name': i.name, 'path': i.filepath, 'size': list(i.size), 'colorspace': i.colorspace_settings.name} for i in bpy.data.images]}
    assert hashlib.sha256(source.read_bytes()).hexdigest() == digest
    out = ROOT / 'gates/groundcover-source/inspection.json'
    assert not out.exists()
    out.write_text(json.dumps(result, indent=2)+'\n')
    return {'result': 'SOURCE_INSPECTED', 'objects': objects, 'receipt': str(out)}

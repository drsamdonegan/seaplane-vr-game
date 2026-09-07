"""Read source topology/material contracts in the owned Blender MCP session."""
from pathlib import Path
import hashlib
import json
import bpy
import bmesh

ROOT = Path(__file__).resolve().parents[2]


def main():
    rows = {}
    for asset in ['coast_rocks_05', 'boulder_01']:
        source = ROOT / 'artifacts/environment/polyhaven-source' / asset / (asset + '_4k.blend')
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
        objects = []
        for obj in bpy.data.objects:
            row = {'name': obj.name, 'type': obj.type, 'location': list(obj.location), 'scale': list(obj.scale)}
            if obj.type == 'MESH':
                mesh = obj.data
                mesh.calc_loop_triangles()
                bm = bmesh.new()
                bm.from_mesh(mesh)
                row.update(vertices=len(mesh.vertices), triangles=len(mesh.loop_triangles),
                           dimensions_m=list(obj.dimensions), uv_layers=list(mesh.uv_layers.keys()),
                           materials=[m.name for m in mesh.materials],
                           boundary_edges=sum(e.is_boundary for e in bm.edges),
                           loose_edges=sum(e.is_wire for e in bm.edges),
                           modifiers=[{'name': m.name, 'type': m.type, 'ratio': getattr(m, 'ratio', None)} for m in obj.modifiers])
                bm.free()
            objects.append(row)
        materials = {}
        for mat in bpy.data.materials:
            if not mat.node_tree:
                continue
            materials[mat.name] = {
                'nodes': [{'type': n.bl_idname, 'name': n.name,
                           'image': n.image.filepath if n.type == 'TEX_IMAGE' and n.image else None,
                           'values': {s.name: str(s.default_value) for s in n.inputs if hasattr(s, 'default_value') and not s.is_linked}}
                          for n in mat.node_tree.nodes],
                'links': [[l.from_node.name, l.from_socket.name, l.to_node.name, l.to_socket.name] for l in mat.node_tree.links]}
        assert hashlib.sha256(source.read_bytes()).hexdigest() == digest
        rows[asset] = {'source_sha256': digest, 'objects': objects, 'materials': materials,
                       'unit_scale': bpy.context.scene.unit_settings.scale_length,
                       'images': [{'name': i.name, 'path': i.filepath, 'size': list(i.size), 'colorspace': i.colorspace_settings.name} for i in bpy.data.images]}
    out = ROOT / 'gates/shore-source/blender-inspection.json'
    assert not out.exists()
    out.write_text(json.dumps(rows, indent=2) + '\n')
    return {'status': 'SOURCE_INSPECTED', 'receipt': str(out), 'objects': {k: v['objects'] for k, v in rows.items()}}

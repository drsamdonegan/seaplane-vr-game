"""Read source geometry, transforms and complete linked shader recipes through Blender MCP."""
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


def graph(tree):
    return dict(nodes=[dict(name=n.name, type=n.bl_idname,
        image=n.image.filepath if n.type == 'TEX_IMAGE' and n.image else None,
        operation=getattr(n, 'operation', None), group=n.node_tree.name if n.type == 'GROUP' and n.node_tree else None,
        inputs=[dict(name=s.name, identifier=s.identifier, value=value(s.default_value)) for s in n.inputs if hasattr(s, 'default_value')]) for n in tree.nodes],
        links=[[l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier] for l in tree.links])


def main():
    result = {}
    for asset in ('shrub_04', 'fern_02'):
        source = ROOT / 'artifacts/environment/understory-source' / asset / (asset + '_2k.blend')
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
        objects = []
        for o in bpy.data.objects:
            row = dict(name=o.name, type=o.type, location=list(o.location), rotation=list(o.rotation_euler), scale=list(o.scale),
                       dimensions=list(o.dimensions), hide_render=o.hide_render, parent=o.parent.name if o.parent else None,
                       modifiers=[dict(name=m.name, type=m.type) for m in o.modifiers])
            if o.type == 'MESH':
                o.data.calc_loop_triangles()
                row.update(vertices=len(o.data.vertices), triangles=len(o.data.loop_triangles), materials=[m.name for m in o.data.materials],
                           bounds_local=[list(v) for v in o.bound_box], uv_layers=[l.name for l in o.data.uv_layers])
            objects.append(row)
        result[asset] = dict(source_sha256=digest, objects=objects,
            materials={m.name: graph(m.node_tree) for m in bpy.data.materials if m.node_tree},
            groups={g.name: graph(g) for g in bpy.data.node_groups if g.bl_idname == 'ShaderNodeTree'},
            images=[dict(name=i.name, path=i.filepath, size=list(i.size), colorspace=i.colorspace_settings.name, depth=i.depth, is_float=i.is_float) for i in bpy.data.images])
        assert hashlib.sha256(source.read_bytes()).hexdigest() == digest
    out = ROOT / 'gates/understory-source/inspection.json'
    assert not out.exists()
    out.write_text(json.dumps(result, indent=2) + '\n')
    return dict(result='UNDERSTORY_INSPECTED', receipt=str(out), objects={k:v['objects'] for k,v in result.items()})

"""Read saved Blender derivative edges and a positive collision surface point."""
from pathlib import Path
import hashlib
import json
import bpy
import bmesh

ROOT = Path(__file__).resolve().parents[2]


def main():
    out = ROOT / 'artifacts/environment/shore-rocks-v1'
    manifest = json.loads((out / 'manifest.json').read_text())
    result = {}
    for asset in manifest['assets']:
        path = out / (asset['name'] + '.blend')
        assert hashlib.sha256(path.read_bytes()).hexdigest() == manifest['files'][path.name]
        bpy.ops.wm.open_mainfile(filepath=str(path), use_scripts=False, load_ui=False)
        points, facts = set(), []
        for lod in asset['lods']:
            mesh = bpy.data.objects[lod['name']].data
            mesh.calc_loop_triangles()
            assert len(mesh.loop_triangles) == lod['triangles']
            bm = bmesh.new()
            bm.from_mesh(mesh)
            for edge in bm.edges:
                if edge.is_boundary:
                    for v in edge.verts:
                        points.add((v.co.x*100, -v.co.y*100, v.co.z*100))
            facts.append({'lod': lod['lod'], 'signed_volume_m3': bm.calc_volume(signed=True), 'triangles': len(mesh.loop_triangles)})
            bm.free()
        mesh = bpy.data.objects[asset['name']].data
        face = max((p for p in mesh.polygons if p.normal.z > .75), key=lambda p: p.center.z)
        result[asset['name']] = {'boundary_points_unreal_cm': sorted(points), 'lods': facts,
                                 'positive_surface_cm': [face.center.x*100, -face.center.y*100, face.center.z*100],
                                 'positive_normal': [face.normal.x, -face.normal.y, face.normal.z]}
    target = out / 'placement-geometry.json'
    assert not target.exists()
    target.write_text(json.dumps(result, indent=2) + '\n')
    return {'result': 'SAVED_DERIVATIVES_VERIFIED', 'boundary_points': {k: len(v['boundary_points_unreal_cm']) for k, v in result.items()}, 'receipt': str(target)}

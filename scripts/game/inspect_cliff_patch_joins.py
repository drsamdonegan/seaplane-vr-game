"""Read current reshaped cliff boundaries through Blender MCP; never save the scene."""
from pathlib import Path
import hashlib
import json
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    out = ROOT / 'gates/cliff-integration'
    receipt = out / 'source-joins.json'
    assert not receipt.exists(), 'Preserve the earlier inspection'
    profile = json.loads((ROOT / 'scripts/game/navigation_profiles/lagoon_steepening_v1.json').read_text(encoding='utf-8'))
    source = ROOT / profile['source_directory'] / 'LagoonReshape.blend'
    before = sha(source)
    manifest = json.loads((source.parent / 'manifest.json').read_text(encoding='utf-8'))
    assert manifest['files'][source.name] == before, 'Saved EF7 source changed'
    assert not bpy.data.is_dirty, 'Inspect unsaved source before switching files'
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
    assert not bpy.data.is_dirty
    backing = sorted((o for o in bpy.data.objects if o.name.startswith('SM_NAV_InteriorCliff_') and '_LOD' not in o.name), key=lambda o: o.name)
    scans = sorted((o for o in bpy.data.objects if o.name.startswith('SM_ScannedLagoon_')), key=lambda o: o.name)
    assert len(backing) == 5 and len(scans) == 3
    verts, faces = [], []
    for obj in backing:
        mesh = obj.data
        mesh.calc_loop_triangles()
        base = len(verts)
        verts.extend(obj.matrix_world @ v.co for v in mesh.vertices)
        faces.extend(tuple(base + i for i in t.vertices) for t in mesh.loop_triangles)
    bvh = BVHTree.FromPolygons(verts, faces, all_triangles=True)
    rows = []
    for obj in scans:
        mesh = obj.data
        mesh.calc_loop_triangles()
        xyz = np.asarray([tuple(obj.matrix_world @ v.co) for v in mesh.vertices])
        triangles = np.asarray([tuple(t.vertices) for t in mesh.loop_triangles], dtype=np.int32)
        edge_array = np.sort(np.concatenate([triangles[:, [0, 1]], triangles[:, [1, 2]], triangles[:, [2, 0]]]), axis=1)
        edges, counts = np.unique(edge_array, axis=0, return_counts=True)
        boundary = np.unique(edges[counts == 1])
        samples, missing = [], []
        for index in boundary:
            point = xyz[index]
            origin = np.asarray([*profile['center_m'], point[2]])
            delta = point - origin
            distance = float(np.linalg.norm(delta))
            direction = delta / distance
            hit, normal, face, ray_distance = bvh.ray_cast(Vector(origin), Vector(direction), 500)
            if hit is None:
                missing.append(int(index))
            else:
                samples.append({'vertex': int(index), 'position_m': point.tolist(), 'backing_hit_m': list(hit), 'gap_toward_lagoon_m': ray_distance - distance, 'backing_face': face})
        gaps = np.asarray([s['gap_toward_lagoon_m'] for s in samples])
        row = {'name': obj.name, 'vertices': len(xyz), 'triangles': len(triangles), 'boundary_edges': int(np.count_nonzero(counts == 1)), 'nonmanifold_edges': int(np.count_nonzero(counts > 2)), 'boundary_vertices': len(boundary), 'backing_misses': missing, 'gap_percentiles_m': dict(zip(['min', 'p10', 'median', 'p90', 'max'], np.percentile(gaps, [0, 10, 50, 90, 100]).tolist())), 'exposed_over_50cm': int(np.count_nonzero(gaps > .5)), 'samples': samples}
        rows.append(row)
    assert sha(source) == before and not bpy.data.is_dirty
    report = {'result': 'CURRENT_CLIFF_JOINS_READ_ONLY', 'pid': os.getpid(), 'source': str(source), 'source_sha256': before, 'backing_names': [o.name for o in backing], 'backing_triangles': len(faces), 'rows': rows, 'scene_dirty': bpy.data.is_dirty, 'visual_cycle_used': False, 'method': 'Open-boundary vertices projected radially from current EF7 lagoon centre at the same height; positive gap is toward the lagoon, not nearest-surface distance.'}
    receipt.write_text(json.dumps(report, indent=2), encoding='utf-8')
    return {**{k: v for k, v in report.items() if k != 'rows'}, 'rows': [{k: v for k, v in row.items() if k not in ['samples', 'backing_misses']} | {'backing_misses': len(row['backing_misses'])} for row in rows]}

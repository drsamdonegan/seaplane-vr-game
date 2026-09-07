"""Locate the reproduced branch artifact against original geometry, through Blender MCP."""
from pathlib import Path
import hashlib
import json
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    out = ROOT/'gates/canopy-source-comparison/branch-geometry.json'
    assert not out.exists() and not bpy.data.is_dirty
    profile = json.loads((ROOT/'scripts/game/environment_pine_derivative.json').read_text(encoding='utf-8'))
    source = ROOT/profile['source_blend']
    derivative = ROOT/profile['source_directory']/'PineDerivative.blend'
    pins = {str(p): sha(p) for p in (source, derivative)}
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
    mesh = bpy.data.objects[profile['source_object']].data
    ground = min(v.co.z for v in mesh.vertices)
    xyz = (np.asarray([tuple(v.co) for v in mesh.vertices])-[0, 0, ground])*profile['prototype_scale_xyz']
    faces = [p for p in mesh.polygons if p.material_index == 0]
    source_polys = [list(p.vertices) for p in faces]
    bvh = BVHTree.FromPolygons([Vector(v) for v in xyz], source_polys, all_triangles=False)
    # Connected original bark pieces can be thinned without adding new spanning faces.
    adjacent = {}
    for face in faces:
        for a, b in zip(face.vertices, list(face.vertices[1:])+[face.vertices[0]]):
            adjacent.setdefault(a, set()).add(b)
            adjacent.setdefault(b, set()).add(a)
    seen, components = set(), []
    face_by_vertex = {}
    for face in faces:
        for v in face.vertices:
            face_by_vertex.setdefault(v, set()).add(face.index)
    for first in sorted(adjacent):
        if first in seen:
            continue
        todo, verts, ids = [first], [], set()
        seen.add(first)
        while todo:
            v = todo.pop()
            verts.append(v)
            ids.update(face_by_vertex[v])
            for other in adjacent[v]:
                if other not in seen:
                    seen.add(other)
                    todo.append(other)
        points = xyz[verts]
        components.append({'first_vertex': first, 'vertices': len(verts),
                           'faces': sorted(ids),
                           'triangles': sum(len(mesh.polygons[i].vertices)-2 for i in ids),
                           'diagonal_m': float(np.linalg.norm(points.max(0)-points.min(0)))})
    mesh.calc_loop_triangles()
    source_triangles = np.asarray([tuple(t.vertices) for t in mesh.loop_triangles if t.material_index == 0])
    p = xyz[source_triangles]
    areas = np.linalg.norm(np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]), axis=1)*.5
    result = {'pid': os.getpid(), 'source_pins': pins, 'source_bark_components': components,
              'source_bark_triangle_area_m2': dict(zip(('median', 'p90', 'p99', 'max'), np.quantile(areas, (.5, .9, .99, 1)).tolist())),
              'scope': 'Blender geometry surface-distance diagnosis; no native draw-ID/LOD or visual acceptance'}
    bpy.ops.wm.open_mainfile(filepath=str(derivative), use_scripts=False, load_ui=False)
    mesh = bpy.data.objects[profile['asset_name']].data
    points = np.asarray([tuple(v.co) for v in mesh.vertices])
    candidates = []
    all_distances = []
    for poly in mesh.polygons:
        if poly.material_index != 0:
            continue
        p = points[list(poly.vertices)]
        samples = np.vstack([p.mean(0), (p+np.roll(p, -1, axis=0))*.5])
        distances = [bvh.find_nearest(Vector(x))[3] for x in samples]
        assert all(x is not None for x in distances)
        all_distances.extend(distances)
        candidates.append({'polygon': poly.index, 'vertices': list(poly.vertices),
                           'max_sample_distance_m': max(distances), 'centroid_distance_m': distances[0],
                           'sample_distances_m': distances})
    candidates.sort(key=lambda x: x['max_sample_distance_m'], reverse=True)
    result['derivative_bark_polygons'] = len(candidates)
    result['sample_distance_m'] = dict(zip(('median', 'p90', 'p99', 'max'), np.quantile(all_distances, (.5, .9, .99, 1)).tolist()))
    result['polygons_with_sample_over_5cm'] = sum(x['max_sample_distance_m'] > .05 for x in candidates)
    result['largest_departures'] = candidates[:40]
    result['sources_unchanged'] = all(sha(Path(p)) == digest for p, digest in pins.items())
    result['dirty'] = bpy.data.is_dirty
    assert result['sources_unchanged'] and not result['dirty']
    out.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    return {'result': 'BRANCH_GEOMETRY_INSPECTED', 'receipt': str(out),
            'source_components': len(components), 'source_max_triangle_area': float(areas.max()),
            'largest_sample_distance_m': max(all_distances),
            'polygons_with_sample_over_5cm': result['polygons_with_sample_over_5cm'], 'dirty': False}

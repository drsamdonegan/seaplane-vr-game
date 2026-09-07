"""Blender MCP, read-only nearest-source projection for the missing trunk blend."""
from pathlib import Path
import hashlib
import json
import os
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]

def source_data():
    source = ROOT / 'artifacts/environment/polyhaven-source/pine_tree_01/pine_tree_01_1k.blend'
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
    mesh = bpy.data.objects['pine_tree_01_b_LOD2'].data
    mesh.calc_loop_triangles()
    xyz = np.asarray([tuple(v.co) for v in mesh.vertices])
    tris = [t for t in mesh.loop_triangles if t.material_index == 1]
    faces = np.asarray([tuple(t.vertices) for t in tris])
    cols = np.asarray([[mesh.color_attributes['Col'].data[i].color[0] for i in t.loops] for t in tris])
    bvh = BVHTree.FromPolygons([Vector(v) for v in xyz], faces.tolist(), all_triangles=True)
    return xyz, faces, cols, bvh, float(xyz[:, 2].min())

def project(point, xyz, faces, cols, bvh):
    near, normal, index, distance = bvh.find_nearest(Vector(point))
    assert index is not None
    a, b, c = xyz[faces[index]]
    e, f, d = b-a, c-a, np.asarray(near)-a
    ee, ef, ff = e@e, e@f, f@f
    den = ee*ff-ef*ef
    assert den > 1e-20
    u, v = ((d@e)*ff-(d@f)*ef)/den, ((d@f)*ee-(d@e)*ef)/den
    weights = np.asarray([1-u-v, u, v])
    assert weights.min() > -1e-3 and weights.max() < 1.001
    weights = np.clip(weights, 0, 1); weights /= weights.sum()
    return float(weights @ cols[index]), float(distance), int(index)

def main():
    out = ROOT / 'gates/pine-material-parity/blend-transfer-probe.json'
    assert not out.exists() and not bpy.data.is_dirty
    pins = json.loads((ROOT / 'gates/pine-material-parity/source-inspection.json').read_text(encoding='utf-8'))['source_pins']
    xyz, faces, cols, bvh, ground = source_data()
    repaired = ROOT / 'artifacts/environment/pine-branch-repair-v1/PineBranchRepair.blend'
    bpy.ops.wm.open_mainfile(filepath=str(repaired), use_scripts=False, load_ui=False)
    scale = np.asarray([.76, .76, .336])
    rows = []
    for obj in sorted((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o:o.name):
        ids = sorted({v for p in obj.data.polygons if p.material_index == 1 for v in p.vertices})
        data = [project(np.asarray(obj.data.vertices[i].co)/scale+[0, 0, ground], xyz, faces, cols, bvh) for i in ids]
        values, distances = np.asarray(data)[:, 0], np.asarray(data)[:, 1]
        rows.append({'name': obj.name, 'trunk_vertices': len(ids), 'source_distance_m_quantiles': np.quantile(distances, [0,.5,.9,.99,1]).tolist(), 'factor_quantiles': np.quantile(values,[0,.5,.9,.99,1]).tolist(), 'mixed_vertices': int(((values > .001) & (values < .999)).sum())})
    assert not bpy.data.is_dirty and all(hashlib.sha256(Path(path).read_bytes()).hexdigest()==value for path,value in pins.items())
    result = {'result':'PINE_BLEND_TRANSFER_PROBED','pid':os.getpid(),'rows':rows,'method':'Closest original trunk triangle in original object space; barycentric linear Col R; source and repaired files unchanged'}
    out.write_text(json.dumps(result,indent=2),encoding='utf-8')
    return result

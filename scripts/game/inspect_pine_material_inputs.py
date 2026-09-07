"""Blender MCP inspection of missing pine material inputs and trunk bake feasibility."""
from pathlib import Path
import hashlib
import json
import os
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'gates/pine-material-parity/source-inspection.json'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    assert not OUT.exists() and not bpy.data.is_dirty
    original = ROOT / 'artifacts/environment/polyhaven-source/pine_tree_01/pine_tree_01_1k.blend'
    repaired = ROOT / 'artifacts/environment/pine-branch-repair-v1/PineBranchRepair.blend'
    pins = {str(p): sha(p) for p in (original, repaired)}
    bpy.ops.wm.open_mainfile(filepath=str(original), use_scripts=False, load_ui=False)
    obj = bpy.data.objects['pine_tree_01_b_LOD2']
    mesh = obj.data
    mesh.calc_loop_triangles()
    uv = np.asarray([tuple(x.uv) for x in mesh.uv_layers.active.data])
    col = np.asarray([tuple(x.color) for x in mesh.color_attributes['Col'].data])
    result = {'pid': os.getpid(), 'source_pins': pins, 'matrix_world': [list(r) for r in obj.matrix_world], 'source_min_z': min(v.co.z for v in mesh.vertices), 'roles': [], 'materials': {}}
    for role, mat in enumerate(mesh.materials):
        polygons = [p for p in mesh.polygons if p.material_index == role]
        loops = [i for p in polygons for i in p.loop_indices]
        values = col[loops]
        result['roles'].append({'role': role, 'name': mat.name, 'polygons': len(polygons), 'uv_min': uv[loops].min(0).tolist(), 'uv_max': uv[loops].max(0).tolist(), 'col_min': values.min(0).tolist(), 'col_max': values.max(0).tolist(), 'col_rgb_channel_spread': float(np.max(values[:, :3].max(1) - values[:, :3].min(1))), 'nonwhite_corners': int(np.any(values[:, :3] < .999, axis=1).sum())})
        nodes = []
        for n in mat.node_tree.nodes:
            item = {'name': n.name, 'type': n.bl_idname}
            for key in ['layer_name', 'projection_blend', 'data_type', 'blend_type', 'clamp_factor', 'clamp_result', 'factor_mode']:
                if hasattr(n, key): item[key] = getattr(n, key)
            if n.type == 'TEX_IMAGE' and n.image:
                item.update(image=n.image.name, colorspace=n.image.colorspace_settings.name, path=bpy.path.abspath(n.image.filepath))
            nodes.append(item)
        result['materials'][mat.name] = nodes
    # Pixel-centre UV occupancy is a bake feasibility measurement, not a texture edit.
    size = 512
    coverage = np.zeros((size, size), dtype=np.uint16)
    triangles = [t for t in mesh.loop_triangles if t.material_index == 1]
    for t in triangles:
        tri = uv[list(t.loops)] * size
        lo = np.maximum(0, np.floor(tri.min(0)).astype(int))
        hi = np.minimum(size, np.ceil(tri.max(0)).astype(int))
        if np.any(hi <= lo): continue
        yy, xx = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]]
        a, b, c = tri
        ab, ac = b-a, c-a
        den = ab[0]*ac[1] - ab[1]*ac[0]
        if abs(den) < 1e-10: continue
        dx, dy = xx+.5-a[0], yy+.5-a[1]
        u, v = (dx*ac[1]-dy*ac[0])/den, (ab[0]*dy-ab[1]*dx)/den
        coverage[lo[1]:hi[1], lo[0]:hi[0]] += (u > 1e-7) & (v > 1e-7) & (u+v < 1-1e-7)
    result['trunk_uv_occupancy'] = {'resolution': size, 'triangles': len(triangles), 'occupied_pixels': int((coverage > 0).sum()), 'overlapping_pixels': int((coverage > 1).sum()), 'max_overlap': int(coverage.max())}
    assert not bpy.data.is_dirty
    bpy.ops.wm.open_mainfile(filepath=str(repaired), use_scripts=False, load_ui=False)
    result['repaired_objects'] = [{'name': o.name, 'color_attributes': [a.name for a in o.data.color_attributes], 'uv_layers': [a.name for a in o.data.uv_layers], 'materials': [m.name for m in o.data.materials]} for o in bpy.data.objects if o.type == 'MESH']
    assert not bpy.data.is_dirty and all(sha(Path(path)) == value for path, value in pins.items())
    OUT.write_text(json.dumps(result, indent=2), encoding='utf-8')
    return {'result': 'PINE_MATERIAL_INPUTS_INSPECTED', 'pid': os.getpid(), 'receipt': str(OUT), 'dirty': bpy.data.is_dirty, 'trunk_uv_occupancy': result['trunk_uv_occupancy']}

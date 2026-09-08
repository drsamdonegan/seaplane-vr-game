"""Read-only Blender MCP survey of the existing terrain beneath the saved grove."""
from pathlib import Path
import hashlib, json
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]


def main():
    source = ROOT / 'artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend'
    sha = hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha == 'ce5d3d8bb1fade00d722bfd34b61cc5261be2aaea8084495796ee2fdf3f0423a'
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
    rows, trees = [], []
    for obj in bpy.data.objects:
        if obj.type != 'MESH' or not obj.name.startswith('SM_NAV_') or '_LOD' in obj.name:
            continue
        mesh = obj.data
        mesh.calc_loop_triangles()
        v = np.array([list(obj.matrix_world @ x.co) for x in mesh.vertices])
        faces = [list(t.vertices) for t in mesh.loop_triangles]
        uvs = np.array([list(x.uv) for x in mesh.uv_layers.active.data]) if mesh.uv_layers else None
        rows.append(dict(name=obj.name, vertices=len(v), triangles=len(faces), bounds=[v.min(0).tolist(),v.max(0).tolist()],
                         uv_layers=len(mesh.uv_layers), uv_bounds=[uvs.min(0).tolist(),uvs.max(0).tolist()] if uvs is not None else None,
                         materials=[m.name if m else None for m in mesh.materials]))
        trees.append((obj, BVHTree.FromPolygons(v, faces, all_triangles=True)))
    hits = []
    # Terrain source is Blender metres, native position is X,-Y,Z in centimetres.
    for x in [65, 80, 95]:
        for y in [210, 220, 230, 240, 245]:
            found=[]
            for obj, tree in trees:
                p,n,i,d=tree.ray_cast(Vector((x,y,300)),Vector((0,0,-1)),600)
                if p is not None: found.append(dict(object=obj.name,position=list(p),normal=list(n),triangle=i,distance=d))
            hits.append(dict(native_xy_cm=[x*100,-y*100],hits=sorted(found,key=lambda r:r['distance'])[:3]))
    result=dict(source=str(source),source_sha256=sha,objects=rows,hits=hits,dirty=bpy.data.is_dirty)
    assert hashlib.sha256(source.read_bytes()).hexdigest()==sha
    path=ROOT/'gates/floor-source/terrain-inspection.json'
    assert not path.exists()
    path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    return dict(result='FLOOR_SOURCE_INSPECTED',receipt=str(path),objects=len(rows),hits=hits)

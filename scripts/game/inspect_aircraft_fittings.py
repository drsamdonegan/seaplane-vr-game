"""Blender MCP: inspect existing unpainted aircraft geometry and attachment sites."""
from pathlib import Path
import hashlib,json,os
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]
PARTS=['FloatL','FloatR','FloatStrutL','FloatStrutR','PropHub','Pylon','StrutL1','StrutL2','StrutL3','StrutR1','StrutR2','StrutR3','Windscreen']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def tree(obj):
    obj.data.calc_loop_triangles();return BVHTree.FromPolygons([obj.matrix_world@v.co for v in obj.data.vertices],[tuple(t.vertices) for t in obj.data.loop_triangles],all_triangles=True)
def main():
    source=ROOT/'artifacts/aircraft/exterior-finish-v1/S21_ExteriorFinish.blend';m=json.loads((source.parent/'manifest.json').read_text())
    assert not bpy.data.filepath and not bpy.data.is_dirty and sha(source)==m['files'][source.name]
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);rows=[]
    for name in PARTS:
        o=bpy.data.objects[name];mesh=o.data;assert o.type=='MESH' and not mesh.uv_layers and not o.modifiers
        mesh.calc_loop_triangles();xyz=np.array([list(v.co) for v in mesh.vertices]);adj=[set() for _ in xyz]
        for e in mesh.edges:a,b=e.vertices;adj[a].add(b);adj[b].add(a)
        unseen=set(range(len(xyz)));groups=[]
        while unseen:
            start=min(unseen);unseen.remove(start);group={start};todo=[start]
            while todo:
                for v in adj[todo.pop()]&unseen:unseen.remove(v);group.add(v);todo.append(v)
            ids=sorted(group);groups.append(dict(vertices=ids,bounds=[xyz[ids].min(0).tolist(),xyz[ids].max(0).tolist()]))
        rows.append(dict(name=name,triangles=len(mesh.loop_triangles),vertices=len(xyz),groups=groups,bounds=[xyz.min(0).tolist(),xyz.max(0).tolist()],matrix_world=[list(r) for r in o.matrix_world],materials=[m.name for m in mesh.materials]))
    hull=tree(bpy.data.objects['SM_S21_Exterior_Hull']);mounts={}
    for name in PARTS:
        if name.startswith('Strut'):
            obj=bpy.data.objects[name];origin=obj.matrix_world.translation;upper=Vector((origin.x,origin.y,127.5));target=Vector((origin.x,0,40));hit,normal,index,distance=hull.ray_cast(upper,(target-upper).normalized(),300)
            assert hit is not None;lower=hit-normal*1.0;mounts[name]=dict(upper_world_cm=list(upper),surface_hit_world_cm=list(hit),surface_normal=list(normal),lower_world_cm=list(lower),hull_face=index)
        elif name.startswith('FloatStrut'):
            obj=bpy.data.objects[name];float_obj=bpy.data.objects['Float'+name[-1]];bvh=tree(float_obj);legs=[]
            for sign in [-1,1]:
                cast=Vector((float_obj.location.x+38*sign,float_obj.location.y,30));hit,normal,index,distance=bvh.ray_cast(cast,Vector((0,0,-1)),200);assert hit is not None
                legs.append(dict(upper_world_cm=[float_obj.location.x+55*sign,float_obj.location.y,127.5],surface_hit_world_cm=list(hit),surface_normal=list(normal),lower_world_cm=list(hit-normal*.6),float_face=index))
            mounts[name]=legs
    assert not bpy.data.is_dirty and sha(source)==m['files'][source.name]
    result=dict(result='FITTINGS_SOURCE_INSPECTED',pid=os.getpid(),source=source.relative_to(ROOT).as_posix(),source_sha256=sha(source),parts=rows,mounts=mounts,source_unchanged=True)
    out=ROOT/'gates/aircraft-fittings/source-1/inspection.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n')
    return dict(result=result['result'],parts=len(rows),propeller_islands=next(r for r in rows if r['name']=='PropHub')['groups'],mounts=mounts,pid=os.getpid())

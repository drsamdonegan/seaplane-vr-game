"""Read-only geometry review through Blender MCP; checks actual finite crossings."""
from pathlib import Path
import json,hashlib,math
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT=ROOT/'artifacts/islands/island_02/rock-patch-v004'

def keys(v,f):
    t=np.array(v[f],np.float32)
    order=np.lexsort((t[:,:,2],t[:,:,1],t[:,:,0]),axis=1)
    return np.ascontiguousarray(np.take_along_axis(t,order[:,:,None],axis=1)).view('V36').reshape(-1)

def run():
    source=OUT/'DriftwoodCove_RockPatch.blend'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    a=np.load(OUT/'joined-surface.npz');old=np.load(ROOT/'artifacts/islands/island_02/rock-patch-v003/joined-surface.npz')
    v=a['blender_vertices_m'];f=a['triangles'];ov=old['blender_vertices_m'];of=old['triangles']
    k=keys(v,f);ok=keys(ov,of);old_face=np.isin(k,ok)
    angle=math.radians(99.875);basis=np.array([[-math.sin(angle),-math.cos(angle),0],[math.cos(angle),-math.sin(angle),0],[0,0,1]])
    chart=(ov-[0,-161.16,0])@basis.T
    outside=((chart[of].max(1)<np.array([-11.2,76,12])-.002)|(chart[of].min(1)>np.array([11.2,94,36])+.002)).any(1)
    missing=np.flatnonzero(outside&~np.isin(ok,k))
    vec=[Vector(x) for x in v];tree=BVHTree.FromPolygons(vec,f.tolist(),all_triangles=True)
    pairs=tree.overlap(tree);tested=0;hits=[]
    def crosses(i,j):
        tri=[vec[int(x)] for x in f[j]]
        for index in range(3):
            start=vec[int(f[i,index])];end=vec[int(f[i,(index+1)%3])];direction=end-start
            if direction.length_squared<1e-16:continue
            point=intersect_ray_tri(*tri,direction,start,True)
            if point is not None:
                t=(point-start).dot(direction)/direction.length_squared
                if 1e-5<t<1-1e-5:return True
        return False
    for i,j in pairs:
        if i>=j or (old_face[i] and old_face[j]) or any(x in f[j] for x in f[i]):continue
        tested+=1
        if crosses(i,j) or crosses(j,i):
            hits.append({'faces':[int(i),int(j)],'old_faces':[bool(old_face[i]),bool(old_face[j])],
                'midpoint_m':v[f[[i,j]].ravel()].mean(0).tolist()})
    lengths=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)*.5
    r={'result':'ROCK_PATCH_SOLID_GEOMETRY_REVIEW','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
       'vertices':len(v),'triangles':len(f),'unchanged_triangles':int(old_face.sum()),
       'old_triangles_wholly_outside_clip':int(outside.sum()),'missing_outside_triangles':missing.tolist(),
       'zero_area_triangles':int((lengths<1e-10).sum()),'bvh_pairs':len(pairs),'nonadjacent_new_pairs_tested':tested,
       'proper_segment_intersections':len(hits),'hits':hits,
       'scope':'Finite edge/face crossings involving changed triangles. Shared-vertex neighbours and coplanar containment excluded; not a complete intersection theorem.'}
    (OUT/'geometry-review.json').write_text(json.dumps(r,indent=2)+'\n')
    return {key:value for key,value in r.items() if key!='hits'}

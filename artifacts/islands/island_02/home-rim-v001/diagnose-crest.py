"""Read-only world geometry attribution for the visible narrow crest."""
from pathlib import Path
import bpy,numpy as np,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def main():
 assert not bpy.data.is_dirty
 trees={}
 for key in ['Beach02A','Pier02B','Rear03','East01','West04']:
  d=np.load(H.with_name('home-lagoon-unify-v001')/(key+'-geometry.npz'));v=d['vertices'].copy();v[:,1]+=90.25;trees[key]=BVHTree.FromPolygons(v.tolist(),d['triangles'].tolist(),all_triangles=True)
 d=np.load(H/'ridge-geometry.npz');trees['Ridge']=BVHTree.FromPolygons(d['vertices'].tolist(),d['triangles'].tolist(),all_triangles=True)
 p=Vector((0,120,2.4));f=(Vector((72,174,18))-p).normalized();right=f.cross(Vector((0,0,1))).normalized();up=right.cross(f).normalized();rows=[]
 for x in [1020,1050,1080,1110,1140]:
  for y in [120,150,180,210,240]:
   direction=(f+right*(x/800-1)+up*((1-y/450)*900/1600)).normalized();hits=[]
   for key,tree in trees.items():
    hit,normal,face,dist=tree.ray_cast(p,direction,400)
    if hit is not None:hits.append(dict(key=key,position_m=list(hit),face=face,distance=dist))
   rows.append(dict(pixel=[x,y],hit=min(hits,key=lambda h:h['distance']) if hits else None))
 (H/'crest-attribution.json').write_text(json.dumps(rows,indent=2));return dict(result='READ_ONLY_CREST_PIXEL_RAYS',rays=rows)

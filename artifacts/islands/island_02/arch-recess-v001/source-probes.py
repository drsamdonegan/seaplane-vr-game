"""Paired saved-source complex surface probes for native collision comparison."""
from pathlib import Path
import bpy,numpy as np,json,runpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;S=runpy.run_path(str(H/'source.py'))
def run():
 assert not bpy.data.is_dirty and S['sha'](H/'DriftwoodCove_ArchRecess01.blend')==S['read'](H/'source-manifest.json')['sha256']
 d=np.load(H.with_name('shoreline-form-v001')/'terrain-before.npz');f=d['faces'];old=np.load(H.with_name('shoreline-form-v001')/'proposal.npz')['vertices'];new=np.load(H.with_name('coast-substrate-v001')/'corner-proposal.npz')['vertices']
 trees=[BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True) for v in (old,new)];rows=[]
 for y in range(82,109,2):
  for z in (-2.,-4.,-6.):
   for side in (-1,1):
    start=[0.,float(y),z];end=[float(side*60),float(y),z];hits=[]
    for tree in trees:
     co,n,i,distance=tree.ray_cast(Vector((0,-y,z)),Vector((side,0,0)),60)
     hits.append(None if co is None else dict(position_m=[co.x,-co.y,co.z],face=i,distance_m=distance))
    if all(hits) and abs(hits[0]['distance_m']-hits[1]['distance_m'])>.0001:rows.append(dict(start=start,end=end,before=hits[0],after=hits[1]))
 assert rows and all(r['after']['distance_m']>=r['before']['distance_m']-.0001 for r in rows)
 result=dict(result='ARCH_RECESS_SOURCE_PROBES',rays=rows,count=len(rows),all_changed_outward_rays_gain_clearance=True,maximum_gain_m=max(r['after']['distance_m']-r['before']['distance_m'] for r in rows),source_clean=not bpy.data.is_dirty);S['write']('source-probes.json',result);return {k:v for k,v in result.items() if k!='rays'}

"""Carry existing ridge vegetation with its supporting surface deformation."""
from pathlib import Path
import bpy,numpy as np,json,gzip
from mathutils import Vector,Quaternion
from mathutils.geometry import barycentric_transform
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def main():
 assert not bpy.data.is_dirty
 old=np.load(H/'ridge-source.npz');new=np.load(H/'ridge-geometry.npz');v=new['vertices'];base=new['base_vertices'];f=new['triangles']
 ot=BVHTree.FromPolygons(old['vertices'].tolist(),old['triangles'].tolist(),all_triangles=True);bt=BVHTree.FromPolygons(base.tolist(),f.tolist(),all_triangles=True);nt=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
 world=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));rows=[];examined=0;errors=[]
 for ap,a in world['actors'].items():
  if a.get('hidden'):continue
  for cp,c in a['components'].items():
   if not c.get('instance_count') or not c.get('visible') or c.get('hidden_in_game'):continue
   t=c['world_transform'];q=Quaternion((t[6],t[3],t[4],t[5]));s=Vector(t[7:])
   for i,pose in enumerate(c['instance_local_transforms']):
    native=q@Vector([pose[k]*s[k] for k in range(3)])+Vector(t[:3]);p=Vector((native.x/100,-native.y/100,native.z/100))
    if not (8<p.x<172 and 153<p.y<320 and 33<p.z<58):continue
    hit=ot.ray_cast(p+Vector((0,0,3)),Vector((0,0,-1)),6)[0]
    if hit is None or abs(hit.z-p.z)>.8:continue
    near,_,face,distance=bt.find_nearest(hit);assert near is not None and distance<.002;ids=f[face]
    moved=barycentric_transform(near,*[Vector(x) for x in base[ids]],*[Vector(x) for x in v[ids]]);target=p+(moved-near);examined+=1
    if (target-p).length<.0001:continue
    # A long vertical ray can land on a different overhanging ledge above the
    # original support. Follow the same surface point and preserve its root offset.
    check,normal,_,error=nt.find_nearest(moved);assert check is not None and error<.001
    gap=p.z-hit.z;assert ((target-check)-(p-near)).length<.001
    local=q.inverted()@(Vector((target.x*100,-target.y*100,target.z*100))-Vector(t[:3]));updated=list(pose);updated[:3]=[local[k]/s[k] for k in range(3)]
    rows.append(dict(actor=ap,label=a['label'],component=cp,index=i,old_local=pose,new_local=updated,old_world_m=list(p),new_world_m=list(target),old_support_gap_m=gap,new_support_gap_m=target.z-check.z,support_cm=[check.x*100,-check.y*100,check.z*100],support_normal_native=[normal.x,-normal.y,normal.z],maximum_shift_m=(target-p).length))
 result=dict(result='RIDGE_VEGETATION_REANCHORED_IN_SOURCE',examined=examined,changed=len(rows),maximum_shift_m=max([r['maximum_shift_m'] for r in rows]+[0]),rotation_scale_exact=True,rows=rows);(H/'root-adjustments.json').write_text(json.dumps(result,indent=2));return {k:v for k,v in result.items() if k!='rows'}

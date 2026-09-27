"""Translate only plants whose original supporting surface moved with the crest."""
from pathlib import Path
import bpy,numpy as np,json,gzip,runpy
from mathutils import Vector,Quaternion
from mathutils.geometry import barycentric_transform
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def main():
 assert not bpy.data.is_dirty;F=runpy.run_path(str(H/'field.py'));trees={};world=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()))
 for key in ['Pier','East','Plateau']:
  d=np.load(H/(key+'-geometry.npz'));b=d['base_vertices'];v=d['vertices'];f=d['triangles'];trees[key]=(b,v,f,BVHTree.FromPolygons(b.tolist(),f.tolist(),all_triangles=True),BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True))
 rows=[];unmatched=[];examined=0
 for ap,a in world['actors'].items():
  if a.get('hidden'):continue
  for cp,c in a['components'].items():
   if not c.get('instance_count') or not c.get('visible') or c.get('hidden_in_game'):continue
   t=c['world_transform'];q=Quaternion((t[6],t[3],t[4],t[5]));s=Vector(t[7:])
   for i,pose in enumerate(c['instance_local_transforms']):
    native=q@Vector([pose[k]*s[k] for k in range(3)])+Vector(t[:3]);p=Vector((native.x/100,-native.y/100,native.z/100))
    if p.z<31 or p.z>70 or F['weight'](np.array([p]))[0]==0:continue
    examined+=1;hits=[]
    for key,(b,v,f,old,new) in trees.items():
     hit,normal,face,distance=old.ray_cast(p+Vector((0,0,3)),Vector((0,0,-1)),6)
     if hit is not None:hits.append((abs(hit.z-p.z),key,hit,face))
    hits.sort(key=lambda h:h[0]);method='vertical_original_support'
    if (not hits or hits[0][0]>.8) and a['label'].startswith('HomeArt_LedgePlants_'):
     # Fresh nearest-surface inspection attributes these offset ledge plants
     # to the East wall at .482m/.612m, inside the same .8m attachment tolerance.
     hits=[];method='inspected_ledge_attachment'
     for key,(b,v,f,old,new) in trees.items():
      hit,normal,face,distance=old.find_nearest(p)
      if hit is not None:hits.append((distance,key,hit,face))
     hits.sort(key=lambda h:h[0])
    if not hits or hits[0][0]>.8:
     unmatched.append(dict(label=a['label'],index=i,position_m=list(p),nearest_gap_m=hits[0][0] if hits else None));continue
    gap,key,hit,face=hits[0];b,v,f,old,new=trees[key];ids=f[face];moved=barycentric_transform(hit,*[Vector(x) for x in b[ids]],*[Vector(x) for x in v[ids]]);target=p+moved-hit
    if (target-p).length<.0001:continue
    check,normal,_,error=new.find_nearest(moved);assert check is not None and error<.001;assert ((target-check)-(p-hit)).length<.001
    local=q.inverted()@(Vector((target.x*100,-target.y*100,target.z*100))-Vector(t[:3]));updated=list(pose);updated[:3]=[local[k]/s[k] for k in range(3)]
    rows.append(dict(actor=ap,label=a['label'],component=cp,index=i,key=key,method=method,old_local=pose,new_local=updated,old_world_m=list(p),new_world_m=list(target),old_support_gap_m=p.z-hit.z,new_support_gap_m=target.z-check.z,support_cm=[check.x*100,-check.y*100,check.z*100],support_normal_native=[normal.x,-normal.y,normal.z],maximum_shift_m=(target-p).length))
 result=dict(result='CREST_PLANTS_FOLLOW_ORIGINAL_SUPPORT',examined=examined,changed=len(rows),unmatched=unmatched,maximum_shift_m=max([r['maximum_shift_m'] for r in rows]+[0]),rotation_scale_exact=True,rows=rows);(H/'root-adjustments.json').write_text(json.dumps(result,indent=2));return {k:v for k,v in result.items() if k!='rows'}

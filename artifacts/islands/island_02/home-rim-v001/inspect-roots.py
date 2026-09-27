from pathlib import Path
import bpy,numpy as np,json,gzip
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def main():
 assert not bpy.data.is_dirty
 data=[np.load(H/p) for p in ['ridge-source.npz','ridge-geometry.npz']];trees=[BVHTree.FromPolygons(d['vertices'].tolist(),d['triangles'].tolist(),all_triangles=True) for d in data];w=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));affected=[];examined=0
 for ap,a in w['actors'].items():
  if a.get('hidden'):continue
  for cp,c in a['components'].items():
   if not c.get('instance_count') or not c.get('visible') or c.get('hidden_in_game'):continue
   t=c['world_transform'];q=Quaternion((t[6],t[3],t[4],t[5]));s=Vector(t[7:])
   for i,pose in enumerate(c['instance_local_transforms']):
    p=q@Vector([pose[k]*s[k] for k in range(3)])+Vector(t[:3]);p=Vector((p.x/100,-p.y/100,p.z/100))
    if not (8<p.x<172 and 153<p.y<320 and 33<p.z<58):continue
    start=p+Vector((0,0,3));old=trees[0].ray_cast(start,Vector((0,0,-1)),6)[0]
    if old is None or abs(old.z-p.z)>.8:continue
    new=trees[1].ray_cast(start,Vector((0,0,-1)),6)[0];examined+=1
    if new is None or abs(new.z-old.z)>.0002:affected.append(dict(actor=ap,label=a['label'],component=cp,index=i,old_local=pose,old_world_m=list(p),old_surface_m=list(old),new_surface_m=list(new) if new else None,delta_z_cm=(new.z-old.z)*100 if new else None))
 result=dict(result='RIDGE_ROOT_SUPPORT_COMPARISON',roots_supported_by_old_ridge=examined,changed_supports=affected);(H/'root-support.json').write_text(json.dumps(result,indent=2));return dict(result=result['result'],examined=examined,changed=len(affected),missing=sum(r['new_surface_m'] is None for r in affected),maximum_delta_cm=max([abs(r['delta_z_cm']) for r in affected if r['delta_z_cm'] is not None]+[0]))

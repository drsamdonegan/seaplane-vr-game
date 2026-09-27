from pathlib import Path
import bpy,numpy as np,json,gzip
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('home-rim-joins-v001')
def main():
 assert not bpy.data.is_dirty
 def tree(files):
  v=[];f=[]
  for path in files:
   d=np.load(path);f.extend((d['triangles']+len(v)).tolist());v.extend(d['vertices'].tolist())
  return BVHTree.FromPolygons(v,f,all_triangles=True)
 old=tree([P/'Plateau-final-source.npz',P/'Coast-final-source.npz']);new=tree([H/'upper-geometry17.npz',H/'coast-geometry17.npz']);world=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));rows=[];tested=0
 for ap,a in world['actors'].items():
  for cp,c in a['components'].items():
   if not c.get('observable_render_eligible') or not any('HomeRoot' in m for m in c.get('materials',[]) if m):continue
   for index,tr in enumerate(c['instance_local_transforms']):
    p=np.array(tr[:3])*.01;p[1]*=-1;changes=[]
    for dx,dy in [(0,0),(.5,0),(-.5,0),(0,.5),(0,-.5)]:
     start=Vector((p[0]+dx,p[1]+dy,p[2]+.8));hit,n,face,dist=old.ray_cast(start,Vector((0,0,-1)),3)
     if hit is None:continue
     tested+=1;h2,n2,f2,d2=new.ray_cast(start,Vector((0,0,-1)),8)
     if h2 is None or abs(h2.z-hit.z)>.10:changes.append(dict(offset=[dx,dy],old_height_m=hit.z,new_height_m=None if h2 is None else h2.z))
    if changes:rows.append(dict(actor=ap,component=cp,label=a['label'],instance=index,transform=tr,changes=changes))
 result=dict(result='ROOT_SUPPORT_CHANGES_REQUIRE_VISUAL_REVIEW',support_rays=tested,affected_roots=len(rows),rows=rows);(H/'root-support17.json').write_text(json.dumps(result,indent=2));return dict(result=result['result'],support_rays=tested,affected_roots=len(rows))

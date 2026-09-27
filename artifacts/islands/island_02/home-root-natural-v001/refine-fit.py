"""Fit difficult sloped roots using the existing smooth width/depth controls."""
from pathlib import Path
import bpy,os,json,gzip,hashlib,math,time,runpy,shutil
import numpy as np
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main():
 C=read(H/'config.json');assert os.getpid()==C['owner_pid'] and not bpy.data.is_dirty
 D=read(H/'fit-inputs.json');P=read(H/'fit-proposal.json');assert not (H/'fit-proposal-v001.json').exists();shutil.copyfile(H/'fit-proposal.json',H/'fit-proposal-v001.json')
 F=runpy.run_path(str(H/'fit-roots.py'));raw=F['raw'];start=time.monotonic();vs=[];fs=[]
 for row in D['terrain']:
  for s in raw(H/row['file'])['sections']:
   f=np.asarray(s['triangles']).reshape(-1,3);fs.extend((f+len(vs)).tolist());vs.extend((np.asarray(s['vertices_world_cm'])/100).tolist())
 tree=BVHTree.FromPolygons(vs,fs,all_triangles=True);cache={}
 for row in D['roots']:
  data=raw(H/row['file']);p,_=F['samples'](data,C['ground_uv_rects']);v=np.concatenate([np.asarray(s['vertices']) for l in data['lods'] for s in l['sections']]);v=v[v[:,2]<65];cache[row['group']]=(p,F['weight'](p[:,2]),v,F['weight'](v[:,2]))
 refined=0
 for row in P['rows']:
  if not row['reason']:continue
  gi=row['group'];item=D['groups'][gi]['instances'][row['instance']];p,w,v,vw=cache[gi];q=item['rotation'];rot=np.array(Quaternion((q[3],q[0],q[1],q[2])).to_matrix());matrix=rot@np.diag(item['scale']);sz=item['scale'][2];z0=item['position'][2]/100+.8;choices=[]
  for width in [1.,.95,.9,.85,.8,.75,.7,.65]:
   shifted=p.copy();shifted[:,:2]*=(1+(width-1)*w[:,None]);world=(shifted@matrix.T+item['position'])/100;heights=[]
   for point in world:
    hit,normal,face,travel=tree.ray_cast(Vector((point[0],point[1],z0)),Vector((0,0,-1)),5.);heights.append(float('nan') if hit is None else hit.z*100)
   heights=np.asarray(heights)
   if not np.isfinite(heights).all():continue
   depth=max(0,math.ceil(float(np.max((world[:,2]*100-heights+C['bury_cm'])/(w*sz)))*2)/2)
   delta=np.column_stack((v[:,:2]*(width-1)*vw[:,None],-depth*vw));world_delta=delta@matrix.T;maximum=float(np.linalg.norm(world_delta,axis=1).max())
   if maximum+2>row['original_bound_cm']:continue
   residual=world[:,2]*100-depth*w*sz-heights;assert float(residual.max())<=-C['bury_cm']+1e-5
   choices.append(dict(width=width,depth=depth,maximum=maximum,score=float(np.mean(np.square(np.linalg.norm(world_delta,axis=1)))),residual=float(residual.max())))
  if choices:
   choice=min(choices,key=lambda x:x['score']);row.update(depth_local_cm=choice['depth'],width_delta=choice['width']-1,max_world_displacement_cm=choice['maximum'],missing_samples=0,reason=None,maximum_scanned_soil_above_ground_cm=choice['residual'],refined=True);refined+=1
 P['unresolved']=[dict(group=r['group'],instance=r['instance'],reason=r['reason']) for r in P['rows'] if r['reason']]
 P['changed']=sum(not r['reason'] and (r['depth_local_cm']>0 or r['width_delta']!=0) for r in P['rows']);P['unchanged']=len(P['rows'])-P['changed']-len(P['unresolved']);P['refinement']=dict(refined=refined,width_range=[.65,1],displacement_margin_cm=2,elapsed=time.monotonic()-start)
 (H/'fit-proposal.json').write_text(json.dumps(P,indent=2));return dict(result='ROOT_FIT_REFINED_WITHIN_EXISTING_BOUNDS',changed=P['changed'],unresolved=len(P['unresolved']),**P['refinement'])

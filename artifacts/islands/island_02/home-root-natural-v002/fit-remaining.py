"""Read-only Blender BVH search over current home supports for remaining roots."""
from pathlib import Path
import bpy,os,json,gzip,hashlib,math,time,runpy
import numpy as np
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('home-root-natural-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def raw(p):return json.loads(gzip.decompress(p.read_bytes()))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 C=read(H/'config.json');assert os.getpid()==C['owner_pid'] and not bpy.data.is_dirty
 D=read(H/'fit-inputs.json');proposal=read(P/'fit-proposal.json');assert not (H/'fit-proposal.json').exists()
 F=runpy.run_path(str(P/'fit-roots.py'));start=time.monotonic();vs=[];fs=[];face_labels=[]
 for row in D['terrain']:
  assert sha(H/row['file'])==row['sha256']
  for section in raw(H/row['file'])['sections']:
   f=np.asarray(section['triangles']).reshape(-1,3);fs.extend((f+len(vs)).tolist());vs.extend((np.asarray(section['vertices_world_cm'])/100).tolist());face_labels.extend([row['label']]*len(f))
 tree=BVHTree.FromPolygons(vs,fs,all_triangles=True);cache={}
 for row in D['roots']:
  assert sha(H/row['file'])==row['sha256'];data=raw(H/row['file']);p,_=F['samples'](data,C['ground_uv_rects']);v=np.concatenate([np.asarray(s['vertices']) for l in data['lods'] for s in l['sections']]);v=v[v[:,2]<C['cut_cm']];cache[row['group']]=(p,F['weight'](p[:,2]),v,F['weight'](v[:,2]))
 changed=[];remaining=[];bounds={};attempts=[]
 for row in proposal['rows']:
  if not row['reason']:continue
  gi=row['group'];item=D['groups'][gi]['instances'][row['instance']];p,w,v,vw=cache[gi];q=item['rotation'];rot=np.asarray(Quaternion((q[3],q[0],q[1],q[2])).to_matrix());matrix=rot@np.diag(item['scale']);sz=item['scale'][2];z0=item['position'][2]/100+.8;choices=[];best_missing=len(p);minimum_depth=float('inf')
  for width in C['width_choices']:
   shifted=p.copy();shifted[:,:2]*=(1+(width-1)*w[:,None]);world=(shifted@matrix.T+item['position'])/100;heights=[];labels=set()
   for point in world:
    hit,normal,face,travel=tree.ray_cast(Vector((point[0],point[1],z0)),Vector((0,0,-1)),C['support_ray_m']);heights.append(float('nan') if hit is None else hit.z*100)
    if hit is not None:labels.add(face_labels[face])
   heights=np.asarray(heights);missing=int((~np.isfinite(heights)).sum());best_missing=min(best_missing,missing)
   if missing:continue
   depth=max(0,math.ceil(float(np.max((world[:,2]*100-heights+C['bury_cm'])/(w*sz)))*2)/2);minimum_depth=min(minimum_depth,depth)
   if depth>C['max_local_depth_cm']:continue
   delta=np.column_stack((v[:,:2]*(width-1)*vw[:,None],-depth*vw));world_delta=delta@matrix.T;maximum=float(np.linalg.norm(world_delta,axis=1).max());residual=world[:,2]*100-depth*w*sz-heights;assert float(residual.max())<=-C['bury_cm']+1e-5
   choices.append(dict(width=width,depth=depth,maximum=maximum,score=float(np.mean(np.square(np.linalg.norm(world_delta,axis=1)))),residual=float(residual.max()),supports=sorted(labels)))
  if choices:
   choice=min(choices,key=lambda x:x['score']);row.update(depth_local_cm=choice['depth'],width_delta=choice['width']-1,max_world_displacement_cm=choice['maximum'],missing_samples=0,reason=None,maximum_scanned_soil_above_ground_cm=choice['residual'],h214_fit=True,supports=choice['supports']);changed.append(dict(group=gi,instance=row['instance'],**choice));material=D['groups'][gi]['materials'][0];bounds[material]=max(bounds.get(material,0),math.ceil((choice['maximum']+C['bound_margin_cm'])/5)*5,row['original_bound_cm'])
  else:
   remaining.append(dict(group=gi,instance=row['instance'],reason='incomplete current terrain footprint' if best_missing else 'low root shape would stretch beyond the authored limit',missing_samples=best_missing,minimum_depth_local_cm=minimum_depth if math.isfinite(minimum_depth) else None))
  attempts.append(dict(group=gi,instance=row['instance'],candidates=len(choices),best_missing=best_missing))
  (H/'fit-progress.json').write_text(json.dumps(dict(attempts=len(attempts),new_fits=len(changed),remaining=len(remaining),elapsed=time.monotonic()-start)))
 proposal.update(changed=sum(not r['reason'] and (r['depth_local_cm'] or r['width_delta'])!=0 for r in proposal['rows']),unresolved=[dict(group=r['group'],instance=r['instance'],reason=r['reason']) for r in proposal['rows'] if r['reason']],h214=dict(new_fits=changed,remaining=remaining,material_bounds_cm=bounds,attempts=attempts,parameters=C,elapsed=time.monotonic()-start),geometry=proposal['geometry'],grounds=D['terrain'],source_saved=False)
 (H/'fit-proposal.json').write_text(json.dumps(proposal,indent=2));return dict(result='REMAINING_ROOT_FIT_COMPUTED',new_fits=len(changed),total_fits=proposal['changed'],remaining=len(remaining),material_bounds_cm=bounds,elapsed=time.monotonic()-start)

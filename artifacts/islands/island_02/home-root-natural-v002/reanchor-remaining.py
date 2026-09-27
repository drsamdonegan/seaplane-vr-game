"""Search actual nearby ledges for unsupported roots; retain tree count/yaw/scale."""
from pathlib import Path
import bpy,os,json,gzip,hashlib,math,time,runpy,shutil
import numpy as np
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('home-root-natural-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def raw(p):return json.loads(gzip.decompress(p.read_bytes()))
def main(outer=False,crest=False):
 C=read(H/'config.json');assert os.getpid()==C['owner_pid'] and not bpy.data.is_dirty
 D=read(H/'fit-inputs.json');proposal=read(H/'fit-proposal.json');backup=H/('fit-proposal-edge.json' if crest else ('fit-proposal-nearby.json' if outer else 'fit-proposal-fixed.json'));assert not backup.exists();shutil.copyfile(H/'fit-proposal.json',backup)
 radii=C['reanchor_crest_radii_cm'] if crest else (C['reanchor_outer_radii_cm'] if outer else C['reanchor_radii_cm']);limit=C['reanchor_crest_max_translation_cm'] if crest else (C['reanchor_outer_max_translation_cm'] if outer else C['reanchor_max_translation_cm']);max_z=C['reanchor_crest_max_vertical_cm'] if crest else 300;ray_top=max_z+100
 F=runpy.run_path(str(P/'fit-roots.py'));start=time.monotonic();vs=[];fs=[];labels=[]
 for row in D['terrain']:
  for section in raw(H/row['file'])['sections']:
   f=np.asarray(section['triangles']).reshape(-1,3);fs.extend((f+len(vs)).tolist());vs.extend((np.asarray(section['vertices_world_cm'])/100).tolist());labels.extend([row['label']]*len(f))
 tree=BVHTree.FromPolygons(vs,fs,all_triangles=True);cache={};moved=[];remaining=[]
 for row in D['roots']:
  data=raw(H/row['file']);p,_=F['samples'](data,C['ground_uv_rects']);v=np.concatenate([np.asarray(s['vertices']) for l in data['lods'] for s in l['sections']]);v=v[v[:,2]<C['cut_cm']];cache[row['group']]=(p,F['weight'](p[:,2]),v,F['weight'](v[:,2]))
 for row in proposal['rows']:
  if not row['reason']:continue
  gi=row['group'];item=D['groups'][gi]['instances'][row['instance']];p,w,v,vw=cache[gi];q=item['rotation'];matrix=np.asarray(Quaternion((q[3],q[0],q[1],q[2])).to_matrix())@np.diag(item['scale']);old=np.asarray(item['position']);sz=item['scale'][2];coarse=np.linspace(0,len(p)-1,min(48,len(p)),dtype=int);choices=[]
  for radius in radii:
   for angle in ([0] if radius==0 else np.arange(16)*math.tau/16):
    xy=old[:2]+radius*np.array([math.cos(angle),math.sin(angle)]);hit,normal,face,travel=tree.ray_cast(Vector((xy[0]/100,xy[1]/100,(old[2]+ray_top)/100)),Vector((0,0,-1)),ray_top*2/100)
    if hit is None or abs(normal.z)<C['reanchor_min_normal_z']:continue
    pos=np.array([xy[0],xy[1],hit.z*100]);translation=pos-old;distance=float(np.linalg.norm(translation))
    if distance>limit or abs(translation[2])>max_z:continue
    for width in [1.,.85,.65]:
     shifted=p.copy();shifted[:,:2]*=(1+(width-1)*w[:,None]);world=shifted@matrix.T+pos;z0=(pos[2]+80)/100
     def heights_at(indices):
      heights=[];support=set()
      for idx in indices:
       point=world[idx];h,n,f,t=tree.ray_cast(Vector((point[0]/100,point[1]/100,z0)),Vector((0,0,-1)),C['support_ray_m'])
       if h is None:return None,None
       heights.append(h.z*100);support.add(labels[f])
      return np.asarray(heights),support
     heights,_=heights_at(coarse)
     if heights is None:continue
     estimate=max(0,float(np.max((world[coarse,2]-heights+C['bury_cm'])/(w[coarse]*sz))))
     if estimate>C['max_local_depth_cm']:continue
     heights,support=heights_at(range(len(p)))
     if heights is None:continue
     depth=max(0,math.ceil(float(np.max((world[:,2]-heights+C['bury_cm'])/(w*sz)))*2)/2)
     if depth>C['max_local_depth_cm']:continue
     delta=np.column_stack((v[:,:2]*(width-1)*vw[:,None],-depth*vw));delta_world=delta@matrix.T;maximum=float(np.linalg.norm(delta_world,axis=1).max());residual=world[:,2]-depth*w*sz-heights;assert float(residual.max())<=-C['bury_cm']+1e-5
     score=distance**2+float(np.mean(np.square(np.linalg.norm(delta_world,axis=1))));choices.append(dict(width=width,depth=depth,maximum=maximum,score=score,residual=float(residual.max()),supports=sorted(support),position_cm=pos.tolist(),translation_cm=translation.tolist(),translation_length_cm=distance,centre_normal_z=abs(normal.z)))
  if choices:
   choice=min(choices,key=lambda x:x['score']);row.update(depth_local_cm=choice['depth'],width_delta=choice['width']-1,max_world_displacement_cm=choice['maximum'],missing_samples=0,reason=None,maximum_scanned_soil_above_ground_cm=choice['residual'],h214_fit=True,supports=choice['supports'],position_cm=choice['position_cm'],original_position_cm=old.tolist(),translation_cm=choice['translation_cm']);moved.append(dict(group=gi,instance=row['instance'],**choice));material=D['groups'][gi]['materials'][0];bounds=proposal['h214']['material_bounds_cm'];bounds[material]=max(bounds.get(material,0),math.ceil((choice['maximum']+C['bound_margin_cm'])/5)*5,row['original_bound_cm'])
  else:remaining.append(dict(group=gi,instance=row['instance'],reason='no complete nearby ledge within current placement/shape limits'))
  (H/'reanchor-progress.json').write_text(json.dumps(dict(moved=len(moved),remaining=len(remaining),elapsed=time.monotonic()-start)))
 proposal.update(changed=sum(not r['reason'] and (r['depth_local_cm'] or r['width_delta'])!=0 for r in proposal['rows']),unresolved=[dict(group=r['group'],instance=r['instance'],reason=r['reason']) for r in proposal['rows'] if r['reason']])
 proposal['h214'].setdefault('reanchored',[]).extend(moved);proposal['h214']['remaining_after_reanchor']=remaining;proposal['h214']['reanchor_elapsed']=proposal['h214'].get('reanchor_elapsed',0)+time.monotonic()-start;proposal['h214']['outer_ledge_search']=outer;proposal['h214']['crest_ledge_search']=crest;proposal['h214']['parameters']=C
 (H/'fit-proposal.json').write_text(json.dumps(proposal,indent=2));return dict(result='NEARBY_ROOT_LEDGES_FITTED',moved=len(moved),total_fits=proposal['changed'],remaining=len(remaining),maximum_translation_cm=max((r['translation_length_cm'] for r in moved),default=0),elapsed=time.monotonic()-start)
def main_larger():return main(True)
def main_crest():return main(True,True)

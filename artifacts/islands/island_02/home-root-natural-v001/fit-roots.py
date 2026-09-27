"""Blender BVH fit of scanned soil skirts to the freshly inspected home terrain."""
from pathlib import Path
import bpy,os,json,gzip,hashlib,math,time
import numpy as np
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def raw(p):return json.loads(gzip.decompress(p.read_bytes()))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def weight(z):
 t=np.clip((z-3)/62,0,1);return 1-t*t*(3-2*t)
def samples(record,rects):
 allpoints=[];counts=[]
 for lod in record['lods']:
  if lod['lod']==3:continue # identical retained middle level, checked separately later
  for section in lod['sections']:
   v=np.asarray(section['vertices']);f=np.asarray(section['triangles']).reshape(-1,3);uv=np.asarray(section['uvs']);q=uv[f].mean(1);mask=np.zeros(len(f),bool)
   for a,b,c,d in rects:mask|=(q[:,0]>=a)&(q[:,0]<=c)&(q[:,1]>=b)&(q[:,1]<=d)
   mask&=(v[f,2].max(1)<45);chosen=f[mask];assert len(chosen)>20,(record['group'],lod['lod'],len(chosen))
   allpoints.extend([v[np.unique(chosen)],v[chosen].mean(1),v[chosen[:,[0,1]]].mean(1),v[chosen[:,[1,2]]].mean(1),v[chosen[:,[2,0]]].mean(1)])
   counts.append(dict(lod=lod['lod'],triangles=len(chosen),maximum_z_cm=float(v[chosen,2].max())))
 return np.unique(np.round(np.concatenate(allpoints),5),axis=0),counts
def main():
 C=read(H/'config.json');assert os.getpid()==C['owner_pid'];assert not bpy.data.filepath and not bpy.data.is_dirty
 D=read(H/'fit-inputs.json');start=time.monotonic();vs=[];fs=[];grounds=[]
 for row in D['terrain']:
  assert sha(H/row['file'])==row['sha256'];d=raw(H/row['file']);localv=[];localf=[]
  for s in d['sections']:
   p=np.asarray(s['vertices_world_cm'],float)/100;f=np.asarray(s['triangles']).reshape(-1,3);localf.extend((f+len(localv)).tolist());localv.extend(p.tolist())
  fs.extend((np.asarray(localf)+len(vs)).tolist());vs.extend(localv);grounds.append(dict(row,vertices=len(localv),triangles=len(localf)))
 tree=BVHTree.FromPolygons(vs,fs,all_triangles=True);cache={};geometry=[]
 for row in D['roots']:
  assert sha(H/row['file'])==row['sha256'];p,stats=samples(raw(H/row['file']),C['ground_uv_rects']);cache[row['group']]=p;geometry.append(dict(group=row['group'],samples=len(p),selected_ground_charts=stats,max_wpo_cm=row['max_wpo_cm']))
 rows=[];changed=0;unresolved=[];contacts={(r['group'],r['instance']):r['hit'] for r in D['contacts']}
 for gi,g in enumerate(D['groups']):
  p=cache[gi];w=weight(p[:,2]);assert w.min()>.2;bound=D['roots'][gi]['max_wpo_cm']
  for item in g['instances']:
   idx=item['index'];q=item['rotation'];assert abs(q[0])+abs(q[1])<1e-10
   rot=np.array(Quaternion((q[3],q[0],q[1],q[2])).to_matrix());matrix=rot@np.diag(item['scale']);world=(p@matrix.T+item['position'])/100;z0=item['position'][2]/100+.8;heights=[];missing=0
   for point in world:
    hit,normal,face,travel=tree.ray_cast(Vector((point[0],point[1],z0)),Vector((0,0,-1)),5.)
    if hit is None:heights.append(float('nan'));missing+=1
    else:heights.append(hit.z*100)
   heights=np.asarray(heights);valid=np.isfinite(heights);sz=item['scale'][2]
   needed=float(np.max((world[valid,2]*100-heights[valid]+C['bury_cm'])/(w[valid]*sz))) if valid.any() else 0
   depth=max(0,math.ceil(needed*2)/2);reason=None
   if missing:reason='some skirt samples lack a nearby supporting surface'
   elif depth*sz+10>bound:reason='required fit exceeds current material displacement bound'
   elif not contacts[(gi,idx)]['blocking_hit']:reason='centre support requires separate inspection'
   row=dict(group=gi,instance=idx,depth_local_cm=0. if reason else depth,width_delta=0.,required_depth_local_cm=depth,missing_samples=missing,max_world_displacement_cm=depth*sz,original_bound_cm=bound,reason=reason)
   if reason:unresolved.append(dict(group=gi,instance=idx,reason=reason,required_depth_local_cm=depth))
   elif depth>0:
    changed+=1;residual=world[:,2]*100-depth*w*sz-heights;assert float(residual.max())<=-C['bury_cm']+1e-5;row['maximum_scanned_soil_above_ground_cm']=float(residual.max())
   rows.append(row)
  (H/'fit-progress.json').write_text(json.dumps(dict(groups_finished=gi+1,changed=changed,unresolved=len(unresolved),elapsed=time.monotonic()-start)))
 result=dict(result='CURRENT_HOME_ROOT_FIT_COMPUTED',changed=changed,unchanged=len(rows)-changed-len(unresolved),unresolved=unresolved,rows=rows,geometry=geometry,grounds=grounds,parameters=C,elapsed=time.monotonic()-start,source_saved=False)
 (H/'fit-proposal.json').write_text(json.dumps(result,indent=2));return {k:result[k] for k in ['result','changed','unchanged','elapsed']}|dict(unresolved=len(unresolved))

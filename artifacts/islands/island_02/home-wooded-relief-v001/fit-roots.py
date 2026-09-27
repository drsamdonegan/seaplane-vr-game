"""Blender MCP: fit changed tree bases to measured revised terrain within current bounds."""
from pathlib import Path
import bpy,numpy as np,json,gzip,hashlib,os,math,time
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def weight(z):t=np.clip((z-3)/62,0,1);return 1-t*t*(3-2*t)
def main():
 assert os.getpid()==read(H/'blender-owner.json')['pid'] and not bpy.data.is_dirty;start=time.monotonic();inputs=read(H/'root-inputs.json');plan=read(H/'dressing-proposal.json');assert sha(H/'dressing-proposal.json')==inputs['proposal_sha256'];d=np.load(H/'geometry02.npz');v=d['vertices'].copy();v[:,1]*=-1;bvh=BVHTree.FromPolygons(v.tolist(),d['triangles'].tolist(),all_triangles=True);rects=read(H.with_name('home-root-natural-v001')/'config.json')['ground_uv_rects'];cache={};meshproof={}
 for key,row in inputs['meshes'].items():
  assert sha(H/row['file'])==row['sha256'] and sha(Path(row['mesh_file']))==row['mesh_sha256'] and sha(Path(row['material_file']))==row['material_sha256'];data=json.loads(gzip.decompress((H/row['file']).read_bytes()));points=[];boundpoints=[];counts=[]
  for lod in data['lods']:
   for section in lod['sections']:
    q=np.array(section['vertices']);f=np.array(section['triangles']).reshape(-1,3);uv=np.array(section['uvs']);uq=uv[f].mean(1);mask=np.zeros(len(f),bool)
    for x0,y0,x1,y1 in rects:mask|=(uq[:,0]>=x0)&(uq[:,0]<=x1)&(uq[:,1]>=y0)&(uq[:,1]<=y1)
    mask&=q[f,2].max(1)<45;chosen=f[mask];assert len(chosen)>0;counts.append(dict(lod=lod['lod'],triangles=len(chosen)));points.extend([q[np.unique(chosen)],q[chosen].mean(1),q[chosen[:,[0,1]]].mean(1),q[chosen[:,[1,2]]].mean(1),q[chosen[:,[2,0]]].mean(1)]);boundpoints.append(q[q[:,2]<65])
  p=np.unique(np.round(np.concatenate(points),5),axis=0);b=np.unique(np.round(np.concatenate(boundpoints),5),axis=0);cache[key]=(p,weight(p[:,2]),b,weight(b[:,2]));meshproof[key]=dict(samples=len(p),all_lod_ground_charts=counts,max_wpo_cm=row['max_wpo_cm'])
 groups={g['component']:g for g in inputs['groups']};rows=[];failed=[]
 def heights(points):
  hs=[]
  for p in points:
   hit=bvh.ray_cast(Vector((p[0]/100,p[1]/100,150)),Vector((0,0,-1)),160)[0];hs.append(float('nan') if hit is None else hit.z*100)
  return np.array(hs)
 for ri,row in enumerate(plan['rows']):
  g=groups[row['component']];pose=np.array(row['new_transform']);q=pose[3:7];rot=np.array(Quaternion((q[3],*q[:3])).to_matrix());matrix=rot@np.diag(pose[7:]);p,w,b,bw=cache[row['mesh']];bound=inputs['meshes'][row['mesh']]['max_wpo_cm'];sz=pose[9];choices=[]
  if g['custom_floats']==2:
   original=g['custom_data'][2*row['index']:2*row['index']+2];oldwidth,olddepth=original
   for width in sorted(set([oldwidth,*[x for x in [-.05,-.10,-.15,-.20,-.25,-.30,-.35] if x<oldwidth]]),reverse=True):
    shifted=p.copy();shifted[:,:2]*=1+width*w[:,None];world=shifted@matrix.T+pose[:3];h=heights(world)
    if not np.isfinite(h).all():continue
    for lower_cm in [0.,10.,20.,30.]:
     needed=max(0.,math.ceil(float(np.max((world[:,2]-lower_cm-h+3)/(w*sz)))*2)/2);depth=max(olddepth,needed);delta=np.column_stack((b[:,:2]*width*bw[:,None],-depth*bw));maximum=float(np.linalg.norm(delta@matrix.T,axis=1).max());residual=float((world[:,2]-lower_cm-depth*w*sz-h).max())
     if maximum+10>bound or residual>-3+1e-4:continue
     choices.append(dict(custom=[width,depth],lower_cm=lower_cm,maximum_wpo_cm=maximum,residual_cm=residual,score=lower_cm**2*100+((width-oldwidth)*100)**2+(depth-olddepth)**2))
    if choices and any(c['lower_cm']==0 for c in choices):break
  else:
   assert g['custom_floats']==0 and not g['custom_data'];world=p@matrix.T+pose[:3];h=heights(world)
   if np.isfinite(h).all():
    lower=max(0.,math.ceil(float((world[:,2]-h+3).max())*2)/2)
    if lower<=65:choices=[dict(custom=[],lower_cm=lower,maximum_wpo_cm=0,residual_cm=float((world[:,2]-lower-h).max()),score=lower)]
  if not choices:failed.append(dict(component=row['component'],index=row['index'],mesh=row['mesh'],reason='No complete support fit inside existing displacement/translation bounds'));continue
  choice=min(choices,key=lambda r:r['score']);new=pose.copy();new[2]-=choice['lower_cm'];rows.append(dict(row,new_fitted_transform=new.tolist(),custom_floats=g['custom_floats'],custom_before=g['custom_data'][2*row['index']:2*row['index']+2] if g['custom_floats']==2 else [],custom_after=choice['custom'],fit=choice,ground_chart_samples=len(p)))
  if ri%50==0:(H/'root-fit-progress.json').write_text(json.dumps(dict(completed=ri+1,total=len(plan['rows']),failed=len(failed),elapsed=time.monotonic()-start)))
 result=dict(result='ROOT_FIT_COMPUTED' if not failed else 'ROOT_FIT_NEEDS_REVISION',rows=rows,failed=failed,geometry=meshproof,source_geometry_sha256=sha(H/'geometry02.npz'),native_inputs_sha256=sha(H/'root-inputs.json'),all_ground_charts_below_cm=-3,maximum_instance_lowering_cm=max((r['fit']['lower_cm'] for r in rows),default=0),custom_values_changed=sum(r['custom_before']!=r['custom_after'] for r in rows),elapsed=time.monotonic()-start,native_qualification_pending=True)
 (H/'root-fit.json').write_text(json.dumps(result,indent=2));return dict(result=result['result'],fitted=len(rows),failed=len(failed),maximum_instance_lowering_cm=result['maximum_instance_lowering_cm'],custom_values_changed=result['custom_values_changed'],elapsed=result['elapsed'])

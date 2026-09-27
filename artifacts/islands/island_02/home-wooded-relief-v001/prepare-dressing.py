"""Plan vertical transport from exact triangle intersections, without changing native assets."""
from pathlib import Path
import json,gzip,numpy as np
from scipy.spatial import cKDTree
H=Path(__file__).parent;P=H.with_name('home-woodland-ridge-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
d=np.load(H/'proposal01.npz');v=d['previous_vertices'];nv=d['vertices'];f=d['triangles'];changed=d['changed'];tri=v[f];newtri=nv[f];tc=cKDTree(tri[:,:,:2].mean(1));w=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()));custom={r['component']:r for r in read(P/'current-group-data.json')}
# A centroid search identifies candidates; the exact 2D triangle bounds also
# include every triangle containing the query, so long triangles cannot be lost.
lo=tri[:,:,:2].min(1);hi=tri[:,:,:2].max(1)
def heights(p):
 ids=np.flatnonzero((lo[:,0]<=p[0])&(hi[:,0]>=p[0])&(lo[:,1]<=p[1])&(hi[:,1]>=p[1]));t=tri[ids];a=t[:,1,:2]-t[:,0,:2];b=t[:,2,:2]-t[:,0,:2];q=p-t[:,0,:2];det=a[:,0]*b[:,1]-a[:,1]*b[:,0];valid=abs(det)>1e-10;u=np.divide(q[:,0]*b[:,1]-q[:,1]*b[:,0],det,out=np.full(len(t),-10.),where=valid);v2=np.divide(a[:,0]*q[:,1]-a[:,1]*q[:,0],det,out=np.full(len(t),-10.),where=valid);good=valid&(u>=-1e-8)&(v2>=-1e-8)&(u+v2<=1+1e-8)
 if not good.any():return None
 weights=np.c_[1-u-v2,u,v2];old=(t[:,:,2]*weights).sum(1);validids=np.flatnonzero(good);i=validids[np.argmax(old[validids])];new=(newtri[ids[i],:,2]*weights[i]).sum();return dict(old=float(old[i]),new=float(new),triangle=int(ids[i]))
rows=[];static=[];failures=[]
for ap,a in w['actors'].items():
 for cp,c in a['components'].items():
  poses=c.get('instance_local_transforms') or []
  if poses:
   assert c['world_transform']==[0.,0.,0.,0.,0.,0.,1.,1.,1.,1.]
   for index,p in enumerate(poses):
    x,y=p[0]/100,-p[1]/100
    if not (48<x<208 and 274<y<502):continue
    h=heights(np.array([x,y]))
    if h is None or abs(h['new']-h['old'])<.001:continue
    if abs(p[2]/100-h['old'])>2:failures.append(dict(component=cp,index=index,reason='Existing root differs from this source surface by more than 2m',root_z_m=p[2]/100,ground=h));continue
    new=p.copy();new[2]+=(h['new']-h['old'])*100
    r=dict(actor=ap,component=cp,index=index,mesh=c['mesh'],old_transform=p,new_transform=new,source_height=h,existing_root_offset_cm=p[2]-h['old']*100,materials=c['materials'])
    if cp in custom:r.update(custom_floats=2,original_custom_data=custom[cp]['custom_data'][2*index:2*index+2],root_skirt_refit_required=True)
    else:r.update(custom_floats=None,native_custom_data_inspection_required=True,root_skirt_refit_required=True)
    rows.append(r)
  elif a['label'].startswith('HomeArt_GladeRock_'):
   p=c['world_transform'];x,y=p[0]/100,-p[1]/100
   if 48<x<208 and 274<y<502:
    h=heights(np.array([x,y]))
    if h and h['new']-h['old']>.001:
     new=p.copy();new[2]+=(h['new']-h['old'])*100;static.append(dict(actor=ap,component=cp,label=a['label'],old_transform=p,new_transform=new,source_height=h,footprint_fit_review_required=True))
result=dict(result='OFFLINE_DRESSING_TRANSPORT_PROPOSAL',rows=rows,static_rocks=static,failures=failures,instances=len(rows),large_trees=sum(r['custom_floats']==2 for r in rows),small_plants=sum(r['custom_floats'] is None for r in rows),maximum_transport_m=max((r['new_transform'][2]-r['old_transform'][2])/100 for r in rows),retain_rotations_scales_and_indices=True,native_inspection_pending=True,root_skirt_refit_pending=True,root_contact_acceptance=False)
(H/'dressing-proposal.json').write_text(json.dumps(result,indent=2)+'\n');print({k:val for k,val in result.items() if k not in ['rows','static_rocks','failures']});print('Rock translations',len(static),'unresolved surface associations',len(failures))

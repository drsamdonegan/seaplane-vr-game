"""Offline source proposal for unequal limestone ledges; no native mutation."""
from pathlib import Path
import json,hashlib
import numpy as np
from scipy.spatial import ConvexHull,cKDTree
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
H=Path(__file__).parent;P=H.with_name('home-low-shore-v001');cfg=json.loads((H/'ledges.json').read_text());stem=cfg['proposal_stem'];assert not (H/(stem+'.npz')).exists()
assert hashlib.sha256((P/'geometry01.npz').read_bytes()).hexdigest()==cfg['parent_geometry_sha256']
d=np.load(P/'geometry01.npz');v=d['vertices'].astype(float);f=d['triangles'];xy=v[:,:2]
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
amplitude=np.zeros(len(v));mass_values=[]
for mass in cfg['masses']:
 p=np.array(mass['polygon_xy_m']);hull=ConvexHull(p);p=p[hull.vertices];mass['convex_outline_xy_m']=p.tolist();edges=np.roll(p,-1,axis=0)-p;norm=np.c_[-edges[:,1],edges[:,0]]/np.linalg.norm(edges,axis=1)[:,None]
 distance=np.min(np.einsum('nki,ki->nk',xy[:,None,:]-p,norm),axis=1)
 height=mass['lift_m']*smooth(distance/mass['bevel_m']);mass_values.append(height);amplitude=np.maximum(amplitude,height)
low,full_low,full_high,high=cfg['height_envelope_m'];weight=smooth((v[:,2]-low)/(full_low-low))*smooth((high-v[:,2])/(high-full_high))
edges,counts=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0,return_counts=True);boundary=edges[counts==1];ids=np.unique(boundary);dist=cKDTree(v[ids]).query(v)[0]
weight*=smooth(dist/cfg['boundary_fade_m']);weight[ids]=0;dz=amplitude*weight;new=v.copy();new[:,2]+=dz;new=new.astype(np.float32)
changed=np.linalg.norm(new-v,axis=1)>.000001;affected=changed[f].any(1);old_n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);new_n=np.cross(new[f[:,1]]-new[f[:,0]],new[f[:,2]]-new[f[:,0]]);old_area=np.linalg.norm(old_n,axis=1);new_area=np.linalg.norm(new_n,axis=1)
ratio=new_area[affected]/old_area[affected];cosine=(old_n[affected]*new_n[affected]).sum(1)/(old_area[affected]*new_area[affected])
report=dict(result='BEDDING_LEDGE_SOURCE_PROPOSAL',source_authored=False,native_applied=False,vertices_changed=int(changed.sum()),triangles_affected=int(affected.sum()),max_lift_m=float(dz.max()),boundary_exact=bool(np.array_equal(v[ids],new[ids])),xy_exact=bool(np.array_equal(v[:,:2],new[:,:2])),submerged_exact=bool(np.array_equal(v[v[:,2]<=low],new[v[:,2]<=low])),upper_exact=bool(np.array_equal(v[v[:,2]>=high],new[v[:,2]>=high])),collapsed_faces=int((ratio<.015).sum()),minimum_area_ratio=float(ratio.min()),turned_normals=int((cosine<0).sum()),envelope_derivative_lower_bound=1-max(m['lift_m'] for m in cfg['masses'])*1.5/(high-full_high),uv_policy='Recompute world angle/height UV0 from edited geometry; other source objects/materials/joins unchanged.',parameters=cfg)
assert report['boundary_exact'] and report['xy_exact'] and report['submerged_exact'] and report['upper_exact'] and not report['collapsed_faces']
np.savez_compressed(H/(stem+'.npz'),previous_vertices=v.astype(np.float32),vertices=new,triangles=f,materials=d['materials'],vertical_delta_m=dz,boundary=boundary)
(H/(stem+'.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
fig,axes=plt.subplots(1,2,figsize=(13,7),layout='constrained');region=(v[:,0]>-66)&(v[:,0]<-43)&(v[:,1]>62)&(v[:,1]<83)&(v[:,2]>-.2)&(v[:,2]<8)
for ax,points,title in zip(axes,[v,new],['Saved broad apron','Authored unequal ledges — proposal']):
 order=np.argsort(points[region,2]);a=points[region][order];im=ax.scatter(a[:,0],a[:,1],c=a[:,2],s=1,cmap='terrain',vmin=0,vmax=8,rasterized=True);ax.set(aspect='equal',xlim=(-65,-44),ylim=(62,83),xlabel='Source X (m)',ylabel='Source Y (m)',title=title)
 if ax==axes[1]:
  for mass in cfg['masses']:
   p=np.array(mass['convex_outline_xy_m']);p=np.r_[p,p[:1]];ax.plot(p[:,0],p[:,1],color='black',alpha=.35,linewidth=.7)
fig.colorbar(im,ax=axes,label='Height above water (m)');fig.savefig(H/'ledge-plan.png',dpi=150);plt.close(fig)
print({k:v for k,v in report.items() if k!='parameters'})

"""Offline geometric proposal, not a native asset or visual acceptance."""
from pathlib import Path
import json,hashlib,numpy as np
from scipy.spatial import cKDTree
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
H=Path(__file__).parent;T=H.with_name('home-rim-geology-v001')
def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
C=json.loads((H/'relief02.json').read_text());d=np.load(T/'upper-geometry17.npz');v=d['vertices'];f=d['triangles'];n=d['normals'];mat=d['material_indices']
edges=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);e,c=np.unique(edges,axis=0,return_counts=True);boundary=np.unique(e[c==1]);bt=cKDTree(v[boundary,:2])
def lift(points):
 result=np.zeros(len(points))
 for lobe in C['lobes']:
  a=np.radians(lobe['yaw_degrees']);rot=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]);local=(points[:,:2]-lobe['centre_m'])@rot/lobe['radii_m'];q=np.clip(1-np.square(local).sum(1),0,1)
  result+=lobe['height_m']*q**3
 lo,hi=C['ground_height_fade_m'];xlo,xhi=C['crest_hold_x_m']
 return result*smooth(bt.query(points[:,:2])[0]/C['boundary_fade_m'])*smooth((points[:,2]-lo)/(hi-lo))*smooth((xhi-points[:,0])/(xhi-xlo))
delta=lift(v);delta[boundary]=0;nv=v.copy();nv[:,2]+=delta;changed=delta>1e-6
deriv=[]
for k in range(3):
 hi=v.copy();lo=v.copy();hi[:,k]+=.01;lo[:,k]-=.01;deriv.append((lift(hi)-lift(lo))/.02)
grad=np.array(deriv).T;nn=n.copy();nn[:,2]=n[:,2]/(1+grad[:,2]);nn[:,:2]=n[:,:2]-grad[:,:2]*nn[:,2,None];nn/=np.linalg.norm(nn,axis=1)[:,None];nn[~changed]=n[~changed]
before=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);after=np.cross(nv[f[:,1]]-nv[f[:,0]],nv[f[:,2]]-nv[f[:,0]]);areas=np.linalg.norm(before,axis=1);newareas=np.linalg.norm(after,axis=1);assert np.min(1+grad[:,2])>.99;assert (newareas>areas*.2).all();assert np.array_equal(nv[boundary],v[boundary]);assert np.array_equal(nv[:,:2],v[:,:2]);assert np.array_equal(nv[v[:,0]>=208],v[v[:,0]>=208])
np.savez_compressed(H/'proposal02.npz',vertices=nv,previous_vertices=v,triangles=f,normals=nn,material_indices=mat,boundary=boundary,changed=changed,singular_vertex=d['singular_vertex'])
report=dict(result='OFFLINE_WOODED_RELIEF_PROPOSAL',vertices=len(v),triangles=len(f),changed_vertices=int(changed.sum()),changed_bounds_m=[v[changed].min(0).tolist(),v[changed].max(0).tolist()],maximum_lift_m=float(delta.max()),height_before_m=float(v[:,2].max()),height_after_m=float(nv[:,2].max()),minimum_vertical_jacobian=float((1+grad[:,2]).min()),minimum_triangle_area_ratio=float((newareas/areas).min()),xy_exact=True,boundary_exact=True,crest_terrain_exact=True,source_sha256=sha(T/'upper-geometry17.npz'),proposal_sha256=sha(H/'proposal02.npz'),native_review_pending=True,source_authoring_pending=True)
(H/'proposal02.json').write_text(json.dumps(report,indent=2)+'\n')
fig,ax=plt.subplots(1,3,figsize=(15,9),constrained_layout=True)
for i,(points,title) in enumerate([(v,'Existing ground'),(nv,'Proposed wooded rise')]):
 col=PolyCollection(points[f,:2],array=points[f,2].mean(1),cmap='terrain',edgecolors='none',clim=(18,100));ax[i].add_collection(col);ax[i].set(xlim=(40,280),ylim=(270,500),title=title,xlabel='World X, m',ylabel='World Y, m');ax[i].set_aspect('equal');ax[i].grid(alpha=.2)
col=PolyCollection(v[f,:2],array=delta[f].mean(1),cmap='magma',edgecolors='none',clim=(0,40));ax[2].add_collection(col);ax[2].set(xlim=(40,280),ylim=(270,500),title='Ground lift, m',xlabel='World X, m');ax[2].set_aspect('equal');fig.colorbar(col,ax=ax[2],shrink=.5)
fig.savefig(H/'proposal02-plan.png',dpi=130);plt.close(fig)
fig,axes=plt.subplots(2,2,figsize=(11,7),constrained_layout=True)
centres=v[f].mean(1);tc=cKDTree(centres[:,:2]);tri=v[f];tri2=nv[f]
def section(points):
 out=[]
 for p in points:
  candidates=tc.query(p,k=300)[1];t=tri[candidates];a=t[:,1,:2]-t[:,0,:2];b=t[:,2,:2]-t[:,0,:2];z=p-t[:,0,:2];det=a[:,0]*b[:,1]-a[:,1]*b[:,0];valid=abs(det)>1e-9;u=np.divide(z[:,0]*b[:,1]-z[:,1]*b[:,0],det,out=np.full(len(t),-10.),where=valid);w=np.divide(a[:,0]*z[:,1]-a[:,1]*z[:,0],det,out=np.full(len(t),-10.),where=valid);ok=valid&(u>=-1e-8)&(w>=-1e-8)&(u+w<=1+1e-8)
  if not ok.any():out.append([np.nan,np.nan]);continue
  ids=np.flatnonzero(ok);weights=np.c_[1-u-w,u,w];height=(t[:,:,2]*weights).sum(1);i=ids[np.argmax(height[ids])];out.append([height[i],(tri2[candidates[i],:,2]*weights[i]).sum()])
 return np.array(out)
for ax,y in zip(axes.flat,[330,360,390,420]):
 x=np.linspace(40,280,400);z=section(np.c_[x,np.full(len(x),y)]);ax.plot(x,z[:,0],label='Accepted');ax.plot(x,z[:,1],label='Proposal');ax.set(title=f'East-west section at Y={y}m',xlabel='X, m',ylabel='Height m',ylim=(15,100));ax.grid(alpha=.2);ax.legend()
fig.savefig(H/'proposal02-sections.png',dpi=130)
print(json.dumps(report))

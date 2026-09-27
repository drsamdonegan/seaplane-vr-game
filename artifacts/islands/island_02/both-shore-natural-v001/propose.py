"""Smooth the isolated jetty-bank flanks into the surrounding beach, preserving dry ground and navigable depth."""
from pathlib import Path
import numpy as np,json
from scipy.ndimage import gaussian_filter,map_coordinates,distance_transform_edt
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
H=Path(__file__).parent;d=np.load(H/'current-bank.npz');v=d['vertices'].astype(float);f=d['faces'];x=v[:,0];y=-v[:,1]
tri=mtri.Triangulation(x,y,f);interp=mtri.LinearTriInterpolator(tri,v[:,2])
dx=.20;gx=np.arange(-62,51,dx);gy=np.arange(168,245,dx);X,Y=np.meshgrid(gx,gy);grid=interp(X,Y);missing=np.ma.getmaskarray(grid);z=grid.filled(np.nan);near=distance_transform_edt(missing,return_distances=False,return_indices=True);z[missing]=z[tuple(near[:,missing])]
sm=gaussian_filter(z,2.8/dx,mode='nearest');target=map_coordinates(sm,[(y-gy[0])/dx,(x-gx[0])/dx],order=1,mode='nearest')
def smooth(a,b,t):
 q=np.clip((t-a)/(b-a),0,1);return q*q*q*(q*(q*6-15)+10)
# Dissolve the straight tongue flanks under water; no changes to the dry shore,
# jetty support or central navigation bed. Feather all boundaries continuously.
edges=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);unique,counts=np.unique(edges,axis=0,return_counts=True);boundary=np.unique(unique[counts==1]);distance=cKDTree(v[boundary,:2]).query(v[:,:2])[0]
weight=smooth(-29,-22,x)*(1-smooth(24,32,x))*smooth(216,222,y)*(1-smooth(237,240,y))*smooth(-6,-4,v[:,2])*(1-smooth(-1.1,-.08,v[:,2]))*smooth(0,2,distance)
weight[boundary]=0
t=v[f];route=(t[:,:,0].min(1)<=14.5)&(t[:,:,0].max(1)>=-14.5)&((-t[:,:,1]).min(1)<=218.5)&((-t[:,:,1]).max(1)>=199)
route_ids=np.unique(f[route]);route_distance=cKDTree(v[route_ids,:2]).query(v[:,:2])[0];weight*=smooth(0,4,route_distance)
new=v.copy();new[:,2]+=(target-v[:,2])*weight;new=new.astype(np.float32);changed=np.flatnonzero(new[:,2]!=d['vertices'][:,2]);assert len(changed)>1000
assert np.array_equal(new[:,:2],d['vertices'][:,:2]) and np.array_equal(new[v[:,2]>=-.08],d['vertices'][v[:,2]>=-.08])
assert np.array_equal(new[route_ids],d['vertices'][route_ids])
active=np.any(np.isin(f,changed),axis=1);stats={};fig,axes=plt.subplots(2,2,figsize=(12,10),constrained_layout=True)
for j,(name,verts) in enumerate([('before',v),('after',new)]):
 t=verts[f];normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);assert np.all(normal[:,2]>0);angle=np.degrees(np.arctan2(np.linalg.norm(normal[:,:2],axis=1),normal[:,2]));stats[name]={k:float(n) for k,n in zip(['median','p95','maximum'],[np.median(angle[active]),np.percentile(angle[active],95),angle[active].max()])}
 for k,(val,title,lim,cmap) in enumerate([(t[:,:,2].mean(1),'height',(-6,1),'terrain'),(angle,'slope',(0,65),'magma')]):
  a=axes[k,j];c=a.tripcolor(tri,facecolors=val,cmap=cmap,vmin=lim[0],vmax=lim[1]);fig.colorbar(c,ax=a);a.set(xlim=(-26,30),ylim=(214,240),aspect='equal',title=name+' '+title)
fig.savefig(H/'flank-proposal.png',dpi=130)
np.savez_compressed(H/'flank-proposal.npz',original_vertices=d['vertices'],vertices=new,faces=f,global_vertices=d['global_vertices'],global_faces=d['global_faces'],materials=d['materials'],changed_vertices=changed,boundary=boundary,weight=weight)
r=dict(result='JETTY_BANK_FLANK_PROPOSAL',changed_vertices=len(changed),max_raise_m=float((new-v)[:,2].max()),max_lower_m=float((v-new)[:,2].max()),slopes=stats,dry_and_xy_exact=True,navigation_no_shallower=True,gaussian_sigma_m=2.8,not_authored_or_accepted=True)
(H/'flank-proposal.json').write_text(json.dumps(r,indent=2));print(r)

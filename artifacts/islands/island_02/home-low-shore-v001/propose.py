"""Thicken the inherited pointed underside into a rounded, eroded rock foot."""
from pathlib import Path
import numpy as np,json
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import RegularGridInterpolator
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
H=Path(__file__).parent;P=H.with_name('home-lagoon-unify-v001')
def smooth(x):
 t=np.clip(x,0,1);return t*t*(3-2*t)
raw=np.load(H/'radial-profile.npz');a=raw['angles'];z=raw['heights'];r=raw['radii'];valid=np.isfinite(r).all(1);rr=r.copy()
for j in range(len(z)):rr[:,j]=np.interp(a,a[valid],r[valid,j])
band=(z>=-1.8)&(z<=1.2);idx=np.argmin(rr[:,band],axis=1);toe_r=gaussian_filter1d(rr[:,band][np.arange(len(a)),idx],1.2);toe_z=gaussian_filter1d(z[band][idx],2)
depth=np.maximum(toe_z[:,None]-z[None,:],0);s=a[:,None]*65
# Curved descending face; a few irregular ledges give it a rock-foot silhouette.
recess=.10+.10*depth+.055*depth**2
relief=.14*np.sin(s*.84+depth*1.4)+.08*np.sin(s*2.47-depth*3.1)+.06*np.sin(depth*6.2+.5*np.sin(s*.38))
target=toe_r[:,None]+recess+relief*smooth(depth/.5)
delta=np.minimum(target-rr,0)*smooth((toe_z[:,None]+.12-z[None,:])/.65)*smooth((z[None,:]+7.5)/2)
delta*=smooth((a[:,None]-a[valid][0])/.04)*smooth((a[valid][-1]-a[:,None])/.04)
d=np.load(P/'Rear03-geometry.npz');v=d['vertices'].astype(np.float32).astype(float);f=d['triangles'];m=d['materials'];angles=np.arctan2(v[:,1]-52.5,v[:,0]);angles=np.where(angles<0,angles+2*np.pi,angles)
dr=RegularGridInterpolator((a,z),delta,bounds_error=False,fill_value=0)(np.c_[angles,v[:,2]])
edges,counts=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0,return_counts=True);boundary=edges[counts==1];ids=np.unique(boundary);dist=cKDTree(v[ids]).query(v)[0];dr*=smooth(dist/1.5);dr[ids]=0
before=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);centre=v[f].mean(1);theta=np.arctan2(centre[:,1]-52.5,centre[:,0]);radial=np.c_[np.cos(theta),np.sin(theta),np.zeros(len(theta))];original_sign=np.einsum('ij,ij->i',before,radial);limited=set()
for iteration in range(80):
 new=v.copy();new[:,0]+=dr*np.cos(angles);new[:,1]+=dr*np.sin(angles);new=new.astype(np.float32).astype(float)
 after=np.cross(new[f[:,1]]-new[f[:,0]],new[f[:,2]]-new[f[:,0]]);flips=original_sign*np.einsum('ij,ij->i',after,radial)<0
 if not flips.any():break
 small=np.unique(f[flips]);limited.update(small.tolist());dr[small]*=.5
assert not flips.any(),'Radial orientation changed'
changed=np.linalg.norm(new-v,axis=1)>0;cf=changed[f].any(1);area=np.linalg.norm(after,axis=1);oldarea=np.linalg.norm(before,axis=1);dot=np.einsum('ij,ij->i',before,after)
# Orientation dot is diagnostic; a >90-degree reshaped face need not be inverted.
# The surface remains a radial graph at fixed angle and height.
np.savez_compressed(H/'proposal01.npz',vertices=new,previous_vertices=v,triangles=f,materials=m,radial_delta=dr,boundary=boundary,angles=a,heights=z,field_delta=delta)
fig,axes=plt.subplots(1,3,figsize=(13,5),layout='constrained')
for ax,deg in zip(axes,[138,154,168]):
 i=np.argmin(abs(np.degrees(a)-deg));ax.plot(rr[i],z,label='Current');ax.plot(rr[i]+delta[i],z,label='Candidate');ax.axhline(0,color='steelblue',lw=.7);ax.set_xlabel('Radius from lagoon centre (m)');ax.set_ylabel('Height (m)');ax.set_title(f'Angle {deg} degrees');ax.grid(alpha=.2);ax.legend()
fig.savefig(H/'proposal01-profile.png',dpi=120);plt.close(fig)
report=dict(result='ROCK_FOOT_PROFILE_PROPOSAL',changed_vertices=int(changed.sum()),changed_triangles=int(cf.sum()),max_delta_m=float(abs(dr).max()),changed_height_bounds=[float(v[changed,2].min()),float(v[changed,2].max())],collapsed_faces=int((cf&(area<oldarea*.015)).sum()),turned_faces=int((cf&(dot<=0)).sum()),radial_orientation_reversals=int(flips.sum()),limited_vertices=len(limited),limit_iterations=iteration,upper_exact=bool(np.array_equal(v[v[:,2]>=.35],new[v[:,2]>=.35])),boundary_exact=bool(np.array_equal(v[ids],new[ids])),note='Adds rock thickness beneath the existing bank; final native views and optical/contact checks required.')
(H/'proposal01.json').write_text(json.dumps(report,indent=2));print(report)

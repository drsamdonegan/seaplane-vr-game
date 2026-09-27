"""Read-only cross sections and local monotonicity of the ledge proposal."""
from pathlib import Path
import json
import numpy as np
from scipy.spatial import ConvexHull, cKDTree
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
H=Path(__file__).parent
cfg=json.loads((H/'ledges.json').read_text())
d=np.load(H/(cfg['proposal_stem']+'.npz'))
a=d['previous_vertices'].astype(float); b=d['vertices'].astype(float); f=d['triangles']
fig,axes=plt.subplots(2,3,figsize=(15,8),layout='constrained')
for ax,y in zip(axes.flat,[66.5,70.5,72.5,75,77.5,80]):
 for vertices,color,label in [(a,'#6b7681','Saved bank'),(b,'#c07837','Proposed ledges')]:
  q=vertices[f];sel=(q[:,:,1].min(1)<y)&(q[:,:,1].max(1)>=y)&(q[:,:,0].min(1)>-67)&(q[:,:,0].max(1)<-42)&(q[:,:,2].min(1)<9)&(q[:,:,2].max(1)>-1)
  lines=[]
  for t in q[sel]:
   pts=[]
   for p,r in [(t[0],t[1]),(t[1],t[2]),(t[2],t[0])]:
    if (p[1]<y)!=(r[1]<y):pts.append((p+(r-p)*(y-p[1])/(r[1]-p[1]))[[0,2]])
   if len(pts)==2:lines.append(pts)
  ax.add_collection(LineCollection(lines,colors=color,linewidths=1.1,label=label))
 ax.autoscale();ax.set_ylim(-1,9);ax.axhline(0,c='steelblue',lw=.7);ax.set_title(f'Source Y = {y} m');ax.set_xlabel('Source X (m)');ax.set_ylabel('Height above water (m)');ax.grid(alpha=.2)
axes.flat[0].legend();fig.savefig(H/'ledge-sections.png',dpi=140);plt.close(fig)
# Check the actual deformation derivative including the boundary-distance fade.
# Positive samples support local column ordering; they do not prove global mesh fidelity.
ids=np.unique(d['boundary']);tree=cKDTree(a[ids]);changed=np.flatnonzero(np.abs(b[:,2]-a[:,2])>1e-6);p=a[changed]
amplitude=np.zeros(len(p))
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
for mass in cfg['masses']:
 poly=np.array(mass['polygon_xy_m']);poly=poly[ConvexHull(poly).vertices];edges=np.roll(poly,-1,axis=0)-poly
 norm=np.c_[-edges[:,1],edges[:,0]]/np.linalg.norm(edges,axis=1)[:,None]
 distance=np.min(np.einsum('nki,ki->nk',p[:,None,:2]-poly,norm),axis=1)
 amplitude=np.maximum(amplitude,mass['lift_m']*smooth(distance/mass['bevel_m']))
lo,full_lo,full_hi,hi=cfg['height_envelope_m']
def deformation(points):
 z=points[:,2];dist=tree.query(points)[0]
 return z+amplitude*smooth((z-lo)/(full_lo-lo))*smooth((hi-z)/(hi-full_hi))*smooth(dist/cfg['boundary_fade_m'])
eps=.001;up=p.copy();down=p.copy();up[:,2]+=eps;down[:,2]-=eps
derivative=(deformation(up)-deformation(down))/(2*eps)
r=dict(result='OFFLINE_LEDGE_SECTIONS_REVIEW_INPUT',changed_samples=len(p),minimum_sampled_column_derivative=float(derivative.min()),nonpositive_samples=int((derivative<=0).sum()),native_art_acceptance=False)
(H/'profile-check.json').write_text(json.dumps(r,indent=2));print(r)

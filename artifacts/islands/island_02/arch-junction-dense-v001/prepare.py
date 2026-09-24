"""Fit a new single-valued junction surface to fixed boundary curves; no asset edit."""
from pathlib import Path
import numpy as np,json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from scipy.interpolate import RBFInterpolator
H=Path(__file__).parent;d=np.load(H/'dense-survey.npz');v=d['vertices'];f=d['faces'];cut=d['cut'];e=d['boundary'];adj={}
for a,b in e:adj.setdefault(int(a),[]).append(int(b));adj.setdefault(int(b),[]).append(int(a))
assert all(len(x)==2 for x in adj.values());loop=[min(adj)];prev=-1
while True:
 q=next(q for q in adj[loop[-1]] if q!=prev)
 if q==loop[0]:break
 prev=loop[-1];loop.append(q);assert len(loop)<=len(adj)
assert len(loop)==len(adj)
u=np.array([1.,1.,0.])/np.sqrt(2);normal=np.array([-1.,1.,1.])/np.sqrt(3);w=np.cross(normal,u);basis=np.array([u,w,normal]);coords=v@basis.T;curve=coords[loop,:2]
area=np.sum(curve[:,0]*np.roll(curve[:,1],-1)-curve[:,1]*np.roll(curve[:,0],-1))/2
if area<0:loop.reverse();curve=coords[loop,:2]
# A valid one-to-one chart is a prerequisite, not an assumption.
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
crossings=[]
for i in range(len(loop)):
 a=curve[i];b=curve[(i+1)%len(loop)]
 for j in range(i+2,len(loop)):
  if i==0 and j==len(loop)-1:continue
  c=curve[j];dd=curve[(j+1)%len(loop)];den=cross(b-a,dd-c)
  if abs(den)<1e-10:continue
  t=cross(c-a,dd-c)/den;s=cross(c-a,b-a)/den
  if 1e-7<t<1-1e-7 and 1e-7<s<1-1e-7:crossings.append([i,j])
fig,ax=plt.subplots(figsize=(9,8));ax.plot(*np.vstack([curve,curve[0]]).T);ax.scatter(*curve.T,s=8);ax.set_aspect('equal');ax.set(title='Fixed junction boundary in single-valued surface chart',xlabel='U metres',ylabel='V metres');fig.savefig(H/'parameter-boundary.png',dpi=120)
(H/'chart-check.json').write_text(json.dumps(dict(loop_vertices=len(loop),crossings=crossings,area_m2=abs(float(area))),indent=2)+'\n');assert not crossings,crossings
# Fixed boundary values define a fresh C1 thin-plate interpolant, not vertex fairing.
# Its triangulation is rebuilt; boundary IDs will be welded directly to the control.
coarse=np.load(H.with_name('arch-junction-rebuild-v001')/'patch-input02.npz');bc=coarse['vertices'][coarse['loop']]@basis.T
target=RBFInterpolator(bc[:,:2],bc[:,2],kernel='thin_plate_spline',smoothing=0,degree=1)
correction=RBFInterpolator(curve,coords[loop,2]-target(curve),kernel='thin_plate_spline',smoothing=0,degree=1)
fit=lambda uv:target(uv)+correction(uv)
xx,yy=np.meshgrid(np.arange(curve[:,0].min(),curve[:,0].max(),.4),np.arange(curve[:,1].min(),curve[:,1].max(),.4));grid=np.column_stack([xx.ravel(),yy.ravel()]);grid=grid[MPath(curve).contains_points(grid,radius=-.08)]
uv=np.vstack([curve,grid]);height=fit(uv);points=np.column_stack([uv,height])@basis;points[:len(loop)]=v[loop]
np.savez_compressed(H/'patch-input.npz',vertices=v,faces=f,cut=cut,loop=np.array(loop,np.int32),basis=basis,uv=uv,points=points)
r=dict(result='DENSE_BOUNDARY_PATCH_PREPARED',boundary_vertices=len(loop),new_interior_points=len(grid),minimum_x_m=float(points[:,0].min()),max_z_m=float(points[:,2].max()),boundary_fit_max_error_m=float(abs(fit(curve)-coords[loop,2]).max()),method='Retained coarse thin-plate target plus a true dense-boundary residual interpolant define a new surface in the same oblique chart. New constrained triangulation through Blender MCP; unchanged exterior and boundary share original IDs. This is a shape hypothesis, not a topology/visual pass.');(H/'patch-input.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))

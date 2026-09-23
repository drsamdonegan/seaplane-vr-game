"""Constrain the reconstructed surface to a narrow collar of existing boundary faces."""
from pathlib import Path
import numpy as np,json
import matplotlib.tri as mtri
from matplotlib.path import Path as MPath
from scipy.interpolate import RBFInterpolator
H=Path(__file__).parent;d=np.load(H/'patch-input.npz');saved=np.load(H/'constructed-patch.npz');v=saved['original_vertices'].astype(float)*[1,-1,1];f=d['faces'];cut=d['cut'];loop=d['loop'];basis=d['basis'];nb=len(loop);coords=v@basis.T;curve=coords[loop,:2]
coarse=np.load(H.with_name('arch-junction-rebuild-v001')/'patch-input02.npz');bc=coarse['vertices'][coarse['loop']]@basis.T;target=RBFInterpolator(bc[:,:2],bc[:,2],kernel='thin_plate_spline',smoothing=0,degree=1);correction=RBFInterpolator(curve,coords[loop,2]-target(curve),kernel='thin_plate_spline',smoothing=0,degree=1)
cf=f[cut];oldids=np.unique(cf);index=np.full(len(v),-1,np.int32);index[oldids]=np.arange(len(oldids));oldtri=mtri.Triangulation(coords[oldids,0],coords[oldids,1],index[cf[:,[0,2,1]]]);interp=mtri.LinearTriInterpolator(oldtri,coords[oldids,2])
edge_source={}
for face in cf:
 for j in range(3):edge_source.setdefault(tuple(sorted([int(face[j]),int(face[(j+1)%3])])),[]).append(face)
collar=[];edges=[];chart=MPath(curve)
for i in range(nb):
 a=int(loop[i]);b=int(loop[(i+1)%nb]);rows=edge_source[tuple(sorted([a,b]))];assert len(rows)==1;third=next(int(x) for x in rows[0] if x not in (a,b));mid=(coords[a]+coords[b])*.5;delta=coords[third]-mid
 axis=coords[b,:2]-coords[a,:2];alt=abs(axis[0]*delta[1]-axis[1]*delta[0])/np.linalg.norm(axis);fraction=min(.15,.10/max(alt,1e-10));p=mid+delta*fraction
 assert chart.contains_point(p[:2]);collar.append(p);edges.extend([[i,nb+i],[(i+1)%nb,nb+i]])
collar=np.array(collar);grid=d['uv'][nb:];dist=np.full(len(grid),np.inf)
for i in range(nb):
 a=curve[i];delta=curve[(i+1)%nb]-a;t=np.clip((grid-a)@delta/(delta@delta),0,1);dist=np.minimum(dist,np.linalg.norm(grid-a-t[:,None]*delta,axis=1))
grid=grid[dist>.18];dist=dist[dist>.18];original=np.asarray(interp(grid[:,0],grid[:,1]));assert np.all(np.isfinite(original)) and not np.ma.getmaskarray(interp(grid[:,0],grid[:,1])).any()
weight=np.clip(dist/2.,0,1);weight=weight*weight*(3-2*weight);smooth=target(grid)+correction(grid);height=original+(smooth-original)*weight
uv=np.vstack([curve,collar[:,:2],grid]);points=np.vstack([coords[loop],collar,np.column_stack([grid,height])])@basis;points[:nb]=v[loop]
np.savez_compressed(H/'patch-input02.npz',vertices=v,faces=f,cut=cut,loop=loop,basis=basis,uv=uv,points=points,constraint_edges=np.array(edges,np.int32))
r=dict(result='DENSE_BOUNDARY_COLLAR_PREPARED',fixed_boundary=nb,constrained_collar_points=len(collar),interior_points=len(grid),collar_width_m=2.,boundary_triangle_inset_m_max=.10,minimum_x_m=float(points[:,0].min()),maximum_z_m=float(points[:,2].max()),method='Keep fixed outer IDs. Each original boundary edge receives a constrained interior point lying in its original source face. Interior height transitions from original piecewise-linear source within a 2m chart collar to the retained smooth target. No existing point moves; no iterative vertex fairing.');(H/'patch-input02.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))

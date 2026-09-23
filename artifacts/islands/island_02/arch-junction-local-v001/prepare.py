"""Read-only region and continuous influence-mask proposal for the retained full source."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;d=np.load(H.with_name('arch-junction-dense-v001')/'constructed-patch02.npz');v=d['vertices'];f=d['faces'];mat=d['materials'];q=v*[1,-1,1]
inside=(q[:,0]>3)&(q[:,0]<50)&(q[:,1]>54)&(q[:,1]<142)&(q[:,2]>-23)&(q[:,2]<-.25)
region=np.all(inside[f],axis=1)&np.isin(mat,[0,1,3]);rf=f[region];e=np.sort(np.concatenate([rf[:,[0,1]],rf[:,[1,2]],rf[:,[2,0]]]),axis=1);edge,count=np.unique(e,axis=0,return_counts=True);boundary=edge[count==1];ids=np.unique(rf);distance=np.full(len(ids),np.inf);p=v[ids].astype(float)
for a,b in boundary:
 start=v[a].astype(float);delta=v[b].astype(float)-start;t=np.clip((p-start)@delta/(delta@delta),0,1);distance=np.minimum(distance,np.linalg.norm(p-start-t[:,None]*delta,axis=1))
weight=np.clip(distance/2,0,1);weight=weight*weight*(3-2*weight);mask=np.zeros(len(v),np.float32);mask[ids]=weight;mask[np.unique(boundary)]=0
materials=mat.copy();materials[region&(mat==0)]=5;materials[region&np.isin(mat,[1,3])]=6
assert np.all(mask[boundary]==0) and np.all(v[rf,2]<-.25);assert np.all(np.isin(mat[region],[0,1,3]));assert np.all(materials[~region]==mat[~region])
np.savez_compressed(H/'local-material-proposal.npz',region=region,influence=mask,materials=materials,boundary_edges=boundary)
r=dict(result='LOCAL_WET_MATERIAL_REGION_PREPARED',faces=int(region.sum()),vertices=len(ids),boundary_edges=len(boundary),zero_boundary_vertices=len(np.unique(boundary)),mask_full_vertices=int((mask==1).sum()),mask_partial_vertices=int(((mask>0)&(mask<1)).sum()),slot_counts={str(i):int((materials==i).sum()) for i in np.unique(materials)},highest_assigned_vertex_m=float(v[rf,2].max()),collar_width_m=2,scope='UV1.x continuous piecewise-linear influence; region boundary edges exactly zero. Keep original five slots/UV0/point colour and add wet-only rock/bed slots. This local mask multiplies the existing world-position mask; no dry face assignment. Shader filtering continuity still requires native review.');(H/'proposal.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))

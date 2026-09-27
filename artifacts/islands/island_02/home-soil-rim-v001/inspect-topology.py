from pathlib import Path
import json,numpy as np
from scipy.spatial import cKDTree
H=Path(__file__).absolute().parent;G=H.with_name('home-cliff-join-v001');d=np.load(G/'wall-upper.npz');v=d['vertices'].astype(float);f=d['triangles'];m=d['material_indices']
e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);u,c=np.unique(e,axis=0,return_counts=True);boundary=u[c==1];cent=v[boundary].mean(1);a=np.degrees(np.arctan2(cent[:,1]-195.25,cent[:,0]));z=cent[:,2];ids=np.flatnonzero((a>-55)&(a<82)&(z>27))
view=json.loads((H/'views.json').read_text())['forest_edge_south'];eye=np.array(view['position_cm'])/100;forward=np.array(view['target_cm'])/100-eye;forward/=np.linalg.norm(forward);right=np.cross([0,0,1],forward);right/=np.linalg.norm(right);up=np.cross(forward,right)
cv=v.copy();cv[:,1]*=-1;delta=cv-eye;depth=delta@forward;screen=np.array([1019+1019*(delta@right)/depth,394-1019*(delta@up)/depth]).T
rows=[]
for i in ids:
 rows.append(dict(edge=boundary[i].tolist(),xyz=v[boundary[i]].tolist(),angle=float(a[i]),z=float(z[i]),length=float(np.linalg.norm(v[boundary[i,0]]-v[boundary[i,1]])),pixels=screen[boundary[i]].tolist()))
(H/'rim-boundaries.json').write_text(json.dumps(rows,indent=2))
print('vertices',len(v),'faces',len(f),'boundary edges',len(boundary),'nonmanifold',int((c>2).sum()),'upper rim boundary',len(ids))
for i in sorted(ids,key=lambda k:np.linalg.norm(screen[boundary[k]].mean(0)-[450,695]))[:15]:print(boundary[i],cent[i],a[i],screen[boundary[i]])
norm=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);deg=np.linalg.norm(norm,axis=1)<1e-8;print('degenerate',int(deg.sum()))

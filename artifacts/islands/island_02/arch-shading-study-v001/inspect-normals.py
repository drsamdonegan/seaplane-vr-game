"""Read saved original source arrays; quantify local normal/geometry differences."""
from pathlib import Path
import hashlib,json,numpy as np
H=Path(__file__).parent;S=H.with_name('shoreline-form-v001');p=S/'native-expectations.npz'
with p.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
assert sha==json.loads((S/'export-manifest.json').read_text())['expectations_sha256']
a=np.load(p);v=a['vertices_cm'].astype(float)/100;f=a['triangles'];roles=a['material_indices'];alln=a['normals'];tri=v[f];c=tri.mean(1)
ids=np.flatnonzero((abs(c[:,0])>=12)&(abs(c[:,0])<=20)&(c[:,1]>=85)&(c[:,1]<=108)&(c[:,2]>=-12)&(c[:,2]<=2))
t=tri[ids];n=alln[ids].astype(float);cross=-np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);length=np.linalg.norm(cross,axis=1);valid=length>1e-10
ids=ids[valid];t=t[valid];n=n[valid];geom=cross[valid]/length[valid,None];n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-20)
angles=np.degrees(np.arccos(np.clip(np.einsum('ijk,ik->ij',n,geom),-1,1)))
rows=[]
for j in np.argsort(angles.max(1))[-16:][::-1]:
 rows.append(dict(face=int(ids[j]),material=int(roles[ids[j]]),vertices_m=t[j].tolist(),geometric_normal=geom[j].tolist(),corner_normals=n[j].tolist(),corner_angles_deg=angles[j].tolist(),area_m2=float(length[valid][j]/2)))
r=dict(result='ORIGINAL_CORNER_NORMALS_SURVEYED',source_arrays_sha256=sha,region='Face centroids absX12..20,Y85..108,Z-12..2 local metres',faces=len(ids),max_corner_degrees=float(angles.max()),corner_percentiles_deg=np.percentile(angles,[50,90,95,99]).tolist(),faces_with_corner_over_30deg=int((angles.max(1)>30).sum()),faces_with_corner_over_60deg=int((angles.max(1)>60).sum()),examples=rows,scope='Normal disagreement is not automatically a defect: smooth corners legitimately differ. Native visual controls show its appearance; preserve geometry while investigating a local normal treatment.')
(H/'normal-survey.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:x for k,x in r.items() if k!='examples'}))

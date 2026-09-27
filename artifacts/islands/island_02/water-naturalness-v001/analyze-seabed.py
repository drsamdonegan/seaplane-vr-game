"""Read-only seam analysis of fresh native LOD0 exports; does not author geometry."""
from pathlib import Path
import json,gzip,numpy as np
H=Path(__file__).parent;rows=[]
for name in ['DeepSeabed','EntranceSeabed']:
 data=json.loads(gzip.decompress((H/('NavRuntime_SM_NAV_'+name+'-geometry.json.gz')).read_bytes()))
 verts=[];faces=[];offset=0
 for s in data['sections']:
  v=np.asarray(s['vertices_world_cm']);f=np.asarray(s['triangles']).reshape(-1,3);verts.append(v);faces.append(f+offset);offset+=len(v)
 v=np.concatenate(verts);f=np.concatenate(faces);_,idx,inv=np.unique(np.round(v,4),axis=0,return_index=True,return_inverse=True);v=v[idx];f=inv[f]
 edges,ct=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0,return_counts=True);be=edges[ct==1];bc=v[be].mean(1);local=be[(abs(bc[:,0])<10000)&(bc[:,1]>5000)&(bc[:,1]<24000)]
 t=v[f];normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);cent=t.mean(1);mask=(abs(cent[:,0])<10000)&(cent[:,1]>5000)&(cent[:,1]<24000)
 samples=[]
 for x,y in [(0,12000),(0,14000),(0,15000),(0,16000),(4000,14000),(-2000,14000),(0,18000),(7000,14000)]:
  a=t[:,0,:2];b=t[:,1,:2]-a;c=t[:,2,:2]-a;d=np.array([x,y])-a;den=b[:,0]*c[:,1]-b[:,1]*c[:,0];safe=np.where(abs(den)>1e-8,den,np.nan);u=(d[:,0]*c[:,1]-d[:,1]*c[:,0])/safe;w=(b[:,0]*d[:,1]-b[:,1]*d[:,0])/safe;k=(u>=-1e-6)&(w>=-1e-6)&(u+w<=1.000001)
  z=t[:,0,2]+u*(t[:,1,2]-t[:,0,2])+w*(t[:,2,2]-t[:,0,2]);samples.append(dict(xy_cm=[x,y],hits=[dict(z_cm=float(z[i]),normal_z=float(normal[i,2])) for i in np.where(k)[0]]))
 rows.append(dict(mesh=name,vertices=len(v),triangles=len(f),boundary_edges=len(be),local_boundary_edges=v[local].tolist(),local_normal_z_positive=int((normal[mask,2]>0).sum()),local_normal_z_negative=int((normal[mask,2]<0).sum()),samples=samples))
p=H/'seabed-topology-analysis.json';p.write_text(json.dumps(dict(scope='Read-only analysis of fresh native LOD0 exports; OuterShelf not included. Normals use native index winding, not a front-face claim.',meshes=rows),indent=2))
print(json.dumps([{k:v for k,v in row.items() if k!='local_boundary_edges'} for row in rows],indent=2))

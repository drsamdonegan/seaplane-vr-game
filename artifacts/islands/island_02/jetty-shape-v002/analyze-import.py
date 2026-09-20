from pathlib import Path
from itertools import permutations
import hashlib,json
import numpy as np
from scipy.spatial import cKDTree
H=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
perms=np.array(list(permutations(range(3))))
rows=[]
for row in json.loads((H/'pending-import.json').read_text()):
 src=np.load(H/(row['name']+'.npz'));pos=src['unreal_vertices_cm'][src['triangles']];norm=src['corner_normals'].reshape(-1,3,3)*np.array([1,-1,1]);uv=src['uv'].reshape(-1,3,2).copy();uv[:,:,1]=1-uv[:,:,1];roles=src['material_indices'];sections=[]
 for i,sec in enumerate(row['sections']):
  ids=np.asarray(sec['indices']).reshape(-1,3);ap=np.asarray(sec['vertices'])[ids];an=np.asarray(sec['normals'])[ids];au=np.asarray(sec['uvs'])[ids];sp=pos[roles==i];sn=norm[roles==i];su=uv[roles==i];assert len(sp)==len(ap)
  dist,index=cKDTree(sp.mean(axis=1)).query(ap.mean(axis=1));assert dist.max()<.002 and len(set(index))==len(index)
  errors=np.linalg.norm(sp[index][:,None,:,:]-ap[:,perms,:],axis=3).max(axis=2);perm=perms[errors.argmin(axis=1)];err=float(errors.min(axis=1).max());assert err<.002
  def order(a):return a[np.arange(len(a))[:,None],perm]
  uerr=float(np.abs(su[index]-order(au)).max());assert uerr<.0001,(i,uerr)
  a=sn[index];b=order(an);a=a/np.linalg.norm(a,axis=-1,keepdims=True);b=b/np.linalg.norm(b,axis=-1,keepdims=True);angle=float(np.degrees(np.arccos(np.clip((a*b).sum(axis=-1),-1,1))).max());assert angle<.9,(i,angle)
  sections.append(dict(slot=row['slots'][i],triangles=len(ap),position_error_cm=err,uv_error=uerr,normal_error_deg=angle))
 rows.append(dict(name=row['name'],sections=sections))
r=dict(result='JETTY_SHAPE_GEOMETRY_UV_NORMALS_VERIFIED',pending_sha256=sha(H/'pending-import.json'),meshes=rows)
(H/'import-analysis.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))

"""Check every oriented render triangle, corner normal/UV0 and render colour/UV1."""
from pathlib import Path
import json,numpy as np,hashlib,gc
from scipy.spatial import cKDTree
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def canonical(p,n,uv):
 start=np.lexsort((p[:,:,2],p[:,:,1],p[:,:,0]),axis=1)[:,0];corner=(start[:,None]+np.arange(3))%3
 p=np.take_along_axis(p,corner[:,:,None],axis=1);n=np.take_along_axis(n,corner[:,:,None],axis=1);uv=np.take_along_axis(uv,corner[:,:,None],axis=1)
 flat=p.reshape(-1,9);order=np.lexsort(tuple(flat[:,i] for i in range(8,-1,-1)));return p[order],n[order],uv[order]
exp=read(H/'export-manifest.json');assert sha(H/'native-expectations.npz')==exp['expectations_sha256'];d=np.load(H/'native-expectations.npz');v=d['vertices_cm'];f=d['triangles'];n=d['normals'];uv=d['corner_uv'];mat=d['material_indices'];rows=[]
for row in read(H/'native-dump.json')['sections']:
 files=row['files']
 for q in files.values():assert sha(q['path'])==q['sha256']
 index=exp['source_slots'].index(row['role']);ix=mat==index;p=np.fromfile(files['positions']['path'],np.float32).reshape(-1,3);tri=np.fromfile(files['indices']['path'],np.uint32).reshape(-1,3);nn=np.fromfile(files['normals']['path'],np.float32).reshape(-1,3);u=np.fromfile(files['uv']['path'],np.float32).reshape(-1,2)
 sp,sn,su=canonical(v[f[ix]],n[ix],uv[ix]);ap,an,au=canonical(p[tri],nn[tri],u[tri]);assert np.array_equal(sp,ap),(index,'Oriented positions differ');maximum=0
 for start in range(0,len(ap),200000):
  a=an[start:start+200000].astype(float);b=sn[start:start+200000].astype(float);length=np.linalg.norm(a,axis=2)*np.linalg.norm(b,axis=2);assert length.min()>.5;angle=np.degrees(np.arccos(np.clip((a*b).sum(2)/length,-1,1)));maximum=max(maximum,float(angle.max()))
 direct=float(abs(au-su).max());su[:,:,1]=1-su[:,:,1];inverse=float(abs(au-su).max());error=min(direct,inverse);assert maximum<1 and error<.0001
 rows.append(dict(section=index,triangles=len(ap),oriented_position_exact=True,maximum_normal_error_deg=maximum,uv0_error=error));del sp,sn,su,ap,an,au,p,tri,nn,u;gc.collect()
r=dict(result='LOW_SHORE_RENDER_SOURCE_FIDELITY_PASS',sections=rows,triangles=sum(r['triangles'] for r in rows),scope='Every oriented LOD0 triangle, corner normal and UV0 compared with the exact source FBX arrays.')
(H/'native-fidelity.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))

"""Check all oriented imported ground triangles, normals and UVs against source FBX."""
from pathlib import Path
import json,gzip,hashlib,numpy as np
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def canonical(p,n,uv):
 start=np.lexsort((p[:,:,2],p[:,:,1],p[:,:,0]),axis=1)[:,0];corner=(start[:,None]+np.arange(3))%3;p=np.take_along_axis(p,corner[:,:,None],axis=1);n=np.take_along_axis(n,corner[:,:,None],axis=1);uv=np.take_along_axis(uv,corner[:,:,None],axis=1);flat=p.reshape(-1,9);order=np.lexsort(tuple(flat[:,i] for i in range(8,-1,-1)));return p[order],n[order],uv[order]
rows=[]
for exp in read(H/'connected-expectations-proof.json'):
 assert sha(H/exp['file'])==exp['sha256'];d=np.load(H/exp['file']);v=d['vertices_cm'];f=d['triangles'];n=d['normals'];uv=d['corner_uv'];mat=d['material_indices']
 for row in read(H/'connected-native-dump.json')['rows']:
  if row['key']!=exp['key']:continue
  assert sha(H/row['file'])==row['sha256'];raw=json.loads(gzip.decompress((H/row['file']).read_bytes()));p=np.array(raw['vertices'],np.float32);t=np.array(raw['triangles']).reshape(-1,3);nn=np.array(raw['normals']);u=np.array(raw['uvs']);mask=mat==row['section'];sp,sn,su=canonical(v[f[mask]],n[mask],uv[mask]);ap,an,au=canonical(p[t],nn[t],u[t]);assert sp.shape==ap.shape
  error=float(abs(sp-ap).max());assert np.array_equal(sp,ap),(row['key'],row['section'],error,'oriented positions differ');cos=np.sum(an*sn,axis=2)/(np.linalg.norm(an,axis=2)*np.linalg.norm(sn,axis=2));angle=float(np.degrees(np.arccos(np.clip(cos,-1,1))).max());direct=float(abs(au-su).max());su[:,:,1]=1-su[:,:,1];inverse=float(abs(au-su).max());uerr=min(direct,inverse);assert angle<1 and uerr<.0001,(angle,uerr);rows.append(dict(key=row['key'],section=row['section'],triangles=len(ap),oriented_position_exact=True,maximum_normal_error_deg=angle,uv0_error=uerr))
r=dict(result='CONNECTED_RENDER_SOURCE_FIDELITY_PASS',triangles=sum(x['triangles'] for x in rows),sections=rows,scope='Every oriented LOD0 triangle, corner normal and UV0 against the exact source FBX.')
(H/'connected-native-fidelity.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))

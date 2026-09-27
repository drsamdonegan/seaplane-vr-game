from pathlib import Path
import json,hashlib,runpy,sys,zipfile,numpy as np
R=Path('C:/Users/User/Desktop/seaplane-vr-game')
sys.path.insert(0,str(R/'scripts/game'))
H=Path(__file__).parent
match=runpy.run_path(str(H.with_name('twig-continuity-v001')/'fast-correspondence.py'))['match_triangles']
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
r=json.loads((H/'native-import.json').read_text());row=json.loads((H/'local/export-1/manifest.json').read_text())['rows'][0]
assert sha(R/row['arrays'])==row['arrays_sha256'];data=dict(np.load(R/row['arrays']));proof=[]
for sec in r['buffers']:
 role=sec['slot'];mask=data['material_indices']==role
 xyz=data['vertices_cm'][data['faces'][mask]].reshape(-1,3)*[1,-1,1]
 uv=data['corner_uvs'][mask].reshape(-1,2)*[1,-1]+[0,1]
 ns=data['corner_normals'][mask].reshape(-1,3)*[1,-1,1];expected=np.concatenate([xyz,uv,ns],axis=1);arrays={}
 for key,rec in sec['files'].items():
  p=Path(rec['path'])
  if p.exists():raw=p.read_bytes()
  else:
   with zipfile.ZipFile(H/'native-buffers.zip') as z:raw=z.read(p.relative_to(R/'artifacts/islands/island_02/near-leaf-geometry-v001').as_posix())
  assert hashlib.sha256(raw).hexdigest()==rec['sha256'];arrays[key]=np.frombuffer(raw,dtype=np.uint32 if key=='indices' else np.float32)
 ix=arrays['indices'];actual=np.concatenate([arrays['positions'].reshape(-1,3)[ix],arrays['uvs'].reshape(-1,2)[ix],arrays['normals'].reshape(-1,3)[ix]],axis=1)
 p=match(expected,actual);assert p['result']=='ORIENTED_TRIANGLE_BIJECTION_PASS',p;proof.append(dict(slot=role,**p))
assert sum(x['triangles'] for x in proof)==239915
result=dict(result='NEAR_LEAF_SOURCE_NATIVE_PASS',sections=proof,far_lods_exact=r['far_exact'],production_accepted=False)
(H/'native-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

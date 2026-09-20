"""Verify every source/imported corner and preserve prior native geometry."""
from pathlib import Path
import numpy as np,json,hashlib,time,gc
H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def canonical(p,n,uv):
 corner=np.lexsort((p[:,:,2],p[:,:,1],p[:,:,0]),axis=1)
 p=np.take_along_axis(p,corner[:,:,None],axis=1);n=np.take_along_axis(n,corner[:,:,None],axis=1);uv=np.take_along_axis(uv,corner[:,:,None],axis=1)
 flat=p.reshape(-1,9);order=np.lexsort(tuple(flat[:,i] for i in range(8,-1,-1)));return p[order],n[order],uv[order]
def native(row):
 for info in row['files'].values():assert sha(Path(info['path']))==info['sha256']
 v=np.fromfile(row['files']['positions']['path'],dtype=np.float32).reshape(-1,3);f=np.fromfile(row['files']['indices']['path'],dtype=np.uint32).reshape(-1,3);n=np.fromfile(row['files']['normals']['path'],dtype=np.float32).reshape(-1,3);uv=np.fromfile(row['files']['uv']['path'],dtype=np.float32).reshape(-1,2)
 return canonical(v[f],n[f],uv[f])
def keys(a):return np.ascontiguousarray(a).reshape(-1,9).view(np.dtype((np.void,36))).reshape(-1)


report=read(H/"native-import.json"); export=read(H/"source-manifest.json"); assert sha(H/"native-expectations.npz")==export["expectations_sha256"]; d=np.load(H/"native-expectations.npz"); sp,sn,suv=canonical(d["vertices_cm"][d["triangles"]],d["normals"],d["corner_uv"]); ap,an,auv=native(report); assert np.array_equal(sp,ap); normal_error=np.degrees(np.arccos(np.clip((sn*an).sum(2)/(np.linalg.norm(sn,axis=2)*np.linalg.norm(an,axis=2)),-1,1))).max(); uv_error=min(abs(auv-suv).max(),abs(auv-suv*np.array([1,-1])-np.array([0,1])).max()); assert normal_error<1 and uv_error<.0001; r=dict(result="APRON_NATIVE_FIDELITY_PASS",triangles=len(sp),positions_exact=True,max_normal_error_degrees=float(normal_error),uv_error=float(uv_error)); (H/"native-fidelity.json").write_text(json.dumps(r,indent=2)); print(r)

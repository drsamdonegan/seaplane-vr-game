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

assert not (H/'native-fidelity-review.json').exists();started=time.monotonic();export=read(H/'export-manifest.json');assert sha(H.with_name('beach-remesh-v001')/'native-expectations.npz')==export['expectations_sha256']
report=read(B/'aaa129-candidate-dump-1/result.json');assert report['result']=='SHORELINE_FORM1_NATIVE_ARRAYS_DUMPED'
d=np.load(H.with_name('beach-remesh-v001')/'native-expectations.npz');vertices=d['vertices_cm'];faces=d['triangles'];normals=d['normals'];uv=d['corner_uv'];roles=d['material_indices'];slots=export['material_slots'];records=[]
for row in report['sections']:
 index=slots.index(row['role']);selected=roles==index;sp,sn,suv=canonical(vertices[faces[selected]],normals[selected],uv[selected]);ap,an,auv=native(row);exact=np.array_equal(sp,ap);assert exact
 maximum=0.;invalid=0
 for offset in range(0,len(sp),200000):
  a=an[offset:offset+200000].astype(float);b=sn[offset:offset+200000].astype(float);length=np.linalg.norm(a,axis=2)*np.linalg.norm(b,axis=2);invalid+=int((length<.5).sum());angle=np.degrees(np.arccos(np.clip((a*b).sum(2)/np.maximum(length,1e-20),-1,1)));maximum=max(maximum,float(angle.max()))
 direct=float(np.max(abs(auv-suv)));suv[:,:,1]=1-suv[:,:,1];inverse=float(np.max(abs(auv-suv)));rec=dict(role=row['role'],triangles=len(sp),every_triangle_corner_position_exact=exact,maximum_normal_error_degrees=maximum,invalid_normals=invalid,uv_error=min(direct,inverse));assert maximum<1 and invalid==0 and rec['uv_error']<.0001;records.append(rec);del sp,sn,suv,ap,an,auv;gc.collect()
result=dict(result='SHORELINE_FORM1_NATIVE_FIDELITY_PASS',records=records,source_sha256=export['source_sha256'],fbx_sha256=export['fbx_sha256'],elapsed=time.monotonic()-started,scope='Every imported LOD0 triangle position exact to saved Blender source. All normals within packing precision; UVs preserved. Source colours preserved; geometry is the new grading proposal; native colours/collision not evaluated by this check. Not visual acceptance.')
(H/'native-fidelity-review.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

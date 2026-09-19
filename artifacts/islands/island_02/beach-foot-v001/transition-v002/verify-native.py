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
assert not (H/'native-fidelity-review.json').exists();started=time.monotonic();export=read(H/'export-manifest.json');assert sha(H/'native-expectations.npz')==export['expectations_sha256']
report=read(B/'aaa22-beach-foot2-candidate-dump-1/result.json');baseline=read(B/'aaa22-beach-foot-candidate-dump-1/result.json');assert report['result']=='BEACH_FOOT2_NATIVE_ARRAYS_DUMPED' and baseline['result']=='BEACH_FOOT1_NATIVE_ARRAYS_DUMPED'
d=np.load(H/'native-expectations.npz');vertices=d['vertices_cm'];faces=d['triangles'];normals=d['normals'];uv=d['corner_uv'];roles=d['material_indices'];slots=export['material_slots'];records=[];patch_parts=[]
mask=np.load(H/'contact-mask.npz')
for row in report['sections']:
 index=slots.index(row['role']);selected=roles==index;source_p,source_n,source_uv=canonical(vertices[faces[selected]],normals[selected],uv[selected]);actual_p,actual_n,actual_uv=native(row)
 rec=dict(role=row['role'],source_triangles=len(source_p),native_triangles=len(actual_p),every_triangle_corner_position_exact=np.array_equal(source_p,actual_p));assert rec['every_triangle_corner_position_exact']
 maximum=0.;invalid=0
 for offset in range(0,len(source_p),200000):
  a=actual_n[offset:offset+200000].astype(float);b=source_n[offset:offset+200000].astype(float);length=np.linalg.norm(a,axis=2)*np.linalg.norm(b,axis=2);invalid+=int((length<.5).sum());angle=np.degrees(np.arccos(np.clip((a*b).sum(2)/np.maximum(length,1e-20),-1,1)));maximum=max(maximum,float(angle.max()))
 direct=float(np.max(abs(actual_uv-source_uv)));source_uv[:,:,1]=1-source_uv[:,:,1];inverse=float(np.max(abs(actual_uv-source_uv)));rec.update(maximum_normal_error_degrees=maximum,invalid_normals=invalid,normals_within_one_degree=maximum<1 and invalid==0,uv_fidelity=min(direct,inverse)<.0001,uv_error=min(direct,inverse));del source_p,source_n,source_uv
 if index==4:base=canonical(*(np.concatenate([p[k] for p in patch_parts]) for k in range(3)))
 else:
  base=native(next(x for x in baseline['sections'] if x['role']==row['role']))
  if index in [0,1]:
   ids=mask['foot_faces' if index==0 else 'sand_band_faces'];positions,_,_=canonical(vertices[faces[ids]],normals[ids],uv[ids]);pick=np.isin(keys(base[0]),keys(positions));assert pick.sum()==len(ids);patch_parts.append(tuple(a[pick].copy() for a in base));base=tuple(a[~pick].copy() for a in base);del positions
 rec.update(accepted_native_positions_exact=np.array_equal(actual_p,base[0]),accepted_native_normals_exact=np.array_equal(actual_n,base[1]),accepted_native_uvs_exact=np.array_equal(actual_uv,base[2]));records.append(rec)
 (H/'native-fidelity-progress.json').write_text(json.dumps(dict(records=records,elapsed=time.monotonic()-started),indent=2));del actual_p,actual_n,actual_uv,base;gc.collect()
passed=all(all(r[k] for k in ['every_triangle_corner_position_exact','normals_within_one_degree','uv_fidelity','accepted_native_positions_exact','accepted_native_normals_exact','accepted_native_uvs_exact']) for r in records)
result=dict(result='BEACH_FOOT2_NATIVE_FIDELITY_PASS' if passed else 'BEACH_FOOT2_NATIVE_FIDELITY_INCOMPLETE',records=records,source_sha256=export['source_sha256'],fbx_sha256=export['fbx_sha256'],elapsed=time.monotonic()-started,native_accepted=False,production_promoted=False,scope='All LOD0 corner positions/normals/UVs exact to prior native mesh after contact-section reassignment. Source normals agree within packing precision. Color mask is verified separately. Art/performance/collision still require review.')
(H/'native-fidelity-review.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));assert passed

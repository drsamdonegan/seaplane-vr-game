"""Compare every imported triangle/corner against source and accepted native terrain."""
from pathlib import Path
import numpy as np,json,hashlib,time,gc
H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def canonical(p,n,uv):
 corner=np.lexsort((p[:,:,2],p[:,:,1],p[:,:,0]),axis=1)
 p=np.take_along_axis(p,corner[:,:,None],axis=1);n=np.take_along_axis(n,corner[:,:,None],axis=1);uv=np.take_along_axis(uv,corner[:,:,None],axis=1)
 flat=p.reshape(-1,9);order=np.lexsort(tuple(flat[:,i] for i in range(8,-1,-1)))
 return p[order],n[order],uv[order]
def native(row):
 for info in row['files'].values():assert sha(Path(info['path']))==info['sha256']
 v=np.fromfile(row['files']['positions']['path'],dtype=np.float32).reshape(-1,3);f=np.fromfile(row['files']['indices']['path'],dtype=np.uint32).reshape(-1,3);n=np.fromfile(row['files']['normals']['path'],dtype=np.float32).reshape(-1,3);uv=np.fromfile(row['files']['uv']['path'],dtype=np.float32).reshape(-1,2)
 return canonical(v[f],n[f],uv[f])
assert not (H/'native-fidelity-review.json').exists();started=time.monotonic();export=read(H/'export-manifest.json');assert sha(H/'native-expectations.npz')==export['expectations_sha256']
report=read(B/'aaa22-beach-foot-candidate-dump-1/result.json');baseline=read(B/'aaa12-shore1-candidate-dump-1/result.json');assert report['result']=='BEACH_FOOT1_NATIVE_ARRAYS_DUMPED' and baseline['result']=='SHORE_FINISH1_NATIVE_ARRAYS_DUMPED'
d=np.load(H/'native-expectations.npz');vertices=d['vertices_cm'];faces=d['triangles'];normals=d['normals'];uv=d['corner_uv'];roles=d['material_indices'];slots=export['material_slots'];records=[]
# Read the transferred triangles from the prior native sand section exactly once.
ids=json.loads((H/'contact-proposal.json').read_text())['changed_face_ids']
patch_source,_,_=canonical(vertices[faces[ids]],normals[ids],uv[ids])
base_sand=native(next(x for x in baseline['sections'] if x['role']==slots[1]))
def keys(a):return np.ascontiguousarray(a).reshape(-1,9).view(np.dtype((np.void,36))).reshape(-1)
mask=np.isin(keys(base_sand[0]),keys(patch_source));assert mask.sum()==len(ids)
patch_native=tuple(a[mask].copy() for a in base_sand);remaining_sand=tuple(a[~mask].copy() for a in base_sand)
del base_sand,patch_source;gc.collect()
for row in report['sections']:
 index=slots.index(row['role']);selected=roles==index
 source_p,source_n,source_uv=canonical(vertices[faces[selected]],normals[selected],uv[selected]);actual_p,actual_n,actual_uv=native(row);rec=dict(role=row['role'],source_triangles=len(source_p),native_triangles=len(actual_p))
 exact=source_p.shape==actual_p.shape and np.array_equal(source_p,actual_p);rec['every_triangle_corner_position_exact']=exact
 if exact:
  maximum=0.;invalid=0
  for offset in range(0,len(source_p),200000):
   a=actual_n[offset:offset+200000].astype(float);b=source_n[offset:offset+200000].astype(float);length=np.linalg.norm(a,axis=2)*np.linalg.norm(b,axis=2);invalid+=int((length<.5).sum());angle=np.degrees(np.arccos(np.clip((a*b).sum(2)/np.maximum(length,1e-20),-1,1)));maximum=max(maximum,float(angle.max()))
  direct=float(np.max(abs(actual_uv-source_uv)));flipped=source_uv.copy();flipped[:,:,1]=1-flipped[:,:,1];inverse=float(np.max(abs(actual_uv-flipped)));rec.update(maximum_normal_error_degrees=maximum,invalid_normals=invalid,normals_within_one_degree=maximum<1 and invalid==0,uv_fidelity=min(direct,inverse)<.0001,uv_error=min(direct,inverse));del flipped
 del source_p,source_n,source_uv
 if index==1:base_p,base_n,base_uv=remaining_sand
 else:
  base_p,base_n,base_uv=native(next(x for x in baseline['sections'] if x['role']==row['role']))
  if index==0:base_p,base_n,base_uv=canonical(np.concatenate([base_p,patch_native[0]]),np.concatenate([base_n,patch_native[1]]),np.concatenate([base_uv,patch_native[2]]))
 rec.update(accepted_native_positions_exact=np.array_equal(actual_p,base_p),accepted_native_uvs_exact=np.array_equal(actual_uv,base_uv),accepted_native_normals_exact=np.array_equal(actual_n,base_n))
 rec['protected_section']=True
 records.append(rec);(H/'native-fidelity-progress.json').write_text(json.dumps(dict(records=records,elapsed=time.monotonic()-started),indent=2));del actual_p,actual_n,actual_uv,base_p,base_n,base_uv;gc.collect()
protected=all(x['accepted_native_normals_exact'] and x['accepted_native_positions_exact'] and x['accepted_native_uvs_exact'] for x in records if x['protected_section'])
passed=protected and all(x.get('every_triangle_corner_position_exact') and x.get('normals_within_one_degree') and x.get('uv_fidelity') for x in records)
result=dict(result='BEACH_FOOT1_NATIVE_FIDELITY_PASS' if passed else 'BEACH_FOOT1_NATIVE_FIDELITY_INCOMPLETE',records=records,protected_sections_exact=protected,source_sha256=export['source_sha256'],fbx_sha256=export['fbx_sha256'],elapsed=time.monotonic()-started,native_accepted=False,production_promoted=False,scope='All LOD0 triangle positions, material roles, normals and UVs. All prior native positions/normals/UVs exact after transferring the 1356 inspected beach contact faces from sand to limestone. Art, collision and performance reviewed separately.')
(H/'native-fidelity-review.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));assert passed

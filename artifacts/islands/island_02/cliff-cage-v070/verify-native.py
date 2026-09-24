"""Independent all-triangle/corner comparison of native diagnostic arrays."""
from pathlib import Path
import numpy as np,json,hashlib,time,gc
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
N=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa03-continuous69-dump-1')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def canonical(p,n,uv):
    corner=np.lexsort((p[:,:,2],p[:,:,1],p[:,:,0]),axis=1)
    p=np.take_along_axis(p,corner[:,:,None],axis=1);n=np.take_along_axis(n,corner[:,:,None],axis=1);uv=np.take_along_axis(uv,corner[:,:,None],axis=1)
    flat=p.reshape(-1,9);order=np.lexsort(tuple(flat[:,i] for i in range(8,-1,-1)))
    return p[order],n[order],uv[order]
assert not (H/'native-fidelity-review.json').exists();started=time.monotonic();export=read(H/'export-manifest.json');assert sha(H/'native-expectations.npz')==export['expectations_sha256'];report=read(N/'result.json');assert report['result']=='CONTINUOUS69_NATIVE_ARRAYS_DUMPED'
d=np.load(H/'native-expectations.npz');vertices=d['vertices_cm'];faces=d['triangles'];normals=d['normals'];uv=d['corner_uv'];roles=d['material_indices'];slots=export['meshes'][0]['material_slots'];records=[]
for row in report['sections']:
    for info in row['files'].values():assert sha(Path(info['path']))==info['sha256']
    index=slots.index(row['role']);selected=roles==index
    native_v=np.fromfile(row['files']['positions']['path'],dtype=np.float32).reshape(-1,3);native_f=np.fromfile(row['files']['indices']['path'],dtype=np.uint32).reshape(-1,3);native_n=np.fromfile(row['files']['normals']['path'],dtype=np.float32).reshape(-1,3);native_uv=np.fromfile(row['files']['uv']['path'],dtype=np.float32).reshape(-1,2)
    source_p,source_n,source_uv=canonical(vertices[faces[selected]],normals[selected],uv[selected]);actual_p,actual_n,actual_uv=canonical(native_v[native_f],native_n[native_f],native_uv[native_f]);rec=dict(role=row['role'],source_triangles=len(source_p),native_triangles=len(actual_p))
    exact=source_p.shape==actual_p.shape and np.array_equal(source_p,actual_p);rec['every_triangle_corner_position_exact']=exact
    if exact:
        maximum=0.;invalid=0
        for offset in range(0,len(source_p),200000):
            a=actual_n[offset:offset+200000].astype(float);b=source_n[offset:offset+200000].astype(float);length=np.linalg.norm(a,axis=2)*np.linalg.norm(b,axis=2);invalid+=int((length<.5).sum());angle=np.degrees(np.arccos(np.clip((a*b).sum(2)/np.maximum(length,1e-20),-1,1)));maximum=max(maximum,float(angle.max()))
        direct=float(np.max(abs(actual_uv-source_uv)));flipped=source_uv.copy();flipped[:,:,1]=1-flipped[:,:,1];inverse=float(np.max(abs(actual_uv-flipped)));rec.update(matched_corners=len(source_p)*3,maximum_normal_error_degrees=maximum,invalid_normals=invalid,maximum_direct_uv_error=direct,maximum_flipped_v_uv_error=inverse,normals_within_one_degree=maximum<1 and invalid==0,uv_fidelity=min(direct,inverse)<.0001)
        del flipped
    records.append(rec);(H/'native-fidelity-progress.json').write_text(json.dumps(dict(records=records,elapsed=time.monotonic()-started),indent=2));del source_p,source_n,source_uv,actual_p,actual_n,actual_uv,native_v,native_f,native_n,native_uv;gc.collect()
passed=all(x.get('every_triangle_corner_position_exact') and x.get('normals_within_one_degree') and x.get('uv_fidelity') for x in records)
result=dict(result='NATIVE69_ALL_TRIANGLE_NORMAL_UV_CORRESPONDENCE_PASS' if passed else 'NATIVE69_CORRESPONDENCE_INCOMPLETE',records=records,source_sha256=export['source_sha256'],fbx_sha256=export['meshes'][0]['fbx_sha256'],elapsed=time.monotonic()-started,native_accepted=False,production_promoted=False,known_root_footprint_defects=233,scope='All imported LOD0 triangle positions/material roles/corner normals/UV correspondence. Does not establish art quality, routes, roots, runtime cost or current-package approval.')
(H/'native-fidelity-review.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

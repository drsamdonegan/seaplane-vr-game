"""Read-only match of failed native triangles and a minimal source-conditioning proposal."""
from pathlib import Path
import json,gzip,hashlib,numpy as np,collections
H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa03-cage31-import-diag-1')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def keys(v,f):return [tuple(sorted(tuple(float(x) for x in v[i]) for i in face)) for face in f]
report=json.loads((B/'result.json').read_text());payload=B/'native-sections.json.gz';assert sha(payload)==report['payload_sha256']
d=np.load(H/'SM_Island02_Sector_04.npz');v=d['blender_vertices_m'];f=d['triangles'];scale=np.array([100,-100,100],np.float32);cm=v*scale
source=keys(cm,f);native=[]
for part in json.loads(gzip.decompress(payload.read_bytes())):
    native.extend(keys(np.array(part['vertices'],np.float32),np.array(part['indices']).reshape(-1,3)))
a=collections.Counter(source);b=collections.Counter(native);missing=a-b;added=b-a
assert not added and sum(missing.values())==2
missing_ids=[i for i,k in enumerate(source) if k in missing]
assert missing_ids==[38501,38502]
records=[];proposal=v.copy()
for face in missing_ids:
    points=cm[f[face]];duplicates=[(int(f[face,i]),int(f[face,j])) for i in range(3) for j in range(i+1,3) if np.array_equal(points[i],points[j])]
    assert len(duplicates)==1
    records.append(dict(face=face,source_vertices=f[face].tolist(),duplicate_pair=list(duplicates[0]),source_positions_m=v[f[face]].tolist(),native_positions_cm=points.tolist()))
pair=sorted(records[0]['duplicate_pair']);assert all(sorted(r['duplicate_pair'])==pair for r in records)
keep,change=pair;sign=np.sign(float(v[change,0])-float(v[keep,0]));assert sign!=0
steps=0
while np.array_equal(proposal[keep]*scale,proposal[change]*scale):
    proposal[change,0]=np.nextafter(proposal[change,0],np.float32(np.inf*sign));steps+=1;assert steps<=8
delta=float(abs(proposal[change,0]-v[change,0]));assert 0<delta<=2e-5
affected=np.flatnonzero(np.any(f==change,axis=1))
def geometry(points):
    tri=points[f].astype(float);cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);return cross,np.linalg.norm(cross,axis=1)/2
old_cross,old_area=geometry(v);new_cross,new_area=geometry(proposal);native_cross,native_area=geometry(proposal*scale)
assert new_area.min()>1e-10 and native_area.min()>0 and np.all(np.einsum('ij,ij->i',old_cross[affected],new_cross[affected])>0)
assert np.array_equal(proposal[:,1:],v[:,1:]) and np.sum(np.any(proposal!=v,axis=1))==1
assert change not in d['common_cap_vertex_ids'] and 169.9<-float(v[change,1])<178.1 and 14.5<float(v[change,2])<20.3
out=dict(result='NATIVE_TRIANGLE_LOSS_DIAGNOSED',source_sha256=sha(H/'DriftwoodCove_CliffCage.blend'),native_payload_sha256=sha(payload),source_triangles=len(f),native_triangles=len(native),missing_faces=records,unexpected_native_triangles=0,cause='Two distinct source points round to the same centimetre float32 position, collapsing their two connecting faces. Unreal removes exactly those zero-area faces.',proposal=dict(applied=False,vertex=change,coordinate='Blender X',before=v[change].tolist(),after=proposal[change].tolist(),float32_nextafter_steps=steps,displacement_m=delta,affected_faces=affected.tolist(),all_source_areas_above1e10=True,all_native_areas_positive=True,minimum_proposed_source_area_m2=float(new_area.min()),minimum_proposed_native_area_cm2=float(native_area.min()),affected_face_winding_preserved=True,original_y_z_exact=True,shared_cap_untouched=True),next='Author a fresh successor through Blender MCP with bounded source X conditioning before custom normals. Save/reopen, repeat affected source/export/native checks and actual comparisons. Do not lower triangle or normal gates.')
(H/'import-loss-analysis.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))

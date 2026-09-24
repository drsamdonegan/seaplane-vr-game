"""Read-only source/native correspondence for the existing four-LOD scanned ledge."""
from pathlib import Path
import json,gzip,hashlib,collections
import numpy as np
from scipy.spatial import cKDTree
H=Path(__file__).parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
source=json.loads((H/'mesh-source.json').read_text());native=json.loads(gzip.decompress((H/'native-mesh-buffers.json.gz').read_bytes()));reports=[]
for record,data in zip(source['lods'],native):
 lod=record['lod'];p=H/('ledge-lod'+str(lod)+'-expected.npz');assert sha(p)==record['expected_sha256']
 # NpzFile.__getitem__ decompresses on every access. Cache each immutable array once.
 with np.load(p) as archive:e={name:archive[name] for name in archive.files}
 v=np.array(data['vertices']);tri=np.array(data['indices']).reshape(-1,3);norm=np.array(data['normals']);uv=np.array(data['uv']);distance,nearest=cKDTree(e['vertices_cm']).query(v);assert distance.max()<.001,distance.max();a=collections.Counter(tuple(sorted(x)) for x in nearest[tri]);b=collections.Counter(tuple(sorted(x)) for x in e['triangles']);assert a==b,'Exact triangle surface correspondence'
 sourcefaces={tuple(sorted(x)):i for i,x in enumerate(e['triangles'])};assert len(sourcefaces)==len(e['triangles']);normal_error=uv_error=0.
 for face in tri:
  indices=nearest[face];i=sourcefaces[tuple(sorted(indices))];expected_indices=e['triangles'][i]
  for actual,vi in zip(face,indices):
   j=int(np.flatnonzero(expected_indices==vi)[0]);n=e['corner_normals'][i,j];dot=np.dot(norm[actual],n)/(np.linalg.norm(norm[actual])*np.linalg.norm(n));normal_error=max(normal_error,float(np.degrees(np.arccos(np.clip(dot,-1,1)))));wanted=e['corner_uv'][i,j].copy();wanted[1]=1-wanted[1];uv_error=max(uv_error,float(np.max(np.abs(uv[actual]-wanted))))
 assert normal_error<.5 and uv_error<2e-5,(lod,normal_error,uv_error)
 reports.append(dict(lod=lod,triangles=len(tri),maximum_position_error_cm=float(distance.max()),maximum_normal_error_degrees=normal_error,maximum_uv_error=uv_error,uv_convention='Unreal V=1-Blender V',topology_exact=True))
 print('Verified source/native LOD',lod,flush=True)
assert len(reports)==4;r=dict(result='ALL_FOUR_LOD_SCAN_FIDELITY_PASS',source_sha256=source['sha256'],native_buffers_sha256=sha(H/'native-mesh-buffers.json.gz'),mesh=source['native_mesh'],lods=reports);(H/'mesh-fidelity.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))

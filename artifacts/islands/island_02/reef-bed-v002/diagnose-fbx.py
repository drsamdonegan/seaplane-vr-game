"""Read the actual historical export before deciding the shading authority."""
from pathlib import Path
import sys,json,gzip,hashlib
import numpy as np
from scipy.spatial import cKDTree
H=Path(__file__).parent;R=H.parents[3];sys.path.insert(0,str(R/'scripts/game'))
import canopy_fbx as F
from verify_shore_shading import layer_values
from verify_pine_material_native import canonical
native=json.loads(gzip.decompress((H/'native-mesh-buffers.json.gz').read_bytes()))
old=json.loads((R/'gates/rock-normal-read/fixed-correspondence.json').read_text());rows=[]
for d in native:
 lod=d['lod'];name='SM_ShoreLedge_01'+('_LOD'+str(lod) if lod else '');p=R/'artifacts/environment/shore-rocks-v1'/(name+'.fbx');digest=hashlib.sha256(p.read_bytes()).hexdigest();assert digest==next(x['fbx_sha256'] for x in old['rows'] if x['name']==name)
 f=F.parse(p);root,_=sys.modules['_canopy_binary_fbx.parse_fbx'].parse(str(p));g=next(x for x in F.child(root,'Objects').elems if x.id==b'Geometry');uv=layer_values(g,'LayerElementUV','UV',f['faces'],2).reshape(-1,3,2);uv[:,:,1]=1-uv[:,:,1]
 with np.load(H/('ledge-lod'+str(lod)+'-expected.npz')) as z:e={k:z[k] for k in z.files}
 assert np.max(abs(f['vertices_cm']*[1,-1,1]-e['vertices_cm']))<.001
 assert np.array_equal(f['faces'],e['triangles'])
 pnts=f['vertices_cm']*[1,-1,1];dist,idx=cKDTree(pnts).query(np.array(d['vertices']));tri=np.array(d['indices']).reshape(-1,3)
 expected=np.concatenate([pnts[f['faces']],f['corner_normals'].reshape(-1,3,3)*[1,-1,1],uv],axis=2)
 nativec=np.concatenate([np.array(d['vertices']),np.array(d['normals']),np.array(d['uv'])],axis=1)[tri]
 k,w,c=canonical(f['faces'],np.zeros(len(tri)),expected);ak,a,ac=canonical(idx[tri],np.zeros(len(tri)),nativec);assert np.array_equal(k,ak)
 n=a[:,:,3:6];s=w[:,:,3:6];ang=np.degrees(np.arccos(np.clip(np.sum(n*s,axis=2)/np.linalg.norm(n,axis=2)/np.linalg.norm(s,axis=2),-1,1)))
 bn=e['corner_normals'];fn=f['corner_normals'].reshape(-1,3,3)*[1,-1,1];ba=np.degrees(np.arccos(np.clip(np.sum(bn*fn,axis=2)/np.linalg.norm(bn,axis=2)/np.linalg.norm(fn,axis=2),-1,1)))
 row=dict(lod=lod,fbx=str(p),fbx_sha256=digest,triangles=len(tri),position_cm=float(abs(a[:,:,:3]-w[:,:,:3]).max()),normal_component=float(abs(n-s).max()),normal_degrees=float(ang.max()),uv=float(abs(a[:,:,6:8]-w[:,:,6:8]).max()),winding_agrees=bool((np.sum(c*ac,axis=1)>0).all()),blender_to_fbx_normal_degrees=float(ba.max()),blender_to_fbx_normal_corners_over_half_degree=int((ba>.5).sum()),blender_geometry_matches_export=True)
 rows.append(row)
(H/'fbx-diagnosis.json').write_text(json.dumps(dict(scope='Read-only diagnosis, no acceptance gate changed',rows=rows),indent=2)+'\n');print(json.dumps(rows,indent=2))

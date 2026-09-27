from pathlib import Path
import numpy as np,json,gzip
from scipy.spatial import cKDTree
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
rows=[];data={}
for meta in read(H/'native-normal-final-exports.json'):
 tr=np.array(meta['world_transform']);parts={}
 for kind in ['old','new']:
  sections=json.loads(gzip.decompress((H/meta[kind]).read_bytes()));vs=[];ns=[];fs=[];offset=0
  for s in sections:
   v=np.array(s['vertices']);vs.append(v);ns.append(np.array(s['normals']));fs.append(np.array(s['triangles']).reshape(-1,3)+offset);offset+=len(v)
  v=np.concatenate(vs)*tr[7:]+tr[:3];n=np.concatenate(ns)/tr[7:];n/=np.linalg.norm(n,axis=1)[:,None];parts[kind]=(v,n,np.concatenate(fs))
 a,an,af=parts['old'];b,bn,bf=parts['new'];dist,idx=cKDTree(a).query(b);reverse,_=cKDTree(b).query(a);centroids_a=a[af].mean(1);centroids_b=b[bf].mean(1);cd,ci=cKDTree(centroids_a).query(centroids_b);assert max(dist.max(),reverse.max(),cd.max())<.025;assert len(af)==len(bf)
 source=np.load(H/(meta['key']+'-final-source.npz'));v=source['vertices']*100;v[:,1]*=-1;n=source['normals'].copy();n[:,1]*=-1;sd,si=cKDTree(v).query(b);errors=np.linalg.norm(bn-n[si],axis=1);assert errors.max()<.015,(meta['key'],errors.max());data[meta['key']]=(b,bn)
 rows.append(dict(key=meta['key'],triangles=len(bf),max_position_difference_cm=float(max(dist.max(),reverse.max())),max_triangle_centroid_difference_cm=float(cd.max()),max_source_normal_error=float(errors.max()),changed_normals=int((np.linalg.norm(bn-an[idx],axis=1)>.005).sum())))
p=np.load(H/'Plateau-final-source.npz')['vertices']*100;p[:,1]*=-1;c=np.load(H/'Coast-final-source.npz')['vertices']*100;c[:,1]*=-1;sp=[];trees={k:cKDTree(v[0]) for k,v in data.items()}
for i,j,d in read(H/'seam-pairs.json'):
 normals=[]
 for key,point in [('Plateau',p[i]),('Coast',c[j])]:
  v,n=data[key];inds=trees[key].query_ball_point(point,.025);assert inds;normals.append(n[inds].mean(0))
 sp.append(float(np.linalg.norm(normals[0]-normals[1])))
assert max(sp)<.015,max(sp)
r=dict(result='GEOMETRY_UNCHANGED_AND_SHARED_WORLD_NORMALS_PASS',meshes=rows,shared_vertices=len(sp),max_seam_normal_error=max(sp),flight_tests=False);(H/'native-geometry-verification.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))

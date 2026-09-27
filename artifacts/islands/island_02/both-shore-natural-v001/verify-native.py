"""Check every oriented render triangle, corner normal/UV0 and render colour/UV1."""
from pathlib import Path
import json,numpy as np,hashlib,gc
from scipy.spatial import cKDTree
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def canonical(p,n,uv):
 start=np.lexsort((p[:,:,2],p[:,:,1],p[:,:,0]),axis=1)[:,0];corner=(start[:,None]+np.arange(3))%3
 p=np.take_along_axis(p,corner[:,:,None],axis=1);n=np.take_along_axis(n,corner[:,:,None],axis=1);uv=np.take_along_axis(uv,corner[:,:,None],axis=1)
 flat=p.reshape(-1,9);order=np.lexsort(tuple(flat[:,i] for i in range(8,-1,-1)));return p[order],n[order],uv[order]
exp=read(H/'export-manifest.json');assert sha(H/'native-expectations.npz')==exp['expectations_sha256'];d=np.load(H/'native-expectations.npz');v=d['vertices_cm'];f=d['triangles'];n=d['normals'];uv=d['corner_uv'];mat=d['material_indices'];rows=[]
for row in read(H/'native-dump.json')['sections']:
 files=row['files']
 for q in files.values():assert sha(q['path'])==q['sha256']
 index=exp['source_slots'].index(row['role']);ix=mat==index;p=np.fromfile(files['positions']['path'],np.float32).reshape(-1,3);tri=np.fromfile(files['indices']['path'],np.uint32).reshape(-1,3);nn=np.fromfile(files['normals']['path'],np.float32).reshape(-1,3);u=np.fromfile(files['uv']['path'],np.float32).reshape(-1,2)
 sp,sn,su=canonical(v[f[ix]],n[ix],uv[ix]);ap,an,au=canonical(p[tri],nn[tri],u[tri]);assert np.array_equal(sp,ap),(index,'Oriented positions differ');maximum=0
 for start in range(0,len(ap),200000):
  a=an[start:start+200000].astype(float);b=sn[start:start+200000].astype(float);length=np.linalg.norm(a,axis=2)*np.linalg.norm(b,axis=2);assert length.min()>.5;angle=np.degrees(np.arccos(np.clip((a*b).sum(2)/length,-1,1)));maximum=max(maximum,float(angle.max()))
 direct=float(abs(au-su).max());su[:,:,1]=1-su[:,:,1];inverse=float(abs(au-su).max());error=min(direct,inverse);assert maximum<1 and error<.0001
 rows.append(dict(section=index,triangles=len(ap),oriented_position_exact=True,maximum_normal_error_deg=maximum,uv0_error=error));del sp,sn,su,ap,an,au,p,tri,nn,u;gc.collect()
c=read(H/'native-mask-colors.json')
for q in c['files'].values():assert sha(q['path'])==q['sha256']
p=np.fromfile(c['files']['positions']['path'],np.float32).reshape(-1,3);color=np.fromfile(c['files']['colors']['path'],np.float32).reshape(-1,4);mask=np.fromfile(c['files']['uv1']['path'],np.float32).reshape(-1,2)
# Native render vertices split at UV seams. Match each position/UV1 pair to a real
# source corner, then check the colour belonging to that source vertex.
ids=f.ravel();expected_uv=d['corner_uv1'].reshape(-1,2).copy();expected_uv[:,1]=1-expected_uv[:,1]
lookup=np.concatenate([v[ids]*.01,expected_uv],axis=1);unique,first=np.unique(lookup,axis=0,return_index=True);tree=cKDTree(unique);dist,index=tree.query(np.concatenate([p*.01,mask],axis=1));assert dist.max()<1e-6,float(dist.max());chosen=ids[first[index]];err=abs(color-d['vertex_rgba'][chosen]).max(0);assert np.all(err<1/255+1e-7),err
r=dict(result='SHORE_RENDER_SOURCE_FIDELITY_PASS',sections=rows,triangles=sum(r['triangles'] for r in rows),render_vertices=len(p),all_oriented_triangle_positions_exact=True,maximum_rgba_error=err.tolist(),maximum_position_uv1_pair_error=float(dist.max()),uv_channels=c['uv_channels'],scope='Every oriented LOD0 triangle, corner normal and UV0; every render position/UV1 pair and vertex colour checked against source.')
(H/'native-fidelity.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
